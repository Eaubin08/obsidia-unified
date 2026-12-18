"""P6-C: real persisted data and explicitly synthetic historical-importer inputs."""
from copy import deepcopy
import io
import json
import zipfile
import pytest

from app.semantic.lattice.corpus_recovery import recover_stored_lexicon
from app.semantic.lattice.lexical_corpus import get_senses_and_synonyms
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.meaning_modifiers import project_meaning_modifiers
from app.semantic.lattice.expressive_structures import project_expressive_structures


class CapturingConnection:
    """Capture actual importer INSERT parameters, never open writable SQLite."""
    def __init__(self):
        self.senses = []
        self.lemmas = []
    def cursor(self):
        return self
    def executemany(self, sql, rows):
        destination = self.senses if 'INTO senses' in sql else self.lemmas
        destination.extend(tuple(row) for row in rows)
    def commit(self):
        pass


def archive(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w') as z:
        for name, value in files.items():
            z.writestr(name, value)
    stream.seek(0)
    return stream


def test_actual_littre_transform_on_synthetic_xml():
    from scripts.build_linguistic_corpus import ingest_xmlittre
    # Synthetic archive demonstrates behavior, not actual missing source contents.
    xml = ('<root><entree terme=" MOT, Variante " id="ORIGINAL_ENTRY"><nature>s. m.</nature><corps>'
           '<sens id="ORIGINAL_1">1° '+ 'x'*450 + ' Fig. AFTER400</sens>'
           '<sens id="ORIGINAL_2">2° Court <cit>EXCLUDED<em>DESCENDANT_KEPT</em></cit>TAIL_EXCLUDED</sens>'
           '<sens>3° Troisième sens.</sens><sens>4° Quatrième sens.</sens>'
           '<sens>5° FIFTH_NOT_IMPORTED</sens></corps></entree></root>')
    conn = CapturingConnection()
    result = ingest_xmlittre(conn, archive({'fixture.xml': xml}))
    assert result['senses'] == 4 and len(conn.senses) == 4
    assert conn.senses[0][0] == 'mot'
    assert [r[3] for r in conn.senses] == ['littre_0', 'littre_1', 'littre_2', 'littre_3']
    assert len(conn.senses[0][4]) == 400
    assert 'AFTER400' not in conn.senses[0][4]
    assert 'EXCLUDED' not in conn.senses[1][4]
    assert 'DESCENDANT_KEPT' in conn.senses[1][4]
    assert all('FIFTH_NOT_IMPORTED' not in r[4] for r in conn.senses)


def test_actual_oewn_transform_on_synthetic_json():
    from scripts.build_linguistic_corpus import ingest_oewn_senses
    entry = {'partOfSpeech': 'n', 'definition': ['First', 'Second'],
             'members': ['Alpha', 'beta', 99],
             'antonym': ['not-preserved'], 'hypernym': ['parent'],
             'hyponym': ['child'], 'meronym': ['part'], 'holonym': ['whole']}
    conn = CapturingConnection()
    result = ingest_oewn_senses(conn, archive({
        'noun.fixture.json': json.dumps({'SYNSET_ORIGINAL': entry}),
        'nested/noun.ignored.json': json.dumps({'IGNORED': entry})}))
    assert result['senses'] == 2
    assert [r[0] for r in conn.senses] == ['Alpha', 'beta']
    for row in conn.senses:
        assert row[3] == 'SYNSET_ORIGINAL' and row[4] == 'First; Second'
        assert json.loads(row[5]) == ['Alpha', 'beta']
        assert json.loads(row[6]) == []
        assert row[7] == 'oewn_2025' and len(row) == 8


@pytest.mark.parametrize('lemma,count', [('break', 75), ('run', 57)])
def test_real_persisted_senses_recovered_beyond_legacy_limit(lemma, count):
    legacy = get_senses_and_synonyms(lemma, 'en')
    result = recover_stored_lexicon([lemma], language='en')
    assert len(legacy) == 20
    assert len(result['records']) == count
    assert len({r['id'] for r in result['records']}) == count
    assert {r.sense_id for r in legacy} <= {r['sense_id'] for r in result['records']}
    assert [r['id'] for r in result['records']] == sorted(r['id'] for r in result['records'])
    assert not result['provenance']['original_archives_authenticated']


def test_real_memberships_preserve_direction_sense_version_and_raw_lists():
    result = recover_stored_lexicon(['break'], language='en')
    by_id = {r['id']: r for r in result['records']}
    assert result['relations']
    for edge in result['relations']:
        record = by_id[edge['stored_row_id']]
        assert edge['kind'] == 'SYNSET_MEMBERSHIP'
        assert edge['source']['kind'] == 'SYNSET'
        assert edge['source']['id'] == record['sense_id']
        assert edge['source']['version'] == record['source']['version'] == '2025-edition'
        assert edge['source']['language'] == edge['target']['language'] == 'en'
        assert edge['source']['source_sha256'] == record['source']['checksum']
        assert edge['target']['lemma'] == json.loads(record['synonyms'])[edge['member_index']]
        assert edge['status'] == 'ATTESTED_LEXICAL_RELATION'
        assert edge['attestation_scope'] == 'PINNED_CORPUS_STORED_LIST'
        assert edge['direction'] == 'SOURCE_NODE_TO_STORED_LIST_MEMBER'
    assert not any(e['kind'] in {'STORED_ANTONYM', 'HYPERNYM', 'MERONYM'} for e in result['relations'])


def test_real_french_records_are_preserved_not_untruncated():
    result = recover_stored_lexicon(['aigle'])
    littre = next(r for r in result['records'] if r['source_id'] == 'xmlittre_fr')
    legacy = next(s for s in get_senses_and_synonyms('aigle') if s.source_id == 'xmlittre_fr')
    assert littre['sense_id'] == legacy.sense_id == 'littre_1326'
    assert littre['definition'] == legacy.definition
    assert littre['definition_scope'] == 'STORED_TEXT_NOT_RECOVERED_ORIGINAL'
    assert result['phonetic_resource_status'] == 'P6_A_PHONETIC_RESOURCE_MISSING'


def test_real_recovery_reproducible_without_merging_languages():
    a = recover_stored_lexicon(['break', 'aigle', 'break'], language='en')
    b = recover_stored_lexicon(['aigle', 'break'], language='en')
    assert a == b
    assert all(r['lang'] == 'en' for r in a['records'])


@pytest.mark.parametrize('lemmas,language', [(['break'], 'xx'), ([' break'], 'en'),
    ([''], 'fr'), ([None], 'fr'), ('break', 'en'), (['a']*257, 'fr')])
def test_invalid_recovery_requests_rejected(lemmas, language):
    with pytest.raises(ValueError, match='P6_INVALID_LEXICAL_RECOVERY_REQUEST'):
        recover_stored_lexicon(lemmas, language=language)


def test_recovery_option_preserves_native_meaning_and_literal_alternatives():
    frame = parse_utterance('Cet homme est un lion.')
    before = deepcopy(frame)
    p5 = project_meaning_modifiers(frame)
    ordinary = project_expressive_structures(frame)
    result = project_expressive_structures(frame, include_stored_lexicon=True)
    assert frame == before and result['native_meaning'] == p5
    assert result['literal_readings'] == ordinary['literal_readings']
    assert result['devices'] == ordinary['devices']
    assert result['lexical_evidence_categories']['contextual_interpretation'] == 'UNRESOLVED'
    assert result['stored_lexical_recovery']['records']
    assert not result['boundary']['execution_authorized']
    assert not result['boundary']['memory_write']


def test_english_option_is_lexical_exposure_not_new_grammar():
    frame = parse_utterance('break')
    result = project_expressive_structures(frame, include_stored_lexicon=True, lexical_language='en')
    assert len(result['stored_lexical_recovery']['records']) == 75
    assert not result['documented_usage_candidates']
