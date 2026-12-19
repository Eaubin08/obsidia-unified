# CAP-PROV-01 : Merkle, reçus, sceaux, provenance

**Statut : `MERGED_IN_LAB`.** Reprise fidèle depuis l'instantané `kx108-x108proofs-epine-A-494d8c1c7` (épine A, 21/11) : 128 fichiers copiés tels quels (empreintes dans `_copies.json`), **aucune modification de code**.

## Tests
`python tools/run_capability_tests.py CAP-PROV-01` : **287 réussis, 0 échec** (`STATUS.json`), sur 44 fichiers de tests **d'origine** (aucun test écrit ici) : reçus de décision, d'exécution, d'évidence, d'acte, de domaine ; flux canonique des reçus ; conformité de la provenance ; collision Merkle ; contrats de reçus GPS.
Isolement des clés : mêmes règles que CAP-KX108-CORE (vraie clé K1 jamais vue).

## Ce que cela montre, et ne montre pas
Montre : le code de Merkle/reçus de l'épine A se comporte comme ses propres tests l'attendent, sur ce portable, en Python 3.13.
Ne montre pas : l'équivalence avec la ligne P1 (D5 : P1 prime pour le noyau ; comparaison A/P1 à faire), ni la correction mathématique (c'est le rôle des preuves Lean, voir CAP-LEAN-01).

## Limites
- Aucun adaptateur P1 : brique de preuve du noyau, non exposée dans l'interface (`FRONTEND_AUTHORITY=NONE`).
- Un fichier de données (`domain_packets/gps_defense_aviation_decisional_form_v0.yaml`) lu par un test a dû être ajouté à la main : l'analyse statique des imports ne voit pas les fichiers lus à l'exécution.
