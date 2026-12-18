"""G4: real LOCAL computations through World Bus, no external ACT.

World Bus can process and correlate a small sequential work unit, then
produce an unverified Gencoin economic PROJECTION. No mint or payment.
"""

from __future__ import annotations

import hashlib
import math
import re
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from periphery.gencoin_distribution import compute_distribution
from periphery.world_calls.world_action_bus import publish_event


_VALID_ID = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
_ALLOWED_STEPS = {"TEXT_METRICS", "VALUE_PROJECTION", "DISTRIBUTION_PROJECTION"}


@dataclass(frozen=True)
class LocalWorkResult:
    workflow_id: str
    status: str
    completed_steps: tuple[dict[str, Any], ...]
    world_action_blocked: bool = True
    dry_run_only: bool = True
    actual_gencoin_minted: Decimal = Decimal("0")
    external_actions_executed: int = 0

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["actual_gencoin_minted"] = "0"
        result["completed_steps"] = list(self.completed_steps)
        return result


def _money(value: Any, label: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise ValueError("G4_INVALID_" + label)
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("G4_INVALID_" + label)
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("G4_INVALID_" + label) from None
    if not result.is_finite() or result < 0:
        raise ValueError("G4_INVALID_" + label)
    return result


def _plan(steps: list[dict[str, Any]]) -> None:
    if not isinstance(steps, list) or not 1 <= len(steps) <= 12:
        raise ValueError("G4_INVALID_PLAN")
    ids: set[str] = set()
    prior_kind = None
    for step in steps:
        if not isinstance(step, dict) or set(step) != {"id", "kind", "input"}:
            raise ValueError("G4_INVALID_STEP")
        sid, kind, data = step["id"], step["kind"], step["input"]
        if not isinstance(sid, str) or not _VALID_ID.fullmatch(sid) or sid in ids:
            raise ValueError("G4_INVALID_STEP_ID")
        if kind not in _ALLOWED_STEPS or not isinstance(data, dict):
            raise ValueError("G4_UNKNOWN_CAPABILITY")
        if kind == "TEXT_METRICS":
            if set(data) != {"text"} or not isinstance(data["text"], str):
                raise ValueError("G4_INVALID_TEXT_INPUT")
            if len(data["text"]) > 100_000:
                raise ValueError("G4_TEXT_TOO_LARGE")
        elif kind == "VALUE_PROJECTION":
            if set(data) != {"gross_value", "total_debt"}:
                raise ValueError("G4_INVALID_VALUE_INPUT")
            _money(data["gross_value"], "GROSS_VALUE")
            _money(data["total_debt"], "TOTAL_DEBT")
        else:
            if data or prior_kind != "VALUE_PROJECTION":
                raise ValueError("G4_DISTRIBUTION_REQUIRES_PRIOR_VALUE")
        ids.add(sid)
        prior_kind = kind


def run_local_workflow(
    workflow_id: str,
    steps: list[dict[str, Any]],
    *,
    bus_path: str | Path,
) -> LocalWorkResult:
    """Run whitelisted in-process work, correlate results via World Bus.

    An explicit journal path must be provided by trusted application code.
    The client input cannot choose it. The journal describes LOCAL work;
    it never grants permission to perform a world action or mint.
    """
    if not isinstance(workflow_id, str) or not _VALID_ID.fullmatch(workflow_id):
        raise ValueError("G4_INVALID_WORKFLOW_ID")
    if not isinstance(bus_path, (str, Path)) or not str(bus_path):
        raise ValueError("G4_EXPLICIT_JOURNAL_REQUIRED")
    _plan(steps)  # Validate the WHOLE workflow before any journal write.

    results: list[dict[str, Any]] = []
    last_net: Decimal | None = None
    for step in steps:
        kind = step["kind"]
        data = step["input"]
        if kind == "TEXT_METRICS":
            raw = data["text"]
            output = {
                "characters": len(raw),
                "words": len(raw.split()),
                "lines": 0 if not raw else len(raw.splitlines()),
                "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
            }
        elif kind == "VALUE_PROJECTION":
            gross = _money(data["gross_value"], "GROSS_VALUE")
            debt = _money(data["total_debt"], "TOTAL_DEBT")
            last_net = max(Decimal(0), gross - debt)
            output = {
                "gross_value": str(gross),
                "total_debt": str(debt),
                "net_value_projection": str(last_net),
                "economic_provenance": "UNVERIFIED_INPUT_ESTIMATE_ONLY",
            }
        else:
            assert last_net is not None
            projection = compute_distribution(workflow_id, float(last_net))
            projection.assert_human_priority()
            # Reflect the EXISTING Gencoin policy exactly. Its agent cap
            # can leave a residual; never silently pretend shares total 100%.
            shares = {
                "human_share_projection": Decimal(str(projection.human_share)),
                "audit_share_projection": Decimal(str(projection.audit_share)),
                "maintenance_share_projection": Decimal(str(projection.maintenance_share)),
                "agent_share_projection": Decimal(str(projection.agent_share)),
                "reserve_share_projection": Decimal(str(projection.reserve_share)),
                "burn_or_zero_projection": Decimal(str(projection.burn_or_zero_share)),
            }
            residual = last_net - sum(shares.values(), Decimal(0))
            output = {
                **{key: str(value) for key, value in shares.items()},
                "unallocated_value_projection": str(residual),
                "allocation_complete": residual == 0,
                "mint_allowed": False,
                "payout_executed": False,
                "economic_provenance": "UNVERIFIED_INPUT_ESTIMATE_ONLY",
            }
        event = publish_event(
            action_id=workflow_id,
            sovereign_ticket_id="",
            world_call_class="NO_WORLD_CALL",
            action_risk_class="READ_ONLY",
            autonomy_level=0,
            intent="g4_local_workflow:" + kind,
            domain="local_workflow",
            blocked=True,
            block_reason="G4_NO_EXTERNAL_ACT_OR_SOVEREIGN_PERMISSION",
            bus_path=str(bus_path),
        )
        if event.blocked is not True or event.dry_run_only is not True:
            raise RuntimeError("G4_WORLD_BUS_AUTHORITY_BOUNDARY_VIOLATED")
        results.append({
            "step_id": step["id"],
            "kind": kind,
            "status": "LOCAL_COMPLETED",
            "result": output,
            "world_bus_event_id": event.event_id,
        })
    return LocalWorkResult(
        workflow_id=workflow_id,
        status="LOCAL_WORKFLOW_COMPLETED_ECONOMY_UNVERIFIED",
        completed_steps=tuple(results),
    )
