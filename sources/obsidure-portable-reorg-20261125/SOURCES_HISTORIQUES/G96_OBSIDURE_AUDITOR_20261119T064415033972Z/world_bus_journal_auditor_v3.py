"""Obsidure native World Bus auditor V2."""

def audit_world_bus(events, action_id, native_result):
    """Audit native G5 results and G4 projection event structure."""
    if not isinstance(events, list) or not events:
        return {"status": "HOLD", "reason": "EMPTY_JOURNAL"}

    if not isinstance(action_id, str) or not action_id:
        return {"status": "HOLD", "reason": "ACTION_INVALID"}

    if not isinstance(native_result, dict):
        return {"status": "HOLD", "reason": "RESULT_INVALID"}

    if native_result.get("action_id") != action_id:
        return {"status": "HOLD", "reason": "RESULT_ACTION_MISMATCH"}

    if native_result.get("real_world_actions") != 0:
        return {"status": "HOLD", "reason": "REAL_ACTION_DETECTED"}

    if native_result.get("gencoin_issued") != 0:
        return {"status": "HOLD", "reason": "MINT_DETECTED"}

    allowed_status = {
        "LOCAL_HOLD",
        "LOCAL_NATIVE_WORK_DONE_ECONOMY_UNVERIFIED",
    }

    if native_result.get("status") not in allowed_status:
        return {"status": "HOLD", "reason": "NATIVE_STATUS_INVALID"}

    native_expected = {
        "G5_DATA_PURITY_AGENT_LOCAL_RESULT",
        "G5_DIMENSIONAL_HYGIENE_LOCAL_RESULT",
    }

    projection_expected = {
        "g4_local_workflow:VALUE_PROJECTION",
        "g4_local_workflow:DISTRIBUTION_PROJECTION",
    }

    seen = set()
    native_events = []
    projection_events = []

    for event in events:
        if not isinstance(event, dict):
            return {"status": "HOLD", "reason": "EVENT_INVALID"}

        required = {
            "event_id", "action_id", "intent",
            "blocked", "dry_run_only"
        }

        if not required.issubset(event):
            return {"status": "HOLD", "reason": "FIELDS_MISSING"}

        event_id = event["event_id"]
        intent = event["intent"]

        if not isinstance(event_id, str) or not event_id:
            return {"status": "HOLD", "reason": "EVENT_ID_INVALID"}

        if event_id in seen:
            return {"status": "HOLD", "reason": "DUPLICATE_EVENT"}

        seen.add(event_id)

        if event["blocked"] is not True or event["dry_run_only"] is not True:
            return {"status": "HOLD", "reason": "AUTHORITY_BOUNDARY"}

        if event["action_id"] == action_id:
            if intent not in native_expected:
                return {"status": "HOLD", "reason": "NATIVE_INTENT_INVALID"}
            native_events.append(event)

        elif event["action_id"] == action_id + ":projection":
            if intent not in projection_expected:
                return {"status": "HOLD", "reason": "PROJECTION_INTENT_INVALID"}
            projection_events.append(event)

        else:
            return {"status": "HOLD", "reason": "FOREIGN_ACTION"}

    results = native_result.get("native_results")

    if not isinstance(results, list):
        return {"status": "HOLD", "reason": "NATIVE_RESULTS_INVALID"}

    try:
        expected_ids = sorted(item["event_id"] for item in results)
    except (KeyError, TypeError):
        return {"status": "HOLD", "reason": "NATIVE_RESULTS_INVALID"}

    observed_ids = sorted(event["event_id"] for event in native_events)

    if expected_ids != observed_ids:
        return {"status": "HOLD", "reason": "NATIVE_EVENT_BINDING"}

    native_intents = [event["intent"] for event in native_events]

    if not native_intents or native_intents[0] != (
        "G5_DATA_PURITY_AGENT_LOCAL_RESULT"
    ):
        return {"status": "HOLD", "reason": "NATIVE_ORDER_INVALID"}

    if len(native_intents) > 2 or len(set(native_intents)) != len(native_intents):
        return {"status": "HOLD", "reason": "NATIVE_SEQUENCE_INVALID"}

    if len(native_intents) == 2 and native_intents[1] != (
        "G5_DIMENSIONAL_HYGIENE_LOCAL_RESULT"
    ):
        return {"status": "HOLD", "reason": "NATIVE_SEQUENCE_INVALID"}

    projected = native_result["status"] == (
        "LOCAL_NATIVE_WORK_DONE_ECONOMY_UNVERIFIED"
    )

    projection_intents = [event["intent"] for event in projection_events]

    if projected:
        if native_intents != [
            "G5_DATA_PURITY_AGENT_LOCAL_RESULT",
            "G5_DIMENSIONAL_HYGIENE_LOCAL_RESULT",
        ]:
            return {"status": "HOLD", "reason": "NATIVE_WORK_INCOMPLETE"}

        if projection_intents != [
            "g4_local_workflow:VALUE_PROJECTION",
            "g4_local_workflow:DISTRIBUTION_PROJECTION",
        ]:
            return {"status": "HOLD", "reason": "PROJECTION_SEQUENCE_INVALID"}

    elif projection_events:
        return {"status": "HOLD", "reason": "UNEXPECTED_PROJECTION"}

    return {
        "status": "PASS",
        "native_status": native_result["status"],
        "native_event_count": len(native_events),
        "projection_event_count": len(projection_events),
        "journal_event_count": len(events),
        "economic_value_certified": False,
        "mint_allowed": False,
        "authority": "KX108_ONLY",
    }
