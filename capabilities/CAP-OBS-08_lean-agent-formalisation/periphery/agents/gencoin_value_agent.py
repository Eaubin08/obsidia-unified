from __future__ import annotations

from typing import Any

from ..common import ActionCandidate, PeripheralSignalPacket
from ..agent_contracts import AgentLayer, NonSovereignAgentSpec, AgentResult, run_agent_safely
from ..gencoin import compute_gencoin

SPEC = NonSovereignAgentSpec(
    agent_id="gencoin_value_agent_v1",
    layer=AgentLayer.GENCOIN,
    description="Computes Gencoin candidate post-proof signal. Never authorizes or executes.",
    can_emit_act=False,
    can_authorize=False,
    can_mutate_kernel=False,
    can_write_memory=False,
)


def compute(action: Any, packet: Any, ticket: Any):
    SPEC.assert_safe()
    return compute_gencoin(action, packet, ticket)


def _run(action: ActionCandidate) -> PeripheralSignalPacket:
    pkt = PeripheralSignalPacket(action_id=action.action_id, domain=action.domain)
    pkt.extra_metrics["gencoin_agent_status"] = "CANDIDATE_PENDING_OS3"
    pkt.extra_metrics["mint_allowed"] = False
    pkt.extra_metrics["gencoin_agent_dry_run"] = True
    return pkt


def run(action: ActionCandidate) -> AgentResult:
    return run_agent_safely(SPEC, _run, action)


def run_with_measured_work(
    action,
    native_outcome,
    evidence,
    journal_path,
):
    """Consume locally verified World Bus work evidence.

    Candidate only. Never certifies economic value or authorizes minting.
    """
    import json
    import math
    from pathlib import Path

    allowed_fields = {
        "action_id",
        "native_status",
        "elapsed_ms",
        "executed_organ_calls",
        "journal_event_ids",
    }

    def hold(reason):
        return {
            "status": "LOCAL_HOLD",
            "reason": reason,
            "agent_executed": False,
            "mint_allowed": False,
            "economic_value_certified": False,
        }

    if not isinstance(evidence, dict) or set(evidence) != allowed_fields:
        return hold("EVIDENCE_SCHEMA_INVALID")

    action_id = getattr(action, "action_id", None)

    if (
        not isinstance(action_id, str)
        or evidence["action_id"] != action_id
        or getattr(native_outcome, "action_id", None) != action_id
    ):
        return hold("ACTION_MISMATCH")

    native_status = getattr(native_outcome, "status", None)

    if (
        native_status != "LOCAL_NATIVE_WORK_DONE_ECONOMY_UNVERIFIED"
        or evidence["native_status"] != native_status
    ):
        return hold("NATIVE_STATUS_INVALID")

    duration = evidence["elapsed_ms"]

    if (
        isinstance(duration, bool)
        or not isinstance(duration, (int, float))
        or not math.isfinite(duration)
        or duration < 0
    ):
        return hold("DURATION_INVALID")

    organs = getattr(native_outcome, "executed_organs", None)

    if (
        not isinstance(organs, tuple)
        or type(evidence["executed_organ_calls"]) is not int
        or evidence["executed_organ_calls"] != len(organs)
    ):
        return hold("WORK_COUNT_MISMATCH")

    results = getattr(native_outcome, "native_results", None)

    if not isinstance(results, tuple):
        return hold("NATIVE_RESULTS_INVALID")

    try:
        expected = sorted(result["event_id"] for result in results)
    except (KeyError, TypeError):
        return hold("NATIVE_EVENTS_INVALID")

    if (
        not expected
        or not isinstance(evidence["journal_event_ids"], list)
        or evidence["journal_event_ids"] != expected
    ):
        return hold("EVENT_BINDING_MISMATCH")

    try:
        journal = Path(journal_path)
        events = [
            json.loads(line)
            for line in journal.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    except (OSError, TypeError, ValueError):
        return hold("JOURNAL_INVALID")

    recorded = {
        event.get("event_id")
        for event in events
        if isinstance(event, dict)
        and event.get("action_id") == action_id
        and event.get("blocked") is True
        and event.get("dry_run_only") is True
    }

    if not set(expected).issubset(recorded):
        return hold("JOURNAL_MISMATCH")

    try:
        result = run(action)
        result.assert_non_sovereign()
    except Exception:
        return hold("NATIVE_AGENT_FAILED")

    packet = result.packet

    if packet.action_id != action_id:
        return hold("NATIVE_PACKET_ACTION_MISMATCH")

    if packet.extra_metrics.get("mint_allowed") is not False:
        return hold("NATIVE_MINT_GUARD_FAILED")

    packet.extra_metrics["measured_work_evidence"] = json.loads(
        json.dumps(evidence, allow_nan=False)
    )
    packet.extra_metrics["measured_work_validated"] = True
    packet.extra_metrics["economic_ok"] = False
    packet.extra_metrics["mint_allowed"] = False

    return {
        "status": "CANDIDATE_ONLY",
        "reason": "MEASURED_WORK_NOT_MONETARY_VALUE",
        "agent_executed": True,
        "agent_id": result.agent_id,
        "packet": packet,
        "mint_allowed": False,
        "economic_value_certified": False,
    }


def run_with_avoided_work(
    action,
    accepted_outcome,
    accepted_evidence,
    accepted_journal,
    rejected_outcome,
    rejected_journal,
    counterfactual_outcome,
    counterfactual_journal,
    avoided_work_ms,
):
    """Native local evidence join; never certifies monetary value."""
    import json
    import math
    from pathlib import Path

    def hold(reason):
        return {
            "status": "LOCAL_HOLD",
            "reason": reason,
            "mint_allowed": False,
            "economic_value_certified": False,
        }

    # Validate rejected work before executing the Gencoin agent.
    if getattr(rejected_outcome, "status", None) != "LOCAL_HOLD":
        return hold("REJECTED_OUTCOME_NOT_HOLD")

    if getattr(rejected_outcome, "economic_projection", None) is not None:
        return hold("REJECTED_OUTCOME_HAS_PROJECTION")

    rejected_id = getattr(rejected_outcome, "action_id", None)

    if not isinstance(rejected_id, str) or not rejected_id:
        return hold("REJECTED_ACTION_INVALID")

    if (
        isinstance(avoided_work_ms, bool)
        or not isinstance(avoided_work_ms, (int, float))
        or not math.isfinite(avoided_work_ms)
        or avoided_work_ms < 0
    ):
        return hold("AVOIDED_WORK_DURATION_INVALID")

    try:
        rejected_events = [
            json.loads(line)
            for line in Path(rejected_journal).read_text(
                encoding="utf-8"
            ).splitlines()
            if line.strip()
        ]

        counterfactual_events = [
            json.loads(line)
            for line in Path(counterfactual_journal).read_text(
                encoding="utf-8"
            ).splitlines()
            if line.strip()
        ]
    except (OSError, TypeError, ValueError):
        return hold("JOURNAL_INVALID")

    rejected_expected = {
        item["event_id"]
        for item in rejected_outcome.native_results
    }

    rejected_recorded = {
        event.get("event_id")
        for event in rejected_events
        if isinstance(event, dict)
        and event.get("action_id") == rejected_id
        and event.get("blocked") is True
        and event.get("dry_run_only") is True
    }

    if not rejected_expected or not rejected_expected.issubset(
        rejected_recorded
    ):
        return hold("REJECTED_JOURNAL_MISMATCH")

    projection = counterfactual_outcome.to_dict()

    if (
        projection.get("status")
        != "LOCAL_WORKFLOW_COMPLETED_ECONOMY_UNVERIFIED"
        or projection.get("dry_run_only") is not True
        or projection.get("world_action_blocked") is not True
    ):
        return hold("COUNTERFACTUAL_INVALID")

    steps = projection.get("completed_steps")

    if not isinstance(steps, list) or len(steps) != 2:
        return hold("COUNTERFACTUAL_STEPS_INVALID")

    kinds = [
        step.get("kind")
        for step in steps
        if isinstance(step, dict)
    ]

    if kinds != ["VALUE_PROJECTION", "DISTRIBUTION_PROJECTION"]:
        return hold("COUNTERFACTUAL_KINDS_INVALID")

    workflow_id = rejected_id + ":counterfactual"

    if projection.get("workflow_id") != workflow_id:
        return hold("COUNTERFACTUAL_ACTION_MISMATCH")

    expected_events = {
        step.get("world_bus_event_id")
        for step in steps
    }

    recorded_events = {
        event.get("event_id")
        for event in counterfactual_events
        if isinstance(event, dict)
        and event.get("action_id") == workflow_id
        and event.get("blocked") is True
        and event.get("dry_run_only") is True
    }

    if (
        None in expected_events
        or len(expected_events) != 2
        or not expected_events.issubset(recorded_events)
    ):
        return hold("COUNTERFACTUAL_JOURNAL_MISMATCH")

    # Existing G23 contract remains the authority for accepted work.
    accepted = run_with_measured_work(
        action,
        accepted_outcome,
        accepted_evidence,
        accepted_journal,
    )

    if accepted.get("status") != "CANDIDATE_ONLY":
        return hold("ACCEPTED_WORK_INVALID")

    if accepted.get("mint_allowed") is not False:
        return hold("GENCOIN_MINT_BOUNDARY_FAILED")

    packet = accepted["packet"]

    packet.extra_metrics["avoided_native_g4_work"] = {
        "rejected_action_id": rejected_id,
        "measured_ms": float(avoided_work_ms),
        "projection_steps_avoided": 2,
        "measurement_basis": "LOCAL_COUNTERFACTUAL_OBSERVATION",
        "production_savings_certified": False,
        "economic_value_eur": None,
    }

    packet.extra_metrics["economic_ok"] = False
    packet.extra_metrics["mint_allowed"] = False

    return {
        "status": "CANDIDATE_ONLY",
        "reason": "VERIFIED_WORK_WITH_LOCAL_AVOIDANCE_OBSERVATION",
        "packet": packet,
        "mint_allowed": False,
        "economic_value_certified": False,
        "real_world_actions": 0,
        "freeze": "HOLD",
        "authority": "KX108_ONLY",
    }


def run_with_functional_gain(
    action,
    native_outcome,
    work_evidence,
    journal_path,
    baseline_records,
    candidate_records,
):
    """Consume structured functional gain through native Gencoin.

    Local candidate only. The supplied observations are not independently
    authenticated. No economic certification or mint authorization.
    """
    from periphery.agents.gencoin_functional_gain_v1 import (
        validate_functional_gain,
    )

    def hold(reason):
        return {
            "status": "LOCAL_HOLD",
            "reason": reason,
            "agent_executed": False,
            "mint_allowed": False,
            "economic_value_certified": False,
        }

    functional = validate_functional_gain(
        baseline_records,
        candidate_records,
    )

    if functional["status"] != "CANDIDATE_ONLY":
        return hold("FUNCTIONAL:" + functional["reason"])

    native = run_with_measured_work(
        action,
        native_outcome,
        work_evidence,
        journal_path,
    )

    if native["status"] != "CANDIDATE_ONLY":
        return hold("NATIVE:" + native.get("reason", "UNKNOWN"))

    packet = native["packet"]

    if (
        packet.extra_metrics.get("mint_allowed") is not False
        or packet.extra_metrics.get("economic_ok") is not False
    ):
        return hold("ECONOMIC_BOUNDARY_FAILED")

    packet.extra_metrics["functional_gain_candidate"] = {
        "case_count": functional["case_count"],
        "baseline_correct": functional["baseline_correct"],
        "candidate_correct": functional["candidate_correct"],
        "net_correctness_gain": functional["net_correctness_gain"],
    }

    packet.extra_metrics["functional_record_structure_validated"] = True
    packet.extra_metrics["functional_execution_independently_authenticated"] = False
    packet.extra_metrics["economic_ok"] = False
    packet.extra_metrics["mint_allowed"] = False

    return {
        "status": "CANDIDATE_ONLY",
        "reason": "STRUCTURED_FUNCTIONAL_GAIN_NOT_MONETARY_VALUE",
        "agent_executed": True,
        "agent_id": native["agent_id"],
        "packet": packet,
        "functional_gain": functional,
        "economic_value_certified": False,
        "mint_allowed": False,
        "authority": "KX108_ONLY",
    }
