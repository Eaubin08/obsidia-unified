"""Offline adversarial tests; never issue a real sovereign action."""

import base64
import copy
import json
import socket

import unittest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from obsidure_native_certifier_v1 import (
    Hold, REQUIRED_COMMIT, SCHEMA, canonical, challenge, sha,
    sign_report, verify_report, verify_response,
    send, receive, matches_pinned_source,
)


def fixture():
    request = challenge()
    action = request["action_id"]
    journal = ("".join(json.dumps({
        "action_id": event_action, "blocked": True,
        "dry_run_only": True, "sovereign_ticket_id": "",
    }) + "\n" for event_action in (action, action, action + ":projection", action + ":projection"))).encode()
    result = {
        "schema": SCHEMA,
        "type": "result",
        "nonce": request["nonce"],
        "action_id": action,
        "producer_commit": REQUIRED_COMMIT,
        "producer_claimed_execution": True,
        "mint_allowed": False,
        "real_act_allowed": False,
        "native": {
            "action_id": action, "status": "CANDIDATE_ONLY",
            "executed_organs": ["purity"], "real_world_actions": 0,
            "gencoin_issued": 0,
        },
        "runtime": {
            "mission_id": action, "verified": True,
            "decision_authority": False, "execution_authority": False,
            "memory_write": False, "kernel_mutation": False,
            "emits_act": False,
        },
        "journal_base64": base64.b64encode(journal).decode(),
        "journal_sha256": sha(journal),
    }
    return request, result


ATTACKS = [
    lambda r: r.update(nonce="0" * 64),
    lambda r: r.update(action_id="WRONG"),
    lambda r: r.update(producer_commit="0" * 40),
    lambda r: r.update(mint_allowed=True),
    lambda r: r.update(real_act_allowed=True),
    lambda r: r["native"].update(real_world_actions=1),
    lambda r: r["native"].update(status="LOCAL_HOLD"),
    lambda r: r["native"].update(gencoin_issued=1),
    lambda r: r["native"].update(action_id="WRONG"),
    lambda r: r["runtime"].update(mission_id="WRONG"),
    lambda r: r["runtime"].update(execution_authority=True),
    lambda r: r["runtime"].update(verified=False),
    lambda r: r.update(journal_sha256="0" * 64),
    lambda r: r.update(journal_base64="malformed"),
]


class WitnessTests(unittest.TestCase):
    def test_actual_g5_journal_base_and_projection_events(self):
        req, result = fixture()
        observation = verify_response(req, result)
        self.assertEqual(observation["journal_event_count"], 4)

    def test_journal_other_actions_rejected_even_with_matching_hash(self):
        for malicious_action in (
            "OTHER-MISSION",
            "OTHER-MISSION:projection",
            "G592-WITNESS-FAKE:projection",
            "G592-WITNESS-FAKE:projection:extra",
        ):
            with self.subTest(action=malicious_action):
                req, result = fixture()
                rows = [json.loads(s) for s in base64.b64decode(result["journal_base64"]).splitlines()]
                rows[2]["action_id"] = malicious_action
                journal = ("\n".join(json.dumps(row) for row in rows) + "\n").encode()
                result["journal_base64"] = base64.b64encode(journal).decode()
                result["journal_sha256"] = sha(journal)
                with self.assertRaisesRegex(Hold, "JOURNAL_ACTION_MISMATCH"):
                    verify_response(req, result)

    def test_journal_missing_projection_denied(self):
        req, result = fixture()
        rows = [json.loads(s) for s in base64.b64decode(result["journal_base64"]).splitlines()]
        rows.pop()
        journal = ("\n".join(json.dumps(row) for row in rows) + "\n").encode()
        result["journal_base64"] = base64.b64encode(journal).decode()
        result["journal_sha256"] = sha(journal)
        with self.assertRaisesRegex(Hold, "JOURNAL_EVENT_DISTRIBUTION_INVALID"):
            verify_response(req, result)

    def test_journal_projection_boundary_denied(self):
        req, result = fixture()
        rows = [json.loads(s) for s in base64.b64decode(result["journal_base64"]).splitlines()]
        rows[2]["blocked"] = False
        journal = ("\n".join(json.dumps(row) for row in rows) + "\n").encode()
        result["journal_base64"] = base64.b64encode(journal).decode()
        result["journal_sha256"] = sha(journal)
        with self.assertRaisesRegex(Hold, "JOURNAL_WORLD_ACT_BOUNDARY"):
            verify_response(req, result)

    def test_pinned_source_accepts_raw_bom_crlf_without_weakening_pin(self):
        committed = b"\xef\xbb\xbf\"\"\"runtime\"\"\"\r\nvalue = 1\r\n"
        pinned_raw = sha(committed)
        self.assertTrue(matches_pinned_source(committed, pinned_raw))
        self.assertFalse(matches_pinned_source(committed + b"# modified", pinned_raw))
        self.assertFalse(matches_pinned_source(committed[3:], pinned_raw))

    def test_pinned_source_still_accepts_original_lf_capture(self):
        committed = b"line 1\r\nline 2\r\n"
        pin_lf = sha(committed.replace(b"\r\n", b"\n"))
        self.assertTrue(matches_pinned_source(committed, pin_lf))
        self.assertFalse(matches_pinned_source(committed + b"extra", pin_lf))

    def test_wire_protocol_local_socket_roundtrip(self):
        req, result = fixture()
        first, second = socket.socketpair()
        try:
            first.settimeout(2)
            second.settimeout(2)
            send(first, req)
            self.assertEqual(receive(second), req)
            send(second, result)
            self.assertEqual(receive(first), result)
        finally:
            first.close()
            second.close()

    def test_valid_boundary_observation_has_no_false_execution_attestation(self):
        req, result = fixture()
        observation = verify_response(req, result)
        self.assertTrue(observation["remote_message_boundary_validated"])
        self.assertFalse(observation["producer_identity_authenticated"])
        self.assertFalse(observation["internals_independently_observed"])
        self.assertFalse(observation["independent_execution_attestation"])

    def test_adversarial_denials(self):
        for i, mutate in enumerate(ATTACKS):
            with self.subTest(case=i):
                req, result = fixture()
                mutate(result)
                with self.assertRaises(Hold):
                    verify_response(req, result)

    def test_bad_journal_event_denied_even_with_matching_hash(self):
        req, result = fixture()
        journal = (json.dumps({
            "action_id": req["action_id"], "blocked": False,
            "dry_run_only": False, "sovereign_ticket_id": "ABUSE",
        }) + "\n").encode()
        result["journal_base64"] = base64.b64encode(journal).decode()
        result["journal_sha256"] = sha(journal)
        with self.assertRaisesRegex(Hold, "JOURNAL_WORLD_ACT_BOUNDARY"):
            verify_response(req, result)

    def test_certificate_signature_and_tamper_denial(self):
        req, result = fixture()
        key = Ed25519PrivateKey.generate()
        signed = sign_report(key, verify_response(req, result))
        self.assertTrue(verify_report(signed))
        forged = copy.deepcopy(signed)
        forged["payload"]["observation"]["native_executed_organs"] = ["forged"]
        self.assertFalse(verify_report(forged))
        forged2 = copy.deepcopy(signed)
        forged2["payload"]["independent_execution_attestation"] = True
        forged2["payload_sha256"] = sha(canonical(forged2["payload"]))
        self.assertFalse(verify_report(forged2))


if __name__ == "__main__":
    unittest.main()
