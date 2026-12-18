"""G5: World Bus executes real local Obsidia functions and captures results.

Native local computations: Data Purity Agent + Dimensional Hygiene.
Economic projection is downstream of both; no assertion of economic proof,
no sovereign decision, no physical or network world ACT.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from periphery.agents import data_purity_agent
from periphery.common import ActionCandidate
from periphery.physics_boundary.dimensional_hygiene import check_dimensional_hygiene
from periphery.world_calls.g4_local_workflow import run_local_workflow
from periphery.world_calls.world_action_bus import publish_event

_ID = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
_PURITY_FLAGS = {
    "clean_json_ready", "critical", "rate_limit_active", "bot_detection_active",
    "self_healing_fetch_failed", "dynamic_content_drift", "js_render_failure",
    "geo_blocked",
}
_PURITY_FIELDS = {"freshness_score", "source_count"} | _PURITY_FLAGS
_FORMULA_STATUS = {"symbolic", "heuristic", "measured", "proven"}


@dataclass(frozen=True)
class G5NativeOutcome:
    action_id: str
    status: str
    executed_organs: tuple[str, ...]
    native_results: tuple[dict[str, Any], ...]
    economic_projection: dict[str, Any] | None
    reason: str = ""
    real_world_actions: int = 0
    gencoin_issued: int = 0


def _validate(action_id: str, purity: dict, formula: dict, economy: dict, path: str | Path) -> None:
    if not isinstance(action_id, str) or not _ID.fullmatch(action_id):
        raise ValueError("G5_INVALID_ACTION_ID")
    if not isinstance(path, (str, Path)) or not str(path):
        raise ValueError("G5_EXPLICIT_JOURNAL_REQUIRED")
    if not isinstance(purity, dict) or set(purity) - _PURITY_FIELDS:
        raise ValueError("G5_INVALID_DATA_PURITY_FIELDS")
    for key, value in purity.items():
        if key in _PURITY_FLAGS and not isinstance(value, bool):
            raise ValueError("G5_INVALID_PURITY_FLAG:" + key)
    score = purity.get("freshness_score", 1.0)
    if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(score) or not 0 <= score <= 1:
        raise ValueError("G5_INVALID_FRESHNESS")
    sources = purity.get("source_count", 1)
    if isinstance(sources, bool) or not isinstance(sources, int) or not 0 <= sources <= 10000:
        raise ValueError("G5_INVALID_SOURCE_COUNT")
    if not isinstance(formula, dict) or set(formula) != {"formula_id", "units", "formula_status"}:
        raise ValueError("G5_INVALID_FORMULA")
    fid, units, status = formula["formula_id"], formula["units"], formula["formula_status"]
    if (not isinstance(fid, str) or not _ID.fullmatch(fid)
            or not isinstance(status, str) or status not in _FORMULA_STATUS):
        raise ValueError("G5_INVALID_FORMULA_ID_OR_STATUS")
    if not isinstance(units, list) or not 1 <= len(units) <= 30 or not all(isinstance(u, str) and 1 <= len(u) <= 24 for u in units):
        raise ValueError("G5_INVALID_UNITS")
    if not isinstance(economy, dict) or set(economy) != {"gross_value", "total_debt"}:
        raise ValueError("G5_INVALID_ECONOMY_INPUT")
    # Validate G4 economic fields *before* any native computation or journal.
    from periphery.world_calls.g4_local_workflow import _money
    _money(economy["gross_value"], "GROSS_VALUE")
    _money(economy["total_debt"], "TOTAL_DEBT")


def _record(action_id: str, intent: str, journal: str | Path) -> str:
    event = publish_event(
        action_id=action_id,
        sovereign_ticket_id="",
        world_call_class="NO_WORLD_CALL",
        action_risk_class="READ_ONLY",
        autonomy_level=0,
        intent=intent,
        domain="g5_local_native",
        blocked=True,
        block_reason="G5_NATIVE_RESULT_NOT_AUTHORIZATION",
        bus_path=str(journal),
    )
    if event.blocked is not True or event.dry_run_only is not True or event.sovereign_ticket_id:
        raise RuntimeError("G5_BUS_AUTHORITY_BOUNDARY_FAILED")
    return event.event_id


def run_native_workflow(
    action_id: str,
    *,
    purity: dict[str, Any],
    formula: dict[str, Any],
    economy: dict[str, Any],
    bus_path: str | Path,
) -> G5NativeOutcome:
    """Run real existing local Obsidia functions, then a candidate estimate."""
    _validate(action_id, purity, formula, economy, bus_path)
    executed: list[str] = []
    results: list[dict[str, Any]] = []

    action = ActionCandidate(
        action_id=action_id,
        domain="WORLD_BUS_G5",
        actor_id="WORLD_BUS_LOCAL",
        intent="inspect_native_data_purity",
        action_type="LOCAL_READ_ONLY_COMPUTATION",
        irreversible=False,
        timestamp_plan=datetime.now(timezone.utc).isoformat(),
        payload=dict(purity),
    )
    agent_result = data_purity_agent.run(action)
    agent_result.assert_non_sovereign()
    pkt = agent_result.packet
    purity_event = _record(action_id, "G5_DATA_PURITY_AGENT_LOCAL_RESULT", bus_path)
    executed.append(agent_result.agent_id)
    results.append({
        "organ": agent_result.agent_id,
        "recommended_gate": pkt.recommended_gate,
        "unknowns": list(pkt.unknowns),
        "risk_flags": list(pkt.risk_flags),
        "evidence_refs": list(pkt.evidence_refs),
        "event_id": purity_event,
    })
    if pkt.recommended_gate != "NONE" or pkt.unknowns or pkt.risk_flags or pkt.contradictions:
        return G5NativeOutcome(action_id, "LOCAL_HOLD", tuple(executed), tuple(results), None,
                               reason="DATA_PURITY_AGENT_REPORTED_UNCERTAINTY")

    dim = check_dimensional_hygiene(
        formula["formula_id"], list(formula["units"]), formula["formula_status"]
    )
    dim_event = _record(action_id, "G5_DIMENSIONAL_HYGIENE_LOCAL_RESULT", bus_path)
    executed.append("DIMENSIONAL_HYGIENE")
    results.append({
        "organ": "DIMENSIONAL_HYGIENE",
        "declared_formula_status": dim.status,
        "units_consistent": dim.units_consistent,
        "unknowns": list(dim.unknowns),
        "risk_flags": list(dim.risk_flags),
        "event_id": dim_event,
    })
    if not dim.units_consistent or dim.unknowns or dim.risk_flags:
        return G5NativeOutcome(action_id, "LOCAL_HOLD", tuple(executed), tuple(results), None,
                               reason="DIMENSIONAL_HYGIENE_FAILED")

    estimate = run_local_workflow(
        action_id + ":projection",
        [
            {"id": "estimated_value", "kind": "VALUE_PROJECTION", "input": dict(economy)},
            {"id": "estimated_shares", "kind": "DISTRIBUTION_PROJECTION", "input": {}},
        ],
        bus_path=bus_path,
    )
    return G5NativeOutcome(
        action_id=action_id,
        status="LOCAL_NATIVE_WORK_DONE_ECONOMY_UNVERIFIED",
        executed_organs=tuple(executed),
        native_results=tuple(results),
        economic_projection=estimate.to_dict(),
    )
