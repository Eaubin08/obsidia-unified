"""G2: record a Gencoin candidate on World Bus without granting authority.

This is a local, explicit, non-sovereign, blocked dry-run connector.
It cannot mint Gencoin, verify/issue tickets, or dispatch a world action.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

from periphery.gencoin_sandbox.regime_metrics import RegimeMetrics
from periphery.gencoin_sandbox.regime_truth_gate import apply_regime_truth_gate
from periphery.world_calls.world_action_bus import WorldActionEvent, publish_event


@dataclass(frozen=True)
class G2DryRunBridgeReceipt:
    action_id: str
    candidate_after_truth_gate: float
    gencoin_blocked: bool
    event: WorldActionEvent


def record_gencoin_candidate_dryrun(
    action_id: str,
    gencoin_candidate: float,
    metrics: RegimeMetrics,
    *,
    bus_path: str | Path,
) -> G2DryRunBridgeReceipt:
    """Journal a Gencoin suggestion; keep the World Bus blocked regardless.

    The explicit bus_path must be supplied by trusted application code.
    Never pass a client-controlled filesystem path into this function.
    """
    if not isinstance(action_id, str) or not action_id.strip():
        raise ValueError("G2_ACTION_ID_REQUIRED")
    if (
        isinstance(gencoin_candidate, bool)
        or not isinstance(gencoin_candidate, (int, float))
        or not math.isfinite(gencoin_candidate)
        or gencoin_candidate < 0
    ):
        raise ValueError("G2_CANDIDATE_INVALID")
    if not isinstance(metrics, RegimeMetrics):
        raise TypeError("G2_METRICS_INVALID")
    if not isinstance(bus_path, (str, Path)) or not str(bus_path):
        raise ValueError("G2_EXPLICIT_BUS_PATH_REQUIRED")

    decision = apply_regime_truth_gate(
        action_id, float(gencoin_candidate), metrics
    )

    # This bridge cannot claim sovereign authority even when
    # the Gencoin regime evaluates to a positive local candidate.
    reason = decision.block_reason or "GENCOIN_NON_SOVEREIGN_DRYRUN_ONLY"
    event = publish_event(
        action_id=action_id,
        sovereign_ticket_id="",
        world_call_class="NO_WORLD_CALL",
        action_risk_class="READ_ONLY",
        autonomy_level=0,
        intent="gencoin_value_candidate",
        domain="gencoin",
        blocked=True,
        block_reason=reason,
        bus_path=str(bus_path),
    )
    if event.blocked is not True or event.dry_run_only is not True:
        raise AssertionError("G2_WORLD_BUS_FAIL_CLOSED_VIOLATED")
    return G2DryRunBridgeReceipt(
        action_id=action_id,
        candidate_after_truth_gate=decision.gencoin_candidate,
        gencoin_blocked=decision.gencoin_blocked,
        event=event,
    )
