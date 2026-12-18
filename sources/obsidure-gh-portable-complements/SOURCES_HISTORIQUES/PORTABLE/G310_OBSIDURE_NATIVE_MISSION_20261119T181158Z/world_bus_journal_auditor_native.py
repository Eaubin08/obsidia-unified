def audit_world_bus(events, action_id):
    """Audit a local, blocked, dry-run World Bus journal."""
    if not isinstance(action_id, str) or not action_id:
        return {"status": "HOLD", "reason": "ACTION_INVALID"}

    if not isinstance(events, list) or not events:
        return {"status": "HOLD", "reason": "EVENTS_INVALID"}

    seen = set()

    for event in events:
        if not isinstance(event, dict):
            return {"status": "HOLD", "reason": "EVENT_SCHEMA"}

        event_id = event.get("event_id")

        if not isinstance(event_id, str) or not event_id:
            return {"status": "HOLD", "reason": "EVENT_ID_INVALID"}

        if event_id in seen:
            return {"status": "HOLD", "reason": "DUPLICATE_EVENT"}

        seen.add(event_id)

        actual_action = event.get("action_id")

        if actual_action not in (action_id, action_id + ":projection"):
            return {"status": "HOLD", "reason": "ACTION_MISMATCH"}

        if event.get("blocked") is not True:
            return {"status": "HOLD", "reason": "UNBLOCKED_EVENT"}

        if event.get("dry_run_only") is not True:
            return {"status": "HOLD", "reason": "NOT_DRY_RUN"}

    return {
        "status": "PASS",
        "event_count": len(events),
        "mint_allowed": False,
        "authority": "KX108_ONLY",
    }
