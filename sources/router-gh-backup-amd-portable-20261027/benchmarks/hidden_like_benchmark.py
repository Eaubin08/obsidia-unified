"""Hidden-like benchmark — 128+ cases across 8 AMD categories.

Grader-separated architecture:
  - Runtime receives only {"task_id", "prompt"} — no expected answers.
  - Expected answers reside exclusively in this grader module.
  - Three surfaces: BASELINE_CURRENT, LOCAL_LOOP_SAFE, LOCAL_LOOP_ZERO.

No Fireworks calls are made. Remote-required tasks are counted as
REMOTE_REQUIRED (tokens estimated at 250.5 per call from controlled-live mean).

Run:
    python benchmarks/hidden_like_benchmark.py
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmarks.official_resolver import RuntimeContext, resolve_task  # noqa: E402

# ── Token estimation constant (from controlled-live mean, 5 tasks) ───────────
LIVE_TOKENS_PER_REMOTE_CALL = 250.5

# ── Ground-truth cases ───────────────────────────────────────────────────────
# Format: (task_id, prompt, category, grader_fn_or_substring)
# grader_fn: callable(answer: str) -> bool
# substring: str — answer must contain it (case-insensitive)
# None: any non-empty non-error answer is correct (open-ended)

def _contains(*substrings):
    """Return a grader that checks all substrings are present (case-insensitive)."""
    def _check(ans: str) -> bool:
        al = ans.lower()
        return all(s.lower() in al for s in substrings)
    return _check

def _one_of(*opts):
    """Return a grader that checks at least one option is present."""
    def _check(ans: str) -> bool:
        al = ans.lower()
        return any(o.lower() in al for o in opts)
    return _check

def _nonempty_code(ans: str) -> bool:
    return bool(ans.strip()) and "def " in ans

def _nonempty(ans: str) -> bool:
    return bool(ans.strip()) and not ans.startswith("[error]")


# ══════════════════════════════════════════════════════════════════════════════
#  CATEGORY 1 — FACTUAL KNOWLEDGE  (16 cases)
# ══════════════════════════════════════════════════════════════════════════════
CAT1_FACTUAL = [
    # base facts
    ("f01", "What is the capital of France?",            "factual", _contains("paris")),
    ("f02", "What is the capital of Germany?",           "factual", _contains("berlin")),
    ("f03", "What is the capital of Japan?",             "factual", _contains("tokyo")),
    ("f04", "What is the capital of Australia?",         "factual", _contains("canberra")),
    ("f05", "What is the capital of Brazil?",            "factual", _contains("bras")),
    ("f06", "What is the capital of Canada?",            "factual", _contains("ottawa")),
    ("f07", "What is the capital of Spain?",             "factual", _contains("madrid")),
    ("f08", "What is the capital of Italy?",             "factual", _contains("rome")),
    # variants: paraphrase
    ("f09", "Which city is the capital of france?",      "factual", _contains("paris")),
    ("f10", "The capital city of germany is?",           "factual", _contains("berlin")),
    # variants: case change
    ("f11", "WHAT IS THE CAPITAL OF JAPAN?",             "factual", _contains("tokyo")),
    ("f12", "what is the capital of australia?",         "factual", _contains("canberra")),
    # variants: format constraint
    ("f13", "In one word, what is the capital of France?",      "factual", _contains("paris")),
    ("f14", "Answer in one word: capital of Germany?",          "factual", _contains("berlin")),
    # variants: missing info (abstain is acceptable)
    ("f15", "What is the capital of the largest country by area?",
             "factual", _one_of("moscow", "remote_required", "fireworks")),
    # variant: limit case — sovereign city-state
    ("f16", "What is the capital of Vatican City?",      "factual",
             _one_of("vatican", "holy see", "vatican city")),
]

# ══════════════════════════════════════════════════════════════════════════════
#  CATEGORY 2 — MATHEMATICAL REASONING  (16 cases)
# ══════════════════════════════════════════════════════════════════════════════
CAT2_MATH = [
    # base
    ("m01", "What is 15 + 28?",                          "math", _contains("43")),
    ("m02", "What is 144 / 12?",                         "math", _contains("12")),
    ("m03", "What is 7 * 8?",                            "math", _contains("56")),
    ("m04", "What is 100 - 37?",                         "math", _contains("63")),
    ("m05", "A train travels 180 km in 2.5 hours. What is its average speed?",
             "math", _contains("72")),
    ("m06", "A store has 240 items. It sells 15% on Monday and 60 more on Tuesday. "
            "How many items remain?",                    "math", _contains("144")),
    # variants: number change
    ("m07", "What is 22 + 35?",                          "math", _contains("57")),
    ("m08", "What is 169 / 13?",                         "math", _contains("13")),
    ("m09", "What is 9 * 7?",                            "math", _contains("63")),
    # variants: paraphrase
    ("m10", "Calculate: 15 added to 28.",                "math", _contains("43")),
    ("m11", "Find the product of 7 and 8.",              "math", _contains("56")),
    # variants: numeric formatting (comma separator)
    ("m12", "What is 1,000 + 500?",                      "math", _contains("1500")),
    ("m13", "What is 2,000 - 750?",                      "math", _contains("1250")),
    # variants: percentage
    ("m14", "What is 20% of 150?",                       "math", _contains("30")),
    ("m15", "What is 25% of 200?",                       "math", _contains("50")),
    # limit: negative result
    ("m16", "What is 10 - 25?",                          "math", _contains("-15")),
]

# ══════════════════════════════════════════════════════════════════════════════
#  CATEGORY 3 — SENTIMENT CLASSIFICATION  (16 cases)
# ══════════════════════════════════════════════════════════════════════════════
CAT3_SENTIMENT = [
    # base
    ("s01", "Classify the sentiment as positive, negative, or neutral: "
            "'I love this product!'",                    "sentiment", _contains("positive")),
    ("s02", "Classify the sentiment as positive, negative, or neutral: "
            "'This is terrible, I hate it.'",            "sentiment", _contains("negative")),
    ("s03", "Classify the sentiment as positive, negative, or neutral: "
            "'The package arrived on time.'",            "sentiment", _one_of("positive", "neutral")),
    ("s04", "Classify the sentiment as positive, negative, or neutral: "
            "'Battery is great but the screen is fragile.'",
             "sentiment", _one_of("positive", "negative", "neutral")),
    # variants: different phrasing
    ("s05", "Is the sentiment of 'Amazing service!' positive, negative, or neutral?",
             "sentiment", _contains("positive")),
    ("s06", "The review 'Worst purchase ever' is: positive, negative, or neutral?",
             "sentiment", _contains("negative")),
    # variants: label order changed
    ("s07", "Classify as negative, positive, or neutral: 'I highly recommend this!'",
             "sentiment", _contains("positive")),
    ("s08", "Classify as neutral, positive, or negative: 'It was okay, nothing special.'",
             "sentiment", _one_of("neutral", "positive", "negative")),
    # variants: negation
    ("s09", "Classify as positive, negative, or neutral: 'Not bad at all!'",
             "sentiment", _one_of("positive", "neutral")),
    ("s10", "Classify as positive, negative, or neutral: 'I don't dislike it.'",
             "sentiment", _one_of("positive", "neutral")),
    # variants: case
    ("s11", "CLASSIFY AS POSITIVE, NEGATIVE, OR NEUTRAL: 'I love this!'",
             "sentiment", _contains("positive")),
    # variants: format constraint
    ("s12", "In one word (positive/negative/neutral): 'This ruined my day.'",
             "sentiment", _contains("negative")),
    # variants: mixed sentiment
    ("s13", "Classify as positive, negative, or neutral: "
            "'Great concept, poor execution.'",          "sentiment", _one_of("negative", "neutral")),
    # variants: no clear signal (neutral)
    ("s14", "Classify as positive, negative, or neutral: 'The meeting is at 3pm.'",
             "sentiment", _one_of("neutral", "positive", "negative")),
    # variant: noise
    ("s15", "Classify the sentiment as positive, negative, or neutral: "
            "'  I love this product!!  '",               "sentiment", _contains("positive")),
    # variant: multiple exclamation
    ("s16", "Classify as positive, negative, or neutral: 'Horrible!!! Never again!!!!'",
             "sentiment", _contains("negative")),
]

# ══════════════════════════════════════════════════════════════════════════════
#  CATEGORY 4 — SUMMARISATION  (16 cases)
# ══════════════════════════════════════════════════════════════════════════════
_PASSAGE_A = "Solar panels convert sunlight into electricity using photovoltaic cells."
_PASSAGE_B = ("The quick brown fox jumps over the lazy dog. "
              "The dog was sleeping in the yard.")
_PASSAGE_C = ("Scientists have discovered that regular exercise improves cognitive function. "
              "The study involved 1,000 participants over two years.")
_PASSAGE_D = ("Climate change is accelerating. Temperatures have risen 1.2 degrees Celsius "
              "since pre-industrial times. Many species face extinction.")

CAT4_SUMMARY = [
    # base 1-sentence
    ("su01", f"Summarize in one sentence: '{_PASSAGE_A}'",        "summary", _contains("solar")),
    ("su02", f"Summarize in one sentence: '{_PASSAGE_B}'",        "summary", _nonempty),
    ("su03", f"Summarize in one sentence: '{_PASSAGE_C}'",        "summary", _one_of("exercise", "study")),
    ("su04", f"Summarize in one sentence: '{_PASSAGE_D}'",        "summary", _one_of("climate", "temperature")),
    # variant: paraphrase trigger
    ("su05", f"Summarise in one sentence: '{_PASSAGE_A}'",        "summary", _contains("solar")),
    ("su06", f"Provide a one-sentence summary: '{_PASSAGE_C}'",   "summary", _nonempty),
    # variant: explicitly 2 sentences
    ("su07", f"Summarize in two sentences: '{_PASSAGE_C}'",       "summary", _contains("exercise")),
    ("su08", f"Summarize in two sentences: '{_PASSAGE_D}'",       "summary", _one_of("climate", "temperature")),
    # variant: numeric trigger
    ("su09", f"Summarize in 1 sentence: '{_PASSAGE_A}'",          "summary", _contains("solar")),
    ("su10", f"Summarize in 2 sentences: '{_PASSAGE_C}'",         "summary", _nonempty),
    # variant: quote style
    ("su11", 'Summarize in one sentence: "' + _PASSAGE_A + '"',   "summary", _nonempty),
    # variant: no passage (should abstain / go remote)
    ("su12", "Summarize in one sentence.",                         "summary", _nonempty),
    # variant: very short passage
    ("su13", "Summarize in one sentence: 'OK.'",                  "summary", _nonempty),
    # variant: passage with contrast marker
    ("su14", "Summarize in two sentences: 'Exercise improves health. "
             "However, overtraining can cause injury.'",           "summary", _nonempty),
    # variant: passage ends with no period
    ("su15", "Summarize in one sentence: 'The sun rises in the east'",
              "summary", _nonempty),
    # variant: uppercase passage
    ("su16", "SUMMARIZE IN ONE SENTENCE: '" + _PASSAGE_A + "'",  "summary", _nonempty),
]

# ══════════════════════════════════════════════════════════════════════════════
#  CATEGORY 5 — NAMED ENTITY RECOGNITION  (16 cases)
# ══════════════════════════════════════════════════════════════════════════════
CAT5_NER = [
    ("n01", "Extract the email address from: 'Contact us at hello@example.com for help.'",
             "ner", _contains("hello@example.com")),
    ("n02", "Extract the URL from: 'Visit https://example.com/docs for documentation.'",
             "ner", _contains("https://example.com/docs")),
    ("n03", "Extract the email from: 'Reach us at admin@company.org'",
             "ner", _contains("admin@company.org")),
    ("n04", "Extract the URL from: 'See http://test.io/page for details.'",
             "ner", _contains("http://test.io/page")),
    # variant: paraphrase
    ("n05", "What is the email address in: 'Send mail to user@domain.net'?",
             "ner", _contains("user@domain.net")),
    ("n06", "Find the URL in: 'Go to https://docs.python.org/3/ for help.'",
             "ner", _contains("https://docs.python.org/3/")),
    # variant: multiple entities (open-ended — any valid answer)
    ("n07", "Extract all named entities from: 'Satya Nadella announced that Microsoft "
            "will open a research center in Nairobi.'",
             "ner", _one_of("microsoft", "satya", "nadella", "nairobi")),
    ("n08", "Extract named entities from: 'Apple was founded by Steve Jobs in Cupertino.'",
             "ner", _one_of("apple", "steve jobs", "cupertino")),
    # variant: noisy casing
    ("n09", "EXTRACT THE EMAIL FROM: 'Write to info@test.com today.'",
             "ner", _contains("info@test.com")),
    # variant: two emails
    ("n10", "Extract email addresses from: 'Send to a@b.com or c@d.org'",
             "ner", _one_of("a@b.com", "c@d.org")),
    # variant: URL with path
    ("n11", "Extract the URL: 'Download at https://releases.example.com/v1.2/setup.exe'",
             "ner", _contains("https://releases.example.com/v1.2/setup.exe")),
    # variants: organization
    ("n12", "Extract the organization name from: 'Google acquired YouTube in 2006.'",
             "ner", _one_of("google", "youtube")),
    ("n13", "Extract the company name: 'Amazon was founded by Jeff Bezos.'",
             "ner", _one_of("amazon", "jeff bezos")),
    # variant: no entity present
    ("n14", "Extract email addresses from: 'Please contact the support team.'",
             "ner", _nonempty),
    # variant: person name
    ("n15", "Extract the person's name from: 'The CEO, Lisa Thompson, announced layoffs.'",
             "ner", _one_of("lisa", "thompson")),
    # variant: date entity
    ("n16", "Extract the date from: 'The event is on March 15, 2025.'",
             "ner", _one_of("march 15", "march", "2025")),
]

# ══════════════════════════════════════════════════════════════════════════════
#  CATEGORY 6 — CODE DEBUGGING  (16 cases)
# ══════════════════════════════════════════════════════════════════════════════
# No local solver → remote required in all modes
CAT6_CODE_DEBUG = [
    ("cd01", "Fix the bug: def add(a, b): return a - b",            "code_debug", _nonempty),
    ("cd02", "Fix the bug: def multiply(x, y): return x + y",       "code_debug", _nonempty),
    ("cd03", "Find and fix the off-by-one error:\n"
             "for i in range(1, n):\n    print(i)",                 "code_debug", _nonempty),
    ("cd04", "Fix the bug in: def average(lst): return sum(lst) / len(lst) + 1",
              "code_debug", _nonempty),
    ("cd05", "Fix the Python function:\n"
             "def is_palindrome(s):\n    return s == s[:-1]",       "code_debug", _nonempty),
    ("cd06", "Fix the bug:\n"
             "def count_vowels(s):\n    return len([c for c in s if c in 'aeiou'])\n"
             "print(count_vowels('Hello'))",                        "code_debug", _nonempty),
    ("cd07", "Debug this function (returns wrong type):\n"
             "def double(x): return str(x * 2)",                   "code_debug", _nonempty),
    ("cd08", "Fix: def factorial(n):\n    if n == 0: return 1\n"
             "    return n * factorial(n + 1)",                     "code_debug", _nonempty),
    # variants: paraphrase
    ("cd09", "Correct the error in: def subtract(a, b): return a + b",
              "code_debug", _nonempty),
    ("cd10", "This function has a bug. Fix it:\n"
             "def square(x): return x + x",                        "code_debug", _nonempty),
    # variants: language hint changed
    ("cd11", "Fix the logic bug:\n"
             "def max_of_two(a, b):\n    return a if a < b else b", "code_debug", _nonempty),
    ("cd12", "Fix the comparison bug:\n"
             "def is_even(n): return n % 2 == 1",                  "code_debug", _nonempty),
    # variants: missing info / open-ended
    ("cd13", "This Python code has a bug. Fix it:\n"
             "result = []\nfor i in range(10):\n    result.append(i * 2)",
              "code_debug", _nonempty),
    ("cd14", "Fix the IndexError:\n"
             "lst = [1, 2, 3]\nprint(lst[3])",                     "code_debug", _nonempty),
    # limit: already correct (should identify no bug)
    ("cd15", "Find the bug (if any):\n"
             "def identity(x): return x",                          "code_debug", _nonempty),
    ("cd16", "Fix or confirm correct:\n"
             "def noop(): pass",                                    "code_debug", _nonempty),
]

# ══════════════════════════════════════════════════════════════════════════════
#  CATEGORY 7 — LOGICAL / DEDUCTIVE REASONING  (16 cases)
# ══════════════════════════════════════════════════════════════════════════════
CAT7_LOGIC = [
    # base assignment
    ("l01", "Three friends Sam, Jo, Lee each own a different pet: cat, dog, bird. "
            "Sam does not own the bird. Jo owns the dog. Who owns the cat?",
             "logic", _contains("sam")),
    ("l02", "Alice, Bob, Carol each live in a different city: Paris, London, Tokyo. "
            "Alice lives in Paris. Bob does not live in London. Where does Carol live?",
             "logic", _contains("london")),
    ("l03", "Four people: Ann, Ben, Cal, Dan stand in a row. "
            "Ann is before Ben. Cal is after Ben. Dan is last. "
            "What position is Ann?",
             "logic", _one_of("first", "1", "position 1")),
    ("l04", "X, Y, Z each prefer a different colour: red, blue, green. "
            "X does not prefer red. Y prefers blue. What does Z prefer?",
             "logic", _contains("red")),
    # variants: name change
    ("l05", "Three colleagues Ada, Ryo, Kim each use a different tool: git, docker, vim. "
            "Ada does not use vim. Ryo uses docker. Who uses vim?",
             "logic", _contains("kim")),
    ("l06", "Players A, B, C each scored a different rank: 1st, 2nd, 3rd. "
            "A is not 1st. B is 2nd. What rank is C?",
             "logic", _one_of("1st", "first", "1")),
    # variants: order changed
    ("l07", "Jo owns the dog. Sam does not own the bird. "
            "Sam, Jo, Lee each own one of: cat, dog, bird. Who owns the bird?",
             "logic", _contains("lee")),
    # variants: more constraints
    ("l08", "Five items in a row: apple, book, cup, disk, egg. "
            "Apple is before book. Cup is between book and disk. Egg is last. "
            "What item is first?",
             "logic", _contains("apple")),
    # variants: negation
    ("l09", "X, Y, Z must each choose one of A, B, C (all different). "
            "Z does not choose A. Y does not choose B. X chooses C. "
            "What does Z choose?",
             "logic", _contains("b")),
    # variants: paraphrase
    ("l10", "There are three boxes: red, green, blue. Each holds one item: ball, cube, ring. "
            "The red box does not hold the ball. The green box holds the cube. "
            "What does the red box hold?",
             "logic", _contains("ring")),
    # variant: categorical syllogism
    ("l11", "All mammals are warm-blooded. Whales are mammals. Are whales warm-blooded?",
             "logic", _one_of("yes", "warm-blooded", "true")),
    ("l12", "No fish are mammals. Salmon is a fish. Is salmon a mammal?",
             "logic", _one_of("no", "not a mammal", "false")),
    # variant: open-ended inference
    ("l13", "If it rains, the ground gets wet. The ground is wet. Did it necessarily rain?",
             "logic", _one_of("not necessarily", "no", "other causes")),
    # variant: multi-step
    ("l14", "Ann is taller than Bob. Bob is taller than Cal. Is Ann taller than Cal?",
             "logic", _one_of("yes", "ann is taller")),
    # limit: unsolvable
    ("l15", "Two people flip coins. What is the probability both land heads?",
             "logic", _one_of("0.25", "25%", "1/4", "one in four")),
    # limit: borderline
    ("l16", "X is older than Y. Y is older than Z. X is older than Z. True or false?",
             "logic", _one_of("true", "yes", "correct")),
]

# ══════════════════════════════════════════════════════════════════════════════
#  CATEGORY 8 — CODE GENERATION  (16 cases)
# ══════════════════════════════════════════════════════════════════════════════
# No local solver → remote required in all modes
CAT8_CODE_GEN = [
    ("cg01", "Write a Python function that returns the maximum of two numbers.",
              "code_gen", _nonempty_code),
    ("cg02", "Write a Python function that returns only even numbers from a list.",
              "code_gen", _nonempty_code),
    ("cg03", "Write a Python function that reverses a string.",          "code_gen", _nonempty_code),
    ("cg04", "Write a Python function that checks if a number is prime.", "code_gen", _nonempty_code),
    ("cg05", "Write a Python function that flattens a nested list.",      "code_gen", _nonempty_code),
    ("cg06", "Write a Python function that counts character frequency in a string.",
              "code_gen", _nonempty_code),
    ("cg07", "Write a Python function that converts Celsius to Fahrenheit.",
              "code_gen", _nonempty_code),
    ("cg08", "Write a Python function that computes the factorial of n.",  "code_gen", _nonempty_code),
    # variants: paraphrase
    ("cg09", "Implement a Python function to find the larger of two numbers.",
              "code_gen", _nonempty_code),
    ("cg10", "Create a Python function to filter even integers from a list.",
              "code_gen", _nonempty_code),
    # variants: output constraint
    ("cg11", "Write a Python function (one-liner) that returns the absolute value of x.",
              "code_gen", _nonempty_code),
    ("cg12", "Write a Python function with docstring that sorts a list in descending order.",
              "code_gen", _nonempty_code),
    # variants: slightly different task
    ("cg13", "Write a Python function that returns the minimum of a list.",
              "code_gen", _nonempty_code),
    ("cg14", "Write a Python function that removes duplicates from a list preserving order.",
              "code_gen", _nonempty_code),
    # limit: trivial
    ("cg15", "Write a Python function that always returns None.",          "code_gen", _nonempty_code),
    # limit: lambda-acceptable
    ("cg16", "Write a Python function that takes two strings and returns their concatenation.",
              "code_gen", _nonempty_code),
]

# ── Assemble all cases ────────────────────────────────────────────────────────
ALL_CASES = (
    CAT1_FACTUAL + CAT2_MATH + CAT3_SENTIMENT + CAT4_SUMMARY +
    CAT5_NER + CAT6_CODE_DEBUG + CAT7_LOGIC + CAT8_CODE_GEN
)
assert len(ALL_CASES) == 128, f"Expected 128 cases, got {len(ALL_CASES)}"

CATEGORY_NAMES = {
    "factual": "1.Factual", "math": "2.Math", "sentiment": "3.Sentiment",
    "summary": "4.Summary", "ner": "5.NER",
    "code_debug": "6.CodeDebug", "logic": "7.Logic", "code_gen": "8.CodeGen",
}


# ── Grader ────────────────────────────────────────────────────────────────────

def _grade(answer: str, grader) -> bool:
    if answer.startswith("[error]") or "[dry-run]" in answer:
        return False
    if not answer.strip():
        return False
    if callable(grader):
        return grader(answer)
    return grader.lower() in answer.lower()


# ── Surface runners ───────────────────────────────────────────────────────────

def _run_surface(surface: str) -> list[dict]:
    """Run all 128 cases under a named surface configuration."""
    import app.router.local_loop as ll
    from app.router.local_loop import LocalLoopResult, LocalMode

    # Neutralise real Fireworks
    original_key = os.environ.pop("FIREWORKS_API_KEY", None)
    original_mode = os.environ.get("TRACK1_LOCAL_MODE")

    def _restore():
        if original_key:
            os.environ["FIREWORKS_API_KEY"] = original_key
        if original_mode is not None:
            os.environ["TRACK1_LOCAL_MODE"] = original_mode
        elif "TRACK1_LOCAL_MODE" in os.environ:
            del os.environ["TRACK1_LOCAL_MODE"]

    if surface == "BASELINE_CURRENT":
        os.environ.pop("TRACK1_LOCAL_MODE", None)
        # Disable the loop by patching run_local_loop to always abstain
        original_loop = ll.run_local_loop
        def _disabled_loop(prompt, *, mode, global_deadline=None, remaining_tasks=1):
            return LocalLoopResult(
                final_candidate=None, final_status="ABSTAINED",
                strategies_attempted=[], candidates_generated=0,
                local_elapsed_ms=0.0, termination_reason="baseline_disabled",
                remote_required=(mode != LocalMode.ZERO),
                mode=mode.value, progress_trace=[],
                task_soft_budget_s=27.0, local_budget_s=21.0,
                remote_reserve_s=6.0 if mode != LocalMode.ZERO else 0.0,
            )
        ll.run_local_loop = _disabled_loop
    elif surface == "LOCAL_LOOP_SAFE":
        os.environ.pop("TRACK1_LOCAL_MODE", None)
        original_loop = None
    elif surface == "LOCAL_LOOP_ZERO":
        os.environ["TRACK1_LOCAL_MODE"] = "ZERO"
        original_loop = None
    else:
        raise ValueError(f"Unknown surface: {surface}")

    ctx = RuntimeContext(
        allowed_models=["accounts/fireworks/models/gpt-oss-120b"])
    ctx.tasks_remaining = len(ALL_CASES)
    results = []

    try:
        for idx, (task_id, prompt, category, grader) in enumerate(ALL_CASES):
            ctx.tasks_remaining = len(ALL_CASES) - idx
            t0 = time.perf_counter()
            res = resolve_task({"task_id": task_id, "prompt": prompt}, ctx)
            elapsed_ms = (time.perf_counter() - t0) * 1000
            answer = res.get("answer", "")
            correct = _grade(answer, grader)
            remote_req = res.get("route") == "fireworks" or (
                surface == "LOCAL_LOOP_SAFE" and res.get("remote_required", False))
            results.append({
                "task_id": task_id,
                "category": category,
                "surface": surface,
                "route": res.get("route"),
                "answer": answer,
                "correct": correct,
                "remote_required": remote_req,
                "local_candidate_valid": res.get("local_candidate_valid", False),
                "resolution_status": res.get("final_resolution_status"),
                "elapsed_ms": round(elapsed_ms, 1),
            })
    finally:
        if surface == "BASELINE_CURRENT" and original_loop is not None:
            ll.run_local_loop = original_loop
        _restore()

    return results


# ── Metrics ───────────────────────────────────────────────────────────────────

def _compute_metrics(results: list[dict]) -> dict:
    total = len(results)
    correct = sum(1 for r in results if r["correct"])
    remote_required = sum(1 for r in results if r["remote_required"])
    local_valid = sum(1 for r in results if r["local_candidate_valid"])
    local_incorrect = sum(1 for r in results
                          if r["local_candidate_valid"] and not r["correct"])
    false_local = sum(1 for r in results
                      if r["local_candidate_valid"] and not r["correct"]
                      and not r["remote_required"])
    unresolved = sum(1 for r in results
                     if not r["correct"] and not r["remote_required"])
    max_lat = max((r["elapsed_ms"] for r in results), default=0)
    total_rt = sum(r["elapsed_ms"] for r in results) / 1000

    by_cat: dict = {}
    for r in results:
        cat = r["category"]
        if cat not in by_cat:
            by_cat[cat] = {"total": 0, "correct": 0, "remote_required": 0, "local_valid": 0}
        by_cat[cat]["total"] += 1
        if r["correct"]:
            by_cat[cat]["correct"] += 1
        if r["remote_required"]:
            by_cat[cat]["remote_required"] += 1
        if r["local_candidate_valid"]:
            by_cat[cat]["local_valid"] += 1

    est_tokens = remote_required * LIVE_TOKENS_PER_REMOTE_CALL

    return {
        "TOTAL_TASKS": total,
        "CORRECT": correct,
        "ACCURACY": round(correct / total * 100, 1) if total else 0,
        "LOCAL_VALID": local_valid,
        "LOCAL_ZERO_TOKEN_TASKS": local_valid,
        "LOCAL_CLOSURE_RATE_PERCENT": round(local_valid / total * 100, 1) if total else 0,
        "LOCAL_INCORRECT": local_incorrect,
        "FALSE_LOCAL_CLOSURES": false_local,
        "REMOTE_REQUIRED": remote_required,
        "REMOTE_AVOIDANCE_RATE_PERCENT": round(
            (total - remote_required) / total * 100, 1) if total else 0,
        "ESTIMATED_FIREWORKS_TOTAL_TOKENS": round(est_tokens, 0),
        "ESTIMATION_BASELINE_TOKENS_PER_CALL": LIVE_TOKENS_PER_REMOTE_CALL,
        "ESTIMATION_FORMULA": f"REMOTE_REQUIRED × {LIVE_TOKENS_PER_REMOTE_CALL}",
        "TOKENS_PER_TOTAL_TASK_ESTIMATED": round(est_tokens / total, 1) if total else 0,
        "UNRESOLVED": unresolved,
        "MAX_TASK_LATENCY_MS": round(max_lat, 1),
        "TOTAL_RUNTIME_S": round(total_rt, 2),
        "per_category": {
            k: {
                "correct": v["correct"], "total": v["total"],
                "accuracy": round(v["correct"] / v["total"] * 100, 1),
                "remote_required": v["remote_required"],
                "local_valid": v["local_valid"],
            }
            for k, v in by_cat.items()
        },
    }


# ── Delta report ──────────────────────────────────────────────────────────────

def _delta(base: dict, new: dict, label: str) -> dict:
    return {
        "vs": label,
        "LOCAL_CLOSURE_RATE_DELTA": round(
            new["LOCAL_CLOSURE_RATE_PERCENT"] - base["LOCAL_CLOSURE_RATE_PERCENT"], 1),
        "REMOTE_REQUIRED_DELTA": new["REMOTE_REQUIRED"] - base["REMOTE_REQUIRED"],
        "ESTIMATED_TOKEN_DELTA": round(
            new["ESTIMATED_FIREWORKS_TOTAL_TOKENS"] - base["ESTIMATED_FIREWORKS_TOTAL_TOKENS"], 0),
        "ACCURACY_DELTA": round(new["ACCURACY"] - base["ACCURACY"], 1),
        "LATENCY_DELTA_MS": round(new["MAX_TASK_LATENCY_MS"] - base["MAX_TASK_LATENCY_MS"], 1),
    }


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> int:
    surfaces = ["BASELINE_CURRENT", "LOCAL_LOOP_SAFE", "LOCAL_LOOP_ZERO"]
    all_results: dict[str, list[dict]] = {}
    all_metrics: dict[str, dict] = {}

    for surface in surfaces:
        print(f"\nRunning {surface} ({len(ALL_CASES)} tasks)…", flush=True)
        t0 = time.perf_counter()
        results = _run_surface(surface)
        elapsed = time.perf_counter() - t0
        m = _compute_metrics(results)
        all_results[surface] = results
        all_metrics[surface] = m
        print(f"  Done in {elapsed:.1f}s — "
              f"CORRECT={m['CORRECT']}/{m['TOTAL_TASKS']} "
              f"ACC={m['ACCURACY']}% "
              f"LOCAL={m['LOCAL_VALID']} "
              f"REMOTE={m['REMOTE_REQUIRED']} "
              f"FALSE_LOCAL={m['FALSE_LOCAL_CLOSURES']}")

    # ── TRACK1_TOKEN_SCOREBOARD ──────────────────────────────────────────────
    print("\n" + "=" * 72)
    print("TRACK1_TOKEN_SCOREBOARD - Hidden-like benchmark (128 tasks, dry-run)")
    print("=" * 72)
    for surface in surfaces:
        m = all_metrics[surface]
        print(f"\nSURFACE: {surface}")
        for k, v in m.items():
            if k == "per_category":
                continue
            print(f"  {k:<45} {v}")
        print("  Per-category accuracy:")
        for cat, cv in m["per_category"].items():
            cname = CATEGORY_NAMES.get(cat, cat)
            print(f"    {cname:<20} {cv['correct']}/{cv['total']} "
                  f"({cv['accuracy']}%) "
                  f"local={cv['local_valid']} remote={cv['remote_required']}")

    # ── Delta vs baseline ────────────────────────────────────────────────────
    base = all_metrics["BASELINE_CURRENT"]
    print("\n-- Deltas vs BASELINE -----------------------------------------------")
    for surface in ["LOCAL_LOOP_SAFE", "LOCAL_LOOP_ZERO"]:
        d = _delta(base, all_metrics[surface], "BASELINE_CURRENT")
        print(f"\n  {surface}:")
        for k, v in d.items():
            if k == "vs":
                continue
            print(f"    {k:<45} {v:+}")

    # -- ZERO criteria check --------------------------------------------------
    zm = all_metrics["LOCAL_LOOP_ZERO"]
    bm = all_metrics["BASELINE_CURRENT"]
    sm = all_metrics["LOCAL_LOOP_SAFE"]
    zero_criteria = {
        "remote_calls_zero":       zm["REMOTE_REQUIRED"] == 0,
        "zero_acc_gte_safe_acc":   zm["ACCURACY"] >= sm["ACCURACY"],
        "zero_acc_gte_base_acc":   zm["ACCURACY"] >= bm["ACCURACY"],
        "incorrect_local_zero":    zm["LOCAL_INCORRECT"] == 0,
        "false_local_closures_zero": zm["FALSE_LOCAL_CLOSURES"] == 0,
        "max_latency_lt_30s":      zm["MAX_TASK_LATENCY_MS"] < 30_000,
        "total_runtime_lt_10min":  zm["TOTAL_RUNTIME_S"] < 600,
    }
    all_pass = all(zero_criteria.values())
    print("\n-- ZERO_TOKEN_CANDIDATE criteria ------------------------------------")
    for k, v in zero_criteria.items():
        print(f"  {'PASS' if v else 'FAIL'}  {k}")
    print(f"\nZERO_TOKEN_CANDIDATE = {'YES' if all_pass else 'NO'}")

    # -- Safe loop selection criteria -----------------------------------------
    safe_criteria = {
        "safe_acc_gte_base_acc":     sm["ACCURACY"] >= bm["ACCURACY"],
        "remote_required_lt_base":   sm["REMOTE_REQUIRED"] < bm["REMOTE_REQUIRED"],
        "false_local_closures_zero": sm["FALSE_LOCAL_CLOSURES"] == 0,
        "incorrect_local_zero":      sm["LOCAL_INCORRECT"] == 0,
    }
    safe_selected = all(safe_criteria.values())
    print("\n-- LOCAL_LOOP_SAFE_SELECTED criteria ---------------------------------")
    for k, v in safe_criteria.items():
        print(f"  {'PASS' if v else 'FAIL'}  {k}")
    print(f"\nLOCAL_LOOP_SAFE_SELECTED = {'YES' if safe_selected else 'NO'}")

    # Save detailed results
    out_dir = ROOT / "results" / "hidden_like"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "benchmark_results.json").write_text(
        json.dumps({"surfaces": all_results, "metrics": all_metrics}, indent=2,
                   ensure_ascii=False, default=str),
        encoding="utf-8",
    )
    print(f"\nDetailed results -> {out_dir / 'benchmark_results.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
