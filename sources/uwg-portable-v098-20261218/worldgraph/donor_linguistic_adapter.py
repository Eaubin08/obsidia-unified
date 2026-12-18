"""Adapters for recovered Brody linguistic structures.

Donor structures are one candidate source for UWG composition. spaCy remains
independent; neither parser's agreement nor a donor status proves a claim.
"""
from __future__ import annotations

from dataclasses import fields, is_dataclass
import hashlib
import re
from collections.abc import Mapping
from enum import Enum
from typing import Any

from ._donor_grammar.english_grammar import parse_english_utterance
from ._donor_grammar.french_grammar import parse_utterance
from ._donor_grammar.ordered_meaning_flow import derive_ordered_meaning_flows
from .contracts import stable_identifier


def _safe(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        value = {field.name: getattr(value, field.name) for field in fields(value)}
    if isinstance(value, Mapping):
        return {str(k): _safe(v) for k, v in value.items()
                if str(k).casefold() not in {"raw", "original", "source_text", "source_sentence"}}
    if isinstance(value, (tuple, list)):
        return [_safe(v) for v in value]
    return value


def _sentence_rows(text: str, deep: dict[str, Any]) -> list[dict[str, Any]]:
    rows = deep.get("sentences", [])
    if rows:
        return rows
    result = []
    for ordinal, match in enumerate(re.finditer(r"[^.!?\n]+(?:[.!?]+|$)", text), 1):
        value = match.group(0).strip()
        if value:
            start = match.start() + len(match.group(0)) - len(match.group(0).lstrip())
            result.append({"ordinal": ordinal, "start": start, "end": start + len(value), "text": value})
    return result


def _native_frame(sentence: str, language: str) -> tuple[dict[str, Any], Any]:
    if language == "fr":
        frame = parse_utterance(sentence, language="fr")
    elif language == "en":
        frame = parse_english_utterance(sentence)
    else:
        return {"status": "unsupported_language", "units": [], "relations": []}, None
    return ({"status": "parsed_candidate" if frame.units or frame.structural_analysis else "unresolved",
            "language": language, "unit_count": len(frame.units),
            "units": [_safe(unit) for unit in frame.units],
            "relations": [_safe(rel) for rel in frame.relations],
            "constraints": list(frame.constraints),
            "unresolved_references": list(frame.unresolved_references),
            "ambiguities": list(frame.ambiguities), "contradictions": list(frame.contradictions),
            "missing": list(frame.missing), "surface_act": frame.surface_act,
            "coordination": [_safe(x) for x in frame.coordinations],
            "operator_scopes": [_safe(x) for x in frame.operator_scopes],
            "structural_analysis": _safe(frame.structural_analysis),
            "closure_status": "descriptive_candidate_only",
            "historical_boundary": {"authority": "source_component_boundary_only",
                                    "memory_write": False, "verified_fact": False}}, frame)


def _spacy_candidate(frame: dict[str, Any], language: str, source_id: str,
                     domain: str, sentence: dict[str, Any]) -> dict[str, Any] | None:
    subject = str(frame.get("subject", "")).strip().strip(" .,:;")
    predicate = str(frame.get("predicate", "")).strip().casefold()
    obj = str(frame.get("object", "")).strip().strip(" .,:;")
    arguments = list(frame.get("arguments", []))
    if not obj:
        obliques = [x for x in arguments if x.get("role") == "oblique" and x.get("head")]
        # A single syntactic oblique is retained as a governed argument. This
        # creates a candidate predicate, not a causal or universal relation.
        if len(obliques) == 1:
            obj = str(obliques[0]["head"])
            marker = str(obliques[0].get("marker", "")).strip()
            if marker:
                predicate = f"{predicate}_{marker.casefold()}"
    if not subject or not predicate or not obj:
        return None
    adverbs = {str(x.get("text", "")).casefold() for x in frame.get("qualifiers", [])}
    modality = frame.get("modality", "unknown")
    if modality == "asserted" and adverbs & {"probably", "possibly", "perhaps", "likely", "probablement", "possiblement", "peut-être"}:
        modality = "possible"
    start = int(sentence.get("start", 0))
    locator = str(frame.get("source_locator", f"sentence:{sentence.get('ordinal', 0)}"))
    pronouns = {"it", "this", "that", "they", "them", "he", "she", "these", "those",
                "il", "elle", "ils", "elles", "cela", "ceci", "ce", "cette", "ces"}
    reference_unresolved = (subject.casefold() in pronouns or obj.casefold() in pronouns)
    nonreferential_pronouns = {"we", "us", "our", "ours", "you", "your", "yours", "i", "me", "my", "mine"}
    unresolved_discourse = bool(re.search(r"^(?:the rest|the former|the latter|the other|another)\b", subject, re.I))
    reference_unresolved = reference_unresolved or subject.casefold() in nonreferential_pronouns or unresolved_discourse
    surface_predicate = str(frame.get("predicate_surface", predicate)).strip()
    predicate = _PREDICATE_ALIASES.get(predicate.casefold(), predicate.casefold())
    dependency = str(frame.get("clause_relation", ""))
    subordinate_candidate = dependency in {"xcomp", "ccomp", "relcl", "acl", "advcl"}
    return {"subject": subject, "predicate": predicate, "object": obj,
            "relation_type": "syntactic_predicate_candidate",
            "polarity": frame.get("polarity", "unknown"),
            "modality": modality,
            "quantifier": frame.get("quantifier", "unspecified"),
            "conditions": [{"text": x.get("text", ""), "kind": x.get("kind", "condition_candidate"),
                            "scope": x.get("scope", "unknown")} for x in frame.get("conditions", [])
                           if x.get("text") and x.get("kind") == "conditional_clause_candidate"],
            "qualifiers": {"arguments": arguments, "structure_signature": frame.get("structure_signature", ""),
                           "parser": "uwg_spacy_dependency", "predicate_surface": surface_predicate,
                           "source_sentence_start": start,
                           "parser_qualifiers": frame.get("qualifiers", []),
                           "parser_comparison_pending": True},
            "temporal": {}, "domain": domain, "language": language,
            "source_id": source_id, "source_locator": locator,
            "source_sentence_sha256": frame.get("sentence_sha256", ""),
            "parse_status": "partially_resolved" if reference_unresolved or subordinate_candidate or frame.get("parse_status") != "parsed_candidate" else "candidate",
            "epistemic_status": "asserted_in_source", "uncertainty": float(frame.get("uncertainty", 0.4)),
            "context": {"origin_parser": "uwg_spacy_dependency", "semantic_truth_inferred": False,
                        "reference_status": "unresolved_discourse_reference" if unresolved_discourse else "unresolved_pronoun" if reference_unresolved else "not_applicable",
                        "clause_dependency": dependency,
                        "governor_frame_key": frame.get("governor_frame_key", "")}}


_PREDICATE_ALIASES = {"depend_on": "depends_on", "depend": "depends_on", "depends": "depends_on",
    "measure_in": "measured_in", "characterize": "characterizes",
    "define_as": "is_defined_as", "be": "is_a", "consist_of": "consists_of",
    "comprise": "comprises", "contain": "contains"}


def _norm_argument(value: Any) -> str:
    articles = {"a", "an", "the", "le", "la", "les", "un", "une", "des", "du", "de", "d'", "l'"}
    return " ".join(token.strip(" .,:;!?()[]{}\"'").casefold()
                     for token in str(value).split()
                     if token.strip(" .,:;!?()[]{}\"'").casefold() not in articles)


def merge_proposition_candidates(primary: list[dict[str, Any]], secondary: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Merge parser agreement without counting one sentence twice as knowledge."""
    merged = list(primary)
    index = {}
    for pos, item in enumerate(merged):
        pred = _PREDICATE_ALIASES.get(str(item.get("predicate", "")).casefold(), str(item.get("predicate", "")).casefold())
        key = (item.get("source_sentence_sha256"), _norm_argument(item.get("subject", "")),
               pred, _norm_argument(item.get("object", "")))
        index[key] = pos
    for item in secondary:
        pred = _PREDICATE_ALIASES.get(str(item.get("predicate", "")).casefold(), str(item.get("predicate", "")).casefold())
        key = (item.get("source_sentence_sha256"), _norm_argument(item.get("subject", "")),
               pred, _norm_argument(item.get("object", "")))
        if key in index:
            prior = merged[index[key]]
            prior.setdefault("qualifiers", {}).setdefault("parser_agreement", []).append(
                item.get("context", {}).get("origin_parser", "secondary_parser"))
            prior.setdefault("context", {}).setdefault("parser_candidates", []).append({
                "parser": item.get("context", {}).get("origin_parser", "secondary_parser"),
                "predicate": item.get("predicate"), "source_locator": item.get("source_locator"),
                "parse_status": item.get("parse_status")})
        else:
            index[key] = len(merged)
            merged.append(item)
    return merged


def analyze_with_donor(text: str, deep: dict[str, Any], *, source_id: str,
                       domain: str, language: str) -> dict[str, Any]:
    """Produce source-aligned donor frames and candidate propositions."""
    language = "fr" if language.casefold().startswith("fr") else "en" if language.casefold().startswith("en") else "und"
    native_frames: list[dict[str, Any]] = []
    native_candidates: list[dict[str, Any]] = []
    flows: list[dict[str, Any]] = []
    disagreements: list[dict[str, Any]] = []
    native_shapes_by_hash: dict[str, set[tuple[str, str]]] = {}
    parse_cache: dict[tuple[str, str], tuple[dict[str, Any], Any, list[dict[str, Any]]]] = {}
    rows_by_content: dict[str, dict[str, Any]] = {}
    for row in _sentence_rows(text, deep):
        value = str(row.get("text", "")).strip()
        if not value:
            start, end = int(row.get("start", 0)), int(row.get("end", 0))
            value = text[start:end].strip()
        if not value:
            continue
        key = " ".join(value.split())
        locator = f"offset:{int(row.get('start', 0))}:{int(row.get('start', 0)) + len(value)}"
        if key in rows_by_content:
            rows_by_content[key].setdefault("occurrence_locators", []).append(locator)
        else:
            rows_by_content[key] = {**row, "text": value, "occurrence_locators": [locator]}
    for row in rows_by_content.values():
        sentence = str(row.get("text", ""))
        if not sentence:
            start, end = int(row.get("start", 0)), int(row.get("end", 0))
            sentence = text[start:end].strip()
        start = int(row.get("start", 0))
        cache_key = (language, sentence)
        cached = parse_cache.get(cache_key)
        if cached is None:
            native, frame_obj = _native_frame(sentence, language)
            cached_flows = _safe(derive_ordered_meaning_flows(frame_obj)) if frame_obj is not None else []
            parse_cache[cache_key] = (native, frame_obj, cached_flows)
        else:
            native, frame_obj, cached_flows = cached
        native = dict(native)
        native["source_locator"] = f"offset:{start}:{start+len(sentence)}"
        native["source_locators"] = list(row.get("occurrence_locators", [native["source_locator"]]))
        native["sentence_sha256"] = hashlib.sha256(sentence.encode("utf-8")).hexdigest()
        native["frame_id"] = stable_identifier("worldgraph.v018.donor_linguistic_frame", source_id, native["sentence_sha256"], language)
        native_frames.append(native)
        try:
            if frame_obj is not None:
                flows.extend(cached_flows)
                for unit in frame_obj.units:
                    subject = str(unit.subject or "").strip()
                    obj = str(unit.object_head or "").strip()
                    if not subject or not obj:
                        continue
                    native_shapes_by_hash.setdefault(native["sentence_sha256"], set()).add((_norm_argument(subject), _norm_argument(obj)))
                    native_candidates.append({"subject": subject, "predicate": str(unit.predicate).casefold(),
                        "object": obj, "relation_type": "native_grammar_action_candidate",
                        "polarity": "negative" if unit.polarity == "negative" else "positive",
                        "modality": "possible" if unit.modality else "asserted",
                        "quantifier": "unspecified", "conditions": [{"text": x, "kind": "constraint_candidate", "scope": "frame"} for x in frame_obj.constraints],
                        "qualifiers": {"unit": _safe(unit), "relations": native["relations"],
                                       "ambiguities": native["ambiguities"], "missing": native["missing"],
                                       "source_locators": native["source_locators"], "parser": "recovered_native_grammar"},
                        "temporal": {}, "domain": domain, "language": language,
                        "source_id": source_id, "source_locator": native["source_locator"],
                        "source_sentence_sha256": native["sentence_sha256"],
                        "parse_status": "partially_resolved" if frame_obj.ambiguities or frame_obj.missing else "candidate",
                        "epistemic_status": "asserted_in_source", "uncertainty": 0.4,
                        "context": {"origin_parser": "recovered_native_grammar", "truth_inferred": False,
                                    "historical_authority_not_imported": True}})
        except (ValueError, TypeError, ImportError) as exc:
            native["adapter_error"] = type(exc).__name__
        matching_clauses = [clause for clause in deep.get("clauses", []) if clause.get("sentence_sha256") == native["sentence_sha256"]]
        # A sentence may contain coordinated predicates with separate objects.
        # Retaining only the first frame erased valid parts of the source claim.
        for clause in matching_clauses:
            candidate = _spacy_candidate(clause, language, source_id, domain, row)
            native_shapes = native_shapes_by_hash.get(native["sentence_sha256"], set())
            if candidate and native_shapes:
                if (_norm_argument(candidate["subject"]), _norm_argument(candidate["object"])) not in native_shapes:
                    disagreements.append({"sentence_sha256": native["sentence_sha256"],
                                          "spacy_candidate": [candidate["subject"], candidate["predicate"], candidate["object"]],
                                          "native_frame_status": native["status"],
                                          "resolution": "preserved_as_competing_candidate"})
            if candidate:
                native_candidates.append(candidate)
    # Keep candidates from distinct parsers, but collapse exact duplicates into
    # one proposition with both parser traces as candidate provenance.
    return {"frames": native_frames, "proposition_candidates": merge_proposition_candidates([], native_candidates),
            "ordered_flows": flows, "parse_disagreements": disagreements,
            "provider": "UWG adapter over recovered candidate grammars",
            "limitations": ["Recovered parser is deterministic and bounded; unsupported frames remain unresolved.",
                            "spaCy and donor outputs are candidates; agreement is not truth or independent corroboration.",
                            "Historical Brody occurrence projection was not imported; complement closure remains conservative."]}
