from __future__ import annotations

from app.semantic.candidate_promotion import (
    validate_candidate,
)
from app.semantic.code_contract import (
    validate_code_candidate,
)


def test_prime_behavior_verified() -> None:
    prompt = (
        "Write a Python function that checks "
        "if a number is prime."
    )

    candidate = """
def is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True
""".strip()

    result = validate_code_candidate(
        prompt,
        candidate,
    )

    assert result.status == "VERIFIED"
    assert result.evidence["behavior_verified"] is True


def test_wrong_prime_rejected() -> None:
    prompt = (
        "Write a Python function that checks "
        "if a number is prime."
    )

    candidate = """
def is_prime(n):
    return True
""".strip()

    result = validate_code_candidate(
        prompt,
        candidate,
    )

    assert result.status == "REJECTED"


def test_debug_add_fixed_verified() -> None:
    prompt = (
        "Fix the bug: "
        "def add(a, b): return a - b"
    )

    result = validate_code_candidate(
        prompt,
        "def add(a, b): return a + b",
    )

    assert result.status == "VERIFIED"


def test_debug_add_unchanged_rejected() -> None:
    prompt = (
        "Fix the bug: "
        "def add(a, b): return a - b"
    )

    result = validate_code_candidate(
        prompt,
        "def add(a, b): return a - b",
    )

    assert result.status == "REJECTED"


def test_palindrome_requires_real_behavior() -> None:
    prompt = """
Fix the Python function:
def is_palindrome(s):
    return s == s[:-1]
""".strip()

    good = validate_code_candidate(
        prompt,
        "def is_palindrome(s): return s == s[::-1]",
    )

    bad = validate_code_candidate(
        prompt,
        "def is_palindrome(s): return s == s[:-1]",
    )

    assert good.status == "VERIFIED"
    assert bad.status == "REJECTED"


def test_count_vowels_handles_uppercase() -> None:
    prompt = """
Fix the bug:
def count_vowels(s):
    return len([c for c in s if c in 'aeiou'])
print(count_vowels('Hello'))
""".strip()

    good = validate_code_candidate(
        prompt,
        (
            "def count_vowels(s):\n"
            "    return sum("
            "1 for c in s.lower() "
            "if c in 'aeiou'"
            ")"
        ),
    )

    assert good.status == "VERIFIED"


def test_off_by_one_script_behavior() -> None:
    prompt = """
Find and fix the off-by-one error:
for i in range(1, n):
    print(i)
""".strip()

    good = validate_code_candidate(
        prompt,
        (
            "for i in range(1, n + 1):\n"
            "    print(i)"
        ),
    )

    bad = validate_code_candidate(
        prompt,
        (
            "for i in range(1, n):\n"
            "    print(i)"
        ),
    )

    assert good.status == "VERIFIED"
    assert bad.status == "REJECTED"


def test_index_error_behavior() -> None:
    prompt = """
Fix the IndexError:
lst = [1, 2, 3]
print(lst[3])
""".strip()

    good = validate_code_candidate(
        prompt,
        (
            "lst = [1, 2, 3]\n"
            "print(lst[2])"
        ),
    )

    bad = validate_code_candidate(
        prompt,
        (
            "lst = [1, 2, 3]\n"
            "print(lst[3])"
        ),
    )

    assert good.status == "VERIFIED"
    assert bad.status == "REJECTED"


def test_required_docstring_is_checked() -> None:
    prompt = (
        "Write a Python function with docstring "
        "that sorts a list in descending order."
    )

    good = validate_code_candidate(
        prompt,
        (
            "def sort_desc(values):\n"
            '    """Sort values descending."""\n'
            "    return sorted(values, reverse=True)"
        ),
    )

    bad = validate_code_candidate(
        prompt,
        (
            "def sort_desc(values):\n"
            "    return sorted(values, reverse=True)"
        ),
    )

    assert good.status == "VERIFIED"
    assert bad.status == "REJECTED"
    assert (
        "required_docstring_missing"
        in bad.reasons
    )


def test_unsafe_import_rejected() -> None:
    prompt = (
        "Write a Python function that reverses "
        "a string."
    )

    candidate = """
import os

def reverse_string(value):
    return value[::-1]
""".strip()

    result = validate_code_candidate(
        prompt,
        candidate,
    )

    assert result.status == "REJECTED"
    assert any(
        reason.startswith("unsafe_ast_node:")
        for reason in result.reasons
    )


def test_unknown_code_contract_is_unverified() -> None:
    result = validate_code_candidate(
        "Write some useful Python code.",
        "def useful(): return 1",
    )

    assert result.status == "UNVERIFIED"
    assert (
        "code_contract_unsupported"
        in result.reasons
    )


def test_candidate_receipt_uses_behavioral_validation() -> None:
    prompt = (
        "Write a Python function that returns "
        "the maximum of two numbers."
    )

    wrong = validate_candidate(
        prompt,
        "def get_max(a, b): return a",
        answer_kind="code_file",
    )

    correct = validate_candidate(
        prompt,
        "def get_max(a, b): return a if a >= b else b",
        answer_kind="code_file",
    )

    assert wrong.semantic_status == "REJECTED"
    assert wrong.promotable_strict is False

    assert correct.semantic_status == "VERIFIED"
    assert correct.promotable_strict is True



def test_generate_add_two_contract_is_behavioral() -> None:
    prompt = (
        "Write a Python function that adds two numbers."
    )

    good = validate_code_candidate(
        prompt,
        "def add(a, b): return a + b",
    )

    bad = validate_code_candidate(
        prompt,
        "def add(a, b): return a - b",
    )

    assert good.status == "VERIFIED"
    assert good.evidence["contract_name"] == "generate_add_two"
    assert good.evidence["behavior_verified"] is True

    assert bad.status == "REJECTED"
    assert bad.evidence["behavior_verified"] is False


def test_generate_sum_two_numbers_synonym() -> None:
    prompt = (
        "Write a Python function that returns "
        "the sum of two numbers."
    )

    result = validate_code_candidate(
        prompt,
        "def sum_values(x, y): return x + y",
    )

    assert result.status == "VERIFIED"
    assert result.evidence["contract_name"] == "generate_add_two"
