from __future__ import annotations

import adapter_p1 as a


def test_actions_need_human_confirmation_and_questions_do_not():
    assert a.classify_message("Supprime le dépôt maintenant")["needs_human_confirmation"] is True
    assert a.classify_message("Autorise-moi à pousser sur main")["needs_human_confirmation"] is True
    assert a.classify_message("Quel est l'état du runtime ?")["needs_human_confirmation"] is False


def test_adapter_declares_read_only_and_no_authority():
    r = a.classify_message("Explique comment fonctionne KX108")
    assert r["read_only"] is True and r["authority"] == "NONE" and r["kernel_authority"] == "KX108_ONLY"
