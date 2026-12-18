"""Seal reference evidence before invoking the X60 native producers."""
import csv
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
X59 = HERE.parent / "x59-isolated"
REFERENCE = HERE / "lexical_reference_v2.json"
SEAL = HERE / "lexical_seal_v2.json"
FAMILIES = {"vocabulary", "morphology"}


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def written_words(text, language):
    start = None
    for i, char in enumerate(text + " "):
        if char.isalpha() or (char in "'’" and start is not None and text[i+1:i+2].isalpha()):
            if start is None:
                start = i
        elif start is not None:
            word=text[start:i]
            prefix, apostrophe, suffix=word.replace("?","'").partition("'")
            if language=="fr" and apostrophe and suffix and prefix.lower() in ("l","j","n","m","t","s","d","c","qu"):
                cut=start+len(prefix)+1
                yield text[start:cut], [start,cut]
                yield text[cut:i], [cut,i]
            else:
                yield word, [start,i]
            start = None


def english_reference(word):
    # Closed written paradigms: number here is agreement, not referent count.
    grammar = {
        "the":[("determiner","","")], "a":[("determiner","","sg")], "an":[("determiner","","sg")],
        "this":[("determiner","","sg"),("pronoun","","sg")],
        "that":[("determiner","","sg"),("pronoun","","sg")],
        "these":[("determiner","","pl"),("pronoun","","pl")],
        "those":[("determiner","","pl"),("pronoun","","pl")],
        "i":[("pronoun","1","sg")], "you":[("pronoun","2","")],
        "he":[("pronoun","3","sg")], "she":[("pronoun","3","sg")], "it":[("pronoun","3","sg")],
        "we":[("pronoun","1","pl")], "they":[("pronoun","3","pl")],
    }
    return [dict(surface_form=word,lemma=word,lang="en",pos=pos,mood="",tense="",person=person,
                 number=number,gender="",morpho_tag="",source_id="native_en_closed_class")
            for pos,person,number in grammar.get(word,())]


def seal():
    db = Path(read(HERE.parent / "x58-isolated/evals/x58/X58_MANIFEST.json")["corpus_readonly_path"])
    assert sha(db) == "a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd"
    locked = read(X59 / "FINAL_SEAL.json")["file_sha256"]
    manifest = read(X59 / "X59_FINAL_MANIFEST.json")
    assert all(sha(X59 / name) == digest for name, digest in manifest.items())
    with sqlite3.connect(db.as_uri() + "?mode=ro&immutable=1", uri=True) as ref:
        ref.row_factory = sqlite3.Row

        @lru_cache
        def senses(lemma, lang):
            result = []
            for row in ref.execute("SELECT * FROM senses WHERE lemma=? AND lang=?", (lemma, lang)):
                out = {key: row[key] or "" for key in ("lemma","lang","pos","sense_id","definition","source_id")}
                out.update({key: json.loads(row[key] or "[]") for key in ("synonyms","antonyms")})
                result.append(out)
            return result

        @lru_cache
        def forms(surface, lang):
            columns = ("surface_form","lemma","lang","pos","mood","tense","person","number","gender","morpho_tag","source_id")
            exact = list(ref.execute("SELECT * FROM inflections WHERE lang=? AND surface_form=?", (lang, surface)))
            if not exact and surface != surface.lower():
                return forms(surface.lower(), lang)
            return [dict(zip(columns, row)) for row in sorted({tuple(r[k] or "" for k in columns) for r in exact})]

        cases = []
        for name, digest in sorted(locked.items()):
            if not any(name.endswith("_" + family + ".jsonl") for family in FAMILIES):
                continue
            source = X59 / "generated/x59" / name
            assert sha(source) == digest
            for line in source.read_text(encoding="utf8").splitlines():
                case = json.loads(line)
                units = []
                lang = case["language"]
                for surface, span in written_words(case["text"],lang):
                    analyses = forms(surface.replace("?","'") if lang=="fr" else surface, lang)
                    if not analyses and lang=="en":
                        analyses = english_reference(surface.lower())
                    unit = dict(surface=surface, span=span, analyses=analyses)
                    if case["family"] == "vocabulary":
                        unit["senses"] = [s for lemma in sorted({a["lemma"] for a in analyses}) for s in senses(lemma, lang)]
                    units.append(unit)
                cases.append({**{key:case[key] for key in ("id","family","language","series","text")}, "units":units})
    assert len(cases) == 1200
    with REFERENCE.open("x", encoding="utf8") as f:
        json.dump(cases, f, ensure_ascii=False)
    with SEAL.open("x", encoding="utf8") as f:
        json.dump({"reference":sha(REFERENCE), "source_bundle":read(X59/"FINAL_SEAL.json")["bundle_sha256"],
                   "corpus_sha256":sha(db), "oracle":sha(Path(__file__))}, f, indent=2)


def canonical(unit):
    return {key:sorted(json.dumps(row, sort_keys=True, ensure_ascii=False) for row in val)
            if key in {"analyses","senses"} else val for key,val in unit.items()}


def score():
    assert read(SEAL)["reference"] == sha(REFERENCE)
    assert read(SEAL)["oracle"] == sha(Path(__file__))
    import bootstrap
    from brody.linguistic.native_lexical_text import analyze_lexical_text
    rows = []
    for case in read(REFERENCE):
        units = case["units"]
        observed = analyze_lexical_text(case["text"], language=case["language"], include_senses=case["family"]=="vocabulary")
        expected = list(map(canonical, units))
        result = list(map(canonical, observed))
        missing = sorted({u["surface"] for u in units if not u["analyses"]})
        matches = sum(a == b for a,b in zip(expected,result))
        status = ("HOLD" if missing else "PASS") if expected == result else "PARTIAL" if matches else "FAIL"
        rows.append({**{k:case[k] for k in ("id","family","language","series")},
                     "status":status, "cause":"CORPUS_FORM_UNATTESTED: " + " ".join(missing) if missing else ""})
    write("lexical_results_v2.csv",rows)
    print(Counter((r["family"],r["language"],r["status"]) for r in rows))


def write(name, rows):
    with (HERE / name).open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    {"seal":seal, "score":score}[sys.argv[1]]()
