# CAP-MEM-03 — mémoire native M3 / candidats (reprise du 22/12/2026)
Base : `sources/x138-fixe-unified-runtime-20261208` (933 fichiers) + `french_grammar.py` copié à la main (sha256 0f6acca22ab2…). Données de laboratoire : index natif, manifeste, Graphiti lecture seule.
Tests rejoués : garde de promotion mémoire (F6a/F6b), automatisation des candidats, porte d'entrée, chaîne de réponse, aucune écriture mémoire, frontières d'autorité KX108. 99 réussis ; 3 mis à part (raisons dans `lab.json`).
Non repris : le test de visibilité (`tests/gates`) exige le module `obsidia_cli`.
