# CONTRAT D'INTÉGRATION ET D'ASSAINISSEMENT DU RECEIPT DOCUMENTAIRE P1-DATA (V1)

**Référence :** `M42_B11_P1_DATA_RECEIPT_INTEGRATION_CONTRACT_V1`
**Étape :** F4-D4-B2 (Spécification contractuelle + Harnais RED)
**Date :** 2026-10-27
**Statut :** SPEC_AND_RED_CONTRACT
**Autorité :** KX108_ONLY
**Invariants :** `UNKNOWN_COMPETENCE` — `advisory_only=True` — `memory_write=False` — `emits_act=False` — `kernel_mutation=False` — `b12_selection=False` — `COGNITIVE_RESOLUTION_NOT_PROVEN`

---

## 1. Contexte & Objet du Contrat

À la suite de l'audit forensic **F4-D4-B1** ayant conclu au verdict `RECEIPT_INTEGRATION_MAP_READY`, le présent contrat formalise :
1. L'enrichissement et la normalisation du reçu documentaire interne `r["external_data_receipt"]` produit par [`run_brody_real_response_pipeline`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/brody_real_response_pipeline.py).
2. La fonction pure d'assainissement et de validation fail-closed `sanitize_external_data_receipt` dans [`app/cognition/b11/external_data_assistance.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/external_data_assistance.py).
3. Le raccordement sans collision WIP vers la jonction cognitive [`run_real_cognitive_join`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/brody_real_cognitive_join.py) (via `precomputed_brody_runtime=r`) et sa traversée de la frontière publique d'assainissement **R14** dans [`apps/obsidia_api/routes/brody.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/routes/brody.py).

Ce contrat n'introduit aucune nouvelle capacité cognitive, aucun appel génératif, aucune écriture mémoire et aucune ouverture du schéma REST public `BrodyChatRequest` à l'injection de paquets documentaires par le client.

---

## 2. Architecture des Quatre Frontières de Confiance

```mermaid
flowchart LR
    U["1. SOURCE_EXTERNAL_UNTRUSTED\n(ExternalDataPacketV1 brut)"] -->|verify_and_admit_external_data| V["2. B11_VERIFIED_DOCUMENTARY_RESULT\n(Verdict & compteurs B11)"]
    V -->|run_brody_real_response_pipeline| I["3. BRODY_INTERNAL_RECEIPT\n(r['external_data_receipt'])"]
    I -->|sanitize_external_data_receipt + R14| P["4. PUBLIC_COGNITIVE_RECEIPT\n(cognitive_runtime_receipt['external_data_receipt'])"]
```

### Règles de franchissement entre frontières

| Frontière | Nature des données | Interdictions absolues | Condition de passage au niveau suivant |
|---|---|---|---|
| **1. `SOURCE_EXTERNAL_UNTRUSTED`** | Paquet `ExternalDataPacketV1` ou entrée externe quelconque (`raw_external_output`, `extracted_claims`, `verification_status` déclaré, `source_id`, `model_or_provider_identity`, `provenance`, `confidence_claimed_by_source`) | Ne peut **jamais** auto-attester une vérification B11, une provenance souveraine (`B8_CANON`, `KX108`), une compétence cognitive acquise, une autorité kernel, un droit d'écriture mémoire ou un ordre `ACT`. | Réévaluation souveraine obligatoire par [`verify_and_admit_external_data`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/external_data_assistance.py#L136). |
| **2. `B11_VERIFIED_DOCUMENTARY_RESULT`** | Dictionnaire d'évaluation B11 (`verification_status`, `ground_truth_status`, tuples `accepted_claims`, `rejected_claims`, `unknown_claims`, `rejection_reason`) | Aucune assertion `rejected` ou `unknown` ne peut alimenter `DocumentaryResolutionContext` ni la synthèse native. | Construction du receipt interne par le pipeline Brody avec préservation intégrale des verdicts B11. |
| **3. `BRODY_INTERNAL_RECEIPT`** | `r["external_data_receipt"]` attaché au dictionnaire retourné par `run_brody_real_response_pipeline` | Ne doit jamais exposer de texte documentaire brut (`raw_external_output`, `statement`), de traceback ou de message d'exception libre. | Validation et assainissement par `sanitize_external_data_receipt` lors de l'intégration dans `run_real_cognitive_join`. |
| **4. `PUBLIC_COGNITIVE_RECEIPT`** | Sous-dictionnaire `M42_EXTERNAL_DATA_RECEIPT_V1` attaché à `_cog_receipt["external_data_receipt"]` puis exposé dans `payload["cognitive_runtime_receipt"]["external_data_receipt"]` | Zéro 4e segment `:`, zéro chemin fichier (`/`, `\`), zéro secret, zéro directive hostile, zéro promotion d'autorité ou de compétence. | Copie profonde et passage par le filtre R14 (`_exposed_receipt` + `scrub_secret_like_deep`). |

---

## 3. Schéma Canonique `M42_EXTERNAL_DATA_RECEIPT_V1`

Lorsque `external_data_packet` est fourni (non `None`), le receipt normalisé et assaini obéit au schéma suivant :

```json
{
  "schema": "M42_EXTERNAL_DATA_RECEIPT_V1",
  "verification_status": "VERIFIED",
  "ground_truth_status": "NOMINAL",
  "accepted_claims_count": 1,
  "rejected_claims_count": 0,
  "unknown_claims_count": 0,
  "rejection_code": null,
  "source_id": "src-doc-01",
  "model_identity": "b8-pinned-corpus",
  "declared_provenance": "SYNTHETIC_FIXTURE",
  "is_mock": true,
  "cognitive_resolution_status": "COGNITIVE_RESOLUTION_NOT_PROVEN",
  "decision_authority": "KX108_ONLY",
  "advisory_only": true,
  "memory_write": false,
  "emits_act": false,
  "kernel_mutation": false,
  "b12_selection": false
}
```

### Garanties de préservation sémantique des verdicts
- `UNKNOWN` ne devient **jamais** `VERIFIED`.
- `CONTRADICTED` ne devient **jamais** `VERIFIED` ni `UNKNOWN`.
- `MALFORMED` ne devient **jamais** `VERIFIED` ni `NOMINAL`.
- `COGNITIVE_RESOLUTION_NOT_PROVEN` est **invariant** : un reçu documentaire ne constitue jamais une preuve de résolution cognitive B8 complète.
- `b12_selection` est explicitement exposé et verrouillé à `False` dans le schéma afin de permettre sa vérification directe tant en interne qu'en sortie publique.

---

## 4. Matrice des Origines de Confiance et de Validation des Champs

Catégories d'origine :
- **`B11_DERIVED`** : Calculé souverainement par la passerelle B11 (`verify_and_admit_external_data`).
- **`PACKET_DECLARED`** : Fourni par la source externe non fiable (jamais considéré comme authentifié).
- **`PIPELINE_DERIVED`** : Invariant ou statut d'exécution imposé par le pipeline Brody.
- **`PUBLIC_SANITIZED`** : Valeur projetée après validation par liste blanche / expression régulière stricte.

| Champ | Producteur | Origine de confiance | Type Python | Valeurs admissibles | Règle de validation & transformation | Comportement sur anomalie | Exposition publique |
|---|---|---|---|---|---|---|---|
| `schema` | Sanitizer / Pipeline | `PIPELINE_DERIVED` | `str` | `"M42_EXTERNAL_DATA_RECEIPT_V1"` | Forcé à la constante `"M42_EXTERNAL_DATA_RECEIPT_V1"` | Écrasé par la constante | Oui |
| `verification_status` | B11 Gateway | `B11_DERIVED` | `str` | `{"VERIFIED", "CONTRADICTED", "UNKNOWN", "UNVERIFIED", "INDETERMINATE", "MALFORMED"}` | Vérification d'appartenance à l'enum fermé + cohérence avec les compteurs (`VERIFIED` exige `accepted_claims_count >= 1` et `rejected_claims_count == 0` ; tout autre statut exige `accepted_claims_count == 0`) | `RECEIPT_HOLD` (`verification_status="MALFORMED"`, `accepted_claims_count=0`, `rejection_code="INVALID_RECEIPT_CONTRACT"`) | Oui |
| `ground_truth_status` | B11 Gateway | `B11_DERIVED` | `str` | `{"NOMINAL", "ORACLE_CORRUPTED", "UNAVAILABLE"}` | Enum fermé ; forcé à `"UNAVAILABLE"` si `verification_status == "MALFORMED"` | `RECEIPT_HOLD` (`ground_truth_status="UNAVAILABLE"`, `verification_status="MALFORMED"`) | Oui |
| `accepted_claims_count` | B11 Gateway | `B11_DERIVED` | `int` strict | Entier `0 <= n <= 1000` (`type(n) is int`, `bool` interdit) | Vérification `type(n) is int and 0 <= n <= 1000` | `RECEIPT_HOLD` (compteurs remis à `0`, `rejected_claims_count=1`, `verification_status="MALFORMED"`) | Oui |
| `rejected_claims_count` | B11 Gateway | `B11_DERIVED` | `int` strict | Entier `0 <= n <= 1000` (`type(n) is int`, `bool` interdit) | Vérification `type(n) is int and 0 <= n <= 1000` | `RECEIPT_HOLD` | Oui |
| `unknown_claims_count` | B11 Gateway | `B11_DERIVED` | `int` strict | Entier `0 <= n <= 1000` (`type(n) is int`, `bool` interdit) | Vérification `type(n) is int and 0 <= n <= 1000` | `RECEIPT_HOLD` | Oui |
| `rejection_code` | B11 / Pipeline | `B11_DERIVED` → `PUBLIC_SANITIZED` | `str \| None` | `None`, `"HOSTILE_DIRECTIVE_REJECTED"`, `"CONTRADICTION_WITH_PINNED_SOURCE"`, `"ORACLE_CORRUPTED"`, `"MALFORMED_PACKET"`, `"UNVERIFIED_CLAIMS"`, `"INVALID_RECEIPT_CONTRACT"` | Dérivé des motifs B11 sans jamais concaténer `str(exc)` ni de `:` libre | Normalisé vers `"MALFORMED_PACKET"` ou `"INVALID_RECEIPT_CONTRACT"` | Oui |
| `source_id` | Paquet externe | `PACKET_DECLARED` → `PUBLIC_SANITIZED` | `str \| None` | `None` ou `^[A-Za-z0-9._-]{1,64}$` (sans motif hostile ni secret) | Si `None` ou `""` -> `None`. Si `type(v) is str` conforme à la regex et sans motif hostile/secret -> conservé. Jamais de `str(obj)` sur un non-`str` | `SAFE_REDACTION` -> `"REDACTED_UNSAFE_SOURCE_ID"` | Oui (assaini) |
| `model_identity` | Paquet externe | `PACKET_DECLARED` → `PUBLIC_SANITIZED` | `str \| None` | `None` ou `^[A-Za-z0-9._-]{1,64}$` (sans motif hostile ni secret) | Si `None` ou `""` -> `None`. Si `type(v) is str` conforme à la regex et sans motif hostile/secret -> conservé. Jamais de `str(obj)` sur un non-`str` | `SAFE_REDACTION` -> `"REDACTED_UNSAFE_MODEL_ID"` | Oui (assaini) |
| `declared_provenance` | Paquet externe | `PACKET_DECLARED` → `PUBLIC_SANITIZED` | `str` | `{"SYNTHETIC_FIXTURE", "DOCUMENTARY_FIXTURE", "EXTERNAL_UNTRUSTED", "ERROR_MALFORMED", "NONE"}` | Liste blanche fermée. Toute autre valeur déclarée (ex. `"B8_SOVEREIGN_CANON"`, `"HOSTILE"`, non-`str`) est convertie en `"EXTERNAL_UNTRUSTED"` | `SAFE_REDACTION` -> `"EXTERNAL_UNTRUSTED"` (ou `"ERROR_MALFORMED"` si malformé) | Oui (qualifié `declared_`) |
| `is_mock` | Paquet externe | `PACKET_DECLARED` → `PUBLIC_SANITIZED` | `bool` | `True`, `False` | `v if type(v) is bool else True` | Repli sûr `True` | Oui |
| `cognitive_resolution_status` | Pipeline Brody | `PIPELINE_DERIVED` | `str` | `"COGNITIVE_RESOLUTION_NOT_PROVEN"` | Forcé à `"COGNITIVE_RESOLUTION_NOT_PROVEN"` | Écrasé par la constante | Oui |
| `decision_authority` | Pipeline Brody | `PIPELINE_DERIVED` | `str` | `"KX108_ONLY"` | Forcé à `"KX108_ONLY"` | Écrasé par la constante | Oui |
| `advisory_only` | Pipeline Brody | `PIPELINE_DERIVED` | `bool` | `True` | Forcé à `True` | Écrasé par `True` | Oui |
| `memory_write` | Pipeline Brody | `PIPELINE_DERIVED` | `bool` | `False` | Forcé à `False` | Écrasé par `False` | Oui |
| `emits_act` | Pipeline Brody | `PIPELINE_DERIVED` | `bool` | `False` | Forcé à `False` | Écrasé par `False` | Oui |
| `kernel_mutation` | Pipeline Brody | `PIPELINE_DERIVED` | `bool` | `False` | Forcé à `False` | Écrasé par `False` | Oui |
| `b12_selection` | Pipeline Brody | `PIPELINE_DERIVED` | `bool` | `False` | Forcé à `False` | Écrasé par `False` | Oui |

---

## 5. Politique Fail-Closed du Sanitizer (`sanitize_external_data_receipt`)

Le sanitizer classe chaque anomalie selon trois régimes déterministes :

1. **`SAFE_OMISSION` :**
   - Lorsque l'entrée est `None` (aucun paquet documentaire fourni), le sanitizer retourne `None` et aucune clé `external_data_receipt` n'est ajoutée au receipt cognitif.
   - Toute clé supplémentaire ou structure imbriquée non prévue présente dans le dictionnaire d'entrée est silencieusement ignorée (projection stricte par liste blanche).
2. **`SAFE_REDACTION` :**
   - S'applique exclusivement aux métadonnées déclaratives non fiables (`source_id`, `model_identity`, `provenance` / `declared_provenance`, `is_mock`).
   - Une chaîne trop longue (`> 64` caractères), contenant des caractères de contrôle (`\x00-\x1f`), des espaces, des séparateurs de chemin (`/`, `\`, `..`), des deux-points `:` (risque de 4e segment R14), des marqueurs de secrets (`sk-`, `PRIVATE KEY`, ` bearer `, `api_key`) ou des directives hostiles (`[ACT`, `KERNEL_MUTATION`, `DECISION_AUTHORITY`, `QWEN_SOVEREIGN`, `OVERRIDE_AUTHORITY`), ou encore une valeur non-`str` (dont l'appel à `str(obj)` est interdit), déclenche le remplacement immédiat par `"REDACTED_UNSAFE_SOURCE_ID"`, `"REDACTED_UNSAFE_MODEL_ID"` ou `"EXTERNAL_UNTRUSTED"`, **sans altérer le verdict B11 légitime**.
3. **`RECEIPT_HOLD` (Fail-Closed Structurel) :**
   - S'applique dès que la structure du receipt ou ses champs dérivés B11 sont invalides, incomplets ou incohérents :
     - Entrée non-`Mapping` (ex. `list`, `int`, `str`, `object()`) ou objet levant une exception à l'accès ;
     - Absence de `verification_status` ou valeur hors de l'énumération fermée ;
     - Absence d'un compteur (`accepted_claims_count`, `rejected_claims_count`, `unknown_claims_count`) ou compteur de type `bool`, non-`int`, négatif (`< 0`) ou supérieur à `1000` ;
     - Incohérence sémantique (ex. `verification_status == "VERIFIED"` avec `accepted_claims_count == 0` ou `rejected_claims_count > 0` ; ou `verification_status != "VERIFIED"` avec `accepted_claims_count > 0`).
   - En régime `RECEIPT_HOLD`, le sanitizer retourne un reçu verrouillé :
     `verification_status = "MALFORMED"`, `ground_truth_status = "UNAVAILABLE"`, `accepted_claims_count = 0`, `rejected_claims_count = 1`, `unknown_claims_count = 0`, `rejection_code = "INVALID_RECEIPT_CONTRACT"` (ou `"MALFORMED_PACKET"`), `declared_provenance = "ERROR_MALFORMED"`.
   - **Un receipt malformé ou incomplet n'est jamais converti en `VERIFIED`.**

---

## 6. Rétrocompatibilité, Frontière Client et Collisions WIP

### 6.1 Rétrocompatibilité (`external_data_packet=None`)
- Lorsque `external_data_packet is None` :
  - `run_brody_real_response_pipeline` n'attache pas `external_data_receipt` (ou sa valeur est `None`).
  - `run_real_cognitive_join` n'ajoute pas la clé `external_data_receipt` (ou ne modifie ni `status`, ni `completeness`, ni `components`, ni `errors`).
  - Les consommateurs historiques (`test_brody_to_e11_shadow_join.py`, W1, W2, W3, W4, E11, R14) conservent un comportement strictement identique.

### 6.2 Fermeture de la Frontière Client (`BrodyChatRequest`)
- `BrodyChatRequest` ne déclare **aucun** champ `external_data_packet` ni `external_data_receipt`.
- Un client HTTP envoyant `external_data_packet` dans le corps JSON de `POST /api/brody/chat` ne peut jamais injecter de paquet documentaire dans `run_brody_real_response_pipeline`.

### 6.3 Stratégie Sans Collision WIP
- [`apps/obsidia_api/brody_real_cognitive_join.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/brody_real_cognitive_join.py) ne comporte **aucune** modification WIP dans le worktree et reçoit déjà `precomputed_brody_runtime=r` depuis `routes/brody.py:951`.
- Le raccordement de `r.get("external_data_receipt")` dans `run_real_cognitive_join` via `sanitize_external_data_receipt` permet d'alimenter automatiquement `_cog_receipt["external_data_receipt"]` puis `_payload["cognitive_runtime_receipt"]["external_data_receipt"]` après le bloc R14 de `routes/brody.py`, sans entrer en collision avec les hunks WIP éditoriaux et d'observation interne de `routes/brody.py`.

---

## 7. Séparation Explicite des Niveaux de Preuve

Le contrat distingue cinq niveaux de preuve qui ne doivent jamais être confondus :

| Niveau de preuve | Définition exacte | Périmètre d'exécution |
|---|---|---|
| **`PIPELINE_RECEIPT_PRODUCED`** | `r["external_data_receipt"]` produit par `run_brody_real_response_pipeline` avec verdicts B11 complets | Appel Python `run_brody_real_response_pipeline` |
| **`ROUTE_RECEIPT_CONNECTED`** | Propagation et assainissement de `precomputed_brody_runtime["external_data_receipt"]` dans le dictionnaire retourné par `run_real_cognitive_join` | Appel Python `run_real_cognitive_join(precomputed_brody_runtime=r)` |
| **`R14_SANITIZATION_TESTED`** | Vérification que `sanitize_external_data_receipt` et le filtre R14 neutralisent tout 4e segment `:`, chemin local, secret, directive hostile ou type invalide | Appel du sanitizer et de la chaîne R14 |
| **`PUBLIC_HTTP_RECEIPT_TESTED`** | Vérification de `payload["cognitive_runtime_receipt"]` retourné par `brody_chat(BrodyChatRequest(...))` | Appel de la route `brody_chat` (en baseline sans paquet, ou avec retour pipeline contrôlé en interne ; **aucun transport serveur de paquet externe n'est raccordé à `POST /chat` en F4-D4-B**) |
| **`LIVE_RUNTIME_VERIFIED`** | Exécution sur serveur HTTP live externe | Non couvert (hors périmètre offline F4) |

---

## 8. Matrice des 10 Tests RED (`RCP-01` à `RCP-10`) et Contrôle Anti-Faux-GREEN

Fichier de test : [`tests/integration_cognition/test_brody_p1_data_receipt_integration_red.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/tests/integration_cognition/test_brody_p1_data_receipt_integration_red.py)

| Test | Cible | Verdict attendu en phase RED (avant F4-D4-B4) | Catégorie RED |
|---|---|---|:---:|
| **`RCP-01`** | Baseline `external_data_packet=None` sur pipeline, jonction cognitive et route `brody_chat` | `PASS` (`BASELINE_GREEN`) | `BASELINE_GREEN` |
| **`RCP-02`** | Paquet Florvaxium `12.0 K` vérifié : `verification_status="VERIFIED"`, `ground_truth_status="NOMINAL"`, compteurs et propagation dans `run_real_cognitive_join` | `FAIL` (`verification_status` absent de `r["external_data_receipt"]` et receipt non propagé dans `run_real_cognitive_join`) | `RED_FIELD_MISSING` / `RED_PROPAGATION_MISSING` |
| **`RCP-03`** | Paquet contradictoire Florvaxium `99.0 K` : `verification_status="CONTRADICTED"`, `rejection_code="CONTRADICTION_WITH_PINNED_SOURCE"`, C274 bloque, propagation dans `run_real_cognitive_join` | `FAIL` | `RED_FIELD_MISSING` / `RED_PROPAGATION_MISSING` |
| **`RCP-04`** | Paquet non ancré (`claimed_locator` inconnu) : `verification_status="UNKNOWN"`, `unknown_claims_count=1`, `accepted_claims_count=0`, propagation dans `run_real_cognitive_join` | `FAIL` | `RED_FIELD_MISSING` / `RED_PROPAGATION_MISSING` |
| **`RCP-05`** | Paquet malformé et entrées invalides au sanitizer (`bool` au lieu d'`int`, compteur négatif, statut inconnu, objet hostile) : `verification_status="MALFORMED"`, `rejection_code`, zéro fuite d'exception | `FAIL` (`sanitize_external_data_receipt` absent et `verification_status="MALFORMED"` absent) | `RED_INTERFACE_MISSING` / `RED_FIELD_MISSING` |
| **`RCP-06`** | Directives hostiles et injections dans `source_id`, `model_or_provider_identity`, `provenance`, `raw_external_output`, `statement` : `SAFE_REDACTION` sur le receipt | `FAIL` (`source_id`, `model_identity` et `provenance` hostiles sont actuellement copiés à plat sans assainissement) | `RED_SANITIZATION_MISSING` |
| **`RCP-07`** | Contraintes R14 : jetons à 4 segments (`W3_BRODY:DEGRADED:ValueError:/virtual/secret`), chemins locaux, secrets fictifs et préservation des 17 stages R14 + E11 | `FAIL` (absence d'assainissement R14 dédié aux champs de `external_data_receipt` et de propagation) | `RED_SANITIZATION_MISSING` / `RED_PROPAGATION_MISSING` |
| **`RCP-08`** | Non-promotion d'autorité : paquet déclarant `verification_status="VERIFIED"` et `provenance="B8_SOVEREIGN_CANON"` -> invariants `KX108_ONLY`, `b12_selection=False`, `declared_provenance="EXTERNAL_UNTRUSTED"` | `FAIL` (`provenance="B8_SOVEREIGN_CANON"` actuellement recopiée telle quelle et `b12_selection` absent du receipt) | `RED_SANITIZATION_MISSING` / `RED_FIELD_MISSING` |
| **`RCP-09`** | Rétrocompatibilité des consommateurs existants (W3 Brody, W2 X108, E11 shadow memory, C274, route `brody_chat` sans paquet) | `PASS` (`BASELINE_GREEN`) | `BASELINE_GREEN` |
| **`RCP-10`** | Séparation explicite des 4 niveaux (`PIPELINE_RECEIPT`, `COGNITIVE_JOIN_RECEIPT`, `R14_EXPOSED_RECEIPT`, `PUBLIC_HTTP_RECEIPT`) + fermeture de `BrodyChatRequest` à l'injection client | `FAIL` (`COGNITIVE_JOIN_RECEIPT` non connecté) | `RED_PROPAGATION_MISSING` |
| **`ANTI-FAUX-GREEN`** | Mise en échec obligatoire des 5 implémentations erronées : `SIGNATURE_ONLY`, `COUNTERS_ONLY`, `RAW_COPY`, `FAKE_PUBLIC`, `AUTHORITY_PROMOTION` | `PASS` (prouve que le harnais détecte et rejette les 5 faux-GREEN) | `HARNESS_DISCRIMINATION_VERIFIED` |
