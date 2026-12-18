
    def artifact_exists(self, artifact_id: str) -> bool:
        cur = self._conn.execute(
            "SELECT 1 FROM b10_artifacts WHERE artifact_id = ?", (artifact_id,)
        )
        return cur.fetchone() is not None

    def get_artifact(self, artifact_id: str) -> Optional[_RecoveredArtifact]:
        cur = self._conn.execute(
            "SELECT artifact_id, artifact_type, canonical_json, payload_hash FROM b10_artifacts WHERE artifact_id = ?",
            (artifact_id,),
        )
        row = cur.fetchone()
        if row is None:
            return None
        stored_hash = row[3]
        if stored_hash is not None:
            computed = _payload_hash(row[2])
            if computed != stored_hash:
                raise _CorruptedReadError(
                    f"B10 artifact {artifact_id!r}: payload_hash mismatch (corrupted storage)"
                )
        return _RecoveredArtifact(
            artifact_id=row[0], artifact_type=row[1], canonical_json=row[2]
        )

    def get_slot_history(self, slot_id: str) -> Iterator[B10SlotRevisionEntry]:
        cur = self._conn.execute(
            "SELECT slot_id, slot_revision, b10_commit_id, committed_artifact_ids_json, recorded_at FROM b10_slot_revisions WHERE slot_id = ? ORDER BY slot_revision ASC",
            (slot_id,),
        )
        for row in cur:
            yield B10SlotRevisionEntry(
                slot_id=row[0], slot_revision=row[1], b10_commit_id=row[2],
                committed_artifact_ids=tuple(json.loads(row[3])),
                recorded_at=row[4],
            )

    def get_revision_entry(self, slot_id: str, slot_revision: int) -> Optional[B10SlotRevisionEntry]:
        cur = self._conn.execute(
            "SELECT slot_id, slot_revision, b10_commit_id, committed_artifact_ids_json, recorded_at FROM b10_slot_revisions WHERE slot_id = ? AND slot_revision = ?",
            (slot_id, slot_revision),
        )
        row = cur.fetchone()
        if row is None:
            return None
        return B10SlotRevisionEntry(
            slot_id=row[0], slot_revision=row[1], b10_commit_id=row[2],
            committed_artifact_ids=tuple(json.loads(row[3])), recorded_at=row[4],
        )

    def get_artifacts_at_or_before(self, slot_id: str, slot_revision: int) -> Iterator[_RecoveredArtifact]:
        cur = self._conn.execute(
            "SELECT committed_artifact_ids_json FROM b10_slot_revisions WHERE slot_id = ? AND slot_revision <= ? ORDER BY slot_revision ASC",
            (slot_id, slot_revision),
        )
        seen: set = set()
        for row in cur:
            for art_id in json.loads(row[0]):
                if art_id not in seen:
                    seen.add(art_id)
                    art = self.get_artifact(art_id)
                    if art is not None:
                        yield art

    def recover_after_restart(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
        self._connect()

    def _load_receipt(self, commit_id: str) -> Optional[B10DurableWriteReceipt]:
        cur = self._conn.execute(
            "SELECT b10_commit_id, artifact_ids_json, slot_id, slot_revision_after, authorization_json, verdict, failure_reason, recorded_at FROM b10_receipts WHERE b10_commit_id = ?",
            (commit_id,),
        )
        row = cur.fetchone()
        if row is None:
            return None
        import types as _types
        auth_raw = json.loads(row[4])
        if isinstance(auth_raw, dict) and "authorization_id" in auth_raw:
            auth_ref = _types.SimpleNamespace(**auth_raw)
        else:
            auth_ref = auth_raw
        return B10DurableWriteReceipt(
            b10_commit_id=row[0], artifact_ids=tuple(json.loads(row[1])),
            slot_id=row[2], slot_revision_after=row[3],
            authorization_ref=auth_ref, verdict=row[5],
            failure_reason=row[6], recorded_at=row[7],
        )
