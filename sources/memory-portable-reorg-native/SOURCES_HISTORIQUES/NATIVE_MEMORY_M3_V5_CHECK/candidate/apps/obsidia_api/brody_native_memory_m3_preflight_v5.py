"""Early read-only MEMZUM gate so M3 can affect the actual response path."""
from __future__ import annotations


def prepare_m3_memory_preflight(message: str, session_id: str, language: str,
                                v3_preflight: object = None) -> dict:
    if type(v3_preflight) is dict and type(v3_preflight.get("memzum")) is dict and v3_preflight["memzum"]:
        return {
            "micro_core": v3_preflight.get("micro_core", {}),
            "balance_engine": v3_preflight.get("balance_engine", {}),
            "point_cloud_21d": v3_preflight.get("point_cloud_21d", {}),
            "memzum": v3_preflight["memzum"],
            "source": "V3_PREFLIGHT_REUSE",
        }
    try:
        from apps.obsidia_api.brody_cognitive_micro_core import run_micro_core
        from apps.obsidia_api.brody_balance_engine import BrodyBalanceEngine
        from apps.obsidia_api.brody_point_cloud_21d_selector import BrodyPointCloud21DSelector
        from apps.obsidia_api.brody_memzum_activation_adapter import evaluate_memzum_activation

        core = run_micro_core(message, session_id=session_id, language=language)
        balance = BrodyBalanceEngine().compute_balances(message, core)
        cloud = BrodyPointCloud21DSelector().compute_vector(message, core, balance)
        memzum = evaluate_memzum_activation(micro_core=core, balance_output=balance,
                                            point_cloud=cloud)
        return {"micro_core": core, "balance_engine": balance,
                "point_cloud_21d": cloud, "memzum": memzum,
                "source": "M3_V5_EARLY_MEMZUM", "memory_write": False,
                "allowed_to_decide": False, "decision_authority": "KX108_ONLY"}
    except Exception:
        return {"status": "DEGRADED", "memzum": {}, "point_cloud_21d": {},
                "source": "M3_V5_MEMZUM_FAILED", "memory_write": False,
                "allowed_to_decide": False, "decision_authority": "KX108_ONLY"}
