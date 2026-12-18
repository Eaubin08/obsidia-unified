

# ---------------------------------------------------------------------------
# Artifact helpers
# ---------------------------------------------------------------------------


def _canonical_id(artifact: Any) -> Optional[str]:
    """Return canonical identity of a B10-persistable artifact."""
    for attr in ("record_id", "claim_id", "receipt_id", "bundle_id", "artifact_id"):
        descriptor = getattr(type(artifact), attr, None)
        if isinstance(descriptor, property):
            return getattr(artifact, attr)
    return None


def _to_json(artifact: Any) -> str:
    """Serialize artifact to canonical JSON.

    Supported domain: objects with to_canonical() or dataclasses.
    Unsupported types raise _SerializationError (fail closed).
    """
    if hasattr(artifact, "to_canonical"):
        return json.dumps(artifact.to_canonical(), sort_keys=True)
    if dataclasses.is_dataclass(artifact):
        try:
            return json.dumps(dataclasses.asdict(artifact), sort_keys=True, default=str)
        except Exception as exc:
            raise _SerializationError(
                f"dataclasses.asdict failed for {type(artifact).__name__!r}: {exc}"
            ) from exc
    raise _SerializationError(
        f"Unsupported artifact type {type(artifact).__name__!r}: "" must be a dataclass or implement to_canonical()."
    )


def _payload_hash(canonical_json: str) -> str:
    return hashlib.sha256(canonical_json.encode()).hexdigest()


# ---------------------------------------------------------------------------
# Bundle completeness (Spec s11 + B10-I11)
# ---------------------------------------------------------------------------


def _check_bundle_completeness(commit: Any) -> Optional[str]:
    """Return failure reason if commit contains incomplete bundle; else None."""
    id_set = set(commit.artifact_ids)
    for artifact in commit.artifacts:
        if isinstance(artifact, _B8Bundle):
            required = {
                artifact.old_to_record_id,
                artifact.new_to_record_id,
                artifact.old_transition_receipt.receipt_id,
                artifact.new_transition_receipt.receipt_id,
            }
            if not required.issubset(id_set):
                return "partial_bundle_failure"
        elif hasattr(artifact, "all_constituent_artifact_ids"):
            required = set(artifact.all_constituent_artifact_ids)
            if not required.issubset(id_set):
                return "partial_bundle_failure"
    return None


# ---------------------------------------------------------------------------
# Authorization seam (Spec s10)
# ---------------------------------------------------------------------------


def _valid_authorization(auth_ref: Any) -> bool:
    """Structural seam. Rejects known-invalid refs. Full KX108 is future E2E."""
    if auth_ref is None:
        return False
    auth_id = getattr(auth_ref, "authorization_id", None)
    granted_by = getattr(auth_ref, "granted_by", None)
    if not auth_id or auth_id in ("", "INVALID_AUTH"):
        return False
    if granted_by == "UNAUTHORIZED_SOURCE":
        return False
    return True


def _serialize_auth(auth_ref: Any) -> str:
    if dataclasses.is_dataclass(auth_ref):
        return json.dumps(dataclasses.asdict(auth_ref), default=str)
    return json.dumps({"repr": repr(auth_ref)})
