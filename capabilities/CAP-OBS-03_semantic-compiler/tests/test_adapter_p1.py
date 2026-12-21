from adapter_p1 import compile_preview, describe

T = "periphery/generated_semantic_v2.py"


def test_describe_has_no_effect_flags():
    d = describe()
    assert d["ok"] and d["authority"] == "NONE" and d["kernel_mutation"] is False and d["world_action"] is False and "ADD_CLASS" in d["semantic_operations"]


def test_compile_preview_renders_text_and_applies_nothing():
    r = compile_preview([{"kind": "CREATE_MODULE", "target_path": T, "payload": {"docstring": "Essai."}},
                         {"kind": "IMPORT_FROM", "target_path": T, "payload": {"module": "typing", "names": ["Any"]}},
                         {"kind": "ADD_CLASS", "target_path": T, "payload": {"name": "Resultat"}}])
    assert r["ok"] and r["applied"] is False and r["count"] == 3
    assert any("Resultat" in d["preview"] for d in r["deltas"])


def test_compile_preview_refuses_bad_input():
    assert compile_preview([])["ok"] is False
    assert compile_preview([{"kind": "INCONNUE", "target_path": T}])["ok"] is False
    assert compile_preview([{"kind": "ADD_CLASS", "target_path": ""}])["ok"] is False
