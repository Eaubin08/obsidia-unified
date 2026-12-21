"""Adaptateur P1 de CAP-SIG-01 : avis Sigma CONSULTATIF sur un domaine, en LECTURE SEULE, sans autorité.

Appelle `sigma.evaluate.evaluate` d'origine. Sigma ne décide jamais : son avis (`x108_gate`) n'autorise aucune action ;
seul KX108 décide. Les traces affichées par Sigma sont écartées. Rien n'est écrit, aucun réseau.
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from sigma.evaluate import evaluate  # noqa: E402

CAPABILITY = "CAP-SIG-01"
DOMAINS = ("bank", "trading", "ecom", "gps_defense_aviation")
MAX_KEYS = 20


def _envelope(**values: Any) -> dict[str, Any]:
    return {"capability": CAPABILITY, "read_only": True, "authority": "NONE", "kernel_authority": "KX108_ONLY",
            "sigma_authority": "CONSULTATIVE_ONLY", **values}


def sigma_consult(domain: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    name = str(domain or "").strip().lower()
    if name not in DOMAINS:
        return _envelope(ok=False, reason="UNSUPPORTED_DOMAIN", supported_domains=list(DOMAINS))
    clean = {str(k)[:60]: v for k, v in list((payload or {}).items())[:MAX_KEYS] if isinstance(v, (str, int, float, bool)) or v is None}
    with contextlib.redirect_stdout(io.StringIO()):
        result = evaluate(name, clean)
    aggregate = result.get("domain_aggregate") or {}
    return _envelope(ok=True, domain=name, payload_keys=sorted(clean), sigma_gate=str(result.get("x108_gate")),
                     verdict=result.get("market_verdict"), reason_code=result.get("reason_code"), severity=result.get("severity"),
                     confidence=result.get("confidence"), unknowns=list(result.get("unknowns") or [])[:10],
                     risk_flags=list(result.get("risk_flags") or [])[:10], contradictions=list(result.get("contradictions") or [])[:10],
                     summary=aggregate.get("summary"), advisory_only=bool(result.get("advisory_only")),
                     allowed_to_decide=bool(result.get("allowed_to_decide")), emits_act=bool(result.get("emits_act")),
                     note="Avis consultatif : il n'autorise rien. Seul KX108 décide.")
