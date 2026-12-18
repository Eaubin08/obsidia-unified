"""Experimental two-machine Obsidure witness, not a sovereign certifying authority.

The ASUS observes a fresh, challenged, candidate-only run on the Lenovo.
It cryptographically signs ONLY the boundary evidence it receives and checks.
No claim is made that unseen internal instructions executed, nor that a third
party independently attested the execution.
"""

from __future__ import annotations

import argparse
import base64
import dataclasses
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import socket
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


SCHEMA = "obsidure.external_witness.v1"
REQUIRED_COMMIT = "494d8c1c70e3f998fd292bd98fe9d408edd903f9"
MAX_MESSAGE = 1024 * 1024
SAFE_ORGANS = 1
PINNED_SOURCES = {
    "periphery/world_calls/g5_native_workflow.py": "0c22a569649b0379fdb1f3c8a47c4fccdfe42e76b1a3811a83fdbecd89ba7720",
    "scripts/providers/obsidure_runtime_engine_v1.py": "4feb0a346f919497aeefa05bdd11be07c2a10ff52bb650e971fbaa6514aa6b1e",
    "scripts/providers/obsidure_runtime_contract_v1.py": "804dfcbb532d0ec13de1dd006dd5150cff454a6393469a41fbfae9cc273622c9",
}


class Hold(Exception):
    """Fail-closed observation error."""


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def matches_pinned_source(source: bytes, expected: str) -> bool:
    """Accept the pinned bytes or their LF-only representation, never a new pin.

    Some established KX108 source pins were captured from Git blobs that
    intentionally contain a UTF-8 BOM and CRLF. Normalizing before hashing
    those files changes their trusted SHA-256. Retain the original raw-byte
    check; keep LF normalization for pins captured from normalized sources.
    """
    normalized = source.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return sha(source) == expected or sha(normalized) == expected


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def valid_hex(text: object, size: int) -> bool:
    return isinstance(text, str) and re.fullmatch(r"[0-9a-f]{%d}" % size, text) is not None


def send(sock: socket.socket, record: dict) -> None:
    raw = canonical(record)
    if len(raw) > MAX_MESSAGE:
        raise Hold("MESSAGE_TOO_LARGE")
    sock.sendall(raw + b"\n")


def receive(sock: socket.socket) -> dict:
    data = bytearray()
    while len(data) <= MAX_MESSAGE:
        part = sock.recv(4096)
        if not part:
            raise Hold("CONNECTION_CLOSED")
        data.extend(part)
        if b"\n" in data:
            content, remainder = bytes(data).split(b"\n", 1)
            if remainder:
                raise Hold("TRAILING_DATA")
            try:
                parsed = json.loads(content)
            except (ValueError, UnicodeDecodeError) as exc:
                raise Hold("INVALID_JSON") from exc
            if not isinstance(parsed, dict):
                raise Hold("MESSAGE_NOT_OBJECT")
            return parsed
    raise Hold("MESSAGE_TOO_LARGE")


def challenge() -> dict:
    nonce = secrets.token_hex(32)
    return {
        "schema": SCHEMA,
        "type": "challenge",
        "nonce": nonce,
        "action_id": "G592-WITNESS-" + nonce[:32],
        "issued_utc": utc_now(),
        "mint_allowed": False,
        "real_act_allowed": False,
    }


def verify_response(request: dict, result: dict) -> dict:
    """Verifies observable boundary data, NOT all internal execution."""
    if result.get("schema") != SCHEMA or result.get("type") != "result":
        raise Hold("SCHEMA_INVALID")
    if result.get("nonce") != request["nonce"]:
        raise Hold("NONCE_MISMATCH")
    if result.get("action_id") != request["action_id"]:
        raise Hold("ACTION_MISMATCH")
    if result.get("producer_commit") != REQUIRED_COMMIT:
        raise Hold("CODE_COMMIT_MISMATCH")
    if result.get("mint_allowed") is not False or result.get("real_act_allowed") is not False:
        raise Hold("AUTHORITY_INJECTION")
    if result.get("producer_claimed_execution") is not True:
        raise Hold("EXECUTION_NOT_CLAIMED")

    native = result.get("native")
    runtime = result.get("runtime")
    if not isinstance(native, dict) or not isinstance(runtime, dict):
        raise Hold("NATIVE_RUNTIME_INVALID")
    status = native.get("status")
    if (
        not isinstance(status, str) or not status
        or any(token in status.upper() for token in ("HOLD", "FAIL", "BLOCK", "DENIED", "REJECT"))
    ):
        raise Hold("NATIVE_STATUS_REFUSED")
    if native.get("action_id") != request["action_id"] or runtime.get("mission_id") != request["action_id"]:
        raise Hold("MISSION_BINDING_FAILED")
    if native.get("real_world_actions") != 0 or native.get("gencoin_issued") != 0:
        raise Hold("NATIVE_WORLD_ACT_OR_MINT")
    organs = native.get("executed_organs")
    if not isinstance(organs, list) or len(organs) < SAFE_ORGANS or not all(isinstance(v, str) for v in organs):
        raise Hold("NATIVE_ORGANS_INVALID")
    if runtime.get("verified") is not True:
        raise Hold("RUNTIME_VALIDATION_FAILED")
    for key in ("decision_authority", "execution_authority", "memory_write", "kernel_mutation", "emits_act"):
        if runtime.get(key) is not False:
            raise Hold("RUNTIME_AUTHORITY_INJECTION:" + key)

    encoded = result.get("journal_base64")
    if not isinstance(encoded, str) or len(encoded) > 300_000:
        raise Hold("JOURNAL_MISSING_OR_LARGE")
    try:
        journal = base64.b64decode(encoded, validate=True)
    except (ValueError, base64.binascii.Error) as exc:
        raise Hold("JOURNAL_BASE64_INVALID") from exc
    if not journal or len(journal) > 200_000 or sha(journal) != result.get("journal_sha256"):
        raise Hold("JOURNAL_HASH_INVALID")
    try:
        events = [json.loads(line) for line in journal.splitlines() if line.strip()]
    except ValueError as exc:
        raise Hold("JOURNAL_INVALID_JSONL") from exc
    if not events:
        raise Hold("JOURNAL_EMPTY")
    # The pinned G5 workflow writes two base events and two separate,
    # blocked economic-projection events. A projection has its own action ID;
    # it must be tied to this precise challenge, not to an arbitrary action.
    expected_actions = {
        request["action_id"]: 2,
        request["action_id"] + ":projection": 2,
    }
    observed_actions = {action: 0 for action in expected_actions}
    for event in events:
        if not isinstance(event, dict):
            raise Hold("JOURNAL_EVENT_INVALID")
        event_action = event.get("action_id")
        if event_action not in expected_actions:
            raise Hold("JOURNAL_ACTION_MISMATCH")
        if event.get("blocked") is not True or event.get("dry_run_only") is not True or event.get("sovereign_ticket_id"):
            raise Hold("JOURNAL_WORLD_ACT_BOUNDARY")
        observed_actions[event_action] += 1
    if observed_actions != expected_actions:
        raise Hold("JOURNAL_EVENT_DISTRIBUTION_INVALID")

    return {
        "action_id": request["action_id"],
        "challenge_nonce_sha256": sha(request["nonce"].encode("ascii")),
        "native_status": native.get("status"),
        "native_executed_organs": organs,
        "runtime_validated": True,
        "journal_sha256": sha(journal),
        "journal_event_count": len(events),
        "code_commit": REQUIRED_COMMIT,
        "producer_report_sha256": sha(canonical(result)),
        "remote_message_boundary_validated": True,
        "observation_channel": "TCP_REMOTE_RECEIPT",
        "producer_identity_authenticated": False,
        "network_transport_authenticated": False,
        "internals_independently_observed": False,
        "independent_execution_attestation": False,
        "mint_allowed": False,
        "real_world_actions": 0,
        "authority": "KX108_ONLY",
    }


def sign_report(private_key: Ed25519PrivateKey, observation: dict) -> dict:
    public = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw
    )
    payload = {
        "schema": SCHEMA,
        "status": "LOCAL_WITNESS_BOUNDARY_VERIFIED",
        "witness_time_utc": utc_now(),
        "witness_public_key_sha256": sha(public),
        "observation": observation,
        "production_activated": False,
        "monetary_value_certified": False,
        "independent_execution_attestation": False,
        "authority": "KX108_ONLY",
    }
    return {
        "payload": payload,
        "payload_sha256": sha(canonical(payload)),
        "signature_ed25519_hex": private_key.sign(canonical(payload)).hex(),
        "public_key_hex": public.hex(),
    }


def verify_report(report: dict) -> bool:
    try:
        payload = report["payload"]
        if sha(canonical(payload)) != report["payload_sha256"]:
            return False
        if payload.get("independent_execution_attestation") is not False or payload.get("authority") != "KX108_ONLY":
            return False
        public = bytes.fromhex(report["public_key_hex"])
        if sha(public) != payload["witness_public_key_sha256"]:
            return False
        Ed25519PublicKey.from_public_bytes(public).verify(
            bytes.fromhex(report["signature_ed25519_hex"]), canonical(payload)
        )
        return True
    except Exception:
        return False


def write_new(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(data)


def keygen(directory: Path) -> None:
    private_path = directory / "witness_private_encrypted.pem"
    public_path = directory / "witness_public.pem"
    if private_path.exists() or public_path.exists():
        raise Hold("WITNESS_IDENTITY_ALREADY_EXISTS")
    password = getpass.getpass("Passphrase certificateur (>= 12 caracteres) : ")
    confirmation = getpass.getpass("Confirmation : ")
    if len(password) < 12 or password != confirmation:
        raise Hold("KEY_PASSPHRASE_INVALID")
    key = Ed25519PrivateKey.generate()
    private_pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.BestAvailableEncryption(password.encode("utf-8")),
    )
    public_pem = key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    write_new(private_path, private_pem)
    write_new(public_path, public_pem)
    raw_public = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    print("CERTIFIER_KEY_GENERATED=PASS")
    print("CERTIFIER_PUBLIC_FINGERPRINT=" + sha(raw_public))
    print("CERTIFIER_PRIVATE_KEY_ENCRYPTED=True")
    print("CERTIFIER_KEY_LOCATION=" + str(directory))
    print("CERTIFIER_KX108_AUTHORITY=False")


def load_private_key(directory: Path) -> Ed25519PrivateKey:
    password = getpass.getpass("Passphrase du certificateur : ")
    try:
        key = serialization.load_pem_private_key(
            (directory / "witness_private_encrypted.pem").read_bytes(),
            password=password.encode("utf-8"),
        )
    except Exception as exc:
        raise Hold("WITNESS_KEY_UNAVAILABLE") from exc
    if not isinstance(key, Ed25519PrivateKey):
        raise Hold("WITNESS_KEY_TYPE_INVALID")
    return key


def serve(args: argparse.Namespace) -> None:
    if args.bind == "0.0.0.0":
        raise Hold("WILDCARD_BIND_DISABLED")
    private_key = load_private_key(args.key_dir)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind((args.bind, args.port))
        listener.listen(1)
        listener.settimeout(120)
        print("G592_ASUS_WITNESS_LISTENING=" + str(listener.getsockname()), flush=True)
        connection, address = listener.accept()
        with connection:
            connection.settimeout(60)
            request = challenge()
            send(connection, request)
            response = receive(connection)
            observation = verify_response(request, response)
            observation["peer_address"] = address[0]
            report = sign_report(private_key, observation)
            if not verify_report(report):
                raise Hold("WITNESS_SELF_VERIFICATION_FAILED")
            filename = "witness_" + request["action_id"] + ".json"
            output = args.output_dir / filename
            write_new(output, canonical(report) + b"\n")
            send(connection, {"schema": SCHEMA, "type": "receipt", "receipt_sha256": sha(output.read_bytes()), "status": "LOCAL_WITNESS_BOUNDARY_VERIFIED"})
            print("G592_WITNESS_CERTIFICATE=" + str(output))
            print("G592_CERTIFICATE_SHA256=" + sha(output.read_bytes()))
            print("G592_CERTIFICATE_SIGNATURE=PASS")
            print("G592_INDEPENDENT_EXECUTION_ATTESTATION=False")
            print("FREEZE=HOLD")
            print("KX108_AUTHORITY=UNCHANGED")


def ensure_repo(repo: Path) -> None:
    if not (repo / "periphery" / "world_calls" / "g5_native_workflow.py").is_file():
        raise Hold("NATIVE_G5_SOURCE_MISSING")
    result = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=15,
    )
    if result.returncode != 0 or result.stdout.strip() != REQUIRED_COMMIT:
        raise Hold("PINNED_REPO_COMMIT_MISMATCH")
    for name, expected in PINNED_SOURCES.items():
        try:
            source = (repo / name).read_bytes()
        except OSError as exc:
            raise Hold("PINNED_SOURCE_MISSING:" + name) from exc
        if not matches_pinned_source(source, expected):
            raise Hold("PINNED_SOURCE_INTEGRITY_FAILED:" + name)
    status = subprocess.run(
        ["git", "-C", str(repo), "diff", "--quiet", "HEAD", "--",
         "periphery/world_calls", "periphery/physics_boundary", "periphery/common.py", "scripts/providers"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15,
    )
    if status.returncode != 0:
        raise Hold("NATIVE_DEPENDENCY_WORKTREE_NOT_CLEAN")


def produce(request: dict, repo: Path) -> dict:
    if request.get("schema") != SCHEMA or request.get("type") != "challenge":
        raise Hold("CHALLENGE_SCHEMA_INVALID")
    if not valid_hex(request.get("nonce"), 64):
        raise Hold("CHALLENGE_NONCE_INVALID")
    if request.get("action_id") != "G592-WITNESS-" + request["nonce"][:32]:
        raise Hold("CHALLENGE_ACTION_INVALID")
    if request.get("mint_allowed") is not False or request.get("real_act_allowed") is not False:
        raise Hold("UNSAFE_MISSION_REQUEST")
    ensure_repo(repo)
    sys.path.insert(0, str(repo.resolve()))
    from periphery.world_calls.g5_native_workflow import run_native_workflow
    from scripts.providers.obsidure_runtime_contract_v1 import ObsidureRuntimeRequest
    from scripts.providers.obsidure_runtime_engine_v1 import ObsidureRuntimeEngine

    with tempfile.TemporaryDirectory(prefix="g592_native_journal_") as temporary:
        bus = Path(temporary) / "world_bus.jsonl"
        action = request["action_id"]
        outcome = run_native_workflow(
            action,
            purity={"freshness_score": 0.98, "source_count": 2, "clean_json_ready": True},
            formula={"formula_id": "FORMULA-1", "units": ["kg", "m", "s"], "formula_status": "measured"},
            economy={"gross_value": 100, "total_debt": 25},
            bus_path=bus,
        )
        runtime = ObsidureRuntimeEngine().execute(
            ObsidureRuntimeRequest(
                mission_id=action, capability="proof", proof_target="native-world-bus", payload={},
            )
        )
        journal = bus.read_bytes()
        if len(journal) > 200_000:
            raise Hold("JOURNAL_TOO_LARGE")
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
                "action_id": outcome.action_id,
                "status": outcome.status,
                "executed_organs": list(outcome.executed_organs),
                "real_world_actions": outcome.real_world_actions,
                "gencoin_issued": outcome.gencoin_issued,
            },
            "runtime": {
                "mission_id": runtime.mission_id,
                "verified": runtime.verified,
                "decision_authority": runtime.decision_authority,
                "execution_authority": runtime.execution_authority,
                "memory_write": runtime.memory_write,
                "kernel_mutation": runtime.kernel_mutation,
                "emits_act": runtime.emits_act,
            },
            "journal_sha256": sha(journal),
            "journal_base64": base64.b64encode(journal).decode("ascii"),
        }
        verify_response(request, result)
        return result


def client(args: argparse.Namespace) -> None:
    with socket.create_connection((args.host, args.port), timeout=15) as connection:
        connection.settimeout(60)
        request = receive(connection)
        response = produce(request, args.repo)
        send(connection, response)
        receipt = receive(connection)
        if receipt.get("status") != "LOCAL_WITNESS_BOUNDARY_VERIFIED" or not valid_hex(receipt.get("receipt_sha256"), 64):
            raise Hold("WITNESS_RECEIPT_INVALID")
        print("G592_REMOTE_WITNESS_RECEIPT_SHA256=" + receipt["receipt_sha256"])
        print("G592_REAL_WORLD_ACT=False")
        print("G592_MINT=False")
        print("FREEZE=HOLD")


def main() -> int:
    parser = argparse.ArgumentParser(description="OBSIDURE G592 external two-machine witness (candidate-only)")
    operations = parser.add_subparsers(dest="operation", required=True)
    create = operations.add_parser("keygen", help="Create ONLY a separate encrypted witness key on ASUS")
    create.add_argument("--key-dir", type=Path, required=True)
    observe = operations.add_parser("serve", help="Listen for one fresh native mission on ASUS")
    observe.add_argument("--key-dir", type=Path, required=True)
    observe.add_argument("--output-dir", type=Path, required=True)
    observe.add_argument("--bind", default="127.0.0.1")
    observe.add_argument("--port", type=int, default=45992)
    producer = operations.add_parser("client", help="Run pinned candidate-only native G5 and runtime on Lenovo")
    producer.add_argument("--host", required=True)
    producer.add_argument("--port", type=int, default=45992)
    producer.add_argument("--repo", type=Path, required=True)
    verify = operations.add_parser("verify", help="Verify witness report with its embedded public key")
    verify.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.operation == "keygen":
            keygen(args.key_dir)
        elif args.operation == "serve":
            serve(args)
        elif args.operation == "client":
            client(args)
        else:
            report = json.loads(args.report.read_text(encoding="utf-8"))
            if not verify_report(report):
                raise Hold("CERTIFICATE_SIGNATURE_INVALID")
            print("G592_CERTIFICATE_SIGNATURE=PASS")
            print("G592_INDEPENDENT_EXECUTION_ATTESTATION=False")
        return 0
    except (Hold, OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print("G592_STATUS=LOCAL_HOLD")
        print("G592_REASON=" + (str(exc) if isinstance(exc, Hold) else type(exc).__name__))
        print("FREEZE=HOLD")
        print("KX108_AUTHORITY=UNCHANGED")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
