"""FreeDict extraction tests: synthetic fixtures are marked separately from pinned TEI."""
import hashlib
import json
from pathlib import Path

import pytest

from app.semantic.lattice.freedict_phonetics import (
    bind_freedict_pronunciations, extract_freedict_pronunciations,
    lookup_freedict_pronunciations)
from app.semantic.lattice.expressive_structures import analyze_verse_form
from app.semantic.lattice.communication import digest


ROOT = Path(__file__).resolve().parents[1]
REAL_TEI = ROOT / 'docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei'


def _synthetic_line_packet(text):
    rows = []
    for i, line in enumerate(text.splitlines()):
        if line.strip():
            rows.append(dict(line_ref=f'line:{i + 1}', alternatives=[dict(
                id='fixture-v1', source_ref='fixture', context='CONNECTED_LINE_PRONUNCIATION',
                unresolved_phenomena=[], syllables=[dict(onset=['l'], nucleus=['i'], coda=['n'])])]))
    return dict(schema='BRODY_P6_PHONETIC_EVIDENCE_V1', text_sha256=digest(text),
        sources=[dict(id='fixture', resource_sha256='0' * 64, record_ref='fixture:1',
                      language='fr', system='IPA', kind='TEST_FIXTURE')], lines=rows)


def _file_sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def _source(path):
    data = path.read_bytes()
    return dict(id='freedict_fra_eng', lang='fr',
        url='https://raw.githubusercontent.com/freedict/fd-dictionaries/master/fra-eng/fra-eng.tei',
        filename='freedict_fra_eng.tei', bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(), license='GPL v2+',
        source='FreeDict Project')


def _fixture(tmp_path, xml):
    path = tmp_path / 'fixture.tei'
    path.write_text(xml, encoding='utf-8')
    return path, _source(path)


def _tei(body, *, header='<editionStmt><edition>TEST_1</edition></editionStmt>'):
    return ('<TEI xmlns="http://www.tei-c.org/ns/1.0" xmlns:xml="http://www.w3.org/XML/1998/namespace">'
            f'<teiHeader>{header}<date when="2026-11-05"/></teiHeader><text><body>{body}</body></text></TEI>')


def test_real_verified_freedict_extracts_sourced_lion_pronunciation():
    source = next(item for item in json.loads(
        (ROOT / 'data/linguistic_corpus/DOWNLOAD_MANIFEST.json').read_text(encoding='utf-8'))
        if item['id'] == 'freedict_fra_eng')
    extracted = extract_freedict_pronunciations(REAL_TEI, source)
    assert extracted['integrity_status'] == 'SOURCE_SHA256_VERIFIED'
    assert extracted['coverage']['entries_total'] == 8505
    assert extracted['coverage']['pronunciation_records'] == 8293
    assert extracted['coverage']['unique_lemmas_with_pronunciation'] == 8205
    assert extracted['coverage']['entries_without_pronunciation'] == 212
    lion = lookup_freedict_pronunciations(extracted, 'lion')
    assert len(lion) == 1
    assert lion[0]['pronunciation'] == 'ljɔ̃'
    assert lion[0]['notation'] is None
    assert lion[0]['notation_status'] == 'NOT_DECLARED_IN_SOURCE'
    assert lion[0]['confidence'] is None
    assert lion[0]['entry_ref'] and lion[0]['variant_ref']
    assert lion[0]['license'] == 'GPL v2+'


def test_synthetic_entry_without_pronunciation_is_counted(tmp_path):
    path, source = _fixture(tmp_path, _tei('<entry><form><orth>bonjour</orth></form></entry>'))
    extracted = extract_freedict_pronunciations(path, source)
    assert extracted['records'] == []
    assert extracted['coverage']['entries_without_pronunciation'] == 1
    assert extracted['coverage']['forms_without_pronunciation'] == 1


def test_synthetic_multiple_pronunciations_are_preserved_as_alternatives(tmp_path):
    body = '<entry><form><orth>test</orth><pron>tɛst</pron><pron notation="UNKNOWN-X">tɛst2</pron></form></entry>'
    path, source = _fixture(tmp_path, _tei(body))
    extracted = extract_freedict_pronunciations(path, source)
    assert [r['pronunciation'] for r in extracted['records']] == ['tɛst', 'tɛst2']
    assert len({r['variant_ref'] for r in extracted['records']}) == 2
    assert extracted['records'][1]['notation'] == 'UNKNOWN-X'
    assert extracted['records'][1]['notation_status'] == 'DECLARED_UNINTERPRETED'


def test_synthetic_multiple_senses_keep_entry_and_sense_refs(tmp_path):
    body = ('<entry xml:id="homograph-1"><form><orth>avocat</orth><pron>avɔka</pron></form>'
            '<sense xml:id="sense-a"/><sense xml:id="sense-b"/></entry>')
    path, source = _fixture(tmp_path, _tei(body))
    record = extract_freedict_pronunciations(path, source)['records'][0]
    assert record['entry_ref'] == 'homograph-1'
    assert record['sense_refs'] == ['sense-a', 'sense-b']


def test_explicit_non_french_language_is_not_misclassified_as_french(tmp_path):
    body = '<entry xml:lang="en"><form><orth>lead</orth><pron>liːd</pron></form></entry>'
    path, source = _fixture(tmp_path, _tei(body))
    extracted = extract_freedict_pronunciations(path, source)
    assert extracted['records'] == []
    assert extracted['coverage']['non_french_entries'] == 1


def test_notation_is_preserved_but_not_interpreted_as_phonemes(tmp_path):
    path, source = _fixture(tmp_path, _tei(
        '<entry><form><orth>abc</orth><pron notation="NOT_A_KNOWN_SYSTEM">abc</pron></form></entry>'))
    record = extract_freedict_pronunciations(path, source)['records'][0]
    assert record['pronunciation'] == 'abc'
    assert record['notation'] == 'NOT_A_KNOWN_SYSTEM'
    assert record['verification_status'] == 'SOURCE_SHA256_VERIFIED_NOTATION_UNVALIDATED'


def test_malformed_xml_fails_closed(tmp_path):
    path, source = _fixture(tmp_path, '<TEI><entry>')
    with pytest.raises(ValueError, match='P6_FREEDICT_XML_INVALID'):
        extract_freedict_pronunciations(path, source)


def test_missing_provenance_fails_closed(tmp_path):
    path, source = _fixture(tmp_path, _tei('<entry/>'))
    source.pop('license')
    with pytest.raises(ValueError, match='P6_FREEDICT_PROVENANCE_MISSING'):
        extract_freedict_pronunciations(path, source)


def test_expected_hash_mismatch_stops_before_extraction(tmp_path):
    path, source = _fixture(tmp_path, _tei('<entry/>'))
    source['sha256'] = '0' * 64
    with pytest.raises(ValueError, match='HOLD_SOURCE_MISMATCH'):
        extract_freedict_pronunciations(path, source)


def test_word_binding_exposes_candidates_but_keeps_rhyme_and_meter_unresolved():
    source = next(item for item in json.loads(
        (ROOT / 'data/linguistic_corpus/DOWNLOAD_MANIFEST.json').read_text(encoding='utf-8'))
        if item['id'] == 'freedict_fra_eng')
    extracted = extract_freedict_pronunciations(REAL_TEI, source)
    packet = bind_freedict_pronunciations(extracted, [{'line_ref': 'line:1', 'lemma': 'lion'}])
    verse = analyze_verse_form('Le lion.', freedict_word_evidence=packet)
    line = verse['lines'][0]
    assert line['lexical_pronunciation_candidates'][0]['pronunciation'] == 'ljɔ̃'
    assert line['lexical_pronunciation_candidates'][0]['status'] == 'SOURCE_ATTESTED_NOTATION_UNVALIDATED'
    assert verse['phonetic_status_code'] == 'PHONETIC_UNRESOLVED'
    assert verse['rhyme_status_code'] == 'RHYME_UNRESOLVED'
    assert verse['metric_status_code'] == 'METRIC_UNRESOLVED'
    assert line['pronunciations'] == []


def test_unknown_word_and_exact_case_miss_remain_unresolved():
    source = next(item for item in json.loads(
        (ROOT / 'data/linguistic_corpus/DOWNLOAD_MANIFEST.json').read_text(encoding='utf-8'))
        if item['id'] == 'freedict_fra_eng')
    extracted = extract_freedict_pronunciations(REAL_TEI, source)
    assert lookup_freedict_pronunciations(extracted, 'LION') == []
    packet = bind_freedict_pronunciations(extracted, [{'line_ref': 'line:1', 'lemma': 'inconnue'}])
    verse = analyze_verse_form('mot inconnu', freedict_word_evidence=packet)
    assert verse['lines'][0]['lexical_pronunciation_candidates'] == []
    assert verse['lexical_pronunciation_status'] == 'PHONETIC_UNRESOLVED'
    assert verse['phonetic_status_code'] == 'PHONETIC_UNRESOLVED'


def test_existing_line_phonetic_annotations_are_not_replaced_by_freedict_word_data():
    source = next(item for item in json.loads(
        (ROOT / 'data/linguistic_corpus/DOWNLOAD_MANIFEST.json').read_text(encoding='utf-8'))
        if item['id'] == 'freedict_fra_eng')
    extracted = extract_freedict_pronunciations(REAL_TEI, source)
    packet = bind_freedict_pronunciations(extracted, [{'line_ref': 'line:1', 'lemma': 'lion'}])
    text = 'lion'
    verse = analyze_verse_form(text, phonetic_evidence=_synthetic_line_packet(text),
                               freedict_word_evidence=packet)
    assert verse['phonetic_status_code'] == 'CONDITIONAL_ON_SUPPLIED_EVIDENCE'
    assert verse['lines'][0]['phonetic_syllable_counts'] == [1]
    assert verse['lines'][0]['lexical_pronunciation_candidates']


def test_canonical_corpus_hash_is_unchanged_by_real_extraction():
    pin = json.loads((ROOT / 'data/linguistic_corpus/PRE_REASONING_CORPUS_PIN_V1.json').read_text(encoding='utf-8'))
    database = ROOT / pin['database_path']
    before = _file_sha(database)
    source = next(item for item in json.loads(
        (ROOT / 'data/linguistic_corpus/DOWNLOAD_MANIFEST.json').read_text(encoding='utf-8'))
        if item['id'] == 'freedict_fra_eng')
    extract_freedict_pronunciations(REAL_TEI, source)
    after = _file_sha(database)
    assert before == after == pin['database_sha256']
