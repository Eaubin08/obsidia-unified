"""Opt-in regression for the pinned C5 V1/V2 route-to-Studio boundary.

This is an in-process ASGI request, not a live HTTP-network check. It requires
the already verified historical deployment to be mounted and configured by
the caller; it never copies or writes into that deployment.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest


SOURCE_ENV = "BRODY_C5_PINNED_SOURCE_ROOT"
DEPLOYMENT_ENV = "BRODY_C5_DEPLOYMENT_ROOT"
STUDIO_ENV = "BRODY_C5_STUDIO_ROOT"

BRIEF = (
    "R\u00e9dige une publication LinkedIn expliquant Comment une petite "
    "entreprise peut utiliser l'IA pour am\u00e9liorer son service client "
    "sans perdre le contact humain ?"
)
BRIEF_SHA256 = "0d5b58a30f9fcda116eae9073c95a314ef4b3c95d38379fdb54bd5d57cb0f0d0"
EXPECTED_DRAFT_SHA256 = {
    "V1": "e947e40d4a0dce01002d46d941c7ce5b92ef263aaabc1d88638b465fcae4d04d",
    "V2": "b60160dc5373caa57a9161c8174edaf0d1c84981088dc962d18ed63b9b71da68",
}


_CHILD = r'''
import asyncio, hashlib, json, os, socket, subprocess, sys, traceback
from pathlib import Path

loop = asyncio.SelectorEventLoop()
asyncio.set_event_loop(loop)
source = Path(os.environ["OBSIDIA_ROUTER_ROOT"]).resolve(strict=True)
deployment = Path(os.environ["OBSIDIA_STUDIO_DEPLOYMENT_ROOT"]).resolve(strict=True)
studio_root = Path(os.environ["BRODY_C5_STUDIO_ROOT"]).resolve(strict=True)
network_attempts = []
usb_write_attempts = []

import httpx
import apps.obsidia_api.main as main
from apps.obsidia_api.routes import brody as route
import apps.obsidia_api.brody_real_response_pipeline as response_pipeline
import apps.obsidia_api.brody_editorial_composition as editorial_composition
import apps.obsidia_api.brody_true_voice_adapter as true_voice
import runtime_wiring.source_runtime.graphiti_memory_readonly_activation as graphiti_activation
import studio_native_editorial as studio

def under(path, root):
    return path == root or root in path.parents

assert under(Path(main.__file__).resolve(), source), main.__file__
assert under(Path(route.__file__).resolve(), source), route.__file__
assert under(Path(response_pipeline.__file__).resolve(), source), response_pipeline.__file__
assert under(Path(editorial_composition.__file__).resolve(), source), editorial_composition.__file__
assert under(Path(true_voice.__file__).resolve(), source), true_voice.__file__
assert under(Path(graphiti_activation.__file__).resolve(), source), graphiti_activation.__file__
assert under(Path(studio.__file__).resolve(), studio_root), studio.__file__

# Keep the existing orchestration boundary inert; the route, producer, ASGI
# serializer, and Studio validator remain real.
route.run_brody_automation_layer = lambda **_kwargs: {}
# The route's read-only Graphiti service probe is an external boundary. Keep
# the actual activation logic but make the unavailable-service result explicit.
graphiti_activation._probe_graphiti_readonly = lambda: {
    "graphiti_read_enabled": False,
    "graphiti_live": False,
    "graphiti_source": "GRAPHITI_V20_HTTP_UNAVAILABLE",
    "graphiti_write": False,
}

def blocked_connect(self, *args, **kwargs):
    network_attempts.append([
        Path(frame.filename).name + ":" + str(frame.lineno) + ":" + frame.name
        for frame in traceback.extract_stack(limit=36)[-32:-1]
    ])
    raise PermissionError("C5 test forbids network connections")
socket.socket.connect = blocked_connect
socket.create_connection = lambda *args, **kwargs: blocked_connect(None, *args, **kwargs)
def blocked_popen(*args, **kwargs):
    raise PermissionError("C5 test forbids subprocess launches")
subprocess.Popen = blocked_popen

def audit(event, args):
    if event != "open" or not args or not isinstance(args[0], (str, bytes, os.PathLike)):
        return
    candidate = Path(os.fsdecode(args[0])).resolve()
    mode = args[1] if len(args) > 1 else "r"
    flags = args[2] if len(args) > 2 else 0
    writing = isinstance(mode, str) and any(char in mode for char in "wax+")
    writing = writing or (isinstance(flags, int) and bool(
        flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)
    ))
    if writing and under(candidate, deployment):
        usb_write_attempts.append(str(candidate))
        raise PermissionError("C5 test forbids deployment writes")

sys.addaudithook(audit)
transport = httpx.ASGITransport(app=main.app)
brief = os.environ["BRODY_C5_EXACT_BRIEF"]
assert hashlib.sha256(brief.encode("utf-8")).hexdigest() == os.environ["BRODY_C5_BRIEF_SHA256"]

async def run_version(version):
    body = {
        "message": brief,
        "language": "fr",
        "allow_provider": False,
        "allow_local_model": False,
        "allow_memory_candidate": False,
        "allow_manual_apply": False,
        "compact": False,
        "debug": False,
        "debug_full": False,
        "session_id": "c5-pinned-asgi-regression",
    }
    if version == "V2":
        body["editorial_version"] = "V2"
    async with httpx.AsyncClient(transport=transport, base_url="http://asgi.test") as client:
        response = await client.post(
            "/api/brody/chat",
            json=body,
            headers={"X-API-Key": "c5-asgi-test-only"},
        )
    assert response.status_code == 200, response.status_code
    # Consume the actual FastAPI JSON response, then pass that decoded payload
    # to the real Studio consumer (no direct Python-dict shortcut).
    payload = response.json()
    assert payload["editorial_route_status"] == "CONSULTATIVE_DRAFT_AVAILABLE"
    assert payload["final_answer_source"] == "BRODY_NATIVE_EDITORIAL_" + version
    assert payload["editorial_artifact"]["schema"] == "BRODY_PUBLIC_EDITORIAL_ARTIFACT_" + version
    assert payload["final_answer"] == payload["response"]
    encoded_payload = json.loads(json.dumps(payload, ensure_ascii=False))
    _post, receipt = studio.validate_native_artifact(
        encoded_payload, brief, editorial_version=version
    )
    assert receipt["lineage_verified"] is True
    assert receipt["decision_authority"] == "KX108_ONLY"
    assert receipt["human_approval_required"] is True
    assert receipt["publication_permitted"] is False
    assert receipt["model_calls"] == 0
    assert receipt["e11_consumer_status"] == "CONTEXT_LIMITED"
    assert receipt["draft_sha256"] == os.environ["BRODY_C5_EXPECTED_" + version + "_SHA256"]

    tampered = json.loads(json.dumps(payload, ensure_ascii=False))
    tampered["final_answer"] += " [tampered]"
    try:
        studio.validate_native_artifact(tampered, brief, editorial_version=version)
    except studio.NativeArtifactError as exc:
        assert str(exc) == "BRODY_NATIVE_ARTIFACT_INVALID"
    else:
        raise AssertionError("tampered artifact was admitted")
    return {"route": "PASS", "studio": "PASS", "tamper_refusal": "PASS",
            "draft_sha256": receipt["draft_sha256"],
            "context": receipt["e11_consumer_status"],
            "human_review": receipt["human_approval_required"],
            "publication_permitted": receipt["publication_permitted"],
            "model_calls": receipt["model_calls"]}

async def run_all():
    return {version: await run_version(version) for version in ("V1", "V2")}

results = loop.run_until_complete(run_all())
assert not usb_write_attempts, usb_write_attempts
print(json.dumps({"results": results, "blocked_network_attempts": network_attempts,
                  "network_connection_opened": False,
                  "usb_write_attempts": usb_write_attempts}, separators=(",", ":")))
loop.close()
'''


class PinnedC5ASGIAdmissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        required = (SOURCE_ENV, DEPLOYMENT_ENV, STUDIO_ENV)
        missing = [name for name in required if not os.environ.get(name)]
        if missing:
            raise unittest.SkipTest("configure pinned C5 roots: " + ", ".join(missing))
        for name in required:
            if not Path(os.environ[name]).is_dir():
                raise unittest.SkipTest(name + " is unavailable")

    def test_pinned_v1_v2_asgi_json_admission_and_tamper_refusal(self):
        source = Path(os.environ[SOURCE_ENV]).resolve(strict=True)
        deployment = Path(os.environ[DEPLOYMENT_ENV]).resolve(strict=True)
        studio_root = Path(os.environ[STUDIO_ENV]).resolve(strict=True)
        env = {
            key: os.environ[key]
            for key in ("PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "PYTHONHOME")
            if os.environ.get(key)
        }
        env.update(
            {
                "PYTHONDONTWRITEBYTECODE": "1",
                "APP_ENV": "dev",
                "OBSIDIA_API_KEY": "c5-asgi-test-only",
                "OBSIDIA_ROUTER_ROOT": str(source),
                "OBSIDIA_STUDIO_DEPLOYMENT_ROOT": str(deployment),
                "BRODY_C5_STUDIO_ROOT": str(studio_root),
                "BRODY_C5_EXACT_BRIEF": BRIEF,
                "BRODY_C5_BRIEF_SHA256": BRIEF_SHA256,
                "BRODY_C5_EXPECTED_V1_SHA256": EXPECTED_DRAFT_SHA256["V1"],
                "BRODY_C5_EXPECTED_V2_SHA256": EXPECTED_DRAFT_SHA256["V2"],
                "PYTHONPATH": str(source) + os.pathsep + str(studio_root),
            }
        )
        completed = subprocess.run(
            [sys.executable, "-B", "-c", _CHILD],
            cwd=source,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=240,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr[-4000:])
        report = json.loads(completed.stdout.strip().splitlines()[-1])
        self.assertFalse(report["network_connection_opened"])
        self.assertEqual(report["blocked_network_attempts"], [])
        self.assertEqual(report["usb_write_attempts"], [])
        for version in ("V1", "V2"):
            result = report["results"][version]
            self.assertEqual(result["route"], "PASS")
            self.assertEqual(result["studio"], "PASS")
            self.assertEqual(result["tamper_refusal"], "PASS")
            self.assertEqual(result["draft_sha256"], EXPECTED_DRAFT_SHA256[version])
            self.assertEqual(result["context"], "CONTEXT_LIMITED")
            self.assertTrue(result["human_review"])
            self.assertFalse(result["publication_permitted"])
            self.assertEqual(result["model_calls"], 0)


if __name__ == "__main__":
    unittest.main()
