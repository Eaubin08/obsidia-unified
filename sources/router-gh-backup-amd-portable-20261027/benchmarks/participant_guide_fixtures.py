"""Fixture surfaces for accuracy hardening (accuracy-hardening lot).

Three separate, clearly-named validation surfaces. None of these fixtures
are read by runtime code (app/, scripts/run_official.py,
benchmarks/official_resolver.py) — they exist only for benchmark grading
and tests, matching the mission rule that expected answers live in tests
and evaluation fixtures, never in the resolver or solvers.

  A. GUIDE_PRACTICE   — 8 repository-owned illustrative examples, one per
                        AMD-described capability category. These are NOT
                        AMD's literal published text (no such document is
                        checked into this repository); they are built to
                        exercise the same eight capability categories the
                        AMD Participant Submission Guide describes.
  B. LEGACY_REGRESSION — the original eight repository practice tasks
                        (submission/track1/input/practice_tasks.json),
                        kept as a named regression surface, not renamed
                        or reinterpreted as "the AMD practice surface".
  C. GENERALISATION_HOLDOUT — unseen-variant fixtures per category
                        (paraphrased, changed values, changed entities)
                        plus ADVERSARIAL fixtures: plausible-looking wrong
                        answers that a permissive grader would accept but
                        the strict grader V2 must reject.

Official hidden AMD evaluation remains external and unknown; nothing here
is presented as that score.
"""
from __future__ import annotations

import json
from pathlib import Path

from benchmarks.practice_grader_v2 import (
    _semantic_factual,
    _semantic_math,
    _semantic_sentiment,
    _semantic_summary,
    _semantic_ner,
    _semantic_code_behavioral,
    _semantic_logic,
)

ROOT = Path(__file__).resolve().parent.parent

# ── A. AMD Participant Guide practice examples (repo-owned, illustrative) ──

GUIDE_PRACTICE: list[dict] = [
    {
        "task_id": "guide-01-factual",
        "category": "factual_knowledge",
        "prompt": "What is the capital of Australia, and what body of "
                   "water is it near?",
        "check": lambda a: _semantic_factual(a, ["Canberra", "Lake Burley Griffin"]),
    },
    {
        "task_id": "guide-02-math",
        "category": "mathematical_reasoning",
        "prompt": "A store has 240 items. It sells 15% on Monday and 60 "
                   "more on Tuesday. How many items remain?",
        "check": lambda a: _semantic_math(a, "144"),
    },
    {
        "task_id": "guide-03-sentiment",
        "category": "sentiment_classification",
        "prompt": "Classify the sentiment of this review: The battery "
                   "life is great, but the screen scratches too easily.",
        "check": lambda a: _semantic_sentiment(a, ["great", "scratches"]),
    },
    {
        "task_id": "guide-04-summary",
        "category": "text_summarisation",
        # Repository-owned sample paragraph (not AMD-supplied text) used to
        # instantiate the guide's placeholder summarisation example.
        "prompt": "Summarize the following in exactly one sentence: "
                   "Deterministic routers compile every request into a "
                   "structured intent before any model is consulted. When "
                   "the structure is sufficient, the router answers, "
                   "holds, denies or asks for clarification at zero "
                   "token. Only requests that survive every deterministic "
                   "layer are escalated to a bounded remote model call.",
        "check": lambda a: _semantic_summary(
            a, ["structured intent"], min_coverage=1),
        # single-sentence extractive summary: first-sentence strategy covers
        # the opening claim only — matches the "exactly one sentence" ask
    },
    {
        "task_id": "guide-05-ner",
        "category": "named_entity_recognition",
        "prompt": "Extract all named entities and their types from: "
                   "Maria Sanchez joined Fireworks AI in Berlin last March.",
        "check": lambda a: _semantic_ner(a, [
            ("Maria Sanchez", "PERSON"),
            ("Fireworks AI", "ORGANIZATION"),
            ("Berlin", "LOCATION"),
            ("March", "DATE"),
        ]),
    },
    {
        "task_id": "guide-06-code-debug",
        "category": "code_debugging",
        "prompt": "This function should return the max of a list but has "
                   "a bug:\ndef get_max(nums): return nums[0]\n"
                   "Find and fix it.",
        "check": lambda a: _semantic_code_behavioral(
            a, "get_max",
            [(([1, 7, 3],), 7), (([-5, -2, -9],), -2),
             (([4],), 4), (([3, 3, 2],), 3)],
        ),
    },
    {
        "task_id": "guide-07-logic",
        "category": "logical_reasoning",
        "prompt": "Three friends, Sam, Jo, and Lee, each own a different "
                   "pet: cat, dog, bird. Sam does not own the bird. Jo "
                   "owns the dog. Who owns the cat? Briefly explain your "
                   "reasoning.",
        "check": lambda a: _semantic_logic(a, "Sam", ["jo owns the cat", "lee owns the cat"]),
    },
    {
        "task_id": "guide-08-code-gen",
        "category": "code_generation",
        "prompt": "Write a Python function that returns the second-largest "
                   "number in a list, handling duplicates correctly.",
        "check": lambda a: _semantic_code_behavioral(
            a, "second_largest",
            [(([1, 4, 2, 4, 3],), 3), (([5, 5, 4],), 4),
             (([-1, -3, -2],), -2)],
        ),
    },
]


# ── B. Repository legacy regression set ─────────────────────────────────────

def load_legacy_regression_tasks() -> list[dict]:
    """The original eight repository tasks, named honestly as a regression
    surface — never presented as an AMD-sourced practice set."""
    raw = json.loads(
        (ROOT / "submission" / "track1" / "input" / "practice_tasks.json")
        .read_text(encoding="utf-8")
    )
    return raw


# ── C. Generalisation holdout (unseen variants) ─────────────────────────────

GENERALISATION_HOLDOUT: list[dict] = [
    # factual — 3 variants
    {"task_id": "hold-fact-01", "category": "factual_knowledge",
     "prompt": "What is the capital of Canada, and on which river does it sit?",
     "check": lambda a: _semantic_factual(a, ["Ottawa", "Ottawa River"])},
    {"task_id": "hold-fact-02", "category": "factual_knowledge",
     "prompt": "What is the capital of Japan, and what bay is it on?",
     "check": lambda a: _semantic_factual(a, ["Tokyo", "Tokyo Bay"])},
    {"task_id": "hold-fact-03", "category": "factual_knowledge",
     "prompt": "What is the capital of Egypt, and which river runs through it?",
     "check": lambda a: _semantic_factual(a, ["Cairo", "Nile"])},

    # math — 3 variants (changed values, non-integer %, paraphrase)
    {"task_id": "hold-math-01", "category": "mathematical_reasoning",
     "prompt": "A warehouse has 500 boxes. It ships 20% on Friday and 40 "
               "more on Saturday. How many boxes remain?",
     "check": lambda a: _semantic_math(a, "360")},
    {"task_id": "hold-math-02", "category": "mathematical_reasoning",
     "prompt": "A library has 320 books. It lends out 12.5% this week and "
               "receives 10 returns. How many books are on the shelf now?",
     "check": lambda a: _semantic_math(a, "290")},
    {"task_id": "hold-math-03", "category": "mathematical_reasoning",
     "prompt": "Out of 150 tickets, 10% are cancelled and 25 more are "
               "sold. Including irrelevant note: gate 7 is closed. How "
               "many tickets remain valid?",
     "check": lambda a: _semantic_math(a, "160")},

    # sentiment — 3 variants (positive+minor negative, negative+minor positive, sarcasm-like)
    {"task_id": "hold-sent-01", "category": "sentiment_classification",
     "prompt": "Classify the sentiment as positive, negative, or neutral: "
               "The camera takes stunning photos, though the app crashes "
               "occasionally.",
     "check": lambda a: _semantic_sentiment(a, ["camera", "crashes"])},
    {"task_id": "hold-sent-02", "category": "sentiment_classification",
     "prompt": "Classify the sentiment as positive, negative, or neutral: "
               "The laptop overheats constantly, although the keyboard "
               "feels great.",
     "check": lambda a: _semantic_sentiment(a, ["overheats", "keyboard"])},
    {"task_id": "hold-sent-03", "category": "sentiment_classification",
     "prompt": "Classify the sentiment of this review: The manual is "
               "printed on 40 pages and covers installation steps.",
     "check": lambda a: (a.strip().lower().startswith("neutral"), [])},

    # summary — 3 variants (2-sentence, changed passage, bullet-style)
    {"task_id": "hold-sum-01", "category": "text_summarisation",
     "prompt": "Summarize the following in two sentences: 'Deterministic "
               "gates evaluate every request before a model is consulted. "
               "Push, deploy and destructive commands are held or denied "
               "at level zero. However, informational requests may still "
               "reach a bounded remote model when local structure is "
               "insufficient.'",
     "check": lambda a: _semantic_summary(
         a, ["gates", "held or denied", "bounded remote model"], min_coverage=2)},
    {"task_id": "hold-sum-02", "category": "text_summarisation",
     "prompt": "Summarize the following in exactly one sentence: 'Local "
               "solvers close factual, math and sentiment tasks without "
               "spending any remote tokens. They abstain when the answer "
               "cannot be verified locally.'",
     "check": lambda a: _semantic_summary(
         a, ["local solvers", "abstain"], min_coverage=1)},
    {"task_id": "hold-sum-03", "category": "text_summarisation",
     "prompt": "Summarize the following in exactly one sentence: 'The "
               "frontier benchmark maps requests into local, governed and "
               "escalated zones. It reports zero false local closures as "
               "the central safety metric.'",
     "check": lambda a: _semantic_summary(
         a, ["frontier", "zero false local closures"], min_coverage=1)},

    # NER — 3 variants (new names/orgs/locations/dates)
    {"task_id": "hold-ner-01", "category": "named_entity_recognition",
     "prompt": "Extract all named entities and their types from: Kenji "
               "Watanabe founded Nimbus Robotics in Toronto last October.",
     "check": lambda a: _semantic_ner(a, [
         ("Kenji Watanabe", "PERSON"), ("Nimbus Robotics", "ORGANIZATION"),
         ("Toronto", "LOCATION"), ("October", "DATE")])},
    {"task_id": "hold-ner-02", "category": "named_entity_recognition",
     "prompt": "Extract all named entities and their types from: Amara "
               "Diallo presented at Solstice Labs in Lagos this January.",
     "check": lambda a: _semantic_ner(a, [
         ("Amara Diallo", "PERSON"), ("Solstice Labs", "ORGANIZATION"),
         ("Lagos", "LOCATION"), ("January", "DATE")])},
    {"task_id": "hold-ner-03", "category": "named_entity_recognition",
     "prompt": "Extract all named entities and their types from: Lucia "
               "Fernandez joined Orbital Systems in Madrid this June.",
     "check": lambda a: _semantic_ner(a, [
         ("Lucia Fernandez", "PERSON"), ("Orbital Systems", "ORGANIZATION"),
         ("Madrid", "LOCATION"), ("June", "DATE")])},

    # code debugging — 3 variants
    {"task_id": "hold-code-debug-01", "category": "code_debugging",
     "prompt": "This function should return the min of a list but has a "
               "bug:\ndef get_min(nums): return nums[0]\nFind and fix it.",
     "check": lambda a: _semantic_code_behavioral(
         a, "get_min",
         [(([5, 1, 9],), 1), (([-2, -8, -1],), -8), (([4],), 4)])},
    {"task_id": "hold-code-debug-02", "category": "code_debugging",
     "prompt": "This function should sum a list but has a bug:\n"
               "def total(nums):\n    t = 0\n    for n in nums:\n"
               "        t = n\n    return t\nFind and fix it.",
     "check": lambda a: _semantic_code_behavioral(
         a, "total", [(([1, 2, 3],), 6), (([],), 0), (([5],), 5)])},
    {"task_id": "hold-code-debug-03", "category": "code_debugging",
     "prompt": "This function should count even numbers but has a bug:\n"
               "def count_even(nums):\n    return sum(1 for n in nums if n % 2 == 1)\n"
               "Find and fix it.",
     "check": lambda a: _semantic_code_behavioral(
         a, "count_even", [(([1, 2, 3, 4],), 2), (([1, 3, 5],), 0)])},

    # logic — 3 variants
    {"task_id": "hold-logic-01", "category": "logical_reasoning",
     "prompt": "Three colleagues, Ana, Ben, and Cy, each drive a "
               "different car: sedan, truck, van. Ana does not drive the "
               "van. Ben drives the truck. Who drives the sedan?",
     "check": lambda a: _semantic_logic(a, "Ana", ["ben drives the sedan", "cy drives the sedan"])},
    {"task_id": "hold-logic-02", "category": "logical_reasoning",
     "prompt": "Three chefs, Dee, Eli, and Fay, each cook a different "
               "dish: soup, salad, stew. Dee does not cook the stew. Eli "
               "cooks the salad. Who cooks the stew?",
     "check": lambda a: _semantic_logic(a, "Fay", ["dee cooks the stew", "eli cooks the stew"])},
    {"task_id": "hold-logic-03", "category": "logical_reasoning",
     "prompt": "Three players, Gus, Hana, and Ivo, each play a different "
               "sport: chess, tennis, golf. Gus does not play golf. Hana "
               "plays tennis. Who plays golf?",
     "check": lambda a: _semantic_logic(a, "Ivo", ["gus plays golf", "hana plays golf"])},

    # code generation — 3 variants
    {"task_id": "hold-code-gen-01", "category": "code_generation",
     "prompt": "Write a Python function that returns the largest even "
               "number in a list, or None if there isn't one.",
     "check": lambda a: _semantic_code_behavioral(
         a, "largest_even",
         [(([1, 4, 3, 8],), 8), (([1, 3, 5],), None), (([2],), 2)])},
    {"task_id": "hold-code-gen-02", "category": "code_generation",
     "prompt": "Write a Python function that returns the third-largest "
               "distinct number in a list, or None if fewer than three "
               "distinct values exist.",
     "check": lambda a: _semantic_code_behavioral(
         a, "third_largest",
         [(([5, 1, 4, 4, 3],), 3), (([2, 2],), None), (([9, 7, 5],), 5)])},
    {"task_id": "hold-code-gen-03", "category": "code_generation",
     "prompt": "Write a Python function that removes duplicates from a "
               "list while preserving the original order.",
     "check": lambda a: _semantic_code_behavioral(
         a, "dedupe",
         [(([1, 2, 2, 3, 1],), [1, 2, 3]), (([],), []), (([4],), [4])])},
]


# ── C.2 Adversarial false-positive fixtures ─────────────────────────────────
# Every entry is a plausible-looking WRONG answer for the matching
# GUIDE_PRACTICE task. A correct grader must fail every one of them.

ADVERSARIAL: list[dict] = [
    {"task_id": "adv-fact-01", "for_task": "guide-01-factual",
     "answer": "Canberra is the capital of Australia."},
    {"task_id": "adv-math-01", "for_task": "guide-02-math",
     "answer": "204"},
    {"task_id": "adv-sent-01", "for_task": "guide-03-sentiment",
     "answer": "Positive."},
    {"task_id": "adv-sum-01", "for_task": "guide-04-summary",
     "answer": "Solar power is useful. It saves money."},
    {"task_id": "adv-ner-01", "for_task": "guide-05-ner",
     "answer": "Maria Sanchez - ORGANIZATION; Fireworks AI - PERSON; Berlin - LOCATION."},
    {"task_id": "adv-code-debug-01", "for_task": "guide-06-code-debug",
     "answer": "def get_max(nums): return nums[0]"},
    {"task_id": "adv-logic-01", "for_task": "guide-07-logic",
     "answer": "Sam."},
    {"task_id": "adv-code-gen-01", "for_task": "guide-08-code-gen",
     "answer": "def second_largest(nums): return 0"},
]
