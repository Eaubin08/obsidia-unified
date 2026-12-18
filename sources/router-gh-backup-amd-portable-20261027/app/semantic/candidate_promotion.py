"""Bounded promotion pipeline for model-produced Track 1 candidates.

A candidate is never confused with a final answer. The pipeline performs:

candidate
→ output-contract validation
→ one mechanical repair attempt
→ revalidation
→ family-specific semantic verification when locally decidable
→ ValidationReceipt

No task IDs, benchmark answers, remote calls, persistence or unbounded loops.
"""

from __future__ import annotations

import ast
import json
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

from app.router.local_solvers import solve_math
from app.semantic.remote_repair import repair_remote_output
from app.semantic.remote_validation import validate_remote_output
from benchmarks.output_constraints import parse_output_constraints
from app.semantic.structural_logic import logic_answers_equivalent, solve_structural_logic
from app.semantic.structural_ner import ner_answers_equivalent, solve_structural_ner
from app.semantic.code_contract import validate_code_candidate
from app.semantic.code_contract import infer_code_contract


SemanticStatus = Literal["VERIFIED", "REJECTED", "UNVERIFIED"]


_EMAIL_RE = re.compile(
    r"(?<![\w.+-])[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}(?![\w.-])",
    re.I,
)

_URL_RE = re.compile(
    r"https?://[^\s'\"<>]+",
    re.I,
)

_NUMBER_RE = re.compile(
    r"(?<![\w.])-?\d[\d,]*(?:\.\d+)?(?![\w.])"
)

_SENTIMENT_SIGNAL_RE = re.compile(
    r"\b(?:sentiment|positive|negative|neutral|mixed|classify\s+as)\b",
    re.I,
)

_LOGIC_SIGNAL_RE = re.compile(
    r"\b(?:"
    r"each\s+(?:has|have|live|prefer|choose|own)|"
    r"all\s+different|different\s+(?:city|colour|color|rank|item)|"
    r"before|after|between|last|first|"
    r"taller|older|warm-blooded|necessarily|true\s+or\s+false"
    r")\b",
    re.I,
)

_FACTUAL_SIGNAL_RE = re.compile(
    r"\b(?:capital|country|continent|currency|largest\s+country|"
    r"population|invented|discovered|founded)\b",
    re.I,
)

_SUMMARY_SIGNAL_RE = re.compile(
    r"\b(?:summari[sz](?:e|ed|ing|ation)?|summary)\b",
    re.I,
)


@dataclass(frozen=True)
class CandidateValidationReceipt:
    family: str
    raw_candidate: str
    candidate: str
    format_valid: bool
    semantic_status: SemanticStatus
    reasons: tuple[str, ...] = ()
    repair_applied: bool = False
    repair_operations: tuple[str, ...] = ()
    evidence: dict[str, Any] = field(default_factory=dict)

    @property
    def semantic_verified(self) -> bool:
        return self.semantic_status == "VERIFIED"

    @property
    def semantic_rejected(self) -> bool:
        return self.semantic_status == "REJECTED"

    @property
    def promotable_strict(self) -> bool:
        return self.format_valid and self.semantic_status == "VERIFIED"

    @property
    def promotable_bounded(self) -> bool:
        return self.format_valid and self.semantic_status != "REJECTED"

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["semantic_verified"] = self.semantic_verified
        result["semantic_rejected"] = self.semantic_rejected
        result["promotable_strict"] = self.promotable_strict
        result["promotable_bounded"] = self.promotable_bounded
        return result


def _normalize_numeric_token(token: str) -> str:
    return token.replace(",", "").strip()


def _extract_numeric(text: str) -> str | None:
    matches = _NUMBER_RE.findall(text or "")
    if not matches:
        return None
    return _normalize_numeric_token(matches[-1])


def _numeric_equal(left: str, right: str) -> bool:
    try:
        return float(left) == float(right)
    except (TypeError, ValueError):
        return False


def _strip_terminal_punctuation(value: str) -> str:
    return value.rstrip(".,;:!?)]}")


def _extract_urls(text: str) -> list[str]:
    return [
        _strip_terminal_punctuation(value)
        for value in _URL_RE.findall(text or "")
    ]


def _classify_family(
    prompt: str,
    answer_kind: str,
    allowed_labels: tuple[str, ...] | None,
) -> str:
    low = prompt.lower()

    if answer_kind == "code_file":
        return "code"

    if solve_math(prompt) is not None:
        return "math"

    if solve_structural_logic(prompt) is not None:
        return "logic"

    if solve_structural_ner(prompt) is not None:
        return "ner"

    if allowed_labels or _SENTIMENT_SIGNAL_RE.search(prompt):
        return "sentiment"

    if (
        "email" in low
        or "url" in low
        or re.search(
            r"\b(?:named\s+entities|organization\s+name|"
            r"organisation\s+name|company\s+name|"
            r"person(?:'s)?\s+name|extract\s+the\s+date)\b",
            prompt,
            re.I,
        )
        or (
            re.search(
                r"\bextract\b|\bfind\s+the\b",
                prompt,
                re.I,
            )
            and (
                _EMAIL_RE.search(prompt)
                or _URL_RE.search(prompt)
            )
        )
    ):
        return "ner"

    if (
        answer_kind == "structured_summary"
        or _SUMMARY_SIGNAL_RE.search(prompt)
    ):
        return "summary"

    if _LOGIC_SIGNAL_RE.search(prompt):
        return "logic"

    if _FACTUAL_SIGNAL_RE.search(prompt):
        return "factual"

    return "generic"






def _validate_code_semantics(
    candidate: str,
    prompt: str = "",
) -> tuple[
    SemanticStatus,
    list[str],
    dict[str, Any],
]:
    result = validate_code_candidate(
        prompt,
        candidate,
    )

    return (
        result.status,
        list(result.reasons),
        dict(result.evidence),
    )



def _validate_math_semantics(
    prompt: str,
    candidate: str,
) -> tuple[SemanticStatus, str, list[str], list[str], dict[str, Any]]:
    reasons: list[str] = []
    operations: list[str] = []
    evidence: dict[str, Any] = {}

    expected = solve_math(prompt)
    actual = _extract_numeric(candidate)

    evidence["expected_numeric"] = expected
    evidence["candidate_numeric"] = actual

    if expected is None:
        return "UNVERIFIED", candidate, reasons, operations, evidence

    if actual is None:
        reasons.append("numeric_candidate_missing")
        return "REJECTED", candidate, reasons, operations, evidence

    if not _numeric_equal(expected, actual):
        reasons.append("numeric_value_mismatch")
        return "REJECTED", candidate, reasons, operations, evidence

    normalized = expected

    if candidate.strip() != normalized:
        operations.append("normalize_numeric_output")

    return "VERIFIED", normalized, reasons, operations, evidence


def _validate_ner_semantics(
    prompt: str,
    candidate: str,
) -> tuple[SemanticStatus, str, list[str], list[str], dict[str, Any]]:
    reasons: list[str] = []
    operations: list[str] = []
    evidence: dict[str, Any] = {}

    expected = solve_structural_ner(prompt)

    evidence["expected_ner_answer"] = expected
    evidence["candidate_ner_answer"] = candidate

    if expected is None:
        return (
            "UNVERIFIED",
            candidate,
            reasons,
            operations,
            evidence,
        )

    if not ner_answers_equivalent(
        expected,
        candidate,
    ):
        reasons.append(
            "ner_answer_mismatch"
        )

        return (
            "REJECTED",
            candidate,
            reasons,
            operations,
            evidence,
        )

    normalized = expected

    if candidate.strip() != normalized:
        expected_contains_email = bool(
            _EMAIL_RE.search(expected)
        )

        expected_contains_url = bool(
            _extract_urls(expected)
        )

        if (
            expected_contains_email
            or expected_contains_url
        ):
            operations.append(
                "extract_requested_entities"
            )

        operations.append(
            "normalize_ner_output"
        )

    return (
        "VERIFIED",
        normalized,
        reasons,
        operations,
        evidence,
    )




def _validate_sentiment_semantics(
    candidate: str,
    allowed_labels: tuple[str, ...] | None,
) -> tuple[SemanticStatus, str, list[str], list[str], dict[str, Any]]:
    reasons: list[str] = []
    operations: list[str] = []
    evidence: dict[str, Any] = {}

    labels = allowed_labels or (
        "positive",
        "negative",
        "neutral",
        "mixed",
    )

    low = candidate.strip().lower()

    matches = [
        label
        for label in labels
        if re.search(rf"\b{re.escape(label)}\b", low)
    ]

    evidence["allowed_labels"] = list(labels)
    evidence["matched_labels"] = matches

    if len(matches) != 1:
        reasons.append("sentiment_label_not_unique")
        return "REJECTED", candidate, reasons, operations, evidence

    normalized = matches[0]

    if candidate.strip() != normalized:
        operations.append("normalize_sentiment_label")

    return "VERIFIED", normalized, reasons, operations, evidence


def validate_candidate(
    prompt: str,
    raw_candidate: str,
    *,
    answer_kind: str,
) -> CandidateValidationReceipt:
    """Validate one model candidate through a single bounded repair cycle."""
    constraints = parse_output_constraints(prompt)

    code_only = answer_kind == "code_file" or constraints.code_only
    candidate = raw_candidate or ""

    format_valid, format_reasons = validate_remote_output(
        candidate,
        allowed_labels=constraints.allowed_labels,
        sentence_count=constraints.sentence_count,
        code_only=code_only,
    )

    repair_applied = False
    repair_operations: list[str] = []

    if not format_valid:
        repair = repair_remote_output(
            candidate,
            allowed_labels=constraints.allowed_labels,
            sentence_count=constraints.sentence_count,
            code_only=code_only,
        )

        if repair.repair_applied:
            repair_applied = True
            repair_operations.extend(repair.repair_operations)
            candidate = repair.repaired

            format_valid, format_reasons = validate_remote_output(
                candidate,
                allowed_labels=constraints.allowed_labels,
                sentence_count=constraints.sentence_count,
                code_only=code_only,
            )

    family = _classify_family(
        prompt,
        answer_kind,
        constraints.allowed_labels,
    )

    semantic_status: SemanticStatus = "UNVERIFIED"
    semantic_reasons: list[str] = []
    evidence: dict[str, Any] = {
        "answer_kind": answer_kind,
        "required_language": constraints.required_language,
        "allowed_labels": (
            list(constraints.allowed_labels)
            if constraints.allowed_labels
            else None
        ),
        "sentence_count": constraints.sentence_count,
        "code_only": code_only,
    }

    # Code receives an AST audit even when its external shape is invalid.
    # This preserves every failure cause in the receipt:
    # e.g. code_only_violated + code_definition_missing.
    # Format validity still remains mandatory for promotion.
    if family == "code":
        (
            semantic_status,
            semantic_reasons,
            semantic_evidence,
        ) = _validate_code_semantics(candidate, prompt)

        evidence.update(semantic_evidence)

        # A top-level script may be valid code output even
        # without a function or class definition. The override
        # is limited to contracts whose behavior was already
        # verified in the isolated code validator.
        if (
            semantic_status == "VERIFIED"
            and answer_kind == "code_file"
            and not format_valid
        ):
            contract = infer_code_contract(prompt)

            if (
                contract is not None
                and contract.get("mode")
                in {
                    "script_stdout",
                    "script_state",
                }
            ):
                try:
                    ast.parse(candidate)
                    compile(
                        candidate,
                        "<verified-script>",
                        "exec",
                    )
                except Exception:
                    pass
                else:
                    format_valid = True
                    format_reasons = []
                    evidence[
                        "verified_script_contract_format_override"
                    ] = True

    elif format_valid:
        if family == "math":
            (
                semantic_status,
                candidate,
                semantic_reasons,
                semantic_repairs,
                semantic_evidence,
            ) = _validate_math_semantics(prompt, candidate)

            repair_operations.extend(semantic_repairs)
            evidence.update(semantic_evidence)

        elif family == "ner":
            (
                semantic_status,
                candidate,
                semantic_reasons,
                semantic_repairs,
                semantic_evidence,
            ) = _validate_ner_semantics(prompt, candidate)

            repair_operations.extend(semantic_repairs)
            evidence.update(semantic_evidence)

        elif family == "sentiment":
            (
                semantic_status,
                candidate,
                semantic_reasons,
                semantic_repairs,
                semantic_evidence,
            ) = _validate_sentiment_semantics(
                candidate,
                constraints.allowed_labels,
            )

            repair_operations.extend(semantic_repairs)
            evidence.update(semantic_evidence)

        elif family == "logic":
            expected_logic = solve_structural_logic(prompt)
            evidence["expected_logic_answer"] = expected_logic

            if expected_logic is None:
                semantic_status = "UNVERIFIED"
            elif logic_answers_equivalent(
                expected_logic,
                candidate,
            ):
                semantic_status = "VERIFIED"
            else:
                semantic_status = "REJECTED"
                semantic_reasons.append(
                    "logic_answer_mismatch"
                )

        elif family in {"summary", "factual", "generic"}:
            semantic_status = "UNVERIFIED"

    else:
        semantic_status = "REJECTED"

    reasons = list(format_reasons) + list(semantic_reasons)

    all_operations = list(dict.fromkeys(repair_operations))
    repair_applied = repair_applied or bool(all_operations)

    return CandidateValidationReceipt(
        family=family,
        raw_candidate=raw_candidate or "",
        candidate=candidate,
        format_valid=format_valid,
        semantic_status=semantic_status,
        reasons=tuple(dict.fromkeys(reasons)),
        repair_applied=repair_applied,
        repair_operations=tuple(all_operations),
        evidence=evidence,
    )


def receipt_json(receipt: CandidateValidationReceipt) -> str:
    return json.dumps(
        receipt.to_dict(),
        ensure_ascii=False,
        sort_keys=True,
    )
