"""Obsidure native World Bus auditor V2."""

def audit_world_bus(events, action_id, native_result):
    """Audit a G5 native execution and its World Bus journal."""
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

        if not isinstance(event_id, str) or not event_id:
            return {"status": "HOLD", "reason": "EVENT_ID_INVALID"}

        if event_id in seen:
            return {"status": "HOLD", "reason": "DUPLICATE_EVENT"}

        seen.add(event_id)

        if event["blocked"] is not True or event["dry_run_only"] is not True:
            return {"status": "HOLD", "reason": "AUTHORITY_BOUNDARY"}

        if event["action_id"] == action_id:
            native_events.append(event)
        elif event["action_id"] == action_id + ":projection":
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

    projected = (
        native_result["status"]
        == "LOCAL_NATIVE_WORK_DONE_ECONOMY_UNVERIFIED"
    )

    if projected and len(projection_events) != 2:
        return {"status": "HOLD", "reason": "PROJECTION_EVENT_COUNT"}

    if not projected and projection_events:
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
