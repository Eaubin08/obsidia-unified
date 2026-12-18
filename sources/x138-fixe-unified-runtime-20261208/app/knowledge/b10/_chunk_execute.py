
    def execute_commit(self, commit: Any) -> B10DurableWriteReceipt:
        now = _now()
        commit_id = commit.b10_commit_id

        def _fail(reason: str) -> B10DurableWriteReceipt:
            return B10DurableWriteReceipt(
                b10_commit_id=commit_id,
                artifact_ids=tuple(commit.artifact_ids),
                slot_id=commit.slot_id,
                slot_revision_after=commit.slot_revision,
                authorization_ref=commit.authorization_ref,
                verdict="FAILED",
                recorded_at=now,
                failure_reason=reason,
            )

        if self._unavailable:
            return _fail("backend_unavailable")
        if not _valid_authorization(commit.authorization_ref):
            return _fail("authorization_denied")
        bundle_error = _check_bundle_completeness(commit)
        if bundle_error:
            return _fail(bundle_error)
        if len(commit.artifact_ids) != len(commit.artifacts):
            return _fail("integrity_mismatch")
        for claimed_id, artifact in zip(commit.artifact_ids, commit.artifacts):
            actual_id = _canonical_id(artifact)
            if actual_id is not None and actual_id != claimed_id:
                return _fail("integrity_mismatch")

        # Pre-serialize all artifacts before opening transaction
        # _SerializationError here = fail closed with serialization_failure
        try:
            serialized = [
                (art_id, type(artifact).__name__, _to_json(artifact))
                for art_id, artifact in zip(commit.artifact_ids, commit.artifacts)
            ]
        except _SerializationError:
            return _fail("serialization_failure")

        hashes = [_payload_hash(cj) for _, _, cj in serialized]

        cur = self._conn.execute(
            "SELECT verdict FROM b10_commits WHERE b10_commit_id = ?",
            (commit_id,),
        )
        existing = cur.fetchone()
        if existing is not None and existing[0] == "DURABLE_SUCCESS":
            stored = self._load_receipt(commit_id)
            if stored is not None:
                return stored
            return B10DurableWriteReceipt(
                b10_commit_id=commit_id,
                artifact_ids=tuple(commit.artifact_ids),
                slot_id=commit.slot_id,
                slot_revision_after=commit.slot_revision,
                authorization_ref=commit.authorization_ref,
                verdict="NO_OP_DUPLICATE",
                recorded_at=now,
            )

        # Revision mismatch: fail closed if (slot_id, slot_revision) exists
        # with a DIFFERENT b10_commit_id -- history must survive unchanged.
        rev_cur = self._conn.execute(
            "SELECT b10_commit_id FROM b10_slot_revisions WHERE slot_id = ? AND slot_revision = ?",
            (commit.slot_id, commit.slot_revision),
        )
        existing_rev = rev_cur.fetchone()
        if existing_rev is not None and existing_rev[0] != commit_id:
            return _fail("revision_mismatch")

        auth_json = _serialize_auth(commit.authorization_ref)
        artifact_ids_json = json.dumps(list(commit.artifact_ids))

        try:
            with self._conn:
                for (art_id, art_type, cj), ph in zip(serialized, hashes):
                    self._conn.execute(
                        "INSERT OR IGNORE INTO b10_artifacts (artifact_id, artifact_type, slot_id, canonical_json, payload_hash, recorded_at) VALUES (?, ?, ?, ?, ?, ?)",
                        (art_id, art_type, commit.slot_id, cj, ph, now),
                    )
                self._conn.execute(
                    "INSERT OR REPLACE INTO b10_commits (b10_commit_id, slot_id, slot_revision, artifact_ids_json, authorization_json, verdict, recorded_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (commit_id, commit.slot_id, commit.slot_revision,
                     artifact_ids_json, auth_json, "DURABLE_SUCCESS", now),
                )
                self._conn.execute(
                    "INSERT OR IGNORE INTO b10_slot_revisions (slot_id, slot_revision, b10_commit_id, committed_artifact_ids_json, recorded_at) VALUES (?, ?, ?, ?, ?)",
                    (commit.slot_id, commit.slot_revision, commit_id,
                     artifact_ids_json, now),
                )
                self._conn.execute(
                    "INSERT OR REPLACE INTO b10_receipts (b10_commit_id, artifact_ids_json, slot_id, slot_revision_after, authorization_json, verdict, failure_reason, recorded_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (commit_id, artifact_ids_json, commit.slot_id,
                     commit.slot_revision, auth_json,
                     "DURABLE_SUCCESS", None, now),
                )
        except sqlite3.Error:
            return _fail("serialization_failure")

        return B10DurableWriteReceipt(
            b10_commit_id=commit_id,
            artifact_ids=tuple(commit.artifact_ids),
            slot_id=commit.slot_id,
            slot_revision_after=commit.slot_revision,
            authorization_ref=commit.authorization_ref,
            verdict="DURABLE_SUCCESS",
            recorded_at=now,
        )
