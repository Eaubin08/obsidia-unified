# CAP-JRV-02 — gouvernance PC de JarJar (g3–g7) — reprise du 22/12/2026
Base : `sources/x138-fixe-unified-runtime-20261208` ; par-dessus : `sources/jarjar-governance-g7-20261002` (branche `work/jarjar-g7-contract-unification`). 406 fichiers, empreintes dans `_copies.json`.
Contenu : passerelle d'exécution JarJar (g3), déplacement gouverné et retour arrière (g4), patch et retour arrière (g5), contrat de résultat unique (g7), capacités PC v1/v2 (écriture gouvernée, approbation humaine obligatoire), graphe des capacités.
Tests rejoués : 7 fichiers, 111 réussis, 0 échec. Aucun adaptateur d'appel direct : ces scripts MODIFIENT le disque quand une décision KX108 les y autorise ; ils ne sont pas exposés dans le terminal tant que le noyau est en HOLD.
