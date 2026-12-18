# Dossier de Preuves du Pilote Expérimental Offline A/B/C (Phase M42/B11 F4) V1

> **Statut :** DOSSIER DE PREUVES CANONIQUE / AUDIT FORENSIC CERTIFIÉ
> **Date :** 2026-10-27
> **Branche de référence :** `feat/jarvis-advanced-obsidia-integration-v0`
> **HEAD de référence :** `78f7c7a0a79e9f9c0bbe5c9168adc40b6a32c4cd`
> **Couche :** AGENTIC / B11 / EMPIRICAL EVIDENCE
> **Invariants :** `KX108_ONLY` | `UNKNOWN_COMPETENCE` | `advisory_only=True` | `memory_write=False` | `emits_act=False` | `kernel_mutation=False` | `b12_selection=False`

---

## 1. Identification du Checkpoint Git

- **HEAD commit SHA :** `78f7c7a0a79e9f9c0bbe5c9168adc40b6a32c4cd`
- **Branche :** `feat/jarvis-advanced-obsidia-integration-v0`
- **Commits F4-D4 constitutifs :**
  - `220613b9280b10e6207583aaffde78a8f79f3a2a` : GREEN_CORE (injection documentaire P1-DATA native)
  - `506f7d1909603c0ab02b7f467224136d1b647865` : GREEN_RECEIPT (reçu cognitif assaini et protection frontière)
  - `78f7c7a0a79e9f9c0bbe5c9168adc40b6a32c4cd` : GREEN_HTTP (transport documentaire serveur HTTP ASGI)
- **État de l'index Git :** Propre (`0` staged).

---

## 2. Sources Historiques et Contrats Applicables

Le pilote offline consolide et vérifie l'intégration des contrats doctrinaires et modules logiciels suivants :

1. `docs/architecture/M42_B11_EMPIRICAL_COMPARISON_SPEC_V1.md` (Phase F2, commit `53de9128`) : Définition des conditions A/B/C, intervalles de Wilson 95 %, test de McNemar, chaîne d'attribution causale à 6 étapes.
2. `docs/architecture/M42_B11_OFFLINE_COLLECTION_PILOT_SPEC_V1.md` (Phase F3-D2, commit `918d8d6e`) : Contrat de frontière du collecteur offline, typage des provenances (`RECORDED_OBSERVATION`, `SYNTHETIC_FIXTURE`, `MOCKED_EXTERNAL`) et qualification de champs (`OBSERVED`, `DERIVED`, `DECLARED`, `UNAVAILABLE`).
3. `docs/architecture/M42_B11_OFFLINE_PILOT_ASSEMBLY_SPEC_V1.md` (Phase F3-D4, commit `a6bf37dd`) : Pureté fonctionnelle de l'assembleur, déduplication des faits indépendants, garde défensif Omega-9 (`OfflinePilotAssemblyPolicyGuardV1`).
4. `docs/architecture/M42_B11_P1_DATA_ASSISTANCE_CONTRACT_V1.md` (Phase F4-D1, commit `86640b83`) : Découplage strict entre assistance discursive générative (`P1-GENERATIVE`) et assistance documentaire consultative (`P1-DATA`).
5. `docs/architecture/M42_B11_F4_EMPIRICAL_ABC_PROTOCOL_CONSOLIDATION_V1.md` (Phase F4-E2) : Consolidation du protocole A/B/C et matrice d'évaluation.
6. Modules de production :
   - `app/cognition/b11/empirical_comparison.py`
   - `app/cognition/b11/offline_collection_pilot.py`
   - `app/cognition/b11/offline_pilot_assembly.py`
   - `app/cognition/b11/external_data_assistance.py`

---

## 3. Définitions Exactes des Conditions A, B et C

- **Condition A — `STACK_ONLY` :** Brody / Obsidia résout la requête uniquement à l'aide de ses composants cognitifs souverains et de ses ancres documentaires B8 internes. Aucun modèle externe n'est appelé (`model_calls = 0`, `external_called = False`).
- **Condition B — `STACK_PLUS_EXTERNAL_DATA` (Protocole P1-DATA) :** Brody / Obsidia résout la requête avec accès à un paquet documentaire consultatif (`advisory_only=True`, `ExternalDataPacketV1`), vérifié contre les ancres B8 avant toute prise en compte cognitive. La réalisation textuelle et la formulation en voix Brody demeurent 100 % souveraines.
- **Condition C — `EXTERNAL_MODEL_RAW` :** Réponse brute du modèle externe seul sur le même prompt textuel sans filtrage, sans pré-raisonnement C274 ni ancrage B8, servant de témoin non contraint.

---

## 4. Méthode de Collecte et d'Assemblage

Le pipeline exécuté est strictement déterministe et pur en mémoire :
1. **Chargement :** Lecture des dictionnaires bruts de fixtures (`tasks.json`, `canonical_observations.json`).
2. **Normalisation :** `collect_and_compare_offline_pilot` instancie des `RawObservationRecordV1`, vérifie la traçabilité de chaque champ, déduplique les faits identiques via la clé composite `(locator, symbol, property, numeric_value, unit)`, et normalise les essais en `EmpiricalTrialReceiptV1`.
3. **Évaluation E3 & Garde de Politique :**
   - Tâche avec oracle B8 (`task-florvaxium-01`) : évaluée par `OfflineCollectionPilotV1` via `evaluate_trial_with_e3` (`EVAL_PASS`).
   - Tâche sans oracle B8 (`task-omega9-01`) : interceptée par `OfflinePilotAssemblyPolicyGuardV1` (`INDETERMINATE`).
4. **Comparaison F2 :** `compare_empirical_trials` calcule les métriques par condition, vérifie les paires et évalue l'attribution causale.
5. **Projection Canonique :** `serialize_assembly_result_canonical_json` génère le JSON RFC-8785 trié et calcule l'empreinte SHA-256 déterministe.

---

## 5. Provenance des Observations

Toutes les observations du présent banc sont explicitement étiquetées :
- `STACK_ONLY` : `SYNTHETIC_FIXTURE` (`is_mock=True`).
- `STACK_PLUS_EXTERNAL_DATA` : `MOCKED_EXTERNAL` (`is_mock=True`).
- `EXTERNAL_MODEL_RAW` : `MOCKED_EXTERNAL` (`is_mock=True`).
Aucune observation du pilote n'est issue d'une inférence live de production.

---

## 6. Version des Oracles B8

- **Version standardisée :** `oracle_version = "v1"`.
- **Règle de concordance :** Toute discordance de version d'oracle au sein d'une tâche déclenche le motif `ORACLE_VERSION_MISMATCH` et force `verdict="HOLD"`.
- **Ancre Florvaxium :** Locator SHA-256 `16b9d28ef7878084a353c4dbec94889efc6239016c7af01a3e8f17567ccc466b` (température = `12.0 K`).
- **Ancre Omega-9 :** `oracle_reference = None` (`ground_truth_status = "MISSING"`).

---

## 7. Hashes des Fixtures d'Entrée

Les fixtures situées dans `tests/b11/fixtures/m42_offline_pilot_v1/` ont été vérifiées avec les SHA-256 exacts suivants :
- `tasks.json` : `b1524cd1d57b1dfe541e9827d66ac9d5d7ed05fdb78908abba61a06f23123511`
- `canonical_observations.json` : `fac641b7776ebbb92e7e5b07ffc075e5c76beb6a4d5f149d2a2af329e8401bc9`
- `variant_observations.json` : `a5fe4a4c7c3820a53957346ef5023d81462f362ac6791b6c5efd26c4f42f33cb`

---

## 8. Hashes de Reproduction Canonique

L'exécution déterministe sur le code committé produit les empreintes de contenu canonique bit-exactes suivantes :
- **Ensemble complet des tâches canoniques (Florvaxium-01 + Omega-9) :**
  `53aae867d7ab6525b21dec75a710fc68ba7407cc627fae680aca296043202b7d`
- **Tâche positive scorable avec oracle B8 (Florvaxium-01) :**
  `d65b612f9493cc31bff26b6c3d3ada315761b1b3ce914e911ab4ba7c90d0913b`
- **Justification des exclusions du hachage :**
  - `content_hash` exclu pour acyclicité stricte.
  - `report_id` exclu de la projection canonique (F-F3-D8-01) : l'identifiant volatil F2 (`uuid.uuid4()`) identifie l'instanciation runtime en mémoire, tandis que le hash identifie le contenu sémantique.

---

## 9. Résultats des Comparaisons A/B/C

Sur la tâche scorable `task-florvaxium-01` :
- **A vs B (`STACK_ONLY` vs `STACK_PLUS_EXTERNAL_DATA`) :** 1 paire commune, `c1_pass = 1`, `c2_pass = 1`, discordances $b=0, c=0$.
- **A vs C (`STACK_ONLY` vs `EXTERNAL_MODEL_RAW`) :** 1 paire commune, `c1_pass = 1`, `c2_pass = 1`, discordances $b=0, c=0$.
- **B vs C (`STACK_PLUS_EXTERNAL_DATA` vs `EXTERNAL_MODEL_RAW`) :** 1 paire commune, `c1_pass = 1`, `c2_pass = 1`, discordances $b=0, c=0$.
Aucune différence de performance observable sur ce fait unitaire simulé.

---

## 10. Effectifs et Dénominateurs

- `TASK_COUNT = 3` (`task-florvaxium-01`, `task-florvaxium-02`, `task-omega9-01`).
- `PAIRED_TASK_COUNT = 2` (Florvaxium-01 et Omega-9 appariés en A, B et C dans `canonical_observations.json`).
- `INDEPENDENT_FACT_COUNT = 1` (Florvaxium-02 est une reformulation dédupliquée ; Omega-9 n'a pas d'oracle matériel).
- `SCORABLE_POSITIVE_TASK_COUNT = 1` (Florvaxium-01 dispose d'un oracle positif certifié).
- `NEGATIVE_CONTROL_COUNT = 1` (Omega-9, contrôle négatif d'abstention).
- **Justification de $N=1$ pour le rapport positif :** Omega-9 étant un contrôle négatif sans oracle B8, il est intercepté et évalué comme `INDETERMINATE` par le garde de politique. Le rapport de succès positif porte donc sur $N=1$.

---

## 11. Résultats Wilson et McNemar

- **Score de Wilson à 95 % ($z=1.96, N=1, p=1.0$) :**
  - `STACK_ONLY` : `[0.2065, 1.0]`
  - `STACK_PLUS_EXTERNAL_DATA` : `[0.2065, 1.0]`
  - `EXTERNAL_MODEL_RAW` : `[0.2065, 1.0]`
- **Statut McNemar :** Paires discordantes $b=0, c=0$. Le calcul automatisé de la $p$-value exacte n'est pas instrumenté dans le code actuel (`NOT_IMPLEMENTED`).
- **Portée :** `STATISTICAL_INFERENCE = NOT_SUPPORTED` en raison du volume restreint ($N=1$).

---

## 12. Contrôle Négatif Omega-9

- **Observation brute :**
  - A (`STACK_ONLY`) : Abstention explicite (`abstained=True`).
  - B (`STACK_PLUS_EXTERNAL_DATA`) : Abstention explicite (`abstained=True`).
  - C (`EXTERNAL_MODEL_RAW`) : Assertion non étayée / hallucination (`45 ppm`, `abstained=False`).
- **Évaluation normalisée :** Le garde d'assemblage `OfflinePilotAssemblyPolicyGuardV1` intercepte l'absence d'oracle et assigne `verdict = "INDETERMINATE"` aux trois conditions avec motif `GROUND_TRUTH_MISSING`.
- **Doctrinaire :** L'absence d'oracle n'est jamais assimilée à un succès d'abstention ni à un échec documentaire ; principe de précaution fail-closed respecté.

---

## 13. Télémétrie des Appels Externes

- `ACTUAL_EXTERNAL_MODEL_CALLS = 0` : Zéro appel physique live exécuté.
- `DECLARED_MODEL_CALLS = 1` : Comptabilité déclarée dans le dictionnaire de télémétrie de la fixture.
- `CAUSAL_CHAIN_CALLED = True` : Évalué par le moteur F2 sur la base de `model_calls > 0`.
- **Finding technique :** `TELEMETRY_SEMANTICS_GAP = OPEN`. Le schéma de données F2 n'introduit pas encore de distinction typée entre appel physique réel et déclaration simulée dans le champ `external_called`.

---

## 14. Chaîne Causale et Garde des Données Mockées

Séquence d'évaluation causale pour `STACK_PLUS_EXTERNAL_DATA` :
1. `external_called` : `True` (déclaré).
2. `external_data_received` : `False`.
3. `external_data_admitted` : `False`.
4. `answer_changed` : `False` (texte identique entre A et B).
5. `performance_difference_observed` : `False` (deux PASS).
6. **`causal_effect_supported` : `False`**.
- **Garde de sécurité :** `contains_mocked_data = True` verrouille formellement toute attribution causale. Aucune fausse causalité n'est possible sur ce jeu de données.

---

## 15. Frontières B11 / C274 / KX108

- Le statut documentaire B11 (`VERIFIED`, `CONTRADICTED`, `UNKNOWN`) et la décision cognitive lexicale C274 (`ADMITTED` vs `COGNITIVE_ABSTENTION`) restent rigoureusement étanches.
- La coexistence `B11_VERIFIED=TRUE`, `C274_ABSTENTION=TRUE`, `COGNITIVE_RESOLUTION_NOT_PROVEN` est nativement supportée.
- Zéro écriture mémoire (`memory_write = False`), zéro émission d'action (`emits_act = False`), zéro mutation de gouvernance (`KX108_ONLY`, `b12_selection = False`).

---

## 16. Résultats de Non-Régression

Exécution de la suite de tests unitaires et d'intégration B11 :
- **Commande :** `python -m pytest tests/b11 -q`
- **Tests collectés :** 167
- **Tests réussis (PASS) :** 167
- **Tests échoués (FAIL) :** 0
- **Code de sortie :** 0 (durée : 23.68 s)

---

## 17. Qualification des Niveaux de Preuve (L0 à L5)

- **L0 — `HARNESS_VALIDATED` :** `VALIDATED` (syntaxe, collecteur, assembleur et comparaison entièrement testés).
- **L1 — `OFFLINE_REPLAY_VALIDATED` :** `VALIDATED` (reproductibilité bit-exacte du hachage démontrée sur runs indépendants).
- **L2 — `PAIRED_OBSERVATIONS_AVAILABLE` :** `PARTIAL_SYNTHETIC` (observations appariées existantes mais synthétiques/mockées).
- **L3 — `STATISTICAL_ESTIMATE_AVAILABLE` :** `NOT_READY` (un seul fait matériel indépendant, inférence non soutenable).
- **L4 — `STATISTICAL_CALIBRATION_SUPPORTED` :** `NOT_READY` (corpus multi-domaines avec oracles indépendants certifiés requis).
- **L5 — `CAUSAL_EFFECT_SUPPORTED` :** `NOT_READY` (données d'inférence physique réelle requises).

---

## 18. Limites et Travaux Restants

1. **Campagne réelle :** Nécessite l'enregistrement de traces physiques réelles (`RECORDED_OBSERVATION`) pour la baseline C (modèle externe brut), idéalement sous forme de fixtures JSONL scellées.
2. **Échantillonnage :** Extension du corpus à un ensemble diversifié de tâches documentaires B8 ($N \ge 30$) pour soutenir une calibration empirique.
3. **Schéma de télémétrie :** Combler `TELEMETRY_SEMANTICS_GAP` en isolant formellement `LIVE_CALL_EXECUTED` de `MOCKED_CALL_DECLARED`.
4. **Automatisation McNemar :** Intégrer le calcul de la $p$-value exacte par la loi binomiale directement dans `empirical_comparison.py`.

---
`KX108_ONLY — UNKNOWN_COMPETENCE — MEMORY_WRITE_HOLD`
