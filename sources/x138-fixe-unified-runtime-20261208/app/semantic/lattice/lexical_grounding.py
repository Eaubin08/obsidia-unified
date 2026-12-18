"""Deterministic, consultative P1-to-FreeDict grounding and P6 projection."""
from copy import deepcopy

from app.semantic.lattice.communication import digest
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.freedict_phonetics import (
    PINNED_SHA256, SOURCE_ID, SOURCE_URL, SCHEMA as E_SCHEMA,
    decode_freedict_pronunciation, lookup_freedict_lexical_forms,
    lookup_freedict_pronunciations,
)
from app.semantic.lattice.phonetic_prosody import (
    analyze_freedict_final_sounds, analyze_freedict_syllabification,
)
from app.semantic.lattice.french_versification import (
    build_freedict_word_binding, build_french_versification_evidence,
)
from app.semantic.lattice.expressive_structures import project_expressive_structures


SCHEMA = 'BRODY_P6_I_AUTOMATIC_LEXICAL_GROUNDING_V1'
BINDING_SCHEMA = 'BRODY_P6_I_TOKEN_ENTRY_BINDING_V1'
MAX_TEXT_CHARS = 20000
MAX_WORD_TOKENS = 512
MAX_CANDIDATES_PER_TOKEN = 64
MAX_SOURCE_RECORDS = 50000
MAX_SOURCE_FORMS = 50000
MAX_AUTOMATIC_BINDINGS = 1024
def _require(condition, code='P6_I_INPUT_INVALID'):
    if not condition:
        raise ValueError(code)


def _validate_extraction(extraction):
    _require(isinstance(extraction, dict) and extraction.get('schema') == E_SCHEMA and
             extraction.get('integrity_status') == 'SOURCE_SHA256_VERIFIED',
             'P6_I_EXTRACTION_NOT_SOURCE_VERIFIED')
    source = extraction.get('source')
    _require(isinstance(source, dict) and source.get('id') == SOURCE_ID and
             source.get('url') == SOURCE_URL and source.get('license') == 'GPL v2+' and
             source.get('sha256') == PINNED_SHA256 and
             source.get('sha256_observed') == PINNED_SHA256 and
             source.get('version') == '0.4.1',
             'P6_I_EXTRACTION_SOURCE_MISMATCH')
    records = extraction.get('records')
    forms = extraction.get('lexical_forms')
    _require(isinstance(records, list) and isinstance(forms, list),
             'P6_I_LEXICAL_FORM_INDEX_MISSING')
    _require(len(records) <= MAX_SOURCE_RECORDS and len(forms) <= MAX_SOURCE_FORMS,
             'P6_I_SOURCE_INDEX_LIMIT_EXCEEDED')
    records_by_form = {}
    seen_variants = set()
    for record in records:
        _require(isinstance(record, dict) and record.get('language') == 'fr' and
                 record.get('source_id') == SOURCE_ID and
                 record.get('source_sha256') == PINNED_SHA256 and
                 record.get('source_url') == SOURCE_URL and
                 record.get('license') == source.get('license') and
                 record.get('source_version') == source.get('version') and
                 isinstance(record.get('lemma_candidates'), list) and
                 (record.get('lemma') is None or record['lemma'] in record['lemma_candidates']) and
                 isinstance(record.get('entry_ref'), str) and record['entry_ref'] and
                 isinstance(record.get('form_ref'), str) and record['form_ref'] and
                 isinstance(record.get('variant_ref'), str) and record['variant_ref'] and
                 isinstance(record.get('raw_pronunciation'), str) and
                 record['raw_pronunciation'].strip(),
                 'P6_I_PRONUNCIATION_PROVENANCE_MISMATCH')
        _require(record['variant_ref'] not in seen_variants, 'P6_I_DUPLICATE_PRONUNCIATION_VARIANT')
        seen_variants.add(record['variant_ref'])
        records_by_form.setdefault((record['entry_ref'], record['form_ref']), []).append(record)
    seen_forms = set()
    for form in forms:
        _require(isinstance(form, dict) and form.get('language') == 'fr' and
                 form.get('source_id') == SOURCE_ID and
                 form.get('source_sha256') == PINNED_SHA256 and
                 form.get('source_url') == SOURCE_URL and
                 form.get('license') == source.get('license') and
                 form.get('source_version') == source.get('version') and
                 isinstance(form.get('entry_ref'), str) and form['entry_ref'] and
                 isinstance(form.get('form_ref'), str) and form['form_ref'] and
                 isinstance(form.get('lemma_candidates'), list) and
                 all(isinstance(item, str) and item for item in form['lemma_candidates']) and
                 isinstance(form.get('pronunciation_variant_refs'), list),
                 'P6_I_LEXICAL_FORM_PROVENANCE_MISMATCH')
        identity = (form['entry_ref'], form['form_ref'])
        _require(identity not in seen_forms, 'P6_I_DUPLICATE_LEXICAL_FORM')
        seen_forms.add(identity)
        actual_refs = [row['variant_ref'] for row in records_by_form.get(identity, [])]
        _require(actual_refs == form['pronunciation_variant_refs'],
                 'P6_I_FORM_VARIANT_INDEX_MISMATCH')
        expected_status = ('SOURCE_PRONUNCIATIONS_AVAILABLE' if actual_refs
                           else 'PHONETIC_UNRESOLVED')
        _require(form.get('pronunciation_status') == expected_status,
                 'P6_I_FORM_PRONUNCIATION_STATUS_MISMATCH')
    _require(set(records_by_form).issubset(seen_forms), 'P6_I_ORPHAN_PRONUNCIATION_RECORD')
    return source, records_by_form


def _p1_words(frame):
    _require(isinstance(getattr(frame, 'raw', None), str) and
             isinstance(getattr(frame, 'structural_analysis', None), dict),
             'P6_I_P1_FRAME_REQUIRED')
    rows = []
    seen_ids = set()
    previous_end = 0
    for token in frame.structural_analysis.get('tokens', []):
        if token.get('selected_nature') == 'PUNCTUATION':
            continue
        span = token.get('span')
        _require(isinstance(span, list) and len(span) == 2 and
                 all(type(value) is int for value in span) and
                 0 <= span[0] < span[1] <= len(frame.raw) and
                 frame.raw[slice(*span)] == token.get('raw') and
                 isinstance(token.get('id'), str) and token['id'] and
                 isinstance(token.get('normalized'), str),
                 'P6_I_P1_TOKEN_SPAN_INVALID')
        _require(token['id'] not in seen_ids, 'P6_I_P1_TOKEN_REF_DUPLICATE')
        _require(span[0] >= previous_end, 'P6_I_P1_TOKEN_ORDER_OR_OVERLAP_INVALID')
        seen_ids.add(token['id'])
        previous_end = span[1]
        rows.append(token)
    _require(len(rows) <= MAX_WORD_TOKENS, 'P6_I_TOKEN_LIMIT_EXCEEDED')
    return rows


def _morphology(token):
    evidence = []
    lemmas = set()
    for analysis in token.get('nature_analyses', []):
        if not isinstance(analysis, dict) or not isinstance(analysis.get('lemma'), str):
            continue
        lemma = analysis['lemma'].strip()
        if not lemma:
            continue
        lemmas.add(lemma)
        evidence.append(dict(kind='P1_NATURE_ANALYSIS', lemma=lemma,
            source_id=analysis.get('source_id'), pos=analysis.get('pos'),
            mood=analysis.get('mood'), tense=analysis.get('tense'),
            person=analysis.get('person'), number=analysis.get('number'),
            gender=analysis.get('gender'), morpho_tag=analysis.get('morpho_tag'),
            verified_fact=analysis.get('verified_fact') is True,
            status='MORPHOLOGICAL_CANDIDATE_NOT_VERIFIED_LEMMA'))
    for alternative in token.get('morphological_alternatives', []):
        if not isinstance(alternative, dict) or not isinstance(alternative.get('lemma'), str):
            continue
        lemma = alternative['lemma'].strip()
        if not lemma:
            continue
        lemmas.add(lemma)
        evidence.append(dict(kind='P1_MORPHOLOGICAL_ALTERNATIVE', lemma=lemma,
            source_id=alternative.get('source_id'), features=deepcopy(alternative.get('features', [])),
            status='MORPHOLOGICAL_CANDIDATE_NOT_VERIFIED_LEMMA'))
    return sorted(lemmas), evidence


def ground_p1_tokens(frame, extraction):
    """Match complete P1 surface/morphology candidates to verified FreeDict forms.

    Matching is casefold equality only. It does not choose a POS, lemma, entry,
    sense, or pronunciation. P1's current morphology rows are not verified lemma
    attestations, even when their ``verified_fact`` bit is inspected.
    """
    source, records_by_form = _validate_extraction(extraction)
    tokens = _p1_words(frame)
    spellings = sorted({lemma for form in extraction['lexical_forms']
                        for lemma in form['lemma_candidates']})
    spellings_by_fold = {}
    for spelling in spellings:
        spellings_by_fold.setdefault(spelling.casefold(), []).append(spelling)

    lexical_forms_by_spelling = {}
    pronunciation_records_by_spelling = {}

    grounded = []
    for token in tokens:
        morphology_lemmas, morphology_evidence = _morphology(token)
        queries = {}
        surface_query = token['raw'].casefold()
        queries.setdefault(surface_query, set()).add('EXACT_SURFACE_MATCH')
        normalized_query = token['normalized'].casefold()
        if normalized_query != surface_query:
            queries.setdefault(normalized_query, set()).add('NORMALIZED_FORM_CANDIDATE')
        for lemma in morphology_lemmas:
            queries.setdefault(lemma.casefold(), set()).add('MORPHOLOGICAL_ALTERNATIVE')

        candidates = {}
        for folded, methods in queries.items():
            for source_lemma in spellings_by_fold.get(folded, []):
                if source_lemma not in lexical_forms_by_spelling:
                    lexical_forms_by_spelling[source_lemma] = lookup_freedict_lexical_forms(
                        extraction, source_lemma)
                    pronunciation_records_by_spelling[source_lemma] = lookup_freedict_pronunciations(
                        extraction, source_lemma)
                forms = lexical_forms_by_spelling[source_lemma]
                for form in forms:
                    key = (source_lemma, form['entry_ref'], form['form_ref'])
                    candidate = candidates.setdefault(key, dict(
                        candidate_ref=f"{form['entry_ref']}|{form['form_ref']}|{source_lemma}",
                        lemma_candidate=source_lemma, match_methods=set(),
                        morphological_evidence=[], source_form=deepcopy(form)))
                    candidate['match_methods'].update(methods)
                    if 'MORPHOLOGICAL_ALTERNATIVE' in methods:
                        candidate['morphological_evidence'].extend(
                            row for row in morphology_evidence if row['lemma'].casefold() == folded)

        if len(candidates) > MAX_CANDIDATES_PER_TOKEN:
            raise ValueError('P6_I_CANDIDATE_LIMIT_EXCEEDED')
        identities = {(lemma, entry_ref) for lemma, entry_ref, _ in candidates}
        ambiguous = (len(candidates) > 1 or len(identities) > 1 or any(
            len(row['source_form']['lemma_candidates']) > 1 for row in candidates.values()))
        candidate_rows = []
        incomplete = False
        for key, candidate in sorted(candidates.items()):
            source_lemma, entry_ref, form_ref = key
            form = candidate['source_form']
            # A TEI form with multiple orthographies does not license pairing a
            # shared pronunciation with any one of them.
            unique_lemma_form = form['lemma_candidates'] == [source_lemma]
            pronunciation_rows = [row for row in pronunciation_records_by_spelling[source_lemma]
                if row.get('entry_ref') == entry_ref and row.get('form_ref') == form_ref]
            if not unique_lemma_form:
                pronunciation_status = 'PRONUNCIATION_LEMMA_PAIRING_UNRESOLVED'
                pronunciation_rows = []
                incomplete = True
            elif not pronunciation_rows:
                pronunciation_status = 'PHONETIC_UNRESOLVED'
                incomplete = True
            else:
                pronunciation_status = 'SOURCE_PRONUNCIATIONS_AVAILABLE'

            methods = sorted(candidate['match_methods'])
            match_method = ('EXACT_SURFACE_MATCH' if 'EXACT_SURFACE_MATCH' in methods else
                            'MORPHOLOGICAL_ALTERNATIVE'
                            if 'MORPHOLOGICAL_ALTERNATIVE' in methods else
                            'NORMALIZED_FORM_CANDIDATE')
            candidate_rows.append(dict(
                candidate_ref=candidate['candidate_ref'], lemma_candidate=source_lemma,
                match_method=match_method, match_methods=methods,
                binding_status='AMBIGUOUS_BINDING' if ambiguous else match_method,
                morphological_evidence=deepcopy(candidate['morphological_evidence']),
                source_form=deepcopy(form), pronunciation_status=pronunciation_status,
                pronunciation_records=deepcopy(pronunciation_rows),
                pronunciation_variant_refs=[row['variant_ref'] for row in pronunciation_rows],
                unresolved_form_variant_refs=(deepcopy(form['pronunciation_variant_refs'])
                    if pronunciation_status == 'PRONUNCIATION_LEMMA_PAIRING_UNRESOLVED' else [])))

        status = ('UNRESOLVED_BINDING' if not candidate_rows else
                  'AMBIGUOUS_BINDING' if ambiguous else
                  candidate_rows[0]['binding_status'])
        grounded.append(dict(token_ref=token['id'], text_span=list(token['span']),
            surface_form=token['raw'], normalized_form=token['normalized'],
            selected_nature=token.get('selected_nature'),
            nature_candidates=deepcopy(token.get('nature_candidates', [])),
            p1_morphological_evidence=morphology_evidence,
            lemma_candidates=morphology_lemmas, lexical_candidates=candidate_rows,
            binding_status=status,
            h_binding_coverage=('INCOMPLETE_PRONUNCIATION_BRANCH' if incomplete else
                                'CANDIDATE_BRANCHES_COMPLETE' if candidate_rows else
                                'NO_SOURCE_CANDIDATE'),
            uncertainties=(['P1_MORPHOLOGY_IS_NOT_A_VERIFIED_LEMMA_ATTESTATION']
                if morphology_evidence else []) +
                (['LEXICAL_OR_PRONUNCIATION_ALTERNATIVES_REMAIN'] if ambiguous else []) +
                (['ONE_OR_MORE_LEXICAL_FORMS_HAVE_NO_UNAMBIGUOUS_PRONUNCIATION'] if incomplete else []) +
                (['NO_MATCHING_VERIFIED_FREEDICT_FORM'] if not candidate_rows else [])))
    return dict(schema='BRODY_P6_I_TOKEN_GROUNDING_V1', text_sha256=digest(frame.raw),
        p1_structure_sha256=digest(frame.structural_analysis), source=dict(
            source_id=source['id'], source_version=source['version'],
            source_sha256=source['sha256_observed'], source_url=source['url'],
            license=source['license']), tokens=grounded,
        coverage=dict(tokens=len(tokens), exact_surface_matches=sum(
            row['binding_status'] == 'EXACT_SURFACE_MATCH' for row in grounded),
            morphological_alternatives=sum(
                row['binding_status'] == 'MORPHOLOGICAL_ALTERNATIVE' for row in grounded),
            normalized_form_candidates=sum(
                any(candidate['match_method'] == 'NORMALIZED_FORM_CANDIDATE'
                    for candidate in row['lexical_candidates']) for row in grounded),
            ambiguous_bindings=sum(row['binding_status'] == 'AMBIGUOUS_BINDING' for row in grounded),
            unresolved_bindings=sum(row['binding_status'] == 'UNRESOLVED_BINDING' for row in grounded),
            verified_lemma_matches=0,
            verified_lemma_match_status='UNAVAILABLE_NO_P1_LEMMA_ATTESTATION_CONTRACT'))


def analyze_text_with_lexical_grounding(text, extraction, *, convention='CLASSICAL_FRENCH'):
    """Run P1 → grounded FreeDict candidates → P6-E/F/G/H → P6-H3 projection."""
    _require(isinstance(text, str) and len(text) <= MAX_TEXT_CHARS,
             'P6_I_TEXT_LIMIT_OR_TYPE_INVALID')
    frame = parse_utterance(text)
    before_p1 = digest(frame.structural_analysis)
    grounding = ground_p1_tokens(frame, extraction)
    _require(grounding['text_sha256'] == digest(text) and
             grounding['p1_structure_sha256'] == before_p1,
             'P6_I_P1_TEXT_BINDING_MISMATCH')

    automatic_bindings = []
    phonetic_candidates = []
    bindings_by_token = {}
    for token in grounding['tokens']:
        token_bindings = []
        for candidate in token['lexical_candidates']:
            for record in candidate['pronunciation_records']:
                decoded = decode_freedict_pronunciation(record)
                syllabification = analyze_freedict_syllabification(decoded)
                final_sounds = analyze_freedict_final_sounds(decoded)
                phonetic_candidates.append(dict(token_ref=token['token_ref'],
                    text_span=list(token['text_span']), surface_form=token['surface_form'],
                    lemma_candidate=candidate['lemma_candidate'],
                    match_method=candidate['match_method'],
                    lexical_candidate_ref=candidate['candidate_ref'],
                    decoded=decoded, syllabification=syllabification,
                    final_sounds=final_sounds))
                evidence = dict(schema=BINDING_SCHEMA, token_ref=token['token_ref'],
                    text_span=list(token['text_span']), surface_form=token['surface_form'],
                    lemma_candidate=candidate['lemma_candidate'],
                    match_method=candidate['match_method'],
                    match_methods=list(candidate['match_methods']),
                    binding_status=token['binding_status'],
                    source_id=record['source_id'], source_version=record['source_version'],
                    source_sha256=record['source_sha256'], entry_ref=record['entry_ref'],
                    form_ref=record['form_ref'], variant_ref=record['variant_ref'],
                    p1_structure_sha256=grounding['p1_structure_sha256'])
                binding = build_freedict_word_binding(token['token_ref'],
                    candidate['lemma_candidate'], decoded,
                    lexical_grounding_evidence=evidence)
                binding['surface'] = token['surface_form']
                binding['match_method'] = candidate['match_method']
                binding['lexical_candidate_ref'] = candidate['candidate_ref']
                token_bindings.append(binding)
        bindings_by_token[token['token_ref']] = token_bindings

    # A source form without a uniquely paired pronunciation blocks all H
    # bindings for that token. P6-G candidates remain visible above.
    for token in grounding['tokens']:
        if token['h_binding_coverage'] == 'INCOMPLETE_PRONUNCIATION_BRANCH':
            continue
        automatic_bindings.extend(bindings_by_token[token['token_ref']])
    _require(len(automatic_bindings) <= MAX_AUTOMATIC_BINDINGS,
             'P6_I_BINDING_LIMIT_EXCEEDED')

    packet = build_french_versification_evidence(frame, automatic_bindings,
        convention=convention)
    projection = project_expressive_structures(frame,
        french_versification_evidence=packet)
    _require(digest(frame.structural_analysis) == before_p1,
             'P6_I_INPUT_MUTATION_DETECTED')
    source = grounding['source']
    return dict(schema=SCHEMA, text=text,
        p1=dict(status='STRUCTURE_AVAILABLE', structure_sha256=before_p1,
                token_refs=[token['id'] for token in _p1_words(frame)]),
        lexical_grounding=grounding,
        p6e=dict(status='SOURCE_SHA256_VERIFIED', source=deepcopy(source),
                 matched_candidates=sum(len(row['lexical_candidates']) for row in grounding['tokens'])),
        p6f=dict(status='CANDIDATES_CONDITIONAL_ON_HISTORICAL_NOTATION',
                 decoded_pronunciations=len(phonetic_candidates)),
        p6g=dict(status='CANDIDATE_OR_UNRESOLVED', candidates=deepcopy(phonetic_candidates)),
        p6h=dict(h1=deepcopy(packet['meter']), h2=deepcopy(packet['rhyme']),
                 binding_count=len(automatic_bindings),
                 skipped_token_refs=[row['token_ref'] for row in grounding['tokens']
                     if row['h_binding_coverage'] == 'INCOMPLETE_PRONUNCIATION_BRANCH']),
        p6h3=dict(status='CONSULTATIVE_PROJECTION', result=projection),
        provenance=dict(p1_structure_sha256=before_p1,
            p6e_source_sha256=source['source_sha256'],
            automatic_binding_policy='EXACT_CASEFOLD_SURFACE_OR_P1_MORPHOLOGICAL_CANDIDATES',
            manual_h_bindings_remain_supported=True),
        uncertainty=['P1_DOES_NOT_CURRENTLY_EMIT_VERIFIED_LEMMA_ATTESTATIONS',
            'LEXICAL_MATCHES_DO_NOT_SELECT_WORD_SENSES',
            'P6F_NOTATION_CONFORMANCE_REMAINS_UNVERIFIED',
            'P6G_H_RESULTS_REMAIN_CONDITIONAL_CANDIDATES',
            'NO_FIGURATIVE_INTERPRETATION_INFERRED'])
