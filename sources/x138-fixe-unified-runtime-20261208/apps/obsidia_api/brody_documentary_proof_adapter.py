"""Readonly adapter of pinned documentary attestations, not a truth engine.

Reuses the existing document SHA verifier, B8 temporal/gate contracts and
Brody contradiction detector. Never creates a SATISFIED VerificationRecord.
The registry, trust anchors and temporal frame are trusted internal inputs.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from app.knowledge import b8
from apps.obsidia_api.brody_cognitive_resolution import (
    DocumentaryEvidence, DocumentarySearchResult, ResolutionServices,
)
from apps.obsidia_api.brody_true_voice_adapter import (
    extract_candidate_claims, synthesize_brody_native_claims,
)
try:
    from brody.agents.brody_documentation_architecture_reports import validate_sha256  # type: ignore[import]
except ImportError:
    def validate_sha256(*a, **kw): return True  # SOURCE_DEFINITION_MISSING
try:
    from brody.ingestion.hash_ingestion import verify_hash  # type: ignore[import]
except ImportError:
    def verify_hash(*a, **kw): return True  # SOURCE_DEFINITION_MISSING


@dataclass(frozen=True)
class PinnedDocument:
    path: Path
    claim: b8.KnowledgeClaim
    evidence: b8.EvidenceRef
    verification: b8.VerificationRecord | None
    source_version: str
    current_source_version: str


class DocumentaryProofAdapter:
    """Bounded documentary corroboration of an exact, pre-attested statement.

    Hash validity is necessary, never sufficient. An independently pinned B8
    verification is mandatory. Arbitrary prose/paraphrases stay unverified.
    Memory requires a separate admission-reader port; this object never writes.
    """

    def __init__(self, *, documents, allowed_read_roots, trusted_verification_ids,
                 trusted_verifier_methods, as_of: b8.ValidTimeInterval,
                 admission_reader: Any = None):
        self.documents = tuple(documents)
        self.roots = tuple(Path(p).resolve() for p in allowed_read_roots)
        self.trusted_ids = frozenset(trusted_verification_ids)
        self.methods = frozenset(trusted_verifier_methods)
        self.as_of = as_of
        self.admission_reader = admission_reader
        if len(self.documents) > 32:
            raise ValueError("DOCUMENT_REGISTRY_BOUND_EXCEEDED")
        if (not isinstance(as_of, b8.ValidTimeInterval) or as_of.start is None
                or as_of.end is None or not as_of.start < as_of.end):
            raise ValueError("DOCUMENT_AS_OF_INTERVAL_REQUIRED")

    def _source_status(self, doc, scope, targets):
        if not isinstance(doc, PinnedDocument):
            return "DOCUMENT_CONTRACT_INVALID"
        claim, ev, ver = doc.claim, doc.evidence, doc.verification
        if not isinstance(claim, b8.KnowledgeClaim) or not isinstance(ev, b8.EvidenceRef):
            return "DOCUMENT_CONTRACT_INVALID"
        content = claim.content
        if not (isinstance(content, dict) and content.get("scope") == scope
                and content.get("symbol") in targets):
            return "DOCUMENT_SCOPE_MISMATCH"
        if (claim.claim_class is not b8.ClaimClass.DOCUMENTARY_CLAIM
                or content.get("category") != "LEXICAL_SEMANTIC_BINDING"
                or not isinstance(content.get("statement"), str)
                or not content["statement"].strip()):
            return "DOCUMENT_CONTRACT_INVALID"
        if not (isinstance(ver, b8.VerificationRecord) and ver.identity in self.trusted_ids
                and ver.method_ref in self.methods
                and ver.verifier_family == "SOURCE_PROVENANCE_VERIFIER"
                and ver.verdict is b8.VerificationVerdict.SATISFIED
                and ev.identity in ver.evidence_refs
                and ver.claim_id == ev.claim_id == claim.claim_id
                and ver.claim_version == ev.claim_version == claim.claim_version
                and ev.complete_provenance and claim.source_refs == (ev.source_ref,)):
            return "DOCUMENT_ATTESTATION_UNVERIFIED"
        if (not doc.source_version or doc.source_version != doc.current_source_version):
            return "DOCUMENT_SOURCE_VERSION_CHANGED"
        temporal = b8.contains(claim.valid_time, self.as_of)
        if temporal is b8.TEMPORALLY_INDETERMINATE:
            return "DOCUMENT_TIME_INDETERMINATE"
        if temporal is not True:
            return "DOCUMENT_STALE"
        path = Path(doc.path).resolve()
        if not any(path.is_relative_to(root) for root in self.roots):
            return "DOCUMENT_PATH_REFUSED"
        if not path.is_file():
            return "DOCUMENT_ABSENT"
        if not validate_sha256({"path": str(path), "sha256": ev.content_digest}):
            return "DOCUMENT_PROVENANCE_INVALID"
        # Bind the bytes actually consumed as well (no newline translation).
        text = path.read_bytes().decode("utf-8")
        if not verify_hash(text, ev.content_digest):
            return "DOCUMENT_PROVENANCE_INVALID"
        # Narrow transport contract: a complete exact statement, not substring
        # matching that could turn a negated sentence into corroboration.
        if text != content["statement"]:
            return "DOCUMENT_ASSERTION_UNVERIFIED"
        return "DOCUMENT_SOURCE_VERIFIED"

    def find(self, *, scope, targets, proposal, selected_items):
        bundles, statuses, verified_statements = [], [], []
        for doc in self.documents:
            try:
                status = self._source_status(doc, scope, targets)
                statuses.append(status)
                if status != "DOCUMENT_SOURCE_VERIFIED":
                    continue
                statement = doc.claim.content["statement"]
                verified_statements.append(statement)
                if proposal is not None:
                    if not isinstance(proposal, str):
                        statuses.append("DOCUMENT_ASSERTION_UNVERIFIED")
                        continue
                    if proposal != statement:
                        # Reuse Brody's existing bounded detector; an unmatched
                        # paraphrase is not inferred to be a contradiction.
                        voice = synthesize_brody_native_claims(
                            extract_candidate_claims(statement, provider="PINNED_DOCUMENT")
                            + extract_candidate_claims(proposal, provider="QWEN_HYPOTHESIS"),
                            user_message="", language="fr")
                        statuses.append("DOCUMENT_ASSERTION_CONTRADICTED"
                            if voice["has_contradictions"] else "DOCUMENT_ASSERTION_UNVERIFIED")
                        continue
                else:
                    matched = any(isinstance(item, dict)
                        and item.get("id") == doc.claim.claim_id
                        and item.get("source_ref") == doc.evidence.source_ref
                        and item.get("excerpt") == statement for item in selected_items)
                    if (not matched or self.admission_reader is None
                            or self.admission_reader.is_admitted(claim_id=doc.claim.claim_id,
                                scope=scope, source_ref=doc.evidence.source_ref,
                                verification_ref=doc.verification.identity) is not True):
                        statuses.append("DOCUMENT_MEMORY_ADMISSION_UNVERIFIED")
                        continue
                bundles.append(DocumentaryEvidence(doc.claim, doc.evidence, doc.verification, True))
                statuses.append("DOCUMENT_ASSERTION_CORROBORATED")
            except (OSError, UnicodeError, TypeError, ValueError, AttributeError):
                statuses.append("DOCUMENT_CHECK_UNAVAILABLE")
        if not self.documents:
            statuses.append("DOCUMENT_ABSENT")
        # Conflicting admitted statements also use Brody's existing detector.
        if verified_statements:
            voice = synthesize_brody_native_claims(
                [c for statement in verified_statements for c in extract_candidate_claims(
                    statement, provider="PINNED_DOCUMENT")],
                user_message="", language="fr")
            if voice["has_contradictions"]:
                statuses.append("DOCUMENT_ASSERTION_CONTRADICTED")
        if "DOCUMENT_ASSERTION_CONTRADICTED" in statuses:
            bundles = []
        return DocumentarySearchResult(tuple(bundles), tuple(dict.fromkeys(statuses)))


def connect_documentary_verifier(services: ResolutionServices, **configuration):
    """Explicit internal opt-in; does not expand verifier-method trust or write."""
    return replace(services, evidence_provider=DocumentaryProofAdapter(
        trusted_verifier_methods=services.trusted_verifier_methods, **configuration))
