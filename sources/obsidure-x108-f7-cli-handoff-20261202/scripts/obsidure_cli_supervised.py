import json
import sys
import uuid
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent
if str(repo_root / "scripts") not in sys.path:
    sys.path.insert(0, str(repo_root / "scripts"))

from obsidure_mission_candidate_supervised_state_adapter_v1 import adapt_mission_candidate_to_supervised_state
from obsidure_supervised_mission_stepper_v1 import propose_supervised_mission_step
from obsidure_supervised_prepare_handoff_v1 import _feedback_from_prepare
from obsidure_supervised_dependency_state_integration_v1 import integrate_supervised_dependency_state
from obsidure_supervised_mission_checkpoint_v1 import save_supervised_mission_checkpoint

def run_supervised(action: str, api: str, args: dict) -> int:
    if action == "prepare":
        p_path = Path(args.get("payload_file", ""))
        payload = json.loads(p_path.read_text(encoding="utf-8"))
        
        r9_proposal = payload.get("r9_proposal", {})
        base_commit_sha = r9_proposal.get("base_commit_sha", "")
        objective = r9_proposal.get("objective", "CLI Generated Patch")
        target_scope = r9_proposal.get("target_scope", [])
        provider_ref = r9_proposal.get("provider_ref", "CLI")

        mission_id = "cli-mission-" + uuid.uuid4().hex[:8]
        
        candidate = {
            "status": "R12_MISSION_CANDIDATE_READY_FOR_R11_B2",
            "human_request": objective,
            "mission_contract": {
                "mission_id": mission_id,
                "status": "ACTIVE",
                "revoked": False,
                "mission_authority": "KX108_ONLY",
                "repository_identity": provider_ref,
                "local_root": str(repo_root),
                "worktree": str(repo_root),
                "branch": "main",
                "base_commit_sha": base_commit_sha,
                "objective": objective,
                "acceptance_criteria": ["Code builds", "Tests pass"],
                "allowed_target_paths": target_scope,
                "allowed_operations": ["APPLY_PATCH"],
                "global_budget": {"remaining_actions": 10, "remaining_tickets": 5},
                "timebox": {},
            },
            "r11_b2_compatible_contract": True,
            "human_mandate_bound": True,
            "decision_authority": "KX108_ONLY",
            "approval_created": False,
            "kx108_called": False,
            "executor_invoked": False,
            "memory_write": False,
            "graphiti_write": False,
            "legacy_direct_apply": False,
            "semantic_context": {},
            "explicit_unknowns": [],
            "evidence_refs": ["receipt-" + r9_proposal.get("proposal_id", "")[:8]],
        }

        supervised_projection = adapt_mission_candidate_to_supervised_state(candidate, observed_project_head=base_commit_sha)
        if supervised_projection.get("status") != "R12_F2_SUPERVISED_MISSION_PROJECTED":
            print("PREPARE_ONLY FAILED: F2 Projection failed:", supervised_projection.get("reason"))
            return 1
            
        f1_projection = dict(supervised_projection)
        f1_projection["status"] = str(f1_projection.get("f1_projection_status") or f1_projection.get("status"))

        supervisor_step = propose_supervised_mission_step(f1_projection, observed_project_head=base_commit_sha)
        if supervisor_step.get("status") != "R12_F3_A_SUPERVISOR_STEP_PROPOSED":
            print(f"PREPARE_ONLY FAILED: F3A Proposal failed: status={supervisor_step.get('status')} reason={supervisor_step.get('reason')}")
            return 1

        prepared = dict(payload)
        prepared["status"] = "R11_B2_SELF_BUILD_PREPARED"
        prepared["self_build_lineage"] = {
            "r9_proposal_id": r9_proposal.get("proposal_id"),
            "r9_manifest_id": payload.get("r9_handoff", {}).get("manifest_id"),
            "r9_validation_id": payload.get("r9_validation", {}).get("validation_id"),
            "r9_handoff_id": payload.get("r9_handoff", {}).get("handoff_id"),
            "inventory_snapshot_id": [],
            "deficiency_evidence_id": [],
            "validation_evidence_id": []
        }
        prepared["candidate_patch_hash"] = payload.get("tested_patch_hash")

        feedback = _feedback_from_prepare(proposal=supervisor_step["step_proposal"], projection=f1_projection, prepared=prepared)
        
        update = integrate_supervised_dependency_state(mission_projection=f1_projection, supervisor_step=supervisor_step, prepare_feedback=feedback, observed_project_head=base_commit_sha)
        if update.get("status") != "R12_F4_B_DEPENDENCY_STATE_UPDATED":
            print("PREPARE_ONLY FAILED: F4B Update failed:", update.get("reason"))
            return 1

        stores_dir = repo_root / "runtime_data" / "supervised_mission_checkpoints"
        saved = save_supervised_mission_checkpoint(update, checkpoint_store_dir=stores_dir)

        if saved.get("status") != "R12_F5_A_CHECKPOINT_SAVED":
            print("PREPARE_ONLY FAILED: F5A Checkpoint failed:", saved.get("reason"))
            return 1

        print("PREPARE_ONLY SUCCESS. Result:")
        print(json.dumps(saved, indent=2))
        return 0

    elif action == "authorize":
        return 0
        
    print(f"Action {action} not fully implemented in CLI wrapper.")
    return 1
