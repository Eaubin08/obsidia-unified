"""P6 annotation port, not a pronunciation dictionary or a syllabifier.

This module validates and counts supplied line-level syllable annotations.
It cannot authenticate a source or establish French prosodic applicability.
"""
from copy import deepcopy
import re
from app.semantic.lattice.communication import digest


CONDITIONAL = 'CONDITIONAL_ON_SUPPLIED_EVIDENCE'


def _require(condition):
    if not condition:
        raise ValueError('P6_INVALID_PHONETIC_EVIDENCE')


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _phones(value, *, nucleus=False):
    _require(isinstance(value, list) and (bool(value) or not nucleus))
    _require(all(_text(p) and not any(c.isspace() for c in p) for p in value))


def apply_phonetic_evidence(verse, text, packet):
    """Return a copy; only exact expression/line-bound annotations are accepted.

    Sources are declared, not authenticated. IPA validity and syllabification
    correctness are not inferred from the declared transcription system.
    Missing coverage is retained; no first-variant selection or cross product.
    """
    result = deepcopy(verse)
    result.update(phonetic_status_code='PHONETIC_UNRESOLVED',
                  rhyme_status_code='RHYME_UNRESOLVED',
                  phonetic_evidence_status='RESOURCE_MISSING',
                  phonetic_tail_scheme=None, phonetic_tail_comparisons=[],
                  metric_status_code='METRIC_UNRESOLVED')
    if packet is None:
        return result
    _require(isinstance(packet, dict))
    _require(packet.get('schema') == 'BRODY_P6_PHONETIC_EVIDENCE_V1')
    _require(packet.get('text_sha256') == digest(text))
    _require(isinstance(packet.get('sources'), list) and bool(packet['sources']))
    _require(isinstance(packet.get('lines'), list) and bool(packet['lines']))
    sources = {}
    for source in packet['sources']:
        _require(isinstance(source, dict))
        _require(all(_text(source.get(k)) for k in ('id', 'record_ref', 'resource_sha256')))
        _require(source['id'] not in sources)
        _require(re.fullmatch(r'[0-9a-f]{64}', source['resource_sha256']) is not None)
        _require(source.get('language') == 'fr' and source.get('system') == 'IPA')
        _require(source.get('kind') in ('DECLARED_RESOURCE', 'TEST_FIXTURE'))
        sources[source['id']] = deepcopy(source)
    native = {line['line_ref']: line for line in result['lines'] if not line['blank']}
    seen = set()
    for supplied in packet['lines']:
        _require(isinstance(supplied, dict))
        ref = supplied.get('line_ref')
        _require(isinstance(ref, str) and ref in native and ref not in seen)
        seen.add(ref)
        variants = supplied.get('alternatives')
        _require(isinstance(variants, list) and 0 < len(variants) <= 64)
        line = native[ref]
        ids = set()
        pronunciations = []
        for variant in variants:
            _require(isinstance(variant, dict) and _text(variant.get('id')))
            _require(variant['id'] not in ids)
            ids.add(variant['id'])
            source_ref = variant.get('source_ref')
            _require(isinstance(source_ref, str) and source_ref in sources)
            _require(variant.get('context') == 'CONNECTED_LINE_PRONUNCIATION')
            unresolved = variant.get('unresolved_phenomena')
            _require(isinstance(unresolved, list) and all(_text(x) for x in unresolved))
            syllables = variant.get('syllables')
            _require(isinstance(syllables, list) and 0 < len(syllables) <= 128)
            for syllable in syllables:
                _require(isinstance(syllable, dict))
                for part in ('onset', 'nucleus', 'coda'):
                    _phones(syllable.get(part), nucleus=part == 'nucleus')
            tail = syllables[-1]['nucleus'] + syllables[-1]['coda']
            # French final schwa and unresolved context need a prosodic rule port.
            usable_tail = not unresolved and not any('ə' in phone for phone in syllables[-1]['nucleus'])
            pronunciations.append(dict(id=variant['id'], source_ref=source_ref,
                source=deepcopy(sources[source_ref]), syllables=deepcopy(syllables),
                phonetic_syllable_count=len(syllables),
                final_nucleus_coda=tail if usable_tail else None,
                unresolved_phenomena=list(unresolved), status=CONDITIONAL))
        line.update(pronunciations=pronunciations,
            phonetic_syllable_counts=sorted({p['phonetic_syllable_count'] for p in pronunciations}),
            phonetic_evidence_status=CONDITIONAL,
            uncertainty=['SUPPLIED_IPA_AND_SEGMENTATION_NOT_AUTHENTICATED',
                         'FRENCH_METRIC_CONVENTIONS_NOT_VALIDATED'])
    result['phonetic_evidence_status'] = 'SUPPLIED_NOT_AUTHENTICATED'
    result['phonetic_sources'] = list(sources.values())
    result['phonetic_evidence_sha256'] = digest(packet)
    complete = bool(native) and seen == set(native)
    if complete and all(not p['unresolved_phenomena']
                        for line in native.values() for p in line['pronunciations']):
        result['phonetic_status_code'] = CONDITIONAL
    # A scheme is decidable only if all variants on every line yield one tail.
    tails = {}
    for ref, line in native.items():
        pronunciations = line['pronunciations']
        if not pronunciations or any(p.get('final_nucleus_coda') is None for p in pronunciations):
            continue
        distinct = {tuple(p['final_nucleus_coda']) for p in pronunciations}
        if len(distinct) == 1:
            tails[ref] = next(iter(distinct))
    refs = list(native)
    for i, left in enumerate(refs):
        for right in refs[i+1:]:
            if left not in tails or right not in tails:
                continue
            result['phonetic_tail_comparisons'].append(dict(line_refs=[left, right],
                equal=tails[left] == tails[right], status=CONDITIONAL,
                interpretation='FINAL_NUCLEUS_CODA_EQUALITY_ONLY',
                evidence_sha256=digest(packet)))
    if complete and len(tails) == len(native):
        labels = {}
        scheme = []
        for ref in refs:
            if tails[ref] not in labels:
                labels[tails[ref]] = len(labels)
            scheme.append(labels[tails[ref]])
        result['phonetic_tail_scheme'] = scheme
    # Never promote tail equality to established French rhyme or metric count.
    return result


def check_sound_constraint(verse, constraint):
    """Check annotation properties, not authenticated literary conformity."""
    kind = constraint['kind']
    if kind == 'PHONETIC_SYLLABLE_COUNT':
        count = constraint.get('count')
        _require(type(count) is int and count > 0)
        lines = [line for line in verse['lines'] if not line['blank']]
        if not lines or verse.get('phonetic_status_code') != CONDITIONAL:
            return 'UNKNOWN', 'PHONETIC_UNRESOLVED'
        values = [p['phonetic_syllable_count'] == count
                  for line in lines for p in line['pronunciations']]
        # All possible lines/variants must agree to pass; mixed readings stay open.
        if all(values):
            return 'PASS', CONDITIONAL
        if any(all(p['phonetic_syllable_count'] != count for p in line['pronunciations'])
               for line in lines):
            return 'FAIL', CONDITIONAL
        return 'UNKNOWN', 'ADMISSIBLE_PRONUNCIATIONS_DISAGREE'
    if kind == 'PHONETIC_TAIL_SCHEME':
        requested = constraint.get('scheme')
        _require(isinstance(requested, str) and bool(requested) and requested.isalpha())
        actual = verse.get('phonetic_tail_scheme')
        if actual is None:
            return 'UNKNOWN', 'RHYME_UNRESOLVED'
        labels = {}
        expected = []
        for letter in requested:
            if letter not in labels:
                labels[letter] = len(labels)
            expected.append(labels[letter])
        return ('PASS' if actual == expected else 'FAIL'), CONDITIONAL
    return 'UNKNOWN', 'FRENCH_RHYME_OR_METRIC_RULES_NOT_VALIDATED'
