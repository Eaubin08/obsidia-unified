"""Explicit, opt-in Brody to Obsidure reasoning handoff.

No automatic invocation from the Brody API pipeline.
No apply, sandbox test, commit, push, or action authority.
"""

from pathlib import Path
from typing import Any


def reason_about_brody_repair(
    response: dict[str, Any],
    *,
    enabled: bool = False,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Produce a reasoning outcome only after strict admission checks."""

    def hold(reason: str) -> dict[str, Any]:
        return {
            "handoff_status": "HOLD",
            "reason": reason,
            "reasoning_outcome": None,
            "decision_authority": "KX108_ONLY",
            "auto_apply": False,
        }

    if not enabled:
        return hold("OPT_IN_REQUIRED")

    if not isinstance(response, dict):
        return hold("INVALID_RESPONSE")

    if repo_root is None:
        return hold("EXPLICIT_REPO_ROOT_REQUIRED")

    root = Path(repo_root)
    if not root.is_dir():
        return hold("INVALID_REPO_ROOT")

    pre = response.get("pre_reasoning_snapshot")
    if not isinstance(pre, dict) or pre.get("intent") != "code_debug":
        return hold("CODE_DEBUG_REQUIRED")

    if response.get("repair_route_status") != "REPAIR_REQUEST_EMITTED":
        return hold("REPAIR_REQUEST_NOT_EMITTED")

    c278 = response.get("action_meaning_validation")
    if not isinstance(c278, dict) or c278.get("stage") != "C278":
        return hold("C278_MISSING")

    result = c278.get("calibration_result")
    if not isinstance(result, dict):
        return hold("C278_INVALID")

    if not (
        result.get("action_meaning_status") == "ALIGNED"
        and result.get("objective_continuity") is True
        and result.get("intent_alignment") is True
        and result.get("uncertainty_present") is False
        and c278.get("node_signal") == "ACTION_MEANING_ALIGNED"
    ):
        return hold("C278_NOT_ALIGNED")

    raw = response.get("repair_request")
    if not isinstance(raw, dict):
        return hold("INVALID_REPAIR_REQUEST")

    try:
        from dataclasses import fields

        from periphery.agents.obsidure_repair_contract import (
            RepairRequest,
            ErrorContextRecord,
            REPAIR_BOUNDARY,
        )

        from periphery.agents.obsidure_reasoning_provider import (
            run_reasoning_cycle,
        )

        if raw.get("origin") != "BRODY":
            return hold("INVALID_REQUEST_ORIGIN")

        if raw.get("boundary") != REPAIR_BOUNDARY:
            return hold("INVALID_REQUEST_BOUNDARY")

        request_id = raw.get("request_id")
        if not isinstance(request_id, str) or not request_id:
            return hold("INVALID_REQUEST_ID")

        trace = c278.get("integration_trace")
        if not isinstance(trace, dict) or (
            trace.get("projection_id") != request_id
        ):
            return hold("C278_REQUEST_ID_MISMATCH")

        allowed = {f.name for f in fields(RepairRequest)}

        if not set(raw).issubset(allowed):
            return hold("UNKNOWN_REQUEST_FIELDS")

        contexts = raw.get("error_contexts", [])
        if not isinstance(contexts, list):
            return hold("INVALID_ERROR_CONTEXTS")

        context_fields = {
            f.name for f in fields(ErrorContextRecord)
        }

        parsed_contexts = []
        for context in contexts:
            if not isinstance(context, dict):
                return hold("INVALID_ERROR_CONTEXT")
            if not set(context).issubset(context_fields):
                return hold("UNKNOWN_ERROR_CONTEXT_FIELDS")
            parsed_contexts.append(ErrorContextRecord(**context))

        payload = dict(raw)
        payload["error_contexts"] = parsed_contexts

        request = RepairRequest(**payload)

        if not isinstance(request.repo_targets, list) or not all(
            isinstance(item, str) and item.strip()
            for item in request.repo_targets
        ):
            return hold("INVALID_REPO_TARGETS")

        if not request.repo_targets:
            return hold("NO_REPO_TARGETS")

        # Admission confinement: never pass untrusted targets to a
        # provider before validating their lexical and physical scope.
        import os
        import stat
        from pathlib import PurePosixPath, PureWindowsPath

        from periphery.agents.obsidure_repair_contract import (
            ALLOWED_REPAIR_PREFIXES,
            ALLOWED_REPAIR_EXTS,
            is_protected_repair_path,
        )

        for raw_target in request.repo_targets:
            if (
                "\\x00" in raw_target
                or "\\\\" in raw_target
                or ":" in raw_target
            ):
                return hold("INVALID_TARGET_PATH")

            posix = PurePosixPath(raw_target)
            windows = PureWindowsPath(raw_target)

            if (
                posix.is_absolute()
                or windows.is_absolute()
                or windows.drive
                or any(part in (".", "..") for part in raw_target.split("/"))
            ):
                return hold("INVALID_TARGET_PATH")

            normalized = posix.as_posix()

            if (
                not normalized.startswith(ALLOWED_REPAIR_PREFIXES)
                or is_protected_repair_path(normalized)
                or posix.suffix.lower() not in ALLOWED_REPAIR_EXTS
            ):
                return hold("TARGET_OUT_OF_SCOPE")

            candidate = root / normalized
            current = root.resolve()

            try:
                for part in posix.parts:
                    current = current / part
                    info = current.lstat()

                    if stat.S_ISLNK(info.st_mode):
                        return hold("TARGET_LINK_REJECTED")

                    if hasattr(info, "st_file_attributes") and (
                        info.st_file_attributes
                        & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
                    ):
                        return hold("TARGET_REPARSE_POINT_REJECTED")

                resolved = candidate.resolve(strict=True)

                if not resolved.is_relative_to(root.resolve()):
                    return hold("TARGET_ESCAPES_REPOSITORY")

                if not resolved.is_file():
                    return hold("TARGET_NOT_REGULAR_FILE")

            except (OSError, ValueError):
                return hold("TARGET_UNAVAILABLE")

        outcome = run_reasoning_cycle(
            request,
            repo_root=root,
            allow_external=False,
        )

        return {
            "handoff_status": "REASONING_COMPLETED",
            "reason": "PROPOSE_ONLY",
            "reasoning_outcome": outcome.to_dict(),
            "decision_authority": "KX108_ONLY",
            "auto_apply": False,
        }

    except Exception as exc:
        return hold("REASONING_HANDOFF_ERROR:" + type(exc).__name__)
