"""Isolated, consultative reader for the pinned Lexique 4.00 TSV.

This module does not import or modify P1, FreeDict, SENS, SQLite, or runtime
routes. Phonological strings are returned exactly as stored and are not decoded.
"""
from __future__ import annotations

import csv
import hashlib
import io
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from typing import Mapping, Sequence


SCHEMA = "BRODY_P6_R2_LEXIQUE400_RESOURCE_V1"
CANDIDATE_SCHEMA = "BRODY_P6_R2_LEXICAL_PHONOLOGICAL_CANDIDATE_V1"
LOOKUP_SCHEMA = "BRODY_P6_R2_LEXIQUE400_LOOKUP_V1"
SOURCE_ID = "lexique_fr_400"
SOURCE_VERSION = "4.00"
SOURCE_URL = "https://www.lexique.org/databases/Lexique400/Lexique400.tsv"
README_URL = "https://www.lexique.org/databases/Lexique400/README-Lexique.txt"
SOURCE_FILENAME = "Lexique400.tsv"
README_FILENAME = "README-Lexique.txt"
SOURCE_BYTES = 33_067_258
SOURCE_SHA256 = "fe333b4f9e1797f23922d5863cde28635ee13685813af0f9b4b4b9f7d4610a5a"
README_BYTES = 2_294
README_SHA256 = "c235151260e7c26d0115331ed417c943c8f8d10d6844f59b5d7f9b1da6b70a26"
HEADER_SHA256 = "0b3f728d84e0a5782b6ffc41f8c62cf0f3daf8c680a3bb2de6dc8e6e59a6df3f"
EXPECTED_ROWS = 189_863
EXPECTED_COLUMNS = 37
MAX_CANDIDATES_PER_TOKEN = 64
MAX_TOKEN_TEXT_CHARS = 20_000
MAX_TOKEN_COUNT = 512

EXPECTED_HEADER = (
    "1_Mot", "2_Phono", "3_Phono_IPA", "4_Lemme", "5_Cgram",
    "6_CgramOrtho", "7_Genre", "8_Nombre", "9_InfoVER", "10_FreqMot",
    "11_FreqOrtho", "12_FreqLemme", "13_CDOrtho", "14_IsLem",
    "15_NbLettres", "16_NbPhons", "17_OLD20", "18_PLD20",
    "19_CVOrtho", "20_CVPhono", "21_VoisOrtho", "22_VoisPhono",
    "23_NbHomog", "24_NbHomoph", "25_SyllPhono", "26_SyllNb",
    "27_SyllCV", "28_PUOrtho", "29_PUPhon", "30_MorphoBase",
    "31_MorphoStruct", "32_MorphoDecomp", "33_Preval", "34_PrevalNb",
    "35_RT_FLP", "36_zRT_FLP", "37_Err_FLP",
)
MAX_FIELD_CHARS = (
    25, 31, 31, 25, 7, 27, 1, 1, 53, 9, 9, 9, 8, 1, 2, 2, 5, 5, 27,
    31, 2, 3, 1, 2, 48, 2, 48, 2, 2, 55, 5, 39, 3, 2, 11, 12, 11,
)
LICENSE = "CC BY-SA 4.0"
ATTRIBUTION = (
    "Lexique — Boris New & Christophe Pallier; contributors as credited by the source"
)
_VERIFIED_INDEX_MARKER = object()

_OUTPUT_FIELDS = (
    "1_Mot", "2_Phono", "3_Phono_IPA", "4_Lemme", "5_Cgram",
    "6_CgramOrtho", "7_Genre", "8_Nombre", "9_InfoVER", "14_IsLem",
    "16_NbPhons", "20_CVPhono", "22_VoisPhono", "25_SyllPhono",
    "26_SyllNb", "27_SyllCV", "30_MorphoBase", "31_MorphoStruct",
    "32_MorphoDecomp",
)


class Lexique400Error(ValueError):
    """Fail-closed adapter error with a stable machine-readable code."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Lexique400Index:
    """Immutable surface index over rows from one verified TSV snapshot."""

    resource: Mapping[str, object]
    header: tuple[str, ...]
    rows_by_surface: Mapping[str, tuple[tuple[int, bytes, tuple[str, ...]], ...]]
    _verification_marker: object = field(repr=False, compare=False)

    @property
    def row_count(self) -> int:
        return sum(len(rows) for rows in self.rows_by_surface.values())


def _nfc_casefold(value: str) -> str:
    return unicodedata.normalize("NFC", value).casefold()


def _freeze(value):
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, tuple):
        return tuple(_freeze(item) for item in value)
    return value


def _plain(value):
    if isinstance(value, Mapping):
        return {key: _plain(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_plain(item) for item in value]
    return value


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
    except FileNotFoundError as exc:
        raise Lexique400Error("RESOURCE_MISSING") from exc
    except OSError as exc:
        raise Lexique400Error("RESOURCE_UNREADABLE") from exc
    return digest.hexdigest()


def _verify_file(path: Path, *, expected_bytes: int, expected_sha256: str,
                 size_error: str, sha_error: str) -> None:
    if not path.is_file():
        raise Lexique400Error("RESOURCE_MISSING")
    try:
        observed_bytes = path.stat().st_size
    except OSError as exc:
        raise Lexique400Error("RESOURCE_UNREADABLE") from exc
    if observed_bytes != expected_bytes:
        raise Lexique400Error(size_error)
    if _sha256_file(path) != expected_sha256:
        raise Lexique400Error(sha_error)


def _parse_tsv_stream(stream, *, expected_rows: int) -> tuple[tuple[str, ...], list[tuple[str, ...]]]:
    """Strict parser separated for unit tests; production passes the pinned count."""
    reader = csv.reader(stream, delimiter="\t", strict=True)
    try:
        header = tuple(next(reader))
    except (StopIteration, csv.Error) as exc:
        raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED") from exc
    if header != EXPECTED_HEADER or len(header) != EXPECTED_COLUMNS:
        raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")
    header_digest = hashlib.sha256("\t".join(header).encode("utf-8")).hexdigest()
    if header_digest != HEADER_SHA256:
        raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")

    rows: list[tuple[str, ...]] = []
    seen_rows: set[tuple[str, ...]] = set()
    try:
        for row in reader:
            if not row or (len(row) == 1 and row[0] == ""):
                raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")
            if len(row) != EXPECTED_COLUMNS or len(rows) >= expected_rows:
                raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")
            if any(len(value) > maximum for value, maximum in zip(row, MAX_FIELD_CHARS)):
                raise Lexique400Error("RESOURCE_LIMIT_EXCEEDED")
            if sum(map(len, row)) > 292:
                raise Lexique400Error("RESOURCE_LIMIT_EXCEEDED")
            if not row[0] or not row[4]:
                raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")
            value = tuple(row)
            if value in seen_rows:
                raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")
            seen_rows.add(value)
            rows.append(value)
    except csv.Error as exc:
        raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED") from exc
    if len(rows) != expected_rows:
        raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")
    return header, rows


def _parse_tsv_index_stream(stream, *, expected_rows: int,
                           pinned_source_layout: bool = False):
    """Validate rows while retaining all source columns in compact records."""
    reader = csv.reader(stream, delimiter="\t", strict=True)
    try:
        header = tuple(next(reader))
    except (StopIteration, csv.Error) as exc:
        raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED") from exc
    if header != EXPECTED_HEADER or len(header) != EXPECTED_COLUMNS:
        raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")
    header_digest = hashlib.sha256("\t".join(header).encode("utf-8")).hexdigest()
    if header_digest != HEADER_SHA256:
        raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")

    surface_column = header.index("1_Mot")
    selected_columns = tuple(header.index(field_name) for field_name in _OUTPUT_FIELDS)
    grouped: dict[str, list[tuple[int, bytes, tuple[str, ...]]]] = {}
    row_count = 0
    try:
        for source_row in reader:
            if not source_row or (len(source_row) == 1 and source_row[0] == ""):
                raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")
            if len(source_row) != EXPECTED_COLUMNS or row_count >= expected_rows:
                raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")
            if any(len(value) > maximum for value, maximum in zip(source_row, MAX_FIELD_CHARS)):
                raise Lexique400Error("RESOURCE_LIMIT_EXCEEDED")
            if sum(map(len, source_row)) > 292:
                raise Lexique400Error("RESOURCE_LIMIT_EXCEEDED")
            if not source_row[0] or not source_row[4]:
                raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")
            row_count += 1
            key = _nfc_casefold(source_row[surface_column])
            source_record = _serialize_tsv_row(
                source_row, separators_verified_absent=pinned_source_layout)
            projected_row = tuple(source_row[column] for column in selected_columns)
            grouped.setdefault(key, []).append((row_count, source_record, projected_row))
    except csv.Error as exc:
        raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED") from exc
    if row_count != expected_rows:
        raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")

    # Replace each mutable bucket in place, avoiding a second full mapping while
    # converting all per-surface lists to immutable tuples.
    for key, bucket in grouped.items():
        grouped[key] = tuple(bucket)
    return header, MappingProxyType(grouped), row_count


def _serialize_tsv_row(row: Sequence[str], *, separators_verified_absent: bool = False) -> bytes:
    """Retain every source column in a compact, reversible TSV record."""
    if separators_verified_absent or not any(
            any(separator in value for separator in "\t\r\n") for value in row):
        return "\t".join(row).encode("utf-8")
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, delimiter="\t", lineterminator="", quoting=csv.QUOTE_MINIMAL)
    writer.writerow(row)
    return stream.getvalue().encode("utf-8")


def _decode_tsv_row(source_record: bytes) -> tuple[str, ...]:
    """Restore all source columns from the compact in-memory TSV record."""
    try:
        if not any(marker in source_record for marker in (b'"', b"\r", b"\n")):
            return tuple(value.decode("utf-8", errors="strict")
                         for value in source_record.split(b"\t"))
        text = source_record.decode("utf-8", errors="strict")
        reader = csv.reader(io.StringIO(text, newline=""), delimiter="\t", strict=True)
        row = tuple(next(reader))
        try:
            next(reader)
        except StopIteration:
            return row
    except (UnicodeDecodeError, StopIteration, csv.Error) as exc:
        raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED") from exc
    raise Lexique400Error("RESOURCE_SCHEMA_BLOCKED")


def _make_index(header: tuple[str, ...], rows: Sequence[tuple[str, ...]],
                resource: Mapping[str, object], *, verification_marker: object) -> Lexique400Index:
    surface_column = header.index("1_Mot")
    selected_columns = tuple(header.index(field_name) for field_name in _OUTPUT_FIELDS)
    grouped: dict[str, list[tuple[int, bytes, tuple[str, ...]]]] = {}
    for row_ordinal, row in enumerate(rows, start=1):
        key = _nfc_casefold(row[surface_column])
        source_record = _serialize_tsv_row(row)
        projected_row = tuple(row[column] for column in selected_columns)
        grouped.setdefault(key, []).append((row_ordinal, source_record, projected_row))
    for key, bucket in grouped.items():
        grouped[key] = tuple(bucket)
    return Lexique400Index(
        resource=_freeze(dict(resource)), header=tuple(header),
        rows_by_surface=MappingProxyType(grouped), _verification_marker=verification_marker,
    )


def load_lexique400(tsv_path: str | Path, readme_path: str | Path) -> Lexique400Index:
    """Verify the exact R2-B0 artifacts and build an in-memory immutable index."""
    tsv = Path(tsv_path)
    readme = Path(readme_path)
    _verify_file(tsv, expected_bytes=SOURCE_BYTES, expected_sha256=SOURCE_SHA256,
                 size_error="RESOURCE_SIZE_MISMATCH", sha_error="RESOURCE_SHA256_MISMATCH")
    _verify_file(readme, expected_bytes=README_BYTES, expected_sha256=README_SHA256,
                 size_error="README_SIZE_MISMATCH", sha_error="README_SHA256_MISMATCH")
    try:
        readme_text = readme.read_bytes().decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise Lexique400Error("README_UTF8_INVALID") from exc
    except OSError as exc:
        raise Lexique400Error("RESOURCE_UNREADABLE") from exc
    if "Lexique 4" not in readme_text or "CC BY SA40.0" not in readme_text:
        raise Lexique400Error("RESOURCE_IDENTITY_BLOCKED")
    try:
        # The exact SHA-256 pin was verified above; the pinned source was
        # qualified as duplicate-free, so retaining a second full-row set here
        # would repeat that check while defeating the streaming memory bound.
        with tsv.open("r", encoding="utf-8", errors="strict", newline="") as stream:
            header, rows_by_surface, row_count = _parse_tsv_index_stream(
                stream, expected_rows=EXPECTED_ROWS, pinned_source_layout=True)
    except UnicodeDecodeError as exc:
        raise Lexique400Error("RESOURCE_UTF8_INVALID") from exc
    except OSError as exc:
        raise Lexique400Error("RESOURCE_UNREADABLE") from exc

    resource = {
        "schema": SCHEMA,
        "source_id": SOURCE_ID,
        "version": SOURCE_VERSION,
        "url": SOURCE_URL,
        "filename": SOURCE_FILENAME,
        "bytes": SOURCE_BYTES,
        "sha256": SOURCE_SHA256,
        "license": LICENSE,
        "attribution": ATTRIBUTION,
        "integrity_status": "SOURCE_SHA256_VERIFIED",
        "documentation": {
            "filename": README_FILENAME,
            "url": README_URL,
            "bytes": README_BYTES,
            "sha256": README_SHA256,
        },
        "row_count": row_count,
        "column_count": len(header),
        "header_sha256": HEADER_SHA256,
    }
    return Lexique400Index(
        resource=_freeze(resource), header=tuple(header),
        rows_by_surface=rows_by_surface,
        _verification_marker=_VERIFIED_INDEX_MARKER,
    )


def _validate_span(text_span) -> list[int] | None:
    if text_span is None:
        return None
    if (not isinstance(text_span, (tuple, list)) or len(text_span) != 2 or
            any(type(part) is not int or part < 0 for part in text_span) or
            text_span[1] <= text_span[0] or text_span[1] > MAX_TOKEN_TEXT_CHARS):
        raise Lexique400Error("TOKEN_SPAN_INVALID")
    return [text_span[0], text_span[1]]


def _nullable(value: str) -> str | None:
    return value if value != "" else None


def _candidate(index: Lexique400Index, row: tuple[str, ...], row_ordinal: int,
               query: str, *, token_ref: str | None, text_span: list[int] | None,
               p1_lemma_candidates: tuple[str, ...], overall_status: str) -> dict:
    values = dict(zip(_OUTPUT_FIELDS, row))
    lemma = _nullable(values["4_Lemme"])
    p1_norms = {_nfc_casefold(item) for item in p1_lemma_candidates}
    lemma_match = lemma is not None and _nfc_casefold(lemma) in p1_norms
    methods = ["EXACT_SURFACE"]
    if lemma_match:
        methods.append("P1_LEXICAL_CANDIDATE")
    uncertainties = ["LEXIQUE_ROW_IS_A_CANDIDATE_NOT_A_SENSE_DECISION"]
    if not values["3_Phono_IPA"] or not values["2_Phono"]:
        uncertainties.append("PHONOLOGICAL_FIELD_MISSING")
    if p1_lemma_candidates:
        uncertainties.append("P1_LEMMAS_REMAIN_CANDIDATES")
    if not lemma_match and p1_lemma_candidates:
        uncertainties.append("NO_EXACT_P1_LEMMA_MATCH_IN_THIS_ROW")
    raw_fields = {key: values[key] for key in _OUTPUT_FIELDS}
    return {
        "schema": CANDIDATE_SCHEMA,
        "token_ref": token_ref,
        "text_span": text_span,
        "surface_form": values["1_Mot"],
        "lemma_candidate": lemma,
        "grammatical_candidates": {
            "cgram": _nullable(values["5_Cgram"]),
            "cgram_ortho": _nullable(values["6_CgramOrtho"]),
            "genre": _nullable(values["7_Genre"]),
            "nombre": _nullable(values["8_Nombre"]),
            "info_ver": _nullable(values["9_InfoVER"]),
            "is_lemma_raw": values["14_IsLem"],
            "morphology_base": _nullable(values["30_MorphoBase"]),
            "morphology_structure": _nullable(values["31_MorphoStruct"]),
            "morphology_decomposition": _nullable(values["32_MorphoDecomp"]),
        },
        "phonology": {
            "legacy_raw": _nullable(values["2_Phono"]),
            "ipa_field_raw": _nullable(values["3_Phono_IPA"]),
            "notation_status": "FIELD_LABEL_IPA_NOT_FULLY_VALIDATED",
            "decoded_segments": [],
            "unresolved_symbols": [],
            "decoding_performed": False,
            "syllabification_raw": _nullable(values["25_SyllPhono"]),
            "syllable_count_raw": _nullable(values["26_SyllNb"]),
            "syllable_cv_raw": _nullable(values["27_SyllCV"]),
            "phoneme_count_raw": _nullable(values["16_NbPhons"]),
            "status": "RAW_ONLY",
        },
        "source_fields": raw_fields,
        "source_provenance": {
            "source_id": SOURCE_ID,
            "source_version": SOURCE_VERSION,
            "source_sha256": SOURCE_SHA256,
            "source_url": SOURCE_URL,
            "entry_ref": f"row:{row_ordinal}",
            "variant_ref": f"row:{row_ordinal}",
            "field_refs": list(_OUTPUT_FIELDS),
            "license": LICENSE,
            "attribution": ATTRIBUTION,
            "integrity_status": "SOURCE_SHA256_VERIFIED",
        },
        "match_method": "P1_LEXICAL_CANDIDATE" if lemma_match else "EXACT_SURFACE",
        "match_methods": methods,
        "query_surface": query,
        "lookup_normalization": "UNICODE_NFC_CASEFOLD",
        "binding_status": overall_status,
        "uncertainties": uncertainties,
    }


def _lookup_candidates(index: Lexique400Index, surface_form: str, *,
                       token_ref: str | None = None,
                       text_span: tuple[int, int] | list[int] | None = None,
                       p1_lemma_candidates: Sequence[str] = ()) -> dict:
    """Lookup core. Callers outside the verified loader must not expose results."""
    if not isinstance(index, Lexique400Index):
        raise Lexique400Error("RESOURCE_INDEX_INVALID")
    if not isinstance(surface_form, str) or not surface_form or len(surface_form) > 55:
        raise Lexique400Error("QUERY_INVALID")
    if token_ref is not None and (not isinstance(token_ref, str) or not token_ref):
        raise Lexique400Error("TOKEN_REF_INVALID")
    span = _validate_span(text_span)
    if p1_lemma_candidates is None or isinstance(p1_lemma_candidates, (str, bytes)):
        raise Lexique400Error("P1_LEMMA_CANDIDATES_INVALID")
    try:
        lemmas = tuple(p1_lemma_candidates)
    except TypeError as exc:
        raise Lexique400Error("P1_LEMMA_CANDIDATES_INVALID") from exc
    if len(lemmas) > MAX_CANDIDATES_PER_TOKEN or any(
            not isinstance(item, str) or len(item) > 55 for item in lemmas):
        raise Lexique400Error("P1_LEMMA_CANDIDATES_INVALID")

    key = _nfc_casefold(surface_form)
    indexed_rows = index.rows_by_surface.get(key, ())
    if len(indexed_rows) > MAX_CANDIDATES_PER_TOKEN:
        raise Lexique400Error("CANDIDATE_LIMIT_EXCEEDED")
    status = "UNRESOLVED" if not indexed_rows else (
        "CANDIDATE" if len(indexed_rows) == 1 else "AMBIGUOUS")
    candidates = [
        _candidate(index, projected_row, ordinal, surface_form,
                   token_ref=token_ref, text_span=span,
                   p1_lemma_candidates=lemmas, overall_status=status)
        for ordinal, _source_record, projected_row in indexed_rows
    ]
    return {
        "schema": LOOKUP_SCHEMA,
        "resource": _plain(index.resource),
        "query": {
            "surface_form": surface_form,
            "token_ref": token_ref,
            "text_span": span,
            "normalization": "UNICODE_NFC_CASEFOLD",
            "p1_lemma_candidates": list(lemmas),
        },
        "status": status,
        "match_method": "NONE" if not indexed_rows else "EXACT_SURFACE",
        "candidates": candidates,
        "uncertainties": [] if indexed_rows else ["NO_EXACT_SURFACE_MATCH"],
    }


def lookup_lexique400(index: Lexique400Index, surface_form: str, *,
                      token_ref: str | None = None,
                      text_span: tuple[int, int] | list[int] | None = None,
                      p1_lemma_candidates: Sequence[str] = ()) -> dict:
    """Return all candidates only for an index produced by the pinned loader."""
    if (not isinstance(index, Lexique400Index) or
            index._verification_marker is not _VERIFIED_INDEX_MARKER):
        raise Lexique400Error("RESOURCE_INDEX_UNVERIFIED")
    return _lookup_candidates(
        index, surface_form, token_ref=token_ref, text_span=text_span,
        p1_lemma_candidates=p1_lemma_candidates,
    )
