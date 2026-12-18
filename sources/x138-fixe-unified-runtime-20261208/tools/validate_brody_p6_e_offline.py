"""Inspect the verified local FreeDict pin and emit compact P6-E evidence only."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'docs/evidence/p6_e_local_20261105'
SOURCE_FILE = EVIDENCE / 'source/freedict_fra_eng.tei'
sys.path.insert(0, str(ROOT))
from app.semantic.lattice.freedict_phonetics import extract_freedict_pronunciations


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def local(tag):
    return tag.rsplit('}', 1)[-1]


def main():
    pin_path = ROOT / 'data/linguistic_corpus/PRE_REASONING_CORPUS_PIN_V1.json'
    corpus_dir = pin_path.parent
    pin = json.loads(pin_path.read_text(encoding='utf-8'))
    manifest = json.loads((corpus_dir / 'DOWNLOAD_MANIFEST.json').read_text(encoding='utf-8'))
    source = next(item for item in manifest if item['id'] == 'freedict_fra_eng')
    critical = [ROOT / pin['database_path'], pin_path, corpus_dir / 'MANIFEST.json',
                corpus_dir / 'DOWNLOAD_MANIFEST.json', corpus_dir / 'INGESTION_REPORT.json']
    before = {str(path.relative_to(ROOT)): sha(path) for path in critical}
    if before[str((ROOT / pin['database_path']).relative_to(ROOT))] != pin['database_sha256']:
        raise SystemExit('HOLD: CORPUS_HASH_MISMATCH')

    extracted = extract_freedict_pronunciations(SOURCE_FILE, source)
    root = ET.parse(SOURCE_FILE).getroot()
    entries = [node for node in root.iter() if local(node.tag) == 'entry']
    independent_records = []
    independent_no_pron = 0
    independent_multi_sense = 0
    explicit_languages = []
    notation_attributes = []
    for node in root.iter():
        if node.attrib.get('{http://www.w3.org/XML/1998/namespace}lang'):
            explicit_languages.append(node.attrib['{http://www.w3.org/XML/1998/namespace}lang'])
        if local(node.tag) == 'pron':
            notation_attributes.append(dict(node.attrib))
    for entry in entries:
        forms = [node for node in list(entry) if local(node.tag) == 'form']
        pron_nodes = [pron for form in forms for pron in list(form) if local(pron.tag) == 'pron']
        orth = [child for form in forms for child in list(form) if local(child.tag) == 'orth']
        if not pron_nodes:
            independent_no_pron += 1
        if sum(local(child.tag) == 'sense' for child in list(entry)) > 1:
            independent_multi_sense += 1
        lemma = ' '.join(''.join(orth[0].itertext()).split()) if len(orth) == 1 else None
        independent_records.extend((lemma, ' '.join(''.join(node.itertext()).split())) for node in pron_nodes)

    observed_pairs = Counter((record['lemma'], record['pronunciation']) for record in extracted['records'])
    independent_pairs = Counter(independent_records)
    if (len(entries) != extracted['coverage']['entries_total'] or
            len(independent_records) != extracted['coverage']['pronunciation_records'] or
            independent_no_pron != extracted['coverage']['entries_without_pronunciation'] or
            independent_multi_sense != extracted['coverage']['entries_with_multiple_senses'] or
            observed_pairs != independent_pairs):
        raise SystemExit('P6_E_INDEPENDENT_PARSE_MISMATCH')

    by_lemma = defaultdict(list)
    for record in extracted['records']:
        by_lemma[record['lemma']].append(record)
    distinct_candidates = []
    for lemma, records in sorted(by_lemma.items()):
        if len({record['pronunciation'] for record in records}) > 1:
            distinct_candidates.append(dict(lemma=lemma, records=[
                dict(pronunciation=record['pronunciation'], entry_ref=record['entry_ref'],
                     variant_ref=record['variant_ref'], sense_refs=record['sense_refs'])
                for record in records]))
    sample_records = []
    for lemma in ('lion', 'liquide', 'Abyssin'):
        record = next(record for record in extracted['records'] if record['lemma'] == lemma)
        sample_records.append({key: record[key] for key in (
            'lemma', 'language', 'pronunciation', 'notation', 'notation_status', 'source_id',
            'source_version', 'source_date', 'source_sha256', 'license', 'entry_ref', 'variant_ref')})

    after = {str(path.relative_to(ROOT)): sha(path) for path in critical}
    if before != after:
        raise SystemExit('P6_E_PROTECTED_CORPUS_MUTATION')
    report = dict(
        source=extracted['source'],
        coverage=extracted['coverage'],
        independent_parse=dict(status='PASS', entry_count=len(entries),
            pronunciation_count=len(independent_records), entries_without_pronunciation=independent_no_pron,
            entries_with_multiple_senses=independent_multi_sense,
            record_lemma_pronunciation_pairs_match=True),
        source_format_observations=dict(tei_namespace='http://www.tei-c.org/ns/1.0',
            explicit_xml_lang_values=explicit_languages,
            pron_attribute_variants=dict(Counter(json.dumps(attrs, sort_keys=True)
                                                 for attrs in notation_attributes)),
            pron_attributes_all_empty=all(not attrs for attrs in notation_attributes)),
        distinct_same_lemma_pronunciation_candidates=distinct_candidates,
        real_entry_examples=sample_records,
        critical_integrity=dict(before=before, after=after, unchanged=True),
        extraction_storage='IN_MEMORY_ONLY_FULL_RECORD_SET_NOT_WRITTEN')
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    target = EVIDENCE / 'source_audit.json'
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    report['source_audit_sha256'] = sha(target)
    (EVIDENCE / 'final_verification.json').write_text(
        json.dumps(dict(source_sha256=extracted['source']['sha256_observed'],
                        source_audit_sha256=report['source_audit_sha256'],
                        canonical_corpus_unchanged=True,
                        full_extraction_persisted=False), indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(status='P6_E_SOURCE_AUDIT_PASS', source_sha256=extracted['source']['sha256_observed'],
                          coverage=extracted['coverage'], independent_parse='PASS',
                          corpus_unchanged=True), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
