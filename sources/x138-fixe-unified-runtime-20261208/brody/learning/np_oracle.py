"""Scope: head and determiner of generated simple prenominal subject NPs."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import bootstrap
from brody.linguistic.french_grammar import parse_utterance

HERE = Path(__file__).resolve().parent


def expected_slots(row):
    text = row["text"]
    clauses = row["tree"]["clauses"]
    features = row["oracle"]["features"]
    if len(clauses) != len(features) or not features:
        return None
    slots = []
    for clause, feature in zip(clauses, features, strict=True):
        shape = clause["subject"].get("shape", "")
        if shape != "BARE" and not shape.startswith("MODIFIED_"):
            return None
        if clause["subject"].get("determiner") not in {"DEFINITE", "DEMONSTRATIVE"}:
            return None
        if feature["noun_kind"] != "NP" or feature["voice"] != "ACTIVE":
            return None
        start, end = feature["subject_span"]
        surface = text[start:end]
        parts = list(re.finditer(r"[^\W\d_]+", surface))
        modifiers = 0 if shape == "BARE" else len(shape.removeprefix("MODIFIED_").split("_"))
        if len(parts) != 2 + modifiers or " ".join(p[0] for p in parts) != surface:
            return None
        det, head = parts[0], parts[-1]
        slots.append({
            "subject": [start, end], "predicate": feature["head_span"],
            "determiner": [start + det.start(), start + det.end()],
            "head": [start + head.start(), start + head.end()],
            "modifiers": [[start + p.start(), start + p.end()] for p in parts[1:-1]],
        })
    return slots


def check_slots(expected, analysis, *, modifiers=False):
    groups = {g["id"]: g for g in analysis.get("groups", [])}
    tokens = {t["id"]: t for t in analysis.get("tokens", [])}
    from scorer import _predicate_head

    for slot in expected:
        matching = []
        for dep in analysis.get("dependencies", []):
            if dep["relation"] != "SUBJECT":
                continue
            noun = groups.get(dep["dependent"], {})
            predicate = groups.get(dep["head"], {})
            if (noun.get("kind") == "NP" and noun["span"] == slot["subject"]
                    and _predicate_head(predicate, tokens) == tuple(slot["predicate"])):
                matching.append(noun)
        if len(matching) != 1:
            return False
        noun = matching[0]
        head_token = tokens.get(noun.get("head_token_ref"), {})
        if head_token.get("span") != slot["head"]:
            return False
        if not any(t["span"] == slot["determiner"] and t.get("selected_nature") == "DETERMINER"
                   for t in tokens.values()):
            return False
        if modifiers:
            observed = [
                groups[d["dependent"]]["span"] for d in analysis["dependencies"]
                if d.get("relation") == "MODIFIER" and d.get("head") == noun["id"]
                and groups.get(d.get("dependent"), {}).get("kind") == "ADJP"
            ]
            if sorted(observed) != slot["modifiers"]:
                return False
    return True


def main():
    data = HERE / "generated/x31"
    files = sorted(data.glob("series*_noun_groups.jsonl"))
    reference = []
    for file in files:
        with file.open(encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                reference.append((row, expected_slots(row)))
    assert len(reference) == 600
    output = HERE / "x31-combined"
    output.mkdir(exist_ok=True)
    manifest = output / "np_head_determiner_oracle.json"
    payload = {"scope": "generated prenominal subject NP head and determiner, with exact outer subject-to-head edge and FR ADJP scope",
               "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "input_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
               "gold": {row["id"]: slots for row, slots in reference}}
    with manifest.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, indent=2)
    print("NP oracle", hashlib.sha256(manifest.read_bytes()).hexdigest(), flush=True)
    cells = defaultdict(Counter)
    modifiers = defaultdict(Counter)
    for row, slots in reference:
        status = "HOLD"
        if slots:
            analysis = parse_utterance(row["text"], language=row["language"]).structural_analysis or {}
            status = "PASS" if check_slots(slots, analysis) else "FAIL"
        cells[row["language"], row["series"]][status] += 1
        if row["language"] == "fr":
            extended = "HOLD" if not slots else "PASS" if check_slots(slots, analysis, modifiers=True) else "FAIL"
            modifiers[row["series"]][extended] += 1
    with (output / "np_head_determiner.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["language", "series", "PASS", "FAIL", "HOLD", "family_status"])
        for key, value in sorted(cells.items()):
            writer.writerow([*key, value["PASS"], value["FAIL"], value["HOLD"], "HOLD"])
    with (output / "np_adjectival_dependencies_fr.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["series", "PASS", "FAIL", "HOLD", "family_status"])
        for series, value in sorted(modifiers.items()):
            writer.writerow([series, value["PASS"], value["FAIL"], value["HOLD"], "HOLD"])
    print(dict(cells))
    print(dict(modifiers))


if __name__ == "__main__":
    main()
