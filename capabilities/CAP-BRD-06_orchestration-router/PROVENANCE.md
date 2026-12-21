# CAP-BRD-06 — provenance

Reprise le 21/12/2026 depuis brody-llm-gh-contributions-20261202 (paquet brody.orchestration complet : session_orchestrator, routeur, repli Qwen). Copies manuelles tracées dans _copies.json : french_grammar.py (390 Ko, archive de l'export du fixe) et 3 fichiers de données. L'ancien instantané x138-fixe-unified-runtime-20261208 a un __init__ qui cite session_orchestrator, absent de cet instantané (paquet non importable tel quel). Comparaison des deux versions du routeur : fichiers de même longueur, différences non analysées au-delà des fins de ligne.

Tests : 8 réussis, 1 mis à part (moteur Studio E11 absent des sources). Code copié tel quel (empreintes dans `_copies.json`), aucun fichier d'origine modifié. Lecture seule ; KX108 reste seul décideur.
