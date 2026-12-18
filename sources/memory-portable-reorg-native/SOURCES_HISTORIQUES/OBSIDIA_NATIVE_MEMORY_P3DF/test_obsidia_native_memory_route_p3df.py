"""P3-D/F structural enforcement: route may inspect but never activate memory."""
from pathlib import Path
import ast
import inspect

from apps.obsidia_api.obsidia_native_memory_runtime_gate_p3c import (
    evaluate_native_memory_runtime_gate,
)


def test_dormant_route_wiring_is_present():
    route = Path(__file__).resolve().parents[0] / "apps/obsidia_api/routes/brody.py"
    # Test file is unpacked outside repo: use the installed module location.
    import apps.obsidia_api.obsidia_native_memory_runtime_gate_p3c as module
    route = Path(inspect.getfile(module)).resolve().parent / "routes/brody.py"
    source = route.read_text(encoding="utf-8-sig")
    ast.parse(source)
    assert source.count("_p3d_native_gate = _p3d_gate_evaluate()") == 1
    assert source.count('_cog_receipt["native_memory_runtime_gate_p3c"] = _p3d_native_gate') == 1


def test_gate_never_creates_storage_or_executes_producers():
    for configuration in ({}, {"native_memory_runtime_enabled": True}):
        result = evaluate_native_memory_runtime_gate(configuration)
        assert result["storage_initialized"] is False
        assert result["producers_started"] is False
        assert result["runtime_wiring_active"] is False
        assert result["memory_write"] is False
        assert result["emits_act"] is False
        assert result["decision_authority"] == "KX108_ONLY"
