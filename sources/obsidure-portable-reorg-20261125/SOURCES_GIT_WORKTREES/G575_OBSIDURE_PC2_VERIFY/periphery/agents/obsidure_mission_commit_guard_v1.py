"""Non-sovereign durable mission state guard.

PREPARED is never automatically retried.
COMMITTED records a successful local candidate.
Neither state certifies external effects or monetary value.
"""

import hashlib
import json
import sqlite3


def _hold(reason):
    return {
        "status": "LOCAL_HOLD",
        "reason": reason,
        "mint_allowed": False,
        "economic_value_certified": False,
        "authority": "KX108_ONLY",
    }


def _connect(database):
    connection = sqlite3.connect(
        str(database),
        timeout=10,
        isolation_level=None,
    )
    connection.execute("PRAGMA busy_timeout=10000")
    return connection


def _schema(connection):
    connection.execute("""
        CREATE TABLE IF NOT EXISTS missions (
            receipt_id TEXT PRIMARY KEY,
            action_id TEXT NOT NULL,
            state TEXT NOT NULL
                CHECK(state IN ('PREPARED', 'COMMITTED', 'REFUSED')),
            result_sha256 TEXT
        )
    """)


def inspect_mission(database, receipt_id):
    if not isinstance(receipt_id, str) or len(receipt_id) != 64:
        return _hold("RECEIPT_INVALID")

    if any(c not in "0123456789abcdef" for c in receipt_id):
        return _hold("RECEIPT_INVALID")

    try:
        connection = _connect(database)
    except (sqlite3.Error, OSError, TypeError, ValueError):
        return _hold("DATABASE_INVALID")

    try:
        _schema(connection)

        row = connection.execute(
            "SELECT action_id, state, result_sha256 "
            "FROM missions WHERE receipt_id=?",
            (receipt_id,),
        ).fetchone()

        if row is None:
            return _hold("MISSION_NOT_FOUND")

        return {
            "status": "LOCAL_STATE_ONLY",
            "action_id": row[0],
            "state": row[1],
            "result_sha256": row[2],
            "mint_allowed": False,
            "economic_value_certified": False,
            "authority": "KX108_ONLY",
        }
    except sqlite3.Error:
        return _hold("DATABASE_FAILED")
    finally:
        connection.close()


def consume_prepared_mission(
    *,
    database,
    receipt_id,
    action_id,
    consumer,
):
    if (
        not isinstance(receipt_id, str)
        or len(receipt_id) != 64
        or any(c not in "0123456789abcdef" for c in receipt_id)
        or not isinstance(action_id, str)
        or not action_id
        or not callable(consumer)
    ):
        return _hold("MISSION_SCHEMA_INVALID")

    try:
        connection = _connect(database)
    except (sqlite3.Error, OSError, TypeError, ValueError):
        return _hold("DATABASE_INVALID")

    try:
        connection.execute("BEGIN IMMEDIATE")
        _schema(connection)

        existing = connection.execute(
            "SELECT state FROM missions WHERE receipt_id=?",
            (receipt_id,),
        ).fetchone()

        if existing is not None:
            connection.execute("ROLLBACK")
            return _hold("MISSION_ALREADY_REGISTERED:" + existing[0])

        connection.execute(
            "INSERT INTO missions "
            "(receipt_id, action_id, state, result_sha256) "
            "VALUES (?, ?, 'PREPARED', NULL)",
            (receipt_id, action_id),
        )
        connection.execute("COMMIT")

        # Deliberately outside the reservation transaction:
        # a crash leaves PREPARED, requiring explicit investigation.
        try:
            result = consumer()
        except Exception:
            result = None

        valid = (
            isinstance(result, dict)
            and result.get("status") == "CANDIDATE_ONLY"
            and result.get("agent_executed") is True
            and result.get("mint_allowed") is False
            and result.get("economic_value_certified") is False
        )

        digest = None

        if valid:
            try:
                encoded = json.dumps(
                    result,
                    sort_keys=True,
                    separators=(",", ":"),
                    ensure_ascii=False,
                    allow_nan=False,
                ).encode("utf-8")
                digest = hashlib.sha256(encoded).hexdigest()
            except (TypeError, ValueError):
                valid = False

        connection.execute("BEGIN IMMEDIATE")

        current = connection.execute(
            "SELECT state, action_id FROM missions "
            "WHERE receipt_id=?",
            (receipt_id,),
        ).fetchone()

        if current != ("PREPARED", action_id):
            connection.execute("ROLLBACK")
            return _hold("MISSION_STATE_CHANGED")

        state = "COMMITTED" if valid else "REFUSED"

        connection.execute(
            "UPDATE missions SET state=?, result_sha256=? "
            "WHERE receipt_id=? AND action_id=? AND state='PREPARED'",
            (state, digest, receipt_id, action_id),
        )

        connection.execute("COMMIT")

        if not valid:
            return _hold("CONSUMER_REFUSED")

        return {
            "status": "CANDIDATE_ONLY",
            "reason": "LOCAL_MISSION_COMMITTED",
            "action_id": action_id,
            "receipt_id": receipt_id,
            "state": "COMMITTED",
            "result_sha256": digest,
            "mint_allowed": False,
            "economic_value_certified": False,
            "independent_attestation": False,
            "authority": "KX108_ONLY",
        }

    except sqlite3.Error:
        if connection.in_transaction:
            try:
                connection.execute("ROLLBACK")
            except sqlite3.Error:
                pass
        return _hold("DATABASE_FAILED")
    finally:
        connection.close()
