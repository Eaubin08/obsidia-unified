# CAP-CREATE-01 — driver d'exécution gouvernée (reprise du 22/12/2026)
Base : `sources/kx108-x108proofs-epine-A-494d8c1c7` ; par-dessus (règle D5) : `sources/kx108-p1-runtime-g1g2`. 48 fichiers, empreintes dans `_copies.json`.
Tests rejoués : 9 réussis, 0 échec ; 4 mis à part (`test_06` à `test_09`, chemin « stack réelle ») : ils exigent un ALLOW du noyau réel, or KX108 répond HOLD ici. Les lever = signature du fondateur.
Le driver n'est exposé nulle part : il modifie le disque seulement après décision KX108.
