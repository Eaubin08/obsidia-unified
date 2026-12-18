"""Bounded deterministic extraction for Track 1 NER families.

Supported requests:

- email address extraction;
- URL extraction;
- person extraction;
- organization/company extraction;
- date extraction;
- typed named-entity extraction.

The solver operates only on the source text embedded in the request. It does
not use task IDs, expected benchmark answers, network calls or model output.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


_EMAIL_RE = re.compile(
    r"(?<![\w.+-])"
    r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}"
    r"(?![\w.-])",
    re.I,
)

_URL_RE = re.compile(
    r"https?://[^\s'\"<>]+",
    re.I,
)

_MONTHS = (
    "January|February|March|April|May|June|"
    "July|August|September|October|November|December"
)

_DATE_RE = re.compile(
    rf"\b(?:{_MONTHS})\s+"
    r"\d{1,2}(?:st|nd|rd|th)?"
    r"(?:,\s*|\s+)\d{4}\b",
    re.I,
)

_EXTRACTION_TRIGGER_RE = re.compile(
    r"\b(?:extract|find|identify|list|what\s+is)\b",
    re.I,
)

_NAMED_ENTITY_REQUEST_RE = re.compile(
    r"\bnamed\s+entit(?:y|ies)\b",
    re.I,
)

_ORGANIZATION_REQUEST_RE = re.compile(
    r"\b(?:organization|organisation|company)\s+name\b",
    re.I,
)

_PERSON_REQUEST_RE = re.compile(
    r"\b(?:person(?:'s)?|people|individual)\s+name\b",
    re.I,
)

_DATE_REQUEST_RE = re.compile(
    r"\bdate\b",
    re.I,
)

_ORG_SUFFIX_RE = re.compile(
    r"\b(?:"
    r"Inc\.?|Corp\.?|Corporation|Company|Co\.?|Ltd\.?|Limited|"
    r"LLC|PLC|Group|Foundation|Institute|University|Association|"
    r"Bank|Labs?|Systems?|Technologies|Holdings"
    r")\b",
    re.I,
)

_CORPORATE_VERBS = (
    "acquired",
    "bought",
    "founded",
    "launched",
    "released",
    "announced",
    "opened",
    "hired",
    "developed",
    "published",
    "created",
)

_ROLE_WORDS = {
    "ceo",
    "cto",
    "cfo",
    "president",
    "director",
    "doctor",
    "professor",
    "founder",
    "chairman",
    "chairwoman",
}

_LOCATION_PREPOSITIONS = (
    "in",
    "at",
    "near",
    "inside",
    "outside",
    "from",
)

_KNOWN_ORGANIZATIONS = {
    "adobe",
    "airbus",
    "alphabet",
    "amazon",
    "amd",
    "apple",
    "google",
    "ibm",
    "intel",
    "meta",
    "microsoft",
    "nvidia",
    "openai",
    "oracle",
    "samsung",
    "sony",
    "tesla",
    "toyota",
    "youtube",
}

_KNOWN_LOCATIONS = {
    "amsterdam",
    "berlin",
    "brussels",
    "cupertino",
    "london",
    "madrid",
    "nairobi",
    "new york",
    "paris",
    "rome",
    "san francisco",
    "seattle",
    "tokyo",
    "vatican city",
    "washington",
}


@dataclass(frozen=True)
class EntityRecord:
    name: str
    kind: str
    start: int


def _clean_terminal_punctuation(value: str) -> str:
    return value.rstrip(".,;:!?)]}")


def _normalize_space(value: str) -> str:
    return re.sub(
        r"\s+",
        " ",
        value.strip(),
    )


def _extract_payload(raw: str) -> str | None:
    """Extract only the source material placed after the request separator.

    Anchoring the quoted payload after ":" prevents possessive apostrophes
    such as ``person's`` from being mistaken for quotation delimiters.
    """
    quoted = re.search(
        r":\s*"
        r"(?P<quote>['\"])"
        r"(?P<value>.*)"
        r"(?P=quote)"
        r"\s*[?.!]*\s*$",
        raw,
        re.S,
    )

    if quoted:
        value = quoted.group("value").strip()
        return value or None

    unquoted = re.search(
        r":\s*"
        r"(?P<value>.+?)"
        r"\s*[?.!]*\s*$",
        raw,
        re.S,
    )

    if unquoted:
        value = unquoted.group("value").strip()
        return value or None

    return None



def _extract_urls(value: str) -> list[str]:
    return [
        _clean_terminal_punctuation(item)
        for item in _URL_RE.findall(value)
    ]


def _capitalized_spans(value: str) -> list[tuple[str, int, int]]:
    pattern = re.compile(
        r"\b[A-Z][A-Za-z0-9&'.-]*"
        r"(?:\s+(?:of\s+)?[A-Z][A-Za-z0-9&'.-]*){0,4}\b"
    )

    return [
        (
            _normalize_space(match.group(0)),
            match.start(),
            match.end(),
        )
        for match in pattern.finditer(value)
    ]


def _add_record(
    records: list[EntityRecord],
    name: str,
    kind: str,
    start: int,
) -> None:
    name = _normalize_space(name).strip(" ,.;:!?")

    if not name:
        return

    lowered = name.lower()

    for existing in records:
        if (
            existing.name.lower() == lowered
            and existing.kind == kind
        ):
            return

    records.append(
        EntityRecord(
            name=name,
            kind=kind,
            start=start,
        )
    )


def _person_records(payload: str) -> list[EntityRecord]:
    records: list[EntityRecord] = []

    appositive = re.compile(
        r"\b(?:CEO|CTO|CFO|president|director|doctor|professor|"
        r"founder|chairman|chairwoman)\s*,?\s+"
        r"(?P<name>"
        r"[A-Z][a-z]+(?:[-'][A-Z]?[a-z]+)?"
        r"(?:\s+[A-Z][a-z]+(?:[-'][A-Z]?[a-z]+)?){1,3}"
        r")\b",
        re.I,
    )

    for match in appositive.finditer(payload):
        _add_record(
            records,
            match.group("name"),
            "PERSON",
            match.start("name"),
        )

    by_person = re.compile(
        r"\bby\s+"
        r"(?P<name>"
        r"[A-Z][a-z]+(?:[-'][A-Z]?[a-z]+)?"
        r"(?:\s+[A-Z][a-z]+(?:[-'][A-Z]?[a-z]+)?){1,3}"
        r")\b"
    )

    for match in by_person.finditer(payload):
        _add_record(
            records,
            match.group("name"),
            "PERSON",
            match.start("name"),
        )

    for name, start, _ in _capitalized_spans(payload):
        parts = name.split()

        if not 2 <= len(parts) <= 4:
            continue

        if any(
            part.lower().rstrip(".") in _ROLE_WORDS
            for part in parts
        ):
            continue

        if _ORG_SUFFIX_RE.search(name):
            continue

        prefix = payload[
            max(0, start - 12):
            start
        ].lower()

        if re.search(
            r"\b(?:in|at|near|from)\s+$",
            prefix,
        ):
            continue

        _add_record(
            records,
            name,
            "PERSON",
            start,
        )

    return records


def _organization_records(payload: str) -> list[EntityRecord]:
    records: list[EntityRecord] = []

    for name, start, _ in _capitalized_spans(payload):
        lowered = name.lower()
        parts = name.split()

        if (
            lowered in _KNOWN_ORGANIZATIONS
            or _ORG_SUFFIX_RE.search(name)
        ):
            _add_record(
                records,
                name,
                "ORGANIZATION",
                start,
            )
            continue

        if len(parts) == 1:
            after = payload[start + len(name):]

            if re.match(
                rf"\s+(?:was\s+|is\s+|has\s+|will\s+)?"
                rf"(?:{'|'.join(_CORPORATE_VERBS)})\b",
                after,
                re.I,
            ):
                _add_record(
                    records,
                    name,
                    "ORGANIZATION",
                    start,
                )

    object_pattern = re.compile(
        r"\b(?:acquired|bought|merged\s+with)\s+"
        r"(?P<name>[A-Z][A-Za-z0-9&'.-]*)\b",
        re.I,
    )

    for match in object_pattern.finditer(payload):
        _add_record(
            records,
            match.group("name"),
            "ORGANIZATION",
            match.start("name"),
        )

    return records


def _location_records(payload: str) -> list[EntityRecord]:
    records: list[EntityRecord] = []

    preposition_pattern = re.compile(
        rf"\b(?:{'|'.join(_LOCATION_PREPOSITIONS)})\s+"
        r"(?P<name>"
        r"[A-Z][A-Za-z'.-]*"
        r"(?:\s+[A-Z][A-Za-z'.-]*){0,3}"
        r")\b"
    )

    for match in preposition_pattern.finditer(payload):
        name = match.group("name")

        if name.lower() in _KNOWN_ORGANIZATIONS:
            continue

        _add_record(
            records,
            name,
            "LOCATION",
            match.start("name"),
        )

    for name, start, _ in _capitalized_spans(payload):
        if name.lower() in _KNOWN_LOCATIONS:
            _add_record(
                records,
                name,
                "LOCATION",
                start,
            )

    return records


def _date_records(payload: str) -> list[EntityRecord]:
    records: list[EntityRecord] = []

    for match in _DATE_RE.finditer(payload):
        _add_record(
            records,
            _normalize_space(match.group(0)),
            "DATE",
            match.start(),
        )

    return records


def extract_named_entities(
    payload: str,
) -> list[EntityRecord]:
    records: list[EntityRecord] = []

    for record in (
        _person_records(payload)
        + _organization_records(payload)
        + _location_records(payload)
        + _date_records(payload)
    ):
        _add_record(
            records,
            record.name,
            record.kind,
            record.start,
        )

    # Resolve overlaps conservatively.
    # Explicit organization and location evidence beats generic person spans.
    preferred: dict[str, EntityRecord] = {}

    priority = {
        "DATE": 4,
        "LOCATION": 3,
        "ORGANIZATION": 2,
        "PERSON": 1,
    }

    for record in records:
        key = record.name.lower()
        existing = preferred.get(key)

        if (
            existing is None
            or priority[record.kind] > priority[existing.kind]
        ):
            preferred[key] = record

    final = sorted(
        preferred.values(),
        key=lambda record: (
            record.start,
            -len(record.name),
        ),
    )

    return final


def _format_typed_entities(
    records: list[EntityRecord],
) -> str:
    return "; ".join(
        f"{record.name} - {record.kind}"
        for record in records
    )


def _solve_structural_ner_impl(raw: str) -> str | None:
    if not _EXTRACTION_TRIGGER_RE.search(raw):
        return None

    payload = _extract_payload(raw)

    if payload is None:
        return None

    low = raw.lower()

    if "email" in low:
        emails = _EMAIL_RE.findall(payload)

        if not emails:
            return "NONE"

        return ", ".join(
            dict.fromkeys(emails)
        )

    if "url" in low:
        urls = _extract_urls(payload)

        if not urls:
            return "NONE"

        return ", ".join(
            dict.fromkeys(urls)
        )

    records = extract_named_entities(payload)

    if _NAMED_ENTITY_REQUEST_RE.search(raw):
        visible = [
            record
            for record in records
            if record.kind in {
                "PERSON",
                "ORGANIZATION",
                "LOCATION",
            }
        ]

        # A generic "all named entities" request cannot safely close with
        # NONE when the payload contains capitalized but unclassifiable
        # tokens. Absence of recognized entities is not proof that no named
        # entities exist, so the deterministic solver must abstain.
        if not visible:
            return None

        return _format_typed_entities(visible)

    if _ORGANIZATION_REQUEST_RE.search(raw):
        organizations = [
            record.name
            for record in records
            if record.kind == "ORGANIZATION"
        ]

        if not organizations:
            return None

        return organizations[0]

    if _PERSON_REQUEST_RE.search(raw):
        people = [
            record.name
            for record in records
            if record.kind == "PERSON"
        ]

        if not people:
            return None

        return people[0]

    if _DATE_REQUEST_RE.search(raw):
        dates = [
            record.name
            for record in records
            if record.kind == "DATE"
        ]

        if not dates:
            return None

        return dates[0]

    return None


def _parse_typed_entities(
    value: str,
) -> set[tuple[str, str]]:
    result: set[tuple[str, str]] = set()

    patterns = (
        re.compile(
            r"(?P<name>[^;\n]+?)\s*[-:]\s*"
            r"(?P<kind>PERSON|ORGANIZATION|LOCATION|DATE)\b",
            re.I,
        ),
        re.compile(
            r"(?P<kind>PERSON|ORGANIZATION|LOCATION|DATE)\s*[-:]\s*"
            r"(?P<name>[^;\n]+)",
            re.I,
        ),
    )

    for pattern in patterns:
        for match in pattern.finditer(value):
            result.add(
                (
                    _normalize_space(
                        match.group("name")
                    ).lower(),
                    match.group("kind").upper(),
                )
            )

    return result


def ner_answers_equivalent(
    expected: str,
    candidate: str,
) -> bool:
    expected = expected.strip()
    candidate = candidate.strip()

    absence_values = {
        "",
        "none",
        "no email",
        "no emails",
        "no email address",
        "no email addresses",
        "no url",
        "no urls",
        "insufficient",
        "[]",
    }

    if expected.lower() == "none":
        return candidate.lower().strip(" .") in absence_values

    expected_emails = set(
        _EMAIL_RE.findall(expected)
    )

    if expected_emails:
        return set(
            _EMAIL_RE.findall(candidate)
        ) == expected_emails

    expected_urls = set(
        _extract_urls(expected)
    )

    if expected_urls:
        return set(
            _extract_urls(candidate)
        ) == expected_urls

    expected_typed = _parse_typed_entities(
        expected
    )

    if expected_typed:
        candidate_typed = _parse_typed_entities(
            candidate
        )

        return candidate_typed == expected_typed

    expected_normalized = _normalize_space(
        expected
    ).lower()

    candidate_normalized = _normalize_space(
        candidate
    ).lower()

    return bool(
        re.search(
            rf"\b{re.escape(expected_normalized)}\b",
            candidate_normalized,
            re.I,
        )
    )


# A generic named-entity request is open-ended. When the bounded structural
# recognisers find no entity, absence cannot be proved: unfamiliar proper
# nouns may still be persons, organisations, locations or dates.
#
# "NONE" remains authoritative only for typed, mechanically decidable
# requests such as email, URL or date extraction.
_GENERIC_NAMED_ENTITIES_REQUEST_RE = re.compile(
    r"\b(?:extract|find|identify|list)\b"
    r".{0,40}"
    r"\b(?:all\s+)?named\s+entities\b",
    re.I | re.S,
)

_TYPED_NER_REQUEST_RE = re.compile(
    r"\b(?:"
    r"email(?:\s+address)?(?:es)?"
    r"|urls?"
    r"|dates?"
    r"|person(?:'s)?(?:\s+name)?"
    r"|people"
    r"|persons?"
    r"|organizations?"
    r"|organisations?"
    r"|compan(?:y|ies)"
    r"|locations?"
    r")\b",
    re.I,
)


def solve_structural_ner(raw: str) -> str | None:
    """Return only deterministically supported NER closures.

    Unknown open-class named entities require a model or another verified
    organ; they must never be converted into a false local NONE closure.
    """
    answer = _solve_structural_ner_impl(raw)

    if answer is None:
        return None

    generic_named_entities = bool(
        _GENERIC_NAMED_ENTITIES_REQUEST_RE.search(raw)
    )

    explicitly_typed = bool(
        _TYPED_NER_REQUEST_RE.search(raw)
    )

    if (
        answer.strip().upper() == "NONE"
        and generic_named_entities
        and not explicitly_typed
    ):
        return None

    return answer
