

# ---------------------------------------------------------------------------
# SQLite schema
# ---------------------------------------------------------------------------

_SCHEMA = (
    "CREATE TABLE IF NOT EXISTS b10_artifacts (  artifact_id TEXT PRIMARY KEY,  artifact_type TEXT NOT NULL,  slot_id TEXT NOT NULL,  canonical_json TEXT NOT NULL,  payload_hash TEXT,  recorded_at TEXT NOT NULL);"
    "CREATE TABLE IF NOT EXISTS b10_commits (  b10_commit_id TEXT PRIMARY KEY,  slot_id TEXT NOT NULL,  slot_revision INTEGER NOT NULL,  artifact_ids_json TEXT NOT NULL,  authorization_json TEXT NOT NULL,  verdict TEXT NOT NULL,  recorded_at TEXT NOT NULL);"
    "CREATE TABLE IF NOT EXISTS b10_receipts (  b10_commit_id TEXT PRIMARY KEY,  artifact_ids_json TEXT NOT NULL,  slot_id TEXT NOT NULL,  slot_revision_after INTEGER NOT NULL,  authorization_json TEXT NOT NULL,  verdict TEXT NOT NULL,  failure_reason TEXT,  recorded_at TEXT NOT NULL);"
    "CREATE TABLE IF NOT EXISTS b10_slot_revisions (  slot_id TEXT NOT NULL,  slot_revision INTEGER NOT NULL,  b10_commit_id TEXT NOT NULL,  committed_artifact_ids_json TEXT NOT NULL,  recorded_at TEXT NOT NULL,  PRIMARY KEY (slot_id, slot_revision));"
)

_MIGRATION_ADD_PAYLOAD_HASH = "ALTER TABLE b10_artifacts ADD COLUMN payload_hash TEXT;"


class B10PersistenceAdapter:
    """B10 durable memory persistence adapter.
    Reference backend: SQLite (stdlib). MEMORY_WRITE=FALSE globally.
    Spec: docs/architecture/B10_DURABLE_MEMORY_SPEC_V1.md (83620fe8)
    Authorization: structural seam only at this M40 slice.
    """

    def __init__(self, db_path: Optional[str] = None) -> None:
        if db_path is None:
            db_path = ":memory:"
        self._db_path = db_path
        self._unavailable: bool = False
        self._conn: Optional[sqlite3.Connection] = None
        self._connect()

    def _connect(self) -> None:
        self._conn = sqlite3.connect(self._db_path)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()
        try:
            self._conn.execute(_MIGRATION_ADD_PAYLOAD_HASH)
            self._conn.commit()
        except sqlite3.OperationalError:
            pass

    def simulate_backend_unavailable(self, flag: bool) -> None:
        self._unavailable = flag

    def assert_memory_write_false(self) -> None:
        from app.knowledge.b8.contracts import BOUNDARY
        assert BOUNDARY["memory_write"] is False, (
            "B10 adapter: BOUNDARY[memory_write] must remain False (B10-I06)"
        )
