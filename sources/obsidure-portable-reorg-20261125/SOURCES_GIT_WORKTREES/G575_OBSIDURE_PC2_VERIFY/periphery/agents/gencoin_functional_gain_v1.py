
"""G59 ? Non-sovereign functional gain evidence validation.

Checks recorded comparison structure and arithmetic.
Does not authenticate execution, certify economic value, or authorize mint.
"""
from __future__ import annotations

import math


_FIELDS = {"id", "expected", "observed", "elapsed_ms"}


def validate_functional_gain(baseline, candidate):
    def hold(reason):
        return {
            "status": "LOCAL_HOLD",
            "reason": reason,
            "mint_allowed": False,
            "economic_value_certified": False,
        }

    if not isinstance(baseline, list) or not isinstance(candidate, list):
        return hold("RECORD_SCHEMA_INVALID")

    if not baseline or len(baseline) != len(candidate):
        return hold("CASE_COUNT_MISMATCH")

    def validate(rows):
        result = {}

        for row in rows:
            if not isinstance(row, dict) or set(row) != _FIELDS:
                raise ValueError("RECORD_SCHEMA_INVALID")

            identifier = row["id"]
            if not isinstance(identifier, str) or not identifier:
                raise ValueError("INVALID_CASE_ID")

            if identifier in result:
                raise ValueError("DUPLICATE_CASE")

            if not isinstance(row["expected"], str):
                raise ValueError("INVALID_REFERENCE")

            if not isinstance(row["observed"], str):
                raise ValueError("INVALID_OBSERVATION")

            elapsed = row["elapsed_ms"]
            if (
                isinstance(elapsed, bool)
                or not isinstance(elapsed, (int, float))
                or not math.isfinite(elapsed)
                or elapsed < 0
            ):
                raise ValueError("INVALID_DURATION")

            result[identifier] = row

        return result

    try:
        before = validate(baseline)
        after = validate(candidate)
    except ValueError as exc:
        return hold(str(exc))

    if set(before) != set(after):
        return hold("CASE_BINDING_MISMATCH")

    for identifier in before:
        if before[identifier]["expected"] != after[identifier]["expected"]:
            return hold("REFERENCE_CHANGED")

    old_correct = sum(
        row["observed"] == row["expected"]
        for row in before.values()
    )

    new_correct = sum(
        row["observed"] == row["expected"]
        for row in after.values()
    )

    improvement = new_correct - old_correct

    return {
        "status": "CANDIDATE_ONLY",
        "reason": "STRUCTURED_FUNCTIONAL_GAIN_NOT_ATTESTED_VALUE",
        "case_count": len(before),
        "baseline_correct": old_correct,
        "candidate_correct": new_correct,
        "net_correctness_gain": improvement,
        "record_structure_validated": True,
        "execution_independently_authenticated": False,
        "economic_value_certified": False,
        "mint_allowed": False,
        "authority": "KX108_ONLY",
    }
