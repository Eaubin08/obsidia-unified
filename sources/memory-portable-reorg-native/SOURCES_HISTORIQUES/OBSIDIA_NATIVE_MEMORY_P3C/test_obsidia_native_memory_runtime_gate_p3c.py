"""Zero-storage P3-C acceptance tests."""
import pytest

from apps.obsidia_api.obsidia_native_memory_runtime_gate_p3c import (
    evaluate_native_memory_runtime_gate as gate,
)


def test_default_is_dormant():
    value = gate()
    assert value["runtime_status"] == "DISABLED"
    assert value["storage_initialized"] is False
    assert value["runtime_wiring_active"] is False
    assert value["producers_started"] is False


@pytest.mark.parametrize("config", [
    {"native_memory_runtime_enabled": True},
    {"native_memory_runtime_enabled": True, "storage_path": "C:/future/obsidia"},
])
def test_activation_always_held(config):
    value = gate(config)
    assert value["runtime_status"] == "HOLD_ACTIVATION_NOT_IMPLEMENTED"
    assert value["storage_initialized"] is False
    assert value["memory_write"] is False


def test_path_is_never_created(tmp_path):
    target = tmp_path / "not_created" / "memory.sqlite"
    value = gate({"storage_path": str(target)})
    assert not target.exists()
    assert value["storage_initialized"] is False


@pytest.mark.parametrize("config", [
    {"native_memory_runtime_enabled": "false"},
    {"native_memory_runtime_enabled": 0},
    {"storage_path": ""},
    {"secret_unknown": "value"},
    [],
])
def test_invalid_config_fails_closed(config):
    with pytest.raises((ValueError, TypeError)):
        gate(config)


def test_authority_and_all_seven_capability_contracts():
    value = gate()
    assert len(value["prepared_capabilities"]) == 7
    assert value["decision_authority"] == "KX108_ONLY"
    assert value["freeze"] == "HOLD"
    assert value["emits_act"] is False
    assert value["translation_certification"] == "NOT_CLAIMED"
