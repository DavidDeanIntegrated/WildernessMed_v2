# Wilderness Medicine, second edition

A clinician-facing wilderness medicine reference with a public reading edition and a local, API-free verification workflow. [Read the chapters](https://daviddeanintegrated.github.io/WildernessMed_v2/) · [Edition register](audit/editions.json) · [Source-access requests](SOURCE-ACCESS.md) · [Curriculum](curriculum/topics.yaml)

The original release manuscripts retain their exact bytes and publication provenance. A new chapter can appear with **Needs physician review** after its whole-chapter and independent instruction checks pass. This label is a public review edition. Physician acceptance requires the physician's explicit decision on that version. Historic acceptance does not transfer to a revision.

## Author and verify a chapter

Use Python 3.12 or later. Create a venv with `python3.12 -m venv .venv`, then install the project with `.venv/bin/python -m pip install -e './pipeline[dev]'`. The review and site build run locally after installing dependencies. Neither needs a model key. The reviewer entry point denies network access, and the inherited provider transport refuses real requests. Authoring and the two fresh Codex readings take place in Codex.

1. Choose the topic in the curriculum, read its scope plan and any mechanism contract, and check the current issuing body's original publication. Work in an ignored directory under `runs/`. Keep source documents in the private local `knowledge/evidence/<source-id>/` store, including `metadata.json` and the original source artifact. Record unavailable sources in the access list.
2. Write the evidence packet and clinician-facing manuscript. Connect each consequential statement and structured field-card instruction to its population, exceptions, evidence and original source. Include numerical claims and chart or table locators. Preserve the distinction between guideline direction, evidence from a study and proposed field judgment.
3. Run `./wmed-local prepare TOPIC --candidate CANDIDATE.md --packet PACKET.json --writer WRITER_ID`. Keep the printed request path. Run `./wmed-local preview REQUEST` to inspect the physician-facing preview. Generate the primary worksheet with `./wmed-local worksheet REQUEST`.
4. Give the request to a fresh primary reader. Generate the separate handoff with `./wmed-local instruction-request REQUEST` and give only that directory to another fresh reader. Primary readers follow the frozen instructions and complete the worksheet. Instruction readers follow their own handoff. Both compare against original passages and report contradictions, missing conditions and uncertain findings. The clinical meaning of an exact quotation match still requires judgment.
5. Run `./wmed-local finish REQUEST PRIMARY.json --instruction-response INDEPENDENT.json`. Preserve the complete private reading, content hashes and prior attempts. Resolve clinical defects against original evidence and refreeze. Unread sections, a contradictory instruction or an unresolved high-risk issue keep the draft out of the public reading edition.
6. Inspect the final preview with `./wmed-local preview REQUEST --reading READING`. The public register records the manuscript hash, packet, verifier result, paired response hashes and a row-by-row clinical comparison index. Source passage digests allow a custodian with the private files to reproduce the comparisons without redistributing textbooks or publisher full text.

## Build and test

From the root, run `.venv/bin/python -m pytest -q pipeline/tests` and `.venv/bin/python scripts/check_editions.py`. In `site/`, run `npm ci` once, then `npm run build`. GitHub Pages serves the prebuilt `docs/` directory. Editing a public manuscript invalidates its stored review identity.

The public repository carries bibliographic records; keep a separate protected copy of private evidence, frozen requests and original reader responses. The public register documents what was checked. It cannot reconstruct licensed source text or demonstrate clinical correctness by itself.
