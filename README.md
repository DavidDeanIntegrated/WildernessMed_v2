# Wilderness Medicine, second edition

A clinician-facing wilderness medicine reference with a public reading edition and a local, API-free verification workflow. [Read the chapters](https://daviddeanintegrated.github.io/WildernessMed_v2/) · [Edition register](audit/editions.json) · [Source-access requests](SOURCE-ACCESS.md) · [Remaining chapter plan](CORPUS-PLAN.md) · [Curriculum](curriculum/topics.yaml) · [October verification benchmark](audit/october-benchmark/)

The original release manuscripts retain their exact bytes and publication provenance. A new chapter can appear with **Needs physician review** after its whole-chapter and independent instruction checks pass. This label is a public review edition. Physician acceptance requires the physician's explicit decision on that version. Historic acceptance does not transfer to a revision.

## How the Codex review edition is judged

New requests use the Codex whole-chapter rubric and a separately sealed instruction audit. The whole-chapter reader tests the field card, teaching scope, patient scenarios and chapter reasoning. The independent reader checks each consequential field instruction against the named originals. A mistaken dose, missing urgent action, unsupported restriction, inadequate evidence for an instruction, or unexamined section holds the chapter. Both readers judge the frozen manuscript, including its stated limits.

When the evidence leaves a decision to clinical judgment, a reader can record a physician question with the exact interim action already taught and the clinician responsible for the decision. A supported comparison and an original source are required. A note cannot clear an open finding. The public comparison record retains these questions. New editions carry **Needs physician review** until the physician explicitly accepts that manuscript. Older signed readings keep their original protocol and verdict.

## What the readers receive

Both readers can search the full local text of every source listed in a new evidence packet. Background sources outside the packet may appear as short leads. For complete PDF extractions, a navigation index at the end of the evidence file maps physical PDF pages to line ranges when the page text matches exactly after whitespace normalization. Printed numbers may be at the end of a page. The index is outside the source blocks and cannot serve as a quotation. Earlier frozen requests retain their original text and checksums. An extraction labeled `full` can still represent selected pages, an abstract or a PDF with image-only tables. Check the original page, including column headers, footnotes and diagram arrows. Record any additional transcriptions as selected passages with the parent source, location and original file hash. Both readers need a new request when the evidence changes.

## Author and verify a chapter

Use Python 3.12 or later. Create a venv with `python3.12 -m venv .venv`, then install the project with `.venv/bin/python -m pip install -e './pipeline[dev]'`. The review and site build run locally after installing dependencies. Neither needs a model key. The reviewer entry point denies network access, and the inherited provider transport refuses real requests. Authoring and the two fresh Codex readings take place in Codex.

1. Run `.venv/bin/python scripts/corpus_status.py --remaining` to list unfinished topics. Choose the topic in the curriculum, read its scope plan and any mechanism contract, and check the current issuing body's original publication. Work in an ignored directory under `runs/`. Keep source documents in the private local `knowledge/evidence/<source-id>/` store, including `metadata.json` and the original source artifact. Record unavailable sources in the access list.
2. Write the evidence packet and clinician-facing manuscript. Connect each consequential statement and structured field-card instruction to its population, exceptions, evidence and original source. Include numerical claims and chart or table locators. Preserve the distinction between guideline direction, evidence from a study and proposed field judgment.
3. Run `./wmed-local prepare TOPIC --candidate CANDIDATE.md --packet PACKET.json --writer WRITER_ID`. Keep the printed request path. Run `./wmed-local preview REQUEST` to inspect the physician-facing preview. Generate the primary worksheet with `./wmed-local worksheet REQUEST`.
4. Give the request to a fresh primary reader. Generate the separate handoff with `./wmed-local instruction-request REQUEST` and give only that directory to another fresh reader. Primary readers follow the frozen instructions and complete the worksheet. Instruction readers follow their own handoff. Both compare against original passages and report contradictions, missing conditions and uncertain findings. The primary reader can run `./wmed-local check-primary HANDOFF PRIMARY.json` against their own copy of the handoff to check its identity, exact quotations, section coverage and response shape before returning it. The command only reads files. For contract units the primary reader can run `.venv/bin/python scripts/check_unit_spans.py HANDOFF PRIMARY.json` on their own worksheet to locate rejected quotation spans before submission. This reuses the original contract check. The reader must judge whether the passage teaches the required decision. The independent reader can run `./wmed-local check-instruction HANDOFF INDEPENDENT.json` to verify the exact quotations and see the number of open findings before returning the reading.
5. Run `./wmed-local finish REQUEST PRIMARY.json --instruction-response INDEPENDENT.json`. Preserve the complete private reading, content hashes and prior attempts. Resolve clinical defects against original evidence and refreeze. Unread sections, a contradictory instruction or an unresolved high-risk issue keep the draft out of the public reading edition.
6. Inspect the final preview with `./wmed-local preview REQUEST --reading READING`. Run `.venv/bin/python scripts/review_edition.py REQUEST PRIMARY.json INDEPENDENT.json` to apply the edition acceptance criteria and validate the field card. Add `--stage` to export the checked edition to the public tree. Review the export before committing and rebuilding the site. The public register records the manuscript hash, packet, verifier result, paired response hashes and a row-by-row clinical comparison index. Source passage digests allow a custodian with the private files to reproduce the comparisons without redistributing textbooks or publisher full text.

### Running a fresh reader from the terminal

For a private revision with separate `primary/` and `independent/` directories, run `.venv/bin/python scripts/read_with_codex.py runs/REVISION/vN/primary` and repeat with the independent directory. Each invocation uses a fresh Codex CLI session with ChatGPT sign-in and gives it only the files for that role. The script validates the returned response against the original handoff and keeps the attempt in the private revision directory. Continue with the paired `finish` and edition checks above.

## Physician reading list

Run `.venv/bin/python scripts/corpus_status.py --reading-list` to refresh `runs/Physician reading list.md`. This local file links each public chapter and its decision notes where available. A private preview appears only if it belongs to the current request. The inventory checks that the acceptance receipt belongs to the same reading and that no open comparisons remain. Staging still reruns the full release checks.

## Build and test

From the root, run `.venv/bin/python -m pytest -q pipeline/tests` and `.venv/bin/python scripts/check_editions.py`. In `site/`, run `npm ci` once, then `npm run build`. GitHub Pages serves the prebuilt `docs/` directory. Editing a public manuscript invalidates its stored review identity.

The public repository carries bibliographic records; keep a separate protected copy of private evidence, frozen requests and original reader responses. The public register documents what was checked. It cannot reconstruct licensed source text or demonstrate clinical correctness by itself.

The local migration preserved the inherited release artifacts in `runs/inherited-releases/`. Recheck them with `.venv/bin/python scripts/check_editions.py --original-archive runs/inherited-releases`. The separate private evidence store includes 1,273 inherited source records. Completeness varies by record. A bibliographic entry alone cannot support a clinical instruction.

For chapters with a private sequence of paired handoffs, run `.venv/bin/python scripts/revision_history.py TOPIC runs/REVISION_FOLDER` to generate a public index of earlier findings, raw response digests and the edition that cleared release. A missing reading is recorded explicitly. [Water treatment revisions](audit/water-treatment/review-history.json) · [Leptospirosis revisions](audit/id-lepto-zoonoses/review-history.json)

## Vercel Services

Use the repository root as the [Vercel Services](https://vercel.com/docs/services) project root. Keep the shared files outside the service directories available to the build. The CLI and Git builds need the public edition register, scripts, curriculum, pipeline and published reports. The private evidence store and drafts are excluded by `.vercelignore`.

- `handbook` serves the static Astro site at `/` and all subpaths. Its build installs the Python validation package, checks the edition register, generates `site/dist`, indexes it with Pagefind and writes the offline cache. A failed check stops the build. The usual `npm run build` still targets GitHub Pages at `/WildernessMed_v2/` in `docs/`.
- `verifier` has no public route. Its only endpoint, `GET` or `HEAD /health`, checks that the Python process responds. It cannot start a review, read a draft or attest to a chapter. Neither service calls the other at runtime, so there are no bindings or internal URLs to configure.

For a local smoke test, use Node with npm and Python 3.12 on PATH. The build uses uv when available and otherwise creates a site-local virtual environment with python3.12. From the repository root run the following commands.

```sh
npm ci --prefix site
npx vercel@69.2.0 dev --local --listen 127.0.0.1:3187
```

Check a chapter, search and `/offline/` at [the local handbook](http://127.0.0.1:3187/). Both `/health` and `/verifier/health` should return 404 on that port. Restart after changing a chapter to rebuild the checked preview. Keep the development server on loopback. The CLI can serve non-ignored repository files directly in local mode, including source files outside the static output. Use a clean checkout for testing.
