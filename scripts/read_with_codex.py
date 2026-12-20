"""Give one sealed handoff to a fresh, ChatGPT-authenticated Codex CLI reader."""
import argparse
import fcntl
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline" / "src"))

from wmed.review.local import FILES, check_instruction, check_primary, digest, encode
from wmed.review.instruction_check import identity as instruction_identity
from check_unit_spans import check as check_unit_spans

INSTRUCTION_FILES = {"candidate.md", "packet.json", "corpus.txt", "instructions.md", "identity.txt"}


def read(handoff):
    handoff = handoff.resolve()
    role = handoff.name
    if not handoff.is_relative_to(ROOT / "runs") or role not in {"primary", "independent"}:
        raise ValueError("Choose a private primary or independent handoff in runs/.")
    credential_names = ("API_KEY", "API_BASE", "BASE_URL", "ACCESS_TOKEN", "AUTH_TOKEN")
    variables = {key: value for key, value in os.environ.items()
                 if not any(token in key for token in credential_names)}
    login = subprocess.run(["codex", "login", "status"], capture_output=True, text=True, env=variables)
    if login.returncode or "Logged in using ChatGPT" not in login.stdout + login.stderr:
        raise ValueError("A ChatGPT login is required for this reader.")

    response = handoff / "response.json"
    with (handoff / ".codex-reader.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if response.exists():
            raise ValueError(f"A reading already exists at {response}")
        session = uuid.UUID(os.environ["WMED_ATTEMPT"]).hex if "WMED_ATTEMPT" in os.environ else uuid.uuid4().hex
        attempt = handoff.parent / "reader-attempts" / f"{role}-{session}"
        attempt.mkdir(parents=True, mode=0o700)
        checker = "check-primary" if role == "primary" else "check-instruction"
        inputs = FILES if role == "primary" else INSTRUCTION_FILES
        recorded = json.loads((handoff / "hashes.json").read_bytes())
        if set(recorded) != inputs:
            raise ValueError("Unexpected sealed input inventory")
        with tempfile.TemporaryDirectory(prefix="wm-clinical-review-") as temp:
            work = Path(temp)
            names = inputs | {"hashes.json"}
            if role == "primary":
                names = names | {"worksheet.json"}
            for name in names:
                shutil.copyfile(handoff / name, work / name)
            # The CLI already denies network access. Run the offline validator directly
            # inside that sandbox so macOS does not need to nest sandbox-exec.
            validate = shlex.join(["env", f"PYTHONPATH={ROOT / 'pipeline/src'}", sys.executable, "-m", "wmed.review.local", checker, ".", "response.json"])
            if role == "primary":
                validate += " && " + shlex.join(["env", f"PYTHONPATH={ROOT / 'pipeline/src'}", sys.executable, str(ROOT / "scripts/check_unit_spans.py"),
                                                  ".", "response.json"])
            variables.update(PYTHONPATH=str(ROOT / "pipeline/src"), PYTHONDONTWRITEBYTECODE="1")
            prompt = (
                f"You are the fresh {role} clinical reader, session {session}. Read only the sealed "
                "clinical material in the current folder. Follow instructions.md and the supplied "
                "worksheet if present. Check the full requested scope against the named originals. "
                "Preserve adverse and uncertain findings. Write your completed response.json here. "
                f"To validate its format and quotations run the following command.\n{validate}\n"
                "Use local reading tools only. Other chapters, other reviews, external sources "
                "and model APIs are outside this handoff."
            )
            for name, expected in recorded.items():
                if digest((work / name).read_bytes()) != expected:
                    raise ValueError(f"Changed sealed input: {name}")
            if role == "primary":
                worksheet = json.loads((work / "worksheet.json").read_bytes())
                if worksheet["request"] != digest(encode(recorded)):
                    raise ValueError("Worksheet and frozen request identify different inputs")
            else:
                content = {name: (work / name).read_bytes() for name in inputs - {"identity.txt"}}
                if instruction_identity(content) != (work / "identity.txt").read_text().strip():
                    raise ValueError("Independent instruction identity differs from its inputs")
            command = ["codex", "exec", "--ignore-user-config", "--ephemeral", "--skip-git-repo-check",
                       "--sandbox", "workspace-write", "-c", 'forced_login_method="chatgpt"',
                       "-c", 'model_reasoning_effort="high"', "-c", 'web_search="disabled"',
                       "-c", "sandbox_workspace_write.network_access=false", "--cd", temp, "-"]
            print(f"Reading {handoff.name}. Private attempt: {attempt}", flush=True)
            with (attempt / "execution.log").open("wb") as log:
                job = subprocess.run(command, input=prompt.encode(), stdout=log,
                                     stderr=subprocess.STDOUT, cwd=work, env=variables)
            returned = attempt / "response.json"
            if (work / "response.json").is_symlink():
                raise ValueError("The reader must return a regular response file")
            if (work / "response.json").is_file():
                shutil.copyfile(work / "response.json", returned)
            if job.returncode:
                raise ValueError(f"Codex returned {job.returncode}. See {attempt}")
        if role == "primary":
            check_primary(handoff, returned)
            errors = check_unit_spans(handoff, returned)
            if errors:
                raise ValueError(f"Rejected unit quotations: {errors}. Retained {returned}")
        else:
            check_instruction(handoff, returned)
        # Install only a fully written result. Never replace a concurrent manual reading.
        with tempfile.NamedTemporaryFile(dir=handoff) as staged:
            staged.write(returned.read_bytes())
            staged.flush()
            os.link(staged.name, response)
        print(response)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handoff", type=Path)
    try:
        read(parser.parse_args().handoff)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(f"Reading incomplete: {exc}")
