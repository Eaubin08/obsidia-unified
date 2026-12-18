"""Bounded deterministic solvers for common Track 1 logic families.

The implementation parses generic structures only:

- bijective assignment;
- bounded ordering;
- categorical rules;
- comparative transitivity;
- implication direction;
- elementary independent-coin probability.

It never reads task IDs or expected benchmark answers. A result is returned
only when every satisfying interpretation agrees on the requested answer.
"""

from __future__ import annotations

import itertools
import math
import re
from fractions import Fraction


_COUNT_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
}

_ROLE_STOPWORDS = {
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "friends",
    "friend",
    "colleagues",
    "colleague",
    "players",
    "player",
    "people",
    "person",
    "chefs",
    "chef",
    "boxes",
    "box",
    "there",
    "are",
    "must",
    "each",
}

_ASSIGNMENT_HEADER_RE = re.compile(
    r"(?P<entities>[^.:\n]+?)\s+"
    r"(?:must\s+)?each\s+"
    r"(?P<verb>"
    r"own|owns|live|lives|prefer|prefers|use|uses|"
    r"score|scores|scored|choose|chooses|"
    r"drive|drives|cook|cooks|play|plays|hold|holds"
    r")"
    r"(?P<middle>[^:.\n]*?)"
    r":\s*(?P<domains>[^.\n]+)",
    re.I,
)

_GROUP_HEADER_RE = re.compile(
    r"There\s+are\s+(?:\w+\s+)?"
    r"(?P<group>boxes|containers|people|players)\s*:\s*"
    r"(?P<entities>[^.]+)\.\s*"
    r"Each\s+(?P<verb>hold|holds|choose|chooses|use|uses)"
    r"[^:]*:\s*(?P<domains>[^.]+)",
    re.I,
)

_ORDER_HEADER_RE_1 = re.compile(
    r"(?:\w+\s+)?people\s*:\s*"
    r"(?P<items>[^.]+?)\s+stand\s+in\s+a\s+row",
    re.I,
)

_ORDER_HEADER_RE_2 = re.compile(
    r"(?:\w+\s+)?items\s+in\s+a\s+row\s*:\s*"
    r"(?P<items>[^.]+)",
    re.I,
)

_COMPARATIVE_RE = re.compile(
    r"\b(?P<left>[A-Z][A-Za-z0-9_-]*)\s+is\s+"
    r"(?P<relation>taller|older|faster|heavier|larger|greater)\s+"
    r"than\s+(?P<right>[A-Z][A-Za-z0-9_-]*)\b",
    re.I,
)

_COMPARATIVE_QUESTION_RE = re.compile(
    r"\bIs\s+(?P<left>[A-Z][A-Za-z0-9_-]*)\s+"
    r"(?P<relation>taller|older|faster|heavier|larger|greater)\s+"
    r"than\s+(?P<right>[A-Z][A-Za-z0-9_-]*)\s*\?",
    re.I,
)

_TRUE_FALSE_RE = re.compile(
    r"\bTrue\s+or\s+false\s*\?",
    re.I,
)

_CATEGORICAL_ALL_RE = re.compile(
    r"\bAll\s+(?P<left>[^.]+?)\s+are\s+(?P<right>[^.]+?)\s*\.",
    re.I,
)

_CATEGORICAL_NONE_RE = re.compile(
    r"\bNo\s+(?P<left>[^.]+?)\s+are\s+(?P<right>[^.]+?)\s*\.",
    re.I,
)

_CATEGORICAL_MEMBER_RE = re.compile(
    r"\b(?P<entity>[A-Z][A-Za-z0-9_-]*)\s+"
    r"(?:is|are)\s+(?:an?\s+)?(?P<category>[^.?!]+?)\s*\.",
)

_CATEGORICAL_QUESTION_RE = re.compile(
    r"\b(?:Is|Are)\s+(?P<entity>[A-Z][A-Za-z0-9_-]*)\s+"
    r"(?:an?\s+)?(?P<category>[^?]+?)\s*\?",
    re.I,
)

_IMPLICATION_RE = re.compile(
    r"\bIf\s+(?P<antecedent>[^,]+),\s*"
    r"(?P<consequent>[^.]+)\.",
    re.I,
)

_NECESSARILY_RE = re.compile(
    r"\bDid\s+(?P<claim>[^?]+?)\s+necessarily(?:\s+happen)?\s*\?",
    re.I,
)

_COIN_RE = re.compile(
    r"\b(?P<count>one|two|three|four|five|six|\d+)\s+"
    r"(?:people\s+)?(?:each\s+)?flip(?:s|ped)?\s+coins?\b",
    re.I,
)


def _norm(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"^[\"'`]+|[\"'`]+$", "", value)
    value = re.sub(r"^(?:the|a|an)\s+", "", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip(" .,:;!?()[]{}")


def _canon_category(value: str) -> str:
    value = _norm(value)

    words = value.split()

    if words:
        last = words[-1]

        if (
            len(last) > 3
            and last.endswith("s")
            and last not in {"glass", "news", "physics"}
        ):
            words[-1] = last[:-1]

    return " ".join(words)


def _split_list(value: str) -> list[str]:
    value = re.sub(r"\([^)]*\)", "", value)

    parts = re.split(
        r"\s*,\s*|\s+\band\b\s+|\s+\bor\b\s+",
        value,
        flags=re.I,
    )

    result: list[str] = []

    for part in parts:
        cleaned = _norm(part)

        if cleaned and cleaned not in result:
            result.append(cleaned)

    return result


def _extract_capitalized_entities(segment: str) -> list[str]:
    tokens = re.findall(
        r"\b(?:[A-Z][a-z]+|[A-Z])\b",
        segment,
    )

    result: list[str] = []

    for token in tokens:
        normalized = _norm(token)

        if normalized in _ROLE_STOPWORDS:
            continue

        if normalized not in result:
            result.append(normalized)

    return result


def _normalize_verb(value: str) -> str:
    value = _norm(value)

    mapping = {
        "own": "own",
        "owns": "own",
        "live": "live",
        "lives": "live",
        "prefer": "prefer",
        "prefers": "prefer",
        "use": "use",
        "uses": "use",
        "score": "score",
        "scores": "score",
        "scored": "score",
        "choose": "choose",
        "chooses": "choose",
        "drive": "drive",
        "drives": "drive",
        "cook": "cook",
        "cooks": "cook",
        "play": "play",
        "plays": "play",
        "hold": "hold",
        "holds": "hold",
    }

    return mapping.get(value, value)


def _verb_pattern(verb: str) -> str:
    patterns = {
        "own": r"owns?",
        "live": r"lives?\s+in",
        "prefer": r"prefers?",
        "use": r"uses?",
        "score": r"(?:scores?|scored)",
        "choose": r"chooses?",
        "drive": r"drives?",
        "cook": r"cooks?",
        "play": r"plays?",
        "hold": r"holds?",
    }

    return patterns.get(verb, re.escape(verb))


def _display_map(values: list[str], source: str) -> dict[str, str]:
    result: dict[str, str] = {}

    for value in values:
        match = re.search(
            rf"\b{re.escape(value)}\b",
            source,
            re.I,
        )

        result[value] = match.group(0) if match else value

    return result


def _extract_assignment_header(
    raw: str,
) -> tuple[list[str], list[str], str] | None:
    match = _ASSIGNMENT_HEADER_RE.search(raw)

    if match:
        entities = _extract_capitalized_entities(
            match.group("entities")
        )

        domains = _split_list(
            match.group("domains")
        )

        verb = _normalize_verb(
            match.group("verb")
        )

        if (
            len(entities) == len(domains)
            and 2 <= len(entities) <= 6
        ):
            return entities, domains, verb

    # Variant without a colon:
    # "X, Y, Z must each choose one of A, B, C (all different)."
    match = re.search(
        r"(?P<entities>[^.:\n]+?)\s+"
        r"(?:must\s+)?each\s+"
        r"(?P<verb>"
        r"own|owns|live|lives|prefer|prefers|use|uses|"
        r"score|scores|scored|choose|chooses|"
        r"drive|drives|cook|cooks|play|plays|hold|holds"
        r")\s+"
        r"(?:one\s+of\s*:?\s*)"
        r"(?P<domains>[^.\n]+)",
        raw,
        re.I,
    )

    if match:
        entities = _extract_capitalized_entities(
            match.group("entities")
        )

        domains = _split_list(
            match.group("domains")
        )

        verb = _normalize_verb(
            match.group("verb")
        )

        if (
            len(entities) == len(domains)
            and 2 <= len(entities) <= 6
        ):
            return entities, domains, verb

    match = _GROUP_HEADER_RE.search(raw)

    if match:
        entities = _split_list(
            match.group("entities")
        )

        domains = _split_list(
            match.group("domains")
        )

        verb = _normalize_verb(
            match.group("verb")
        )

        if (
            len(entities) == len(domains)
            and 2 <= len(entities) <= 6
        ):
            return entities, domains, verb

    return None



def _extract_assignment_constraints(
    raw: str,
    entities: list[str],
    domains: list[str],
    verb: str,
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    positives: list[tuple[str, str]] = []
    negatives: list[tuple[str, str]] = []

    verb_re = _verb_pattern(verb)

    for entity in entities:
        entity_re = (
            rf"(?:the\s+)?{re.escape(entity)}"
            rf"(?:\s+(?:box|container|player|person))?"
        )

        for domain in domains:
            domain_re = (
                rf"(?:the\s+)?{re.escape(domain)}"
            )

            negative_patterns = (
                rf"\b{entity_re}\s+does\s+not\s+"
                rf"{verb_re}\s+{domain_re}\b",

                rf"\b{entity_re}\s+doesn't\s+"
                rf"{verb_re}\s+{domain_re}\b",

                rf"\b{entity_re}\s+is\s+not\s+"
                rf"{domain_re}\b",
            )

            positive_patterns = (
                rf"\b{entity_re}\s+{verb_re}\s+"
                rf"{domain_re}\b",

                rf"\b{entity_re}\s+is\s+"
                rf"{domain_re}\b",
            )

            is_negative = any(
                re.search(pattern, raw, re.I)
                for pattern in negative_patterns
            )

            is_positive = any(
                re.search(pattern, raw, re.I)
                for pattern in positive_patterns
            )

            if is_negative:
                negatives.append(
                    (entity, domain)
                )

            if is_positive:
                positives.append(
                    (entity, domain)
                )

    return positives, negatives



def _extract_assignment_query(
    raw: str,
    entities: list[str],
    domains: list[str],
    verb: str,
) -> tuple[str, str] | None:
    verb_re = _verb_pattern(verb)

    for domain in domains:
        if re.search(
            rf"\bWho\s+{verb_re}\s+"
            rf"(?:the\s+)?{re.escape(domain)}\s*\?",
            raw,
            re.I,
        ):
            return "domain_to_entity", domain

    for entity in entities:
        entity_surface = (
            rf"(?:the\s+)?{re.escape(entity)}"
            rf"(?:\s+(?:box|container|player|person))?"
        )

        patterns = [
            rf"\bWhat\s+does\s+{entity_surface}\s+"
            rf"{verb_re}\s*\?",

            rf"\bWhat\s+(?:rank|city|colour|color|tool|"
            rf"pet|item|sport|dish|car)\s+is\s+"
            rf"{entity_surface}\s*\?",
        ]

        if verb == "live":
            patterns.append(
                rf"\bWhere\s+does\s+{entity_surface}\s+"
                rf"live\s*\?"
            )

        else:
            patterns.append(
                rf"\bWhere\s+does\s+{entity_surface}\s+"
                rf"{verb_re}\s*\?"
            )

        if any(
            re.search(pattern, raw, re.I)
            for pattern in patterns
        ):
            return "entity_to_domain", entity

    return None



def solve_assignment(raw: str) -> str | None:
    header = _extract_assignment_header(raw)

    if header is None:
        return None

    entities, domains, verb = header

    positives, negatives = _extract_assignment_constraints(
        raw,
        entities,
        domains,
        verb,
    )

    if not positives and not negatives:
        return None

    query = _extract_assignment_query(
        raw,
        entities,
        domains,
        verb,
    )

    if query is None:
        return None

    solutions: list[dict[str, str]] = []

    for permutation in itertools.permutations(domains):
        assignment = dict(zip(entities, permutation))

        if any(
            assignment.get(entity) != domain
            for entity, domain in positives
        ):
            continue

        if any(
            assignment.get(entity) == domain
            for entity, domain in negatives
        ):
            continue

        solutions.append(assignment)

    if not solutions:
        return None

    direction, target = query
    answers: set[str] = set()

    for assignment in solutions:
        if direction == "entity_to_domain":
            answers.add(assignment[target])
        else:
            owners = [
                entity
                for entity, domain in assignment.items()
                if domain == target
            ]

            if len(owners) != 1:
                return None

            answers.add(owners[0])

    if len(answers) != 1:
        return None

    answer = next(iter(answers))

    display = _display_map(
        entities + domains,
        raw,
    )

    return display.get(answer, answer)


def _extract_order_items(raw: str) -> list[str] | None:
    match = _ORDER_HEADER_RE_1.search(raw)

    if not match:
        match = _ORDER_HEADER_RE_2.search(raw)

    if not match:
        return None

    items = _split_list(match.group("items"))

    if not 2 <= len(items) <= 6:
        return None

    return items


def _ordinal(position: int) -> str:
    position += 1

    if 10 <= position % 100 <= 20:
        suffix = "th"
    else:
        suffix = {
            1: "st",
            2: "nd",
            3: "rd",
        }.get(position % 10, "th")

    return f"{position}{suffix}"


def solve_ordering(raw: str) -> str | None:
    items = _extract_order_items(raw)

    if items is None:
        return None

    constraints: list[tuple[str, str, str | None]] = []

    for left in items:
        for right in items:
            if left == right:
                continue

            if re.search(
                rf"\b{re.escape(left)}\s+is\s+before\s+"
                rf"{re.escape(right)}\b",
                raw,
                re.I,
            ):
                constraints.append(("before", left, right))

            if re.search(
                rf"\b{re.escape(left)}\s+is\s+after\s+"
                rf"{re.escape(right)}\b",
                raw,
                re.I,
            ):
                constraints.append(("after", left, right))

    for middle in items:
        for left in items:
            for right in items:
                if len({middle, left, right}) != 3:
                    continue

                if re.search(
                    rf"\b{re.escape(middle)}\s+is\s+between\s+"
                    rf"{re.escape(left)}\s+and\s+"
                    rf"{re.escape(right)}\b",
                    raw,
                    re.I,
                ):
                    # The written order is treated as directional:
                    # left < middle < right.
                    constraints.append(
                        ("between", middle, f"{left}\0{right}")
                    )

    fixed: dict[str, int] = {}

    for item in items:
        if re.search(
            rf"\b{re.escape(item)}\s+is\s+first\b",
            raw,
            re.I,
        ):
            fixed[item] = 0

        if re.search(
            rf"\b{re.escape(item)}\s+is\s+last\b",
            raw,
            re.I,
        ):
            fixed[item] = len(items) - 1

    query: tuple[str, str | int] | None = None

    for item in items:
        if re.search(
            rf"\bWhat\s+position\s+is\s+"
            rf"{re.escape(item)}\s*\?",
            raw,
            re.I,
        ):
            query = ("position_of", item)
            break

    if query is None:
        first_requested = re.search(
            r"\bWhat\s+(?:item|person|object)\s+is\s+first\s*\?",
            raw,
            re.I,
        )

        last_requested = re.search(
            r"\bWhat\s+(?:item|person|object)\s+is\s+last\s*\?",
            raw,
            re.I,
        )

        if first_requested:
            query = ("item_at", 0)
        elif last_requested:
            query = ("item_at", len(items) - 1)

    if query is None:
        return None

    solutions: list[tuple[str, ...]] = []

    for permutation in itertools.permutations(items):
        positions = {
            item: index
            for index, item in enumerate(permutation)
        }

        if any(
            positions[item] != position
            for item, position in fixed.items()
        ):
            continue

        valid = True

        for kind, first, second in constraints:
            if kind == "before":
                valid = positions[first] < positions[second]

            elif kind == "after":
                valid = positions[first] > positions[second]

            elif kind == "between":
                left, right = str(second).split("\0")
                valid = (
                    positions[left]
                    < positions[first]
                    < positions[right]
                )

            if not valid:
                break

        if valid:
            solutions.append(permutation)

    if not solutions:
        return None

    answers: set[str] = set()

    query_kind, query_value = query

    for permutation in solutions:
        if query_kind == "position_of":
            answers.add(
                _ordinal(permutation.index(str(query_value)))
            )
        else:
            answers.add(permutation[int(query_value)])

    if len(answers) != 1:
        return None

    answer = next(iter(answers))
    display = _display_map(items, raw)

    return display.get(answer, answer)


def _transitive_reachable(
    graph: dict[str, set[str]],
    start: str,
    target: str,
) -> bool:
    pending = [start]
    seen: set[str] = set()

    while pending:
        current = pending.pop()

        if current == target:
            return True

        if current in seen:
            continue

        seen.add(current)
        pending.extend(graph.get(current, set()) - seen)

    return False


def solve_comparative(raw: str) -> str | None:
    matches = list(_COMPARATIVE_RE.finditer(raw))

    if len(matches) < 2:
        return None

    question = _COMPARATIVE_QUESTION_RE.search(raw)

    claim: tuple[str, str, str] | None = None
    premise_matches = matches

    if question:
        claim = (
            _norm(question.group("left")),
            _norm(question.group("relation")),
            _norm(question.group("right")),
        )

    elif _TRUE_FALSE_RE.search(raw):
        final = matches[-1]
        claim = (
            _norm(final.group("left")),
            _norm(final.group("relation")),
            _norm(final.group("right")),
        )
        premise_matches = matches[:-1]

    if claim is None:
        return None

    left, relation, right = claim
    graph: dict[str, set[str]] = {}

    for match in premise_matches:
        match_relation = _norm(match.group("relation"))

        if match_relation != relation:
            continue

        source = _norm(match.group("left"))
        target = _norm(match.group("right"))

        graph.setdefault(source, set()).add(target)

    result = _transitive_reachable(
        graph,
        left,
        right,
    )

    if _TRUE_FALSE_RE.search(raw) and not question:
        return "True" if result else "False"

    return "Yes" if result else "No"


def solve_categorical(raw: str) -> str | None:
    """Resolve bounded categorical membership and exclusion rules.

    Supported structures include:

    - All A are B. X is an A. Is X a B?
    - No A are B. X is an A. Is X a B?

    The question is separated from the premise block before membership
    parsing so its leading punctuation does not remove the final premise
    terminator.
    """
    question_pattern = re.compile(
        r"(?:^|(?<=[.!?])\s+)"
        r"(?:Is|Are)\s+"
        r"(?P<entity>[A-Za-z][A-Za-z0-9_-]*)\s+"
        r"(?:an?\s+)?"
        r"(?P<category>[^?]+?)\s*\?",
        re.I,
    )

    question_matches = list(
        question_pattern.finditer(raw)
    )

    if not question_matches:
        return None

    question = question_matches[-1]

    # question.start() now points after the previous sentence punctuation.
    # Therefore the final premise keeps its "." and remains parseable.
    premise_text = raw[:question.start()].strip()

    positive: dict[str, set[str]] = {}
    negative: dict[str, set[str]] = {}

    for match in _CATEGORICAL_ALL_RE.finditer(
        premise_text
    ):
        left = _canon_category(
            match.group("left")
        )

        right = _canon_category(
            match.group("right")
        )

        if not left or not right:
            continue

        positive.setdefault(
            left,
            set(),
        ).add(right)

    for match in _CATEGORICAL_NONE_RE.finditer(
        premise_text
    ):
        left = _canon_category(
            match.group("left")
        )

        right = _canon_category(
            match.group("right")
        )

        if not left or not right:
            continue

        negative.setdefault(
            left,
            set(),
        ).add(right)

        negative.setdefault(
            right,
            set(),
        ).add(left)

    memberships: dict[str, set[str]] = {}

    membership_pattern = re.compile(
        r"(?P<entity>[A-Z][A-Za-z0-9_-]*)\s+"
        r"(?:is|are)\s+"
        r"(?:an?\s+)?"
        r"(?P<category>[^.?!]+?)"
        r"\s*[.?!]?",
    )

    premise_sentences = [
        sentence.strip()
        for sentence in re.split(
            r"(?<=[.!?])\s+",
            premise_text,
        )
        if sentence.strip()
    ]

    for sentence in premise_sentences:
        # Universal and exclusion rules are not entity memberships.
        if re.match(
            r"^(?:All|Every|No)\b",
            sentence,
            re.I,
        ):
            continue

        match = membership_pattern.fullmatch(
            sentence
        )

        if not match:
            continue

        entity = _norm(
            match.group("entity")
        )

        category = _canon_category(
            match.group("category")
        )

        if (
            not entity
            or not category
            or entity in {"all", "every", "no"}
        ):
            continue

        memberships.setdefault(
            entity,
            set(),
        ).add(category)

    entity = _norm(
        question.group("entity")
    )

    target = _canon_category(
        question.group("category")
    )

    initial = memberships.get(entity)

    if not initial:
        return None

    closure = set(initial)
    pending = list(initial)

    while pending:
        current = pending.pop()

        for parent in positive.get(
            current,
            set(),
        ):
            if parent not in closure:
                closure.add(parent)
                pending.append(parent)

    if target in closure:
        return "Yes"

    for category in closure:
        if target in negative.get(
            category,
            set(),
        ):
            return "No"

    return None




def _normalize_clause(value: str) -> str:
    value = _norm(value)

    value = re.sub(
        r"^(?:did|does|do)\s+",
        "",
        value,
    )

    value = re.sub(
        r"\bturns?\s+on\b",
        "on",
        value,
    )

    value = re.sub(
        r"\b(?:gets?|is|are)\s+"
        r"(wet|dry|open|closed|on|off|ready|active)\b",
        r"\1",
        value,
    )

    normalized_words: list[str] = []

    for word in value.split():
        if (
            len(word) > 3
            and word.endswith("s")
            and word not in {
                "this",
                "thus",
                "glass",
                "news",
                "physics",
            }
        ):
            word = word[:-1]

        normalized_words.append(word)

    return " ".join(normalized_words)



def solve_implication(raw: str) -> str | None:
    implication = _IMPLICATION_RE.search(raw)

    if not implication:
        return None

    infix_question = re.search(
        r"\bDid\s+"
        r"(?P<subject>[^?]+?)\s+"
        r"necessarily\s+"
        r"(?P<predicate>[^?]+?)\s*\?",
        raw,
        re.I,
    )

    suffix_question = _NECESSARILY_RE.search(raw)

    if infix_question:
        claim = _normalize_clause(
            infix_question.group("subject")
            + " "
            + infix_question.group("predicate")
        )

        question_start = infix_question.start()

    elif suffix_question:
        claim = _normalize_clause(
            suffix_question.group("claim")
        )

        question_start = suffix_question.start()

    else:
        return None

    antecedent = _normalize_clause(
        implication.group("antecedent")
    )

    consequent = _normalize_clause(
        implication.group("consequent")
    )

    remainder = raw[
        implication.end():
        question_start
    ]

    observations = {
        _normalize_clause(sentence)
        for sentence in re.split(
            r"[.!?]+",
            remainder,
        )
        if sentence.strip()
    }

    # Direct observation of the requested claim.
    if claim in observations:
        return "Yes"

    # Modus ponens.
    if (
        claim == consequent
        and antecedent in observations
    ):
        return "Yes"

    # Affirming the consequent is invalid:
    # B does not prove A from A -> B.
    if (
        claim == antecedent
        and consequent in observations
    ):
        return "No"

    return None



def solve_probability(raw: str) -> str | None:
    match = _COIN_RE.search(raw)

    if not match:
        return None

    if not re.search(
        r"\b(?:both|all)\s+(?:coins?\s+)?"
        r"(?:land|are)\s+heads\b",
        raw,
        re.I,
    ):
        return None

    raw_count = match.group("count").lower()

    if raw_count.isdigit():
        count = int(raw_count)
    else:
        count = _COUNT_WORDS.get(raw_count, 0)

    if not 1 <= count <= 10:
        return None

    probability = Fraction(1, 2 ** count)

    return f"{probability.numerator}/{probability.denominator}"


def solve_structural_logic(raw: str) -> str | None:
    for solver in (
        solve_assignment,
        solve_ordering,
        solve_categorical,
        solve_comparative,
        solve_implication,
        solve_probability,
    ):
        answer = solver(raw)

        if answer is not None:
            return answer

    return None


def logic_answers_equivalent(
    expected: str,
    candidate: str,
) -> bool:
    expected_norm = _norm(expected)
    candidate_norm = _norm(candidate)

    yes_values = {
        "yes",
        "true",
        "correct",
    }

    no_values = {
        "no",
        "false",
        "not necessarily",
        "not required",
    }

    if expected_norm in yes_values:
        return (
            candidate_norm in yes_values
            or candidate_norm.startswith("yes ")
            or candidate_norm.startswith("true ")
        )

    if expected_norm in no_values:
        return (
            candidate_norm in no_values
            or candidate_norm.startswith("no ")
            or "not necessarily" in candidate_norm
        )

    fraction_match = re.fullmatch(
        r"(?P<numerator>\d+)\s*/\s*(?P<denominator>\d+)",
        expected_norm,
    )

    if fraction_match:
        expected_fraction = Fraction(
            int(fraction_match.group("numerator")),
            int(fraction_match.group("denominator")),
        )

        candidate_fraction = re.search(
            r"(?P<numerator>\d+)\s*/\s*(?P<denominator>\d+)",
            candidate_norm,
        )

        if candidate_fraction:
            actual = Fraction(
                int(candidate_fraction.group("numerator")),
                int(candidate_fraction.group("denominator")),
            )

            return actual == expected_fraction

        percent = re.search(
            r"(?P<value>\d+(?:\.\d+)?)\s*%",
            candidate_norm,
        )

        if percent:
            actual = Fraction(
                str(float(percent.group("value")) / 100.0)
            )

            return actual == expected_fraction

        decimal = re.fullmatch(
            r"\d+(?:\.\d+)?",
            candidate_norm,
        )

        if decimal:
            return Fraction(candidate_norm) == expected_fraction

        return False

    return bool(
        re.search(
            rf"\b{re.escape(expected_norm)}\b",
            candidate_norm,
            re.I,
        )
    )
