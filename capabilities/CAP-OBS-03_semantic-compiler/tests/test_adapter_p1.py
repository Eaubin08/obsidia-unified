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


def test_apply_in_memory_returns_files_and_writes_nothing(tmp_path):
    from adapter_p1 import apply_in_memory
    ops = [{"kind": "CREATE_MODULE", "target_path": T, "payload": {"docstring": "Essai."}}, {"kind": "ADD_CLASS", "target_path": T, "payload": {"name": "Client"}},
           {"kind": "ADD_FIELD", "target_path": T, "payload": {"class_name": "Client", "name": "nom", "annotation": "str", "default_expr": {"kind": "CONSTANT", "value": ""}}}]
    r = apply_in_memory(ops, {})
    assert r["ok"] and r["applied"] is False and "class Client" in r["files"][T] and "nom: str" in r["files"][T]
    compile(r["files"][T], T, "exec")
    assert apply_in_memory([], {})["ok"] is False
