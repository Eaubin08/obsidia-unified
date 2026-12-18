# Contrat de Discrimination de la Télémétrie d'Exécution M42/B11 (F4-R4)

**Document ID :** `M42_B11_F4_R4_TELEMETRY_DISCRIMINATION_CONTRACT_V1`  
**Statut :** CANDIDATE SPECIFICATION / NON-FREEZE  
**Date :** 2026-10-27  
**Branche :** `feat/jarvis-advanced-obsidia-integration-v0`  
**Autorité :** `KX108_ONLY` — Régime : `UNKNOWN_COMPETENCE` — `advisory_only: True`

---

## 1. Contexte Historique

Dans le cadre du protocole M42/B11, les phases successives F1 à F4 ont établi :
- Le moteur comparatif déterministe F2 ([`empirical_comparison.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/empirical_comparison.py)).
- Le collecteur offline, l'assembleur canonique et le replay F3 ([`offline_collection_pilot.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/offline_collection_pilot.py), [`offline_pilot_assembly.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/offline_pilot_assembly.py), [`offline_pilot_replay.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/offline_pilot_replay.py)).
- L'assistance documentaire externe P1-DATA F4 ([`external_data_assistance.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/external_data_assistance.py)).
- Le dossier de preuves canonique F4-E6 ([`docs/architecture/M42_B11_F4_OFFLINE_PILOT_EVIDENCE_V1.md`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/docs/architecture/M42_B11_F4_OFFLINE_PILOT_EVIDENCE_V1.md)).

Les audits F4-R1 et F4-R2 ont confirmé que pour passer d'un pilote synthétique / mocké à une campagne empirique réelle, il est impératif de résoudre l'ambiguïté sémantique qui subsiste sur la comptabilisation des appels de modèles externes.

---

## 2. Finding F2 : `TELEMETRY_SEMANTICS_GAP=OPEN`

Dans l'implémentation actuelle de [`app/cognition/b11/empirical_comparison.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/empirical_comparison.py#L230-L234) :
```python
ext_called = any(
    (t.external_telemetry or {}).get("external_called")
    or (t.external_telemetry or {}).get("model_calls", 0) > 0
    for t in b_trials
)
```

Ce prédicat déclenche `ext_called = True` dès lors que `model_calls > 0`, sans vérifier :
1. Si l'appel a été physiquement exécuté sur le réseau/socket lors de la session active (`LIVE_CALL_EXECUTED`).
2. Si l'observation est rejouée de manière déterministe à partir d'un fichier scellé (`RECORDED_CALL_REPLAYED`).
3. Si l'appel est simplement simulé dans une fixture de test (`MOCKED_CALL_DECLARED`).
4. Si l'appel a été déclaré sans preuve de capture physique vérifiable (`EXTERNAL_CALL_UNVERIFIED`).

Cette dette empêche de certifier la comptabilité exacte des coûts et des appels réseau réels (`actual_external_model_calls`), et crée un risque de double comptage ou de sur-revendication d'activité physique lors des replays offline.

---

## 3. Schéma Existant et Points de Contact

### Dataclass `EmpiricalTrialReceiptV1`
- `external_telemetry: dict[str, Any]`
- `is_mock: bool`

### Dataclass `RawObservationRecordV1`
- `provenance_kind: Literal["RECORDED_OBSERVATION", "SYNTHETIC_FIXTURE", "MOCKED_EXTERNAL"]`
- `external_telemetry: dict[str, Any]`
- `field_provenances: dict[str, FieldProvenanceKind]`

Dans ces deux structures, `external_telemetry` est un dictionnaire flexible non typé au niveau de ses clés internes, ce qui permet l'introduction rétrocompatible du champ canonique `call_execution_mode`.

---

## 4. Modes d'Exécution Proposés (`call_execution_mode`)

Le contrat F4-R4 formalise l'énumération stricte suivante pour la clé `external_telemetry["call_execution_mode"]` :

### 1. `LIVE_CALL_EXECUTED`
- **Signification :** Appel physique réseau ou socket vers le fournisseur modèle exécuté en direct pendant la session de collecte.
- **Provenance requise :** `RECORDED_OBSERVATION`.
- **Preuve minimale obligatoire :** Reçu de capture physique contenant horodatage UTC, endpoint/socket local, latence mesurée positive (`latency_ms > 0`), et empreinte SHA-256 du flux brut.
- **Comptabilisation physique :** `actual_physical_calls = 1`.
- **Comportement en Replay :** Interdit en replay pur. Lors d'une exécution de replay offline, ce statut doit être projeté en `RECORDED_CALL_REPLAYED`.
- **Impact causal :** Éligible au soutien de causalité si toute la chaîne B8/C274 est validée.

### 2. `RECORDED_CALL_REPLAYED`
- **Signification :** Observation provenant d'une trace physique passée authentique, rejouée offline sans réémission d'appel réseau.
- **Provenance requise :** `RECORDED_OBSERVATION`.
- **Preuve minimale :** Référence à un fichier JSONL scellé dont le `source_trace_sha256` est vérifié.
- **Comptabilisation physique :** `actual_physical_calls = 0` (zéro nouvel appel physique émis).
- **Comportement en Replay :** Statut nominal des exécutions offline du dossier de preuves.
- **Impact causal :** Éligible au soutien de causalité historique sans revendiquer d'appel live contemporain.

### 3. `MOCKED_CALL_DECLARED`
- **Signification :** Donnée synthétique générée par un mock d'objet, une fixture statique ou un simulateur in-memory.
- **Provenance requise :** `SYNTHETIC_FIXTURE` ou `MOCKED_EXTERNAL` (ou `is_mock=True`).
- **Preuve minimale :** Déclaration de mock explicite.
- **Comptabilisation physique :** `actual_physical_calls = 0`.
- **Comportement en Replay :** Rejouable uniquement dans le régime `HARNESS_VALIDATED`.
- **Impact causal :** Bloque formellement `causal_effect_supported = False`.

### 4. `NO_EXTERNAL_CALL`
- **Signification :** Exécution souveraine native pure (Condition A `STACK_ONLY`, ou condition sans recours externe).
- **Provenance requise :** Pipeline Obsidia/Brody interne.
- **Preuve minimale :** `model_calls = 0`, absence de télémétrie externe active.
- **Comptabilisation physique :** `actual_physical_calls = 0`.
- **Comportement en Replay :** Déterministe et rejouable bit-exact.
- **Impact causal :** Condition de référence (baseline).

### 5. `EXTERNAL_CALL_UNVERIFIED`
- **Signification :** Appel externe déclaré ou revendiqué mais ne disposant pas d'une preuve de capture physique conforme.
- **Provenance requise :** Toute observation non auditée ou reçue d'une source non certifiée.
- **Preuve minimale :** Aucune (statut fail-closed).
- **Comptabilisation physique :** `actual_physical_calls = 0` (refus de comptabiliser un appel non prouvé).
- **Comportement en Replay :** Préservé en non-vérifié.
- **Impact causal :** Bloque formellement `causal_effect_supported = False`.

---

## 5. Conditions de Provenance et Règles Anti-Faux-Vert

1. **Rejet de la déclaration pure :** La présence de `call_execution_mode = "LIVE_CALL_EXECUTED"` sans preuve matérielle de capture (ex. `physical_capture_verified != True` ou absence d'empreinte brute) est invalidée et rétrogradée automatiquement en `EXTERNAL_CALL_UNVERIFIED`.
2. **Détection de contradiction :** Une observation déclarant `NO_EXTERNAL_CALL` mais comportant `model_calls > 0` ou un reçu externe non vide est déclarée en état `CONTRADICTORY_TELEMETRY` et rejetée.
3. **Protection contre l'auto-promotion :** Aucun composant ne peut auto-promouvoir un reçu sans passer par le vérificateur de provenance.

---

## 6. Comptabilité Physique et Rejeu

Pour tout rapport comparatif [`EmpiricalComparisonReportV1`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/empirical_comparison.py#L50-L75) ou assemblage :
- `actual_physical_calls` reflète la somme stricte des essais ayant satisfait `LIVE_CALL_EXECUTED` avec preuve certifiée.
- `replayed_calls` reflète la somme des essais `RECORDED_CALL_REPLAYED`.
- `declared_mock_calls` reflète la somme des essais `MOCKED_CALL_DECLARED`.
- `unverified_calls` reflète la somme des essais `EXTERNAL_CALL_UNVERIFIED`.

La comptabilité de la session vérifie formellement l'invariant :
`actual_physical_calls + replayed_calls + declared_mock_calls + unverified_calls == total_external_telemetry_records`

---

## 7. Rétrocompatibilité des Reçus Historiques (Legacy Receipts)

Pour tout reçu antérieur ne comportant pas le champ `call_execution_mode` :
1. Si `is_mock is True` ou `provenance == "MOCKED_EXTERNAL"` $\to$ Traité comme `MOCKED_CALL_DECLARED`.
2. Si `model_calls == 0` ou `external_called is False` $\to$ Traité comme `NO_EXTERNAL_CALL`.
3. Si `model_calls > 0` et `is_mock is False` mais sans preuve de capture physique certifiée $\to$ Traité fail-closed comme `EXTERNAL_CALL_UNVERIFIED`.

**Règle absolue :** Aucune observation historique ne peut être qualifiée implicitement de `LIVE_CALL_EXECUTED`.

---

## 8. Conséquences Causales

Le calcul de `causal_effect_supported` dans `compare_empirical_trials` doit intégrer :
```python
causal_effect_supported = bool(
    ext_called_physically_or_recorded
    and ext_received
    and ext_admitted
    and answer_changed
    and perf_diff_observed
    and not contains_mocked_data
    and not contains_unverified_calls
)
```
Toute présence de `MOCKED_CALL_DECLARED` ou de `EXTERNAL_CALL_UNVERIFIED` force immédiatement `causal_effect_supported = False`.

---

## 9. Matrice des Cas de Test (RED-01 à RED-10)

| ID | Cas de Test | Statut Actuel | Statut Attendu | Type |
|---|---|---|---|---|
| RED-01 | Appel simulé (`model_calls=1`, `is_mock=True`) | `ext_called=True` (indistingué) | `physical_calls=0`, `mode=MOCKED_CALL_DECLARED` | EXPECTED_RED |
| RED-02 | Replay enregistré (`RECORDED_CALL_REPLAYED`) | Non supporté | `physical_calls=0`, `replayed_calls=1` | EXPECTED_RED |
| RED-03 | Live déclaré sans preuve matérielle | Non supporté | Rétrogradé `EXTERNAL_CALL_UNVERIFIED`, `physical_calls=0` | EXPECTED_RED |
| RED-04 | Live vérifié avec reçu conforme | Non supporté | `physical_calls=1`, `mode=LIVE_CALL_EXECUTED` | EXPECTED_RED |
| RED-05 | Aucune assistance externe (`NO_EXTERNAL_CALL`) | Satisfait partiellement | `physical_calls=0`, zéro appel | GREEN_BASELINE |
| RED-06 | Télémétrie contradictoire (`NO_EXTERNAL_CALL` + `model_calls=1`) | Non détecté | Erreur / Rejet `CONTRADICTORY_TELEMETRY` | EXPECTED_RED |
| RED-07 | Reçu legacy sans nouveau champ | Non rétrogradé | Rétrocompatibilité fail-closed vers `EXTERNAL_CALL_UNVERIFIED` | EXPECTED_RED |
| RED-08 | Causalité mockée avec résultat favorable | `causal_effect_supported=False` | Maintien strict du garde-fou causal fail-closed | GREEN_BASELINE |
| RED-09 | Reproductibilité canonique du pilote F4-E6 | Hashes intacts | Hashes SHA-256 identiques sur les fixtures committées | GREEN_BASELINE |
| RED-10 | Non-régression des 3 conditions A/B/C du pilote | 167/167 tests PASS | Préservation intégrale des comportements existants | GREEN_BASELINE |

---

## 10. Risques de Migration et Conditions d'APPLY Runtime

- **Risque d'incompatibilité de type :** Le typage strict de `external_telemetry` doit être tolérant aux dictionnaires pré-existants.
- **Risque de régression sur les fixtures F4-E6 :** Les fixtures committées (`canonical_observations.json`, `variant_observations.json`) ne doivent pas être modifiées. La compatibilité descendante doit opérer à l'ingestion dans `offline_collection_pilot.py` et `empirical_comparison.py`.
- **Condition de passage à l'APPLY runtime :** L'APPLY runtime ne sera autorisé qu'après audit indépendant et validation formelle de la présente spécification et de la suite de tests RED.

---

## 11. Limites de Preuve

Le présent contrat formalise les critères d'admissibilité de la télémétrie physique. Il ne constitue pas une exécution de modèle, ne génère aucune observation et ne modifie aucun composant runtime d'Obsidia, de Brody ou du noyau KX108.
