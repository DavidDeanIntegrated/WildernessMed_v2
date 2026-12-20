# Three-chapter verification pilot

Run from the repository root with the installed environment. All private data stays under runs. The commands below never stage a chapter.

```sh
export PYTHONPATH=pipeline/src
.venv/bin/python scripts/staged_review.py dashboard
.venv/bin/python scripts/staged_review.py prepare
.venv/bin/python scripts/staged_review.py run hemorrhage
```

Use hemorrhage, tick or marinetrauma. Run one coordinator only. Do not run the CLI dispatcher while a fresh session reader is working on that handoff. The CLI requires a ChatGPT login. It runs the two roles serially. After an interruption, inspect the private log, wait for any usage limit to reset, then repeat prepare and run. A valid response is reused. Invalid responses block dispatch and must be preserved for investigation. Follow the README for manual sealed readings, edition checks and publication.

## Author checkpoint

Under runs/pilot-01/TOPIC/REQUEST, read changes.diff, checklist.json and focus.json. Open the linked frozen originals, including adjacent text, table headers, notes and competing guidance. The focus file is an index for author review only. Never give it to final readers. Compare numerical changes separately from prose. A changed quotation or clinical inference still needs a reader even when software finds no difference.

Store each reusable decision under runs/pilot-01/decisions/ID.json. Include id, chapters (array), sources (exact packet source objects), evidence_date, question, population, setting, alternatives, facts, physiology, preferred, exceptions, certainty, verification, physician and locators. Use a new ID for a changed decision. Compare prior decisions against the new patient and source edition. Hash the exact file bytes with SHA-256.

Write audit-v2.json with checklist (SHA-256 of checklist.json), checked (prior objection IDs), claims (triaged changed IDs), decisions (ID to SHA-256 mapping), open (boolean) and concise notes for scenario, boundary, harm, field, card, exceptions, synthesis, adversarial and resolution. A complete form documents judgment. It cannot certify correctness. Resolve material concerns and refreeze changed inputs before final readings. Rubric 1.0 is included in newly generated instructions under the v3 sealed format. Older requests keep their original instructions.

## When reviews disagree

After the second unsuccessful paired round and each later failure, write reassessment.json in that revision directory. Preserve the order of findings.json objections. Each array element contains finding (exact ID and description pair), severity, unsafe (boolean), kind, evidence, response and action. Use the action returned by pilot.route. Use error for incorrect attribution or dangerous care, source for missing evidence, conflict for competing authorities, repeat for earlier disputes, scope for unrelated expansion, editorial for wording, judgment for supported synthesis, uncertainty for incomplete evidence and policy for local decisions. Clinical severity is critical, major, minor, editorial, judgment, uncertainty or policy. Unsafe care always requires correction. A repeat is a comparison prompt, never a waiver. Reassessment changes the revision strategy. It cannot clear a failed reading.

## Measurement

The dashboard uses the private historical CSV and tracked CLI events. Counters are proxies. Unknown totals stay unknown. A running event left by a crash becomes interrupted when the coordinator recovers it. Reader file validation is separate from clinical acceptance. Fresh session readers outside the CLI have no CLI token total. Review repeat candidates manually before labeling a finding novel or crediting either reader with unique detection.

The dashboard also records validated session responses without assigning them CLI totals. Non-CLI workers can use pilot.observe_session with the request directory, revision, role, distinct worker ID, status and stage. Record started and completed separately for elapsed time. Interrupted attempts retain their own ID. A recovered response must still pass both original validators. The remaining-reading estimate assumes one complete pair per unfinished chapter, before any retries.

For field summaries, time the search for a single urgent decision on a phone. Identify the threat, first action, major exception, reassessment and transfer trigger. Keep details that change immediate care together. Link out to the full section for complex treatment when the indication and immediate action are safe on their own. Do not treat word count or a label as proof of rapid usability.
