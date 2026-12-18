
"""Obsidure non-sovereign replay gate ? local pilot only."""
import sqlite3

def consume_once(database, receipt_id, action_id, verifier, consumer):
    def hold(reason):
        return {
            "status": "LOCAL_HOLD",
            "reason": reason,
            "mint_allowed": False,
            "economic_value_certified": False,
        }

    if (
        not isinstance(receipt_id, str)
        or len(receipt_id) != 64
        or any(c not in "0123456789abcdef" for c in receipt_id)
        or not isinstance(action_id, str)
        or not action_id
    ):
        return hold("RECEIPT_IDENTITY_INVALID")

    try:
        proof = verifier()
    except Exception:
        return hold("VERIFIER_EXCEPTION")

    if (
        not isinstance(proof, dict)
        or proof.get("status") != "LOCAL_TRUSTED_RECEIPT_ONLY"
        or proof.get("action_id") != action_id
        or proof.get("proof_integrity_valid") is not True
        or proof.get("mint_allowed") is not False
        or proof.get("economic_value_certified") is not False
    ):
        return hold("PROOF_VERIFICATION_FAILED")

    connection = sqlite3.connect(
        str(database), isolation_level=None, timeout=10
    )

    try:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS receipts (
                receipt_id TEXT PRIMARY KEY,
                action_id TEXT NOT NULL
            )
        """)

        existing = connection.execute(
            "SELECT 1 FROM receipts WHERE receipt_id=?",
            (receipt_id,),
        ).fetchone()

        if existing:
            connection.execute("ROLLBACK")
            return hold("REPLAY_DETECTED")

        try:
            result = consumer()
        except Exception:
            connection.execute("ROLLBACK")
            return hold("CONSUMER_EXCEPTION")

        if (
            not isinstance(result, dict)
            or result.get("status") != "CANDIDATE_ONLY"
            or result.get("agent_executed") is not True
            or result.get("mint_allowed") is not False
            or result.get("economic_value_certified") is not False
        ):
            connection.execute("ROLLBACK")
            return hold("CONSUMER_BOUNDARY_FAILED")

        connection.execute(
            "INSERT INTO receipts VALUES (?, ?)",
            (receipt_id, action_id),
        )
        connection.execute("COMMIT")

        return {
            "status": "CANDIDATE_ONLY",
            "reason": "PERSISTENT_REPLAY_GUARD_CONSUMED",
            "action_id": action_id,
            "receipt_id": receipt_id,
            "mint_allowed": False,
            "economic_value_certified": False,
            "independent_attestation": False,
        }

    except sqlite3.Error:
        if connection.in_transaction:
            connection.execute("ROLLBACK")
        return hold("REPLAY_DATABASE_FAILED")

    finally:
        connection.close()
