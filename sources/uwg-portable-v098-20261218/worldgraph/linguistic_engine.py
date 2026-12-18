"""Model-backed, source-aware linguistic structure for the UWG graph.

spaCy supplies statistical tokenization, morphology and dependencies. UWG
retains provenance, scope, candidate epistemic status and memory integration.
If the small English/French pipelines are absent, callers get an explicit
fallback result instead of a false claim of deep parsing.
"""
from __future__ import annotations
from bisect import bisect_right

import hashlib
import re
from functools import lru_cache
from typing import Any

from .contracts import stable_identifier

_LANG_HINT_FR = re.compile(r"\b(?:le|la|les|des|une|un|est|sont|dans|avec|pour|lorsque|qui|que|dont|leur|viscosit(?:e|\u00e9)|temp\u00e9rature)\b", re.I)
_CLAUSAL_DEPS = {"advcl", "ccomp", "xcomp", "relcl", "acl", "parataxis"}
_SUBJECT_DEPS = {"nsubj", "nsubjpass", "csubj", "expl"}
_OBJECT_DEPS = {"dobj", "obj", "attr", "oprd", "dative", "iobj"}
_MODAL_LEMMAS = {"may": "possible", "might": "possible", "can": "possible", "could": "possible", "must": "necessary", "should": "expected", "may": "possible", "pouvoir": "possible", "devoir": "necessary"}
_QUANTIFIERS = {"all": "all", "every": "all", "each": "all", "some": "some", "many": "many", "most": "most", "no": "none", "aucun": "none", "aucune": "none", "tous": "all", "toutes": "all", "plusieurs": "some"}
_CONDITION_MARKERS = {"if", "when", "whenever", "unless", "si", "lorsque", "quand", "sauf"}


@lru_cache(maxsize=2)
def _load_pipeline(language: str):
    import spacy
    name = "fr_core_news_sm" if language == "fr" else "en_core_web_sm"
    return spacy.load(name), name


def detect_language(text: str, requested: str = "") -> str:
    if requested.casefold() in {"fr", "french", "fran\u00e7ais", "francais"}:
        return "fr"
    if requested.casefold() in {"en", "english", "anglais"}:
        return "en"
    return "fr" if _LANG_HINT_FR.search(text) else "en"


def _subtree_text(token, *, omit_clauses=True) -> str:
    items = []
    for child in token.subtree:
        # Preserve numeric percent signs and mathematical operators: they carry
        # content (e.g. 75%) even though the tokenizer classifies them as punctuation.
        if child.is_punct and child.text not in {"%", "‰", "=", "+", "−", "-", "/", "·"}:
            continue
        if omit_clauses and child != token and child.dep_ in _CLAUSAL_DEPS:
            continue
        items.append(child)
    if not items:
        return token.text
    return " ".join(item.text for item in sorted(items, key=lambda x: x.i)).strip()


def _noun_phrase(token) -> str:
    try:
        for chunk in token.doc.noun_chunks:
            if chunk.start <= token.i < chunk.end:
                return " ".join(x.text for x in chunk if not x.is_punct).strip()
    except (ValueError, NotImplementedError):
        pass
    return _subtree_text(token)


def _role_child(root, deps):
    return next((child for child in root.children if child.dep_ in deps), None)


def _oblique_roles(root):
    result = []
    for child in root.children:
        if child.dep_ not in {"prep", "agent", "obl", "nmod"}:
            continue
        objects = [x for x in child.children if x.dep_ in {"pobj", "obj", "obl", "pcomp"}]
        phrase = _subtree_text(child, omit_clauses=False)
        if phrase:
            result.append({"role": "oblique", "marker": child.lemma_.casefold(), "text": phrase, "head": _subtree_text(objects[0], omit_clauses=False) if objects else phrase, "dependency": child.dep_})
    return result


def _clause_roots(doc):
    roots = []
    for token in doc:
        if token.pos_ not in {"VERB", "AUX"}:
            continue
        if token.dep_ == "ROOT" or token.dep_ in _CLAUSAL_DEPS or token.dep_ == "conj":
            roots.append(token)
    # A parser can label an adjectival predicate as root; keep it represented.
    if not roots:
        roots = [token for token in doc if token.dep_ == "ROOT" and token.pos_ in {"ADJ", "NOUN", "PROPN"}]
    return roots


def _conditions(root):
    values = []
    for child in root.children:
        if child.dep_ not in _CLAUSAL_DEPS:
            continue
        marks = [x.lemma_.casefold() for x in child.children if x.dep_ in {"mark", "advmod"}]
        marker = marks[0] if marks else ""
        values.append({"kind": "conditional_clause_candidate" if marker in _CONDITION_MARKERS else "subordinate_clause_candidate", "marker": marker, "text": _subtree_text(child, omit_clauses=False), "clause_root_lemma": child.lemma_, "scope": "governed_clause", "condition_frame_key": f"{child.i}:{child.lemma_.casefold()}"})
    return values


def _clause_frame(root, domain, source_id, sentence_ordinal):
    subject = _role_child(root, _SUBJECT_DEPS)
    obj = _role_child(root, _OBJECT_DEPS)
    if subject is None and root.dep_ == "conj":
        parent_subject = _role_child(root.head, _SUBJECT_DEPS)
        subject = parent_subject
    roles = []
    if subject is not None:
        roles.append({"role": "subject", "text": _noun_phrase(subject), "head": subject.lemma_, "dependency": subject.dep_, "token_index": subject.i})
    if obj is not None:
        role_name = "complement" if obj.dep_ in {"attr", "oprd"} else "object"
        roles.append({"role": role_name, "text": _subtree_text(obj, omit_clauses=False), "head": obj.lemma_, "dependency": obj.dep_, "token_index": obj.i})
    for extra in root.children:
        if extra.dep_ in {"acomp", "ccomp", "xcomp"}:
            roles.append({"role": "predicate_complement", "text": _subtree_text(extra, omit_clauses=False), "head": extra.lemma_, "dependency": extra.dep_, "token_index": extra.i})
    roles.extend(_oblique_roles(root))
    negated = any(child.dep_ == "neg" or child.lemma_.casefold() in {"not", "n't", "ne", "pas", "jamais"} for child in root.children)
    modals = [child.lemma_.casefold() for child in root.children if child.dep_ == "aux" and child.lemma_.casefold() in _MODAL_LEMMAS]
    # Quantifier scope is tied to the grammatical subject. A determiner inside
    # the object (e.g. "all water") must not become a quantifier over the subject.
    determiners = [token.lemma_.casefold() for token in subject.subtree if token.dep_ in {"det", "nummod", "amod"}] if subject is not None else []
    quantifier = next((_QUANTIFIERS[q] for q in determiners if q in _QUANTIFIERS), "unspecified")
    qualifiers = [{"text": child.text, "lemma": child.lemma_, "pos": child.pos_, "dependency": child.dep_} for child in root.children if child.pos_ in {"ADV", "ADJ"} and child.dep_ not in {"neg"}]
    sent = root.sent
    return {
        "frame_id": stable_identifier("worldgraph.v017.semantic_frame", source_id, sentence_ordinal, root.i, root.lemma_),
        "source_id": source_id,
        "domain": domain,
        "language": root.lang_,
        "predicate": root.lemma_.casefold(),
        "predicate_surface": root.text,
        "predicate_pos": root.pos_,
        "arguments": roles,
        "subject": next((x["text"] for x in roles if x["role"] == "subject"), ""),
        "object": next((x["text"] for x in roles if x["role"] in {"object", "complement"}), ""),
        "polarity": "negative" if negated else "positive",
        "modality": _MODAL_LEMMAS.get(modals[0], "asserted") if modals else "asserted",
        "quantifier": quantifier,
        "qualifiers": qualifiers,
        "conditions": _conditions(root),
        "clause_relation": root.dep_,
        "governor_frame_key": f"{root.head.i}:{root.head.lemma_.casefold()}" if root.head != root else "",
        "source_locator": f"sentence:{sentence_ordinal}:token:{root.i}",
        "sentence_sha256": hashlib.sha256(sent.text.encode("utf-8")).hexdigest(),
        "parse_status": "parsed_candidate" if subject is not None else "partially_resolved",
        "epistemic_status": "asserted_in_source",
        "uncertainty": 0.3,
        "conditions_preserved": True,
        "source_text_persisted": False,
    }


def _signature(frame, token_by_index):
    root = token_by_index.get(int(frame["source_locator"].rsplit(":", 1)[-1]))
    if root is None:
        return ""
    # Lexical lemmas are intentionally excluded: template captures grammatical
    # roles, not a verb-to-relation dictionary.
    nodes = [(root.dep_, root.pos_)]
    nodes.extend(sorted((child.dep_, child.pos_) for child in root.children if child.dep_ not in {"punct", "det"}))
    return "|".join(f"{dep}:{pos}" for dep, pos in nodes)


def parse_document(text: str, domain: str = "unknown", source_id: str = "", requested_language: str = "") -> dict[str, Any]:
    language = detect_language(text, requested_language)
    try:
        nlp, model_name = _load_pipeline(language)
    except (ImportError, OSError) as exc:
        return {"status": "fallback", "language": language, "model": None, "model_error": str(exc), "sentences": [], "clauses": [], "math_expressions": _math_spans(text), "limitations": ["spaCy and its selected language pipeline are required for dependency parsing; caller may use the finite V0.15 parser as an explicit fallback."]}
    # Keep CPU and memory use bounded for web pages and book sections.
    bounded = text[:1_000_000]
    # HTML extractors preserve heading boundaries as Markdown-like lines. spaCy
    # may otherwise attach a heading to the next sentence and misassign its noun
    # as the subject of that sentence. Mark heading boundaries for sentence split.
    bounded = re.sub(r"(?m)^\s{0,3}#{1,6}\s+.*?$", lambda m: "." + " " * (len(m.group(0)) - 1), bounded)
    doc = nlp(bounded)
    sentences = []
    frames = []
    structures = []
    roots_by_sentence: dict[int, list[Any]] = {}
    chunks_by_sentence: dict[int, list[dict[str, Any]]] = {}
    sentence_bounds = [(sent.start, sent.end) for sent in doc.sents]
    sentence_starts = [start for start, _ in sentence_bounds]
    for root in _clause_roots(doc):
        index = bisect_right(sentence_starts, root.i) - 1
        if index >= 0 and root.i < sentence_bounds[index][1]:
            roots_by_sentence.setdefault(index, []).append(root)
    for chunk in doc.noun_chunks:
        index = bisect_right(sentence_starts, chunk.start) - 1
        if index >= 0 and chunk.start < sentence_bounds[index][1]:
            chunks_by_sentence.setdefault(index, []).append({"text": chunk.text, "root_lemma": chunk.root.lemma_, "start": chunk.start, "end": chunk.end, "root_i": chunk.root.i})
    for ordinal, sent in enumerate(doc.sents, 1):
        token_rows = [{"i": t.i, "text": t.text, "lemma": t.lemma_, "pos": t.pos_, "tag": t.tag_, "dep": t.dep_, "head_i": t.head.i, "shape": t.shape_, "is_stop": t.is_stop, "start": t.idx, "end": t.idx + len(t.text)} for t in sent]
        sentence_roots = roots_by_sentence.get(ordinal - 1, [])
        sentence_frames = [_clause_frame(root, domain, source_id, ordinal) for root in sentence_roots]
        sentences.append({"ordinal": ordinal, "start": sent.start_char, "end": sent.end_char, "sha256": hashlib.sha256(sent.text.encode("utf-8")).hexdigest(), "token_count": len(token_rows), "token_rows": token_rows, "noun_chunks": chunks_by_sentence.get(ordinal - 1, []), "frame_ids": [x["frame_id"] for x in sentence_frames]})
        frames.extend(sentence_frames)
    all_tokens = {t.i: t for t in doc}
    for frame in frames:
        frame["structure_signature"] = _signature(frame, all_tokens)
        structures.append({"language": language, "domain": domain, "signature": frame["structure_signature"], "frame_id": frame["frame_id"], "source_id": source_id, "sentence_sha256": frame["sentence_sha256"], "source_locator": frame["source_locator"], "lexical_content_excluded": True})
    return {
        "status": "parsed" if frames or not bounded.strip() else "partial",
        "language": language,
        "model": model_name,
        "model_version": nlp.meta.get("version", "unknown"),
        "parser_components": list(nlp.pipe_names),
        "text_characters_processed": len(bounded),
        "text_truncated": len(text) > len(bounded),
        "sentences": sentences,
        "clauses": frames,
        "structures": structures,
        "math_expressions": _math_spans(bounded),
        "limitations": ["Statistical dependency parses are candidates and may be wrong, especially on technical prose outside model training domains.", "A parse structure is not a verified semantic relation.", "Text beyond one million characters is not parsed in this call."],
    }


def _math_spans(text: str) -> list[dict[str, Any]]:
    pattern = re.compile(r"(?:\\\[.*?\\\]|\\\(.*?\\\)|\$\$.*?\$\$|\$[^$\r\n]{1,300}\$|<math\b.*?</math>|(?<!\w)[A-Za-z][A-Za-z0-9_{}^]*\s*=\s*[^\r\n.;]{1,180})", re.S | re.I)
    found = []
    for match in pattern.finditer(text):
        value = match.group(0).strip()
        found.append({"text": value[:500], "start": match.start(), "end": match.end(), "sha256": hashlib.sha256(value.encode("utf-8")).hexdigest(), "representation": "mathml" if value.casefold().startswith("<math") else "latex" if "\\" in value or "$" in value else "plain_equation"})
        if len(found) >= 500:
            break
    return found


def abstract_structure(frame: dict[str, Any]) -> str:
    return str(frame.get("structure_signature", ""))
