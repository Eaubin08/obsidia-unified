"""Read-only aggregate audit for the local P6-R1 French resources.

This utility emits aggregate coverage and integrity metadata only. It never
prints lexical forms, pronunciations, or evaluation rows and never writes to
the source resources or canonical SQLite corpus.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import sqlite3
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


DEFAULT_TEI = Path("docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei")
DEFAULT_LEXIK = Path(
    "docs/evidence/p6_v_20261106/references/lexik_1_0/lexik_formes_mots.tsv.gz"
)
DEFAULT_DB = Path("data/linguistic_corpus/lexicon.db")
TEI_NS = {"tei": "http://www.tei-c.org/ns/1.0"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def freedict_summary(path: Path) -> tuple[dict[str, Any], set[str]]:
    root = ET.parse(path).getroot()
    entries = root.findall(".//tei:entry", TEI_NS)
    forms: set[str] = set()
    pronounced_forms: set[str] = set()
    pron_count = 0
    entries_without_pronunciation = 0
    extra_pronunciations = 0
    notation_attribute_count = 0
    for entry in entries:
        orthographies = [
            (node.text or "").strip()
            for node in entry.findall("./tei:form/tei:orth", TEI_NS)
            if (node.text or "").strip()
        ]
        pronunciations = [
            (node.text or "").strip()
            for node in entry.findall(".//tei:pron", TEI_NS)
            if (node.text or "").strip()
        ]
        if orthographies:
            normalized = orthographies[0].casefold()
            forms.add(normalized)
            if pronunciations:
                pronounced_forms.add(normalized)
        pron_count += len(pronunciations)
        if not pronunciations:
            entries_without_pronunciation += 1
        extra_pronunciations += max(0, len(pronunciations) - 1)
        notation_attribute_count += sum(
            any(key.rsplit("}", 1)[-1].lower() in {"notation", "xml:lang", "lang"} for key in node.attrib)
            for node in entry.findall(".//tei:pron", TEI_NS)
        )
    return (
        {
            "entry_count": len(entries),
            "unique_surface_forms_casefold": len(forms),
            "unique_pronounced_surface_forms_casefold": len(pronounced_forms),
            "pronunciation_element_count": pron_count,
            "entries_without_pronunciation": entries_without_pronunciation,
            "additional_pronunciation_elements_beyond_first_per_entry": extra_pronunciations,
            "pronunciation_elements_with_notation_or_language_attribute": notation_attribute_count,
            "sha256": sha256(path),
            "bytes": path.stat().st_size,
        },
        forms,
    )


def lexik_summary(path: Path) -> tuple[dict[str, Any], set[str]]:
    forms: set[str] = set()
    pronounced_forms: set[str] = set()
    lemmas: set[str] = set()
    row_count = 0
    rows_with_pronunciation = 0
    confidence_counts: dict[str, int] = {}
    with gzip.open(path, "rt", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            row_count += 1
            orthography = row.get("ortho", "").strip()
            lemma = row.get("lemme", "").strip()
            pronunciation = row.get("phone", "").strip()
            confidence = row.get("confiance", "").strip()
            if orthography:
                forms.add(orthography.casefold())
                if pronunciation:
                    pronounced_forms.add(orthography.casefold())
                    rows_with_pronunciation += 1
            if lemma:
                lemmas.add(lemma.casefold())
            if confidence:
                confidence_counts[confidence] = confidence_counts.get(confidence, 0) + 1
    return (
        {
            "row_count": row_count,
            "unique_surface_forms_casefold": len(forms),
            "unique_pronounced_surface_forms_casefold": len(pronounced_forms),
            "pronounced_analysis_rows": rows_with_pronunciation,
            "unique_lemmas_casefold": len(lemmas),
            "confidence_analysis_row_counts": dict(sorted(confidence_counts.items())),
            "sha256": sha256(path),
            "bytes": path.stat().st_size,
        },
        forms,
    )


def sqlite_summary(path: Path) -> dict[str, Any]:
    uri = f"file:{path.resolve().as_posix()}?mode=ro"
    with sqlite3.connect(uri, uri=True) as connection:
        table_names = [
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            )
        ]
        columns = {
            name: [row[1] for row in connection.execute(f'PRAGMA table_info("{name}")')]
            for name in table_names
        }
    phonetic_columns = [
        f"{table}.{column}"
        for table, names in columns.items()
        for column in names
        if any(token in column.casefold() for token in ("phon", "phone", "pron", "syll"))
    ]
    return {
        "sha256": sha256(path),
        "bytes": path.stat().st_size,
        "table_names": table_names,
        "phonetic_related_columns": phonetic_columns,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tei", type=Path, default=DEFAULT_TEI)
    parser.add_argument("--lexik", type=Path, default=DEFAULT_LEXIK)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    for label, path in (("tei", args.tei), ("lexik", args.lexik), ("db", args.db)):
        if not path.is_file():
            parser.error(f"{label} input is not available at the declared local path")

    freedict, freedict_forms = freedict_summary(args.tei)
    lexik, lexik_forms = lexik_summary(args.lexik)
    intersection = len(freedict_forms & lexik_forms)
    result = {
        "audit": "P6-R1 descriptive local coverage; not a quality ranking",
        "normalization": "Unicode casefold only; no accent stripping or punctuation rewriting",
        "freedict": freedict,
        "lexik_evaluation_only": lexik,
        "surface_intersection": {
            "casefold_exact_form_count": intersection,
            "freedict_forms_covered_by_lexik_percent": round(
                100 * intersection / len(freedict_forms), 4
            )
            if freedict_forms
            else None,
            "lexik_forms_covered_by_freedict_percent": round(
                100 * intersection / len(lexik_forms), 6
            )
            if lexik_forms
            else None,
        },
        "canonical_sqlite": sqlite_summary(args.db),
        "privacy": "No individual forms, lemmas, or pronunciations emitted.",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
