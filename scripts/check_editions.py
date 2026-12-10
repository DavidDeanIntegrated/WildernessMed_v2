"""Validate everything the public reader can render. Run from any directory."""
import hashlib
import json
from pathlib import Path
import re

import yaml
from wmed.publication.identity import candidate_digest

ROOT = Path(__file__).resolve().parents[1]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def check(root=ROOT):
    def load(path):
        return json.loads((root / path).read_bytes())
    editions = load('audit/editions.json')
    topics = {t['id']: t for t in yaml.safe_load((root/'curriculum/topics.yaml').read_text())}
    articles = {p.stem: p for p in (root/'knowledge/reports').glob('*.md')}
    if articles.keys() != editions.keys():
        raise ValueError('The public manuscripts and edition register disagree')
    for topic, entry in editions.items():
        manuscript = articles[topic].read_bytes()
        fm = yaml.safe_load(manuscript.decode().split('---', 2)[1])
        if topic not in topics or fm['id'] != topic or fm['domain'] != topics[topic]['domain']:
            raise ValueError(f'{topic}: wrong curriculum identity')
        if sha(manuscript) != entry['manuscript_sha256']:
            raise ValueError(f'{topic}: manuscript changed after review')
        if entry['status'] == 'original_publication':
            if fm['status'] != 'published' or not re.fullmatch('[a-f0-9]{40}', entry['original_commit']):
                raise ValueError(f'{topic}: missing original publication provenance')
            continue
        if entry['status'] != 'needs_physician_review' or fm['status'] != 'draft':
            raise ValueError(f'{topic}: unexpected edition status')
        audit = root/'audit'/topic
        packet = (audit/'packet.json').read_bytes()
        verdict = json.loads((audit/'verification.json').read_bytes())
        binding = json.loads((audit/'verification.binding.json').read_bytes())
        ledger_bytes = (audit/'comparisons.json').read_bytes()
        ledger = json.loads(ledger_bytes)
        eligibility_bytes = (audit/'eligibility.json').read_bytes()
        eligibility = json.loads(eligibility_bytes)
        # The original verifier binds the canonical model record separately from the
        # enriched verification.json that includes Codex-specific transport metadata.
        from wmed.models.run import VerificationRecord
        from wmed.publication.identity import verification_digest
        from wmed.review.instruction_check import physician_questions, validate_physician_note
        for row in ledger['primary'] + ledger['independent']:
            validate_physician_note(row, manuscript.decode())
        if ledger.get('workflow') == 'codex-clinical-review-v3' or 'workflow' in entry:
            if (entry.get('workflow') != ledger.get('workflow')
                    or entry.get('physician_questions') != physician_questions(ledger)):
                raise ValueError(f'{topic}: physician review questions differ from the signed comparisons')
        checks = [
            sha(ledger_bytes) == entry['comparisons_sha256'],
            sha(eligibility_bytes) == entry['eligibility_sha256'],
            eligibility['topic_id'] == topic and eligibility['accepted'] and not eligibility['blockers'] and not eligibility['not_evaluated'],
            verdict['topic_id'] == topic == binding['topic_id'] == json.loads(packet)['topic_id'],
            verdict['provider'] == 'codex-session', verdict['verdict'] == 'pass',
            not verdict['critical_errors'], not verdict['major_errors'],
            binding['candidate_bytes_sha256'] == sha(manuscript),
            binding['candidate_identity_sha256'] == candidate_digest(manuscript.decode()),
            binding['evidence_packet_sha256'] == sha(packet) == entry['packet_sha256'],
            ledger['request'] == entry['request'] == verdict['request'],
            ledger['reading'] == entry['reading'],
            binding['verification_sha256'] == verification_digest(VerificationRecord.model_validate(verdict)),
            binding['evaluation_run'] == '/'.join(['codex-local',ledger['request'],ledger['primary_response_sha256'],ledger['instruction_response_sha256']]),
            len(ledger['primary']) == entry['whole_chapter_comparisons'] > 0,
            len(ledger['independent']) == entry['independent_comparisons'] > 0,
            all(row['outcome'] == 'supported' for row in ledger['primary']+ledger['independent']),
            len({ledger['writer'].casefold(),ledger['primary_reader'].casefold(),ledger['independent_reader'].casefold()}) == 3,
            all(row['candidate_quote'] in manuscript.decode() for row in ledger['primary']+ledger['independent']),
        ]
        if not all(checks):
            raise ValueError(f'{topic}: clinical verification or independent comparison binding failed')
    return len(articles)

def check_original_archive(archive, root=ROOT):
    records = json.loads((root / 'audit/editions.json').read_bytes())
    count = 0
    for topic, entry in records.items():
        if entry['status'] != 'original_publication':
            continue
        for relative_path, expected in entry['original_release_files'].items():
            original = archive / relative_path
            if not original.is_file() or sha(original.read_bytes()) != expected:
                raise ValueError(f'{topic}: original release missing or changed: {relative_path}')
            count += 1
    print(f'{count} original release artifacts match their imported hashes.')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original-archive', type=Path, help='Check the preserved private release files')
    args = parser.parse_args()
    print(f'{check()} public manuscripts match their edition records.')
    if args.original_archive is not None:
        check_original_archive(args.original_archive)
