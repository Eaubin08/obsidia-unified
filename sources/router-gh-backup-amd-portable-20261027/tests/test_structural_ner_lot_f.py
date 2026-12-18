from __future__ import annotations

import pytest

from app.router.local_solvers import try_local_solvers
from app.semantic.structural_ner import (
    ner_answers_equivalent,
    solve_structural_ner,
)


CASES = [
    (
        "Extract the email address from: "
        "'Contact us at hello@example.com for help.'",
        "hello@example.com",
    ),
    (
        "Extract the URL from: "
        "'Visit https://example.com/docs for documentation.'",
        "https://example.com/docs",
    ),
    (
        "Extract the email from: "
        "'Reach us at admin@company.org'",
        "admin@company.org",
    ),
    (
        "Extract the URL from: "
        "'See http://test.io/page for details.'",
        "http://test.io/page",
    ),
    (
        "What is the email address in: "
        "'Send mail to user@domain.net'?",
        "user@domain.net",
    ),
    (
        "Find the URL in: "
        "'Go to https://docs.python.org/3/ for help.'",
        "https://docs.python.org/3/",
    ),
    (
        "Extract all named entities from: "
        "'Satya Nadella announced that Microsoft will open "
        "a research center in Nairobi.'",
        (
            "Satya Nadella - PERSON; "
            "Microsoft - ORGANIZATION; "
            "Nairobi - LOCATION"
        ),
    ),
    (
        "Extract named entities from: "
        "'Apple was founded by Steve Jobs in Cupertino.'",
        (
            "Apple - ORGANIZATION; "
            "Steve Jobs - PERSON; "
            "Cupertino - LOCATION"
        ),
    ),
    (
        "EXTRACT THE EMAIL FROM: "
        "'Write to info@test.com today.'",
        "info@test.com",
    ),
    (
        "Extract email addresses from: "
        "'Send to a@b.com or c@d.org'",
        "a@b.com, c@d.org",
    ),
    (
        "Extract the URL: "
        "'Download at https://releases.example.com/v1.2/setup.exe'",
        "https://releases.example.com/v1.2/setup.exe",
    ),
    (
        "Extract the organization name from: "
        "'Google acquired YouTube in 2006.'",
        "Google",
    ),
    (
        "Extract the company name: "
        "'Amazon was founded by Jeff Bezos.'",
        "Amazon",
    ),
    (
        "Extract email addresses from: "
        "'Please contact the support team.'",
        "NONE",
    ),
    (
        "Extract the person's name from: "
        "'The CEO, Lisa Thompson, announced layoffs.'",
        "Lisa Thompson",
    ),
    (
        "Extract the date from: "
        "'The event is on March 15, 2025.'",
        "March 15, 2025",
    ),
]


@pytest.mark.parametrize(
    ("prompt", "expected"),
    CASES,
)
def test_structural_ner_surface(
    prompt: str,
    expected: str,
) -> None:
    answer = solve_structural_ner(prompt)

    assert answer is not None
    assert ner_answers_equivalent(
        expected,
        answer,
    )


@pytest.mark.parametrize(
    ("prompt", "expected"),
    CASES,
)
def test_structural_ner_is_wired_into_local_cascade(
    prompt: str,
    expected: str,
) -> None:
    result = try_local_solvers(prompt)

    assert result is not None
    assert result["solver"] == "ner_structural_local"
    assert ner_answers_equivalent(
        expected,
        result["answer"],
    )


def test_non_extraction_email_code_request_abstains() -> None:
    prompt = (
        "Write a Python function that validates "
        "and normalizes an email address."
    )

    assert solve_structural_ner(prompt) is None


def test_no_payload_abstains() -> None:
    assert solve_structural_ner(
        "Extract the email address."
    ) is None


def test_named_entity_types_are_required_for_equivalence() -> None:
    expected = (
        "Ada Lovelace - PERSON; "
        "London - LOCATION"
    )

    assert ner_answers_equivalent(
        expected,
        "Ada Lovelace - PERSON; London - LOCATION",
    )

    assert not ner_answers_equivalent(
        expected,
        "Ada Lovelace - LOCATION; London - PERSON",
    )


def test_url_trailing_punctuation_is_removed() -> None:
    answer = solve_structural_ner(
        "Extract the URL from: "
        "'Visit https://example.org/path for details.'"
    )

    assert answer == "https://example.org/path"



def test_generic_unknown_named_entities_abstain_instead_of_false_none() -> None:
    from app.router.local_solvers import try_local_solvers

    prompt = (
        "Extract all named entities from: "
        "Xylophorus visited Qbrtz last Flurpday."
    )

    assert solve_structural_ner(prompt) is None
    assert try_local_solvers(prompt) is None


def test_typed_absence_can_still_close_as_none() -> None:
    prompt = (
        "Extract email addresses from: "
        "'Please contact the support team.'"
    )

    assert solve_structural_ner(prompt) == "NONE"


def test_known_generic_named_entities_remain_structurally_closed() -> None:
    prompt = (
        "Extract named entities from: "
        "'Apple was founded by Steve Jobs in Cupertino.'"
    )

    answer = solve_structural_ner(prompt)

    assert answer is not None
    assert "Apple" in answer
    assert "Steve Jobs" in answer
    assert "Cupertino" in answer



def test_unknown_named_entities_abstain() -> None:
    prompt = (
        "Extract all named entities from: "
        "Xylophorus visited Qbrtz last Flurpday."
    )

    assert solve_structural_ner(prompt) is None
    assert try_local_solvers(prompt) is None
