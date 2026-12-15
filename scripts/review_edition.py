"""Export one independently verified public review edition from privately held sources."""
import argparse
import fcntl
import json
from pathlib import Path

from wmed.config import load_config
from wmed.curriculum.coverage import check_coverage, load_contracts
from wmed.curriculum.loader import load_curriculum
from wmed.ioutil import atomic_write_text
from wmed.models.evidence import EvidencePacket
from wmed.models.run import VerificationRecord
from wmed.paths import RepoPaths
from wmed.publication.identity import candidate_digest, packet_digest, split_frontmatter, verification_digest
from wmed.publication.numeric import check_numeric_preservation
from wmed.publication.semantics import check_semantic_preservation
from wmed.publication.strict_gate import load_policy, strict_gate_reasons
from wmed.review.instruction_check import physician_questions
from wmed.review.local import (FILES, check_curriculum_identity, check_packet_corpus, finish,
                               paired_review_holds, read_bundle)
from wmed.verification.acceptance import evaluate
from wmed.verification.binding import binding_digest, resolve_binding
from wmed.verification.units import contract_units
from wmed.writing.writer import accept_clinical_summary, draft_citations

from check_editions import ROOT, check, sha

def encoded(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + '\n'

def eligibility(paths, topic, draft, packet_bytes, record, binding_file):
    fm, body = split_frontmatter(draft)
    check_curriculum_identity(load_curriculum(paths), topic, fm)
    packet = EvidencePacket.model_validate_json(packet_bytes)
    _, problems = accept_clinical_summary(fm.get('clinical_summary'), packet, body)
    if problems:
        raise ValueError('Field card: ' + ' | '.join(problems))
    binding = resolve_binding(paths, topic, candidate_text=draft, packet_text=packet_bytes.decode(),
                              record=record, explicit=binding_file)
    contract = load_contracts(paths.curriculum).get(topic)
    units = contract_units(contract) if contract else []
    ids = {s.source_id for s in packet.sources}
    return evaluate(record, candidate_sha256=candidate_digest(draft),
                    verification_sha256=verification_digest(record), evidence_packet_sha256=packet_digest(packet_bytes),
                    packet_source_ids=ids, semantic_report=check_semantic_preservation(packet, body),
                    numeric_report=check_numeric_preservation(packet, body),
                    strict_dose_reasons=strict_gate_reasons(packet, body, policy=load_policy(paths.config), topic_id=topic),
                    coverage_report=check_coverage(contract, packet) if contract else None,
                    coverage_contract_declared=contract is not None, unlinked_citation_ids=sorted(set(draft_citations(body))-ids),
                    candidate_markdown=draft, pair_binding_sha256=binding_digest(binding),
                    verification_unit_ids=[u.unit_id for u in units] if contract else None,
                    verification_optional_unit_ids=[u.unit_id for u in units if u.optional] if contract else None,
                    require_verification_matrix=load_config(paths.config).publication.verification_matrix_required,
                    candidate_sha256_raw=sha(draft.encode()))

def private_to_public(request, primary_path, independent_path, root, write):
    files = read_bundle(request, FILES)
    check_packet_corpus(EvidencePacket.model_validate_json(files['packet.json']), files['corpus.txt'].decode())
    meta = json.loads(files['review.json'])
    if 'instruction_protocol' not in meta:
        raise ValueError('A new review edition requires a two-reader request.')
    reading = finish(request, primary_path, independent_path)
    summary = json.loads((reading/'summary.json').read_bytes())
    holds = paired_review_holds(summary)
    if holds:
        raise ValueError(f"Review held: {' | '.join(holds)}. See {reading}")
    paths = RepoPaths(root)
    topic = meta['topic']
    draft = files['candidate.md'].decode()
    ver = (reading/'verification.json').read_bytes()
    assessment = eligibility(paths, topic, draft, files['packet.json'], VerificationRecord.model_validate_json(ver),
                             reading/'verification.binding.json')
    local_receipt = request.parent.parent / 'edition-checks' / request.name / (reading.name + '.json')
    local_receipt.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(local_receipt, assessment.model_dump_json(indent=2) + '\n')
    if not assessment.accepted:
        raise ValueError('Acceptance criteria: '+str(assessment.blockers))
    if not write:
        print(assessment.model_dump_json(indent=2))
        return
    primary = json.loads(primary_path.read_bytes())
    independent = summary['instruction_check']
    def passage(s, q):
        return {'source_id':s, 'passage_sha256':sha(q.encode())}
    def comparison(r):
        return {k:r[k] for k in ('candidate_quote','outcome','reason','physician_review') if k in r}
    ledger = {
        'request':request.name,'reading':reading.name,'primary_response_sha256':sha(primary_path.read_bytes()),
        'instruction_response_sha256':summary['instruction_response_sha256'],'writer':meta['writer'],
        'primary_reader':primary['reviewer'],'independent_reader':independent['reviewer'],
        'frozen_file_sha256':json.loads((request/'hashes.json').read_bytes()),'sections_examined':summary['sections_examined'],
        'primary':[{**comparison(r),'section':r['section'],'challenge':r['challenge'],
                    'sources':[passage(r['source_id'],r['source_quote'])]} for r in primary['challenges']],
        'independent':[{**comparison(r),'id':r['id'],'sources':[passage(s['source_id'],s['source_quote'])
                         for s in r['sources']]} for r in independent['rows']]
    }
    if meta.get('workflow') == 'codex-clinical-review-v3':
        ledger['workflow'] = meta['workflow']
    entry = {'status':'needs_physician_review','manuscript_sha256':sha(files['candidate.md']),
             'request':request.name,'reading':reading.name,'packet_sha256':sha(files['packet.json']),
             'comparisons_sha256':sha(encoded(ledger).encode()),
             'eligibility_sha256':sha((assessment.model_dump_json(indent=2)+'\n').encode()),
             'whole_chapter_comparisons':len(ledger['primary']),'independent_comparisons':len(ledger['independent'])}
    if meta.get('workflow') == 'codex-clinical-review-v3':
        entry['workflow'] = meta['workflow']
        entry['physician_questions'] = physician_questions(ledger)
    # All validation happens before an export. The register is the final marker.
    with (root/'runs/.edition-lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        register = root/'audit/editions.json'
        editions = json.loads(register.read_bytes())
        previous = editions.get(topic)
        if previous and previous != entry:
            raise ValueError('An existing public edition requires an explicit revision and retained history.')
        audit = root/'audit'/topic
        audit.mkdir(parents=True,exist_ok=True)
        outputs = {'comparisons.json':encoded(ledger),'packet.json': files['packet.json'].decode(),
                   'verification.json':ver.decode(),'verification.binding.json':(reading/'verification.binding.json').read_text(),
                   'eligibility.json':assessment.model_dump_json(indent=2)+'\n'}
        for name, value in outputs.items():
            atomic_write_text(audit/name, value)
        bib_path=root/'audit/bibliography.json'
        bib=json.loads(bib_path.read_bytes())
        for s in json.loads(files['packet.json'])['sources']:
            sid=s['source_id']; f=paths.evidence/sid/'metadata.json'
            if f.exists():
                m=json.loads(f.read_bytes())
                source = {k:m[k] for k in ('title','url','doi','pmid','published') if m.get(k)}
                publication = {k:m['crossref'][k] for k in ('container','year') if (m.get('crossref') or {}).get(k)}
                if publication:
                    source['crossref'] = publication
                completeness = (m.get('artifact') or {}).get('completeness')
                if completeness:
                    source['artifact'] = {'completeness':completeness}
                bib[sid] = source
        atomic_write_text(bib_path,encoded(dict(sorted(bib.items()))))
        atomic_write_text(root/'knowledge/reports'/f'{topic}.md',draft)
        editions[topic]=entry
        atomic_write_text(register,encoded(dict(sorted(editions.items()))))
        check(root)
        print(f'{topic}: checked review edition staged locally. No physician acceptance was recorded.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request',type=Path)
    parser.add_argument('primary',type=Path)
    parser.add_argument('independent',type=Path)
    parser.add_argument('--stage',action='store_true',help='Write public-safe manuscript and review records for the site build.')
    args=parser.parse_args()
    private_to_public(args.request.resolve(),args.primary,args.independent,ROOT,args.stage)
