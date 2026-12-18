from __future__ import annotations

import pytest

from app.router.local_solvers import try_local_solvers
from app.semantic.structural_logic import (
    logic_answers_equivalent,
    solve_structural_logic,
)


CASES = [
    (
        "Three friends Sam, Jo, Lee each own a different pet: "
        "cat, dog, bird. Sam does not own the bird. Jo owns the dog. "
        "Who owns the cat?",
        "Sam",
    ),
    (
        "Alice, Bob, Carol each live in a different city: "
        "Paris, London, Tokyo. Alice lives in Paris. "
        "Bob does not live in London. Where does Carol live?",
        "London",
    ),
    (
        "Four people: Ann, Ben, Cal, Dan stand in a row. "
        "Ann is before Ben. Cal is after Ben. Dan is last. "
        "What position is Ann?",
        "1st",
    ),
    (
        "X, Y, Z each prefer a different colour: red, blue, green. "
        "X does not prefer red. Y prefers blue. What does Z prefer?",
        "red",
    ),
    (
        "Three colleagues Ada, Ryo, Kim each use a different tool: "
        "git, docker, vim. Ada does not use vim. Ryo uses docker. "
        "Who uses vim?",
        "Kim",
    ),
    (
        "Players A, B, C each scored a different rank: "
        "1st, 2nd, 3rd. A is not 1st. B is 2nd. "
        "What rank is C?",
        "1st",
    ),
    (
        "Jo owns the dog. Sam does not own the bird. "
        "Sam, Jo, Lee each own one of: cat, dog, bird. "
        "Who owns the bird?",
        "Lee",
    ),
    (
        "Five items in a row: apple, book, cup, disk, egg. "
        "Apple is before book. Cup is between book and disk. "
        "Egg is last. What item is first?",
        "apple",
    ),
    (
        "X, Y, Z must each choose one of A, B, C (all different). "
        "Z does not choose A. Y does not choose B. X chooses C. "
        "What does Z choose?",
        "B",
    ),
    (
        "There are three boxes: red, green, blue. "
        "Each holds one item: ball, cube, ring. "
        "The red box does not hold the ball. "
        "The green box holds the cube. "
        "What does the red box hold?",
        "ring",
    ),
    (
        "All mammals are warm-blooded. "
        "Whales are mammals. "
        "Are whales warm-blooded?",
        "Yes",
    ),
    (
        "No fish are mammals. Salmon is a fish. "
        "Is salmon a mammal?",
        "No",
    ),
    (
        "If it rains, the ground gets wet. "
        "The ground is wet. "
        "Did it necessarily rain?",
        "No",
    ),
    (
        "Ann is taller than Bob. Bob is taller than Cal. "
        "Is Ann taller than Cal?",
        "Yes",
    ),
    (
        "Two people flip coins. "
        "What is the probability both land heads?",
        "1/4",
    ),
    (
        "X is older than Y. Y is older than Z. "
        "X is older than Z. True or false?",
        "True",
    ),
]


@pytest.mark.parametrize(
    ("prompt", "expected"),
    CASES,
)
def test_structural_logic_surface(
    prompt: str,
    expected: str,
) -> None:
    answer = solve_structural_logic(prompt)

    assert answer is not None
    assert logic_answers_equivalent(expected, answer)


@pytest.mark.parametrize(
    ("prompt", "expected"),
    CASES,
)
def test_structural_logic_is_wired_into_local_cascade(
    prompt: str,
    expected: str,
) -> None:
    result = try_local_solvers(prompt)

    assert result is not None
    assert result["solver"] == "logic_structural_local"
    assert logic_answers_equivalent(
        expected,
        result["answer"],
    )


def test_underconstrained_assignment_abstains() -> None:
    prompt = (
        "Al, Bo, Cy each own a different pet: cat, dog, bird. "
        "Al does not own the bird. Who owns the cat?"
    )

    assert solve_structural_logic(prompt) is None


def test_contradictory_assignment_abstains() -> None:
    prompt = (
        "Al, Bo each own a different pet: cat, dog. "
        "Al owns the cat. Al does not own the cat. "
        "Who owns the cat?"
    )

    assert solve_structural_logic(prompt) is None


def test_assignment_generalizes_to_new_names_and_domains() -> None:
    prompt = (
        "Mia, Noor, Pia each drive a different car: sedan, truck, van. "
        "Mia does not drive the van. Noor drives the truck. "
        "Who drives the van?"
    )

    assert solve_structural_logic(prompt) == "Pia"


def test_query_invariant_can_close_without_unique_full_assignment() -> None:
    prompt = (
        "A, B, C each choose a different option: red, blue, green. "
        "A chooses red. What does A choose?"
    )

    assert solve_structural_logic(prompt) == "red"


@pytest.mark.parametrize(
    ("expected", "candidate"),
    [
        ("Yes", "Yes."),
        ("No", "Not necessarily."),
        ("1/4", "25%"),
        ("London", "Carol lives in London."),
        ("1st", "Ann is 1st."),
    ],
)
def test_logic_answer_equivalence(
    expected: str,
    candidate: str,
) -> None:
    assert logic_answers_equivalent(
        expected,
        candidate,
    )
