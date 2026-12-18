"""Regression tests for the semantic generalisation lot.

Covers the three generic capability extensions (bounded stock-word-problem
math, bijective-assignment logic with parametric verbs, multi-component
factual corpus) plus the abstention guarantees that keep
FALSE_LOCAL_CLOSURES = 0.
"""
from __future__ import annotations

from app.router.local_solvers import solve_math_multistep, solve_logic_puzzle
from app.router.fact_resolver import solve_fact


# ── Math: generic quantity extraction, not noun fingerprints ─────────────────

def test_math_generic_nouns_boxes():
    assert solve_math_multistep(
        "A warehouse has 500 boxes. It ships 20% on Friday and 40 more on "
        "Saturday. How many boxes remain?") == "360"


def test_math_lends_out_with_returns_addition():
    assert solve_math_multistep(
        "A library has 320 books. It lends out 12.5% this week and receives "
        "10 returns. How many books are on the shelf now?") == "290"


def test_math_original_store_case_unchanged():
    assert solve_math_multistep(
        "A store has 240 items. It sells 15% on Monday and 60 more on "
        "Tuesday. How many items remain?") == "144"


def test_math_passive_mixed_voice_abstains():
    # "10% are cancelled and 25 more are sold" — add-or-remove semantics is
    # genuinely ambiguous; the solver must escalate, never guess.
    assert solve_math_multistep(
        "Out of 150 tickets, 10% are cancelled and 25 more are sold. "
        "How many tickets remain valid?") is None


def test_math_non_integer_percentage_abstains():
    # 13% of 150 = 19.5 — discrete stock cannot lose half an item.
    assert solve_math_multistep(
        "A store has 150 items. It sells 13% on Monday and 5 more. "
        "How many items remain?") is None


def test_math_multiple_percent_abstains():
    assert solve_math_multistep(
        "A store has 200 items. It sells 10% on Monday and 20% on Tuesday "
        "and 5 more. How many items remain?") is None


# ── Logic: parametric verbs, unique-solution requirement ────────────────────

def test_logic_drive_verb():
    a = solve_logic_puzzle(
        "Three colleagues, Ana, Ben, and Cy, each drive a different car: "
        "sedan, truck, van. Ana does not drive the van. Ben drives the "
        "truck. Who drives the sedan?")
    assert a is not None and a.startswith("Ana drives the sedan.")


def test_logic_cook_verb():
    a = solve_logic_puzzle(
        "Three chefs, Dee, Eli, and Fay, each cook a different dish: soup, "
        "salad, stew. Dee does not cook the stew. Eli cooks the salad. "
        "Who cooks the stew?")
    assert a is not None and a.startswith("Fay cooks the stew.")


def test_logic_play_verb_no_article():
    a = solve_logic_puzzle(
        "Three players, Gus, Hana, and Ivo, each play a different sport: "
        "chess, tennis, golf. Gus does not play golf. Hana plays tennis. "
        "Who plays golf?")
    assert a is not None and a.startswith("Ivo plays golf.")


def test_logic_underconstrained_abstains():
    # Only one constraint: two consistent assignments exist — must escalate.
    assert solve_logic_puzzle(
        "Three friends, Al, Bo, and Cy, each own a different pet: cat, dog, "
        "bird. Al does not own the bird. Who owns the cat?") is None


def test_logic_answer_contains_brief_derivation():
    a = solve_logic_puzzle(
        "Three friends, Sam, Jo, and Lee, each own a different pet: cat, "
        "dog, bird. Sam does not own the bird. Jo owns the dog. Who owns "
        "the cat? Briefly explain your reasoning.")
    assert a is not None
    assert "Given that" in a
    assert "jo owns the cat" not in a.lower()


# ── Factual: multi-component corpus answers, unknown → abstain ───────────────

def test_fact_canada_river():
    a = solve_fact("What is the capital of Canada, and on which river does it sit?")
    assert a is not None and "Ottawa" in a and "Ottawa River" in a


def test_fact_egypt_nile():
    a = solve_fact("What is the capital of Egypt, and which river runs through it?")
    assert a is not None and "Cairo" in a and "Nile" in a


def test_fact_unknown_country_abstains():
    assert solve_fact("What is the capital of Zylophoria?") is None


def test_fact_australia_unchanged():
    a = solve_fact("What is the capital of Australia, and what body of water is it near?")
    assert a is not None and "Canberra" in a and "Lake Burley Griffin" in a
