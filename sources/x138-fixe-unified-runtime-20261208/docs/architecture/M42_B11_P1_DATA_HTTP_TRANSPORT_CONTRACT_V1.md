# CONTRAT D'ARCHITECTURE DU TRANSPORT SERVEUR HTTP P1-DATA (V1)

**Référence :** `M42_B11_P1_DATA_HTTP_TRANSPORT_CONTRACT_V1`
**Étape :** F4-D4-C2 (Spécification contractuelle + Harnais RED HTTP)
**Date :** 2026-10-27
**Statut :** SPEC_AND_RED_CONTRACT
**Architecture retenue :** `OPTION_C + OPTION_A` (`SERVER_DOCUMENTARY_PACKET_REGISTRY_V1` + résolution serveur par `external_data_source_id` borné)
**Autorité :** `KX108_ONLY`
**Invariants :** `UNKNOWN_COMPETENCE` — `advisory_only=True` — `memory_write=False` — `emits_act=False` — `kernel_mutation=False` — `b12_selection=False` — `COGNITIVE_RESOLUTION_NOT_PROVEN`

---

## 1. Objet et Périmètre du Contrat

À la suite de l'audit forensic **F4-D4-C1** (`HTTP_TRANSPORT_MAP_READY_WITH_FINDINGS`), ce contrat formalise le transport serveur permettant à un paquet documentaire P1-DATA (`ExternalDataPacketV1`), enregistré côté serveur dans un registre borné, d'atteindre [`run_brody_real_response_pipeline`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/brody_real_response_pipeline.py) lors d'un appel HTTP `POST /api/brody/chat` sur l'application ASGI [`apps.obsidia_api.main:app`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/main.py).

Ce contrat garantit simultanément :
1. **L'absence totale d'injection documentaire par le client HTTP** (interdiction de soumettre un paquet, un verdict B11, des assertions admises ou des ancres de confiance dans le corps JSON).
2. **La non-souveraineté du registre serveur** : la présence d'un paquet dans le registre serveur ne constitue qu'un transport interne de donnée externe non fiable ; tout paquet résolu doit impérativement traverser [`verify_and_admit_external_data`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/external_data_assistance.py#L136), la garde pré-raisonnement **C274**, la synthèse native conditionnelle et le sanitizer [`sanitize_external_data_receipt`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/external_data_assistance.py#L671).
3. **L'indépendance vis-à-vis du WIP non suivi** : l'intégralité du registre et du transport repose sur [`app/cognition/b11/external_data_assistance.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/external_data_assistance.py) et [`apps/obsidia_api/routes/brody.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/routes/brody.py), sans dépendre de `brody_editorial_composition.py` ni de `brody_internal_observation_adapter.py`.

---

## 2. Spécification du Registre Serveur (`SERVER_DOCUMENTARY_PACKET_REGISTRY_V1`)

### 2.1 Emplacement et Constantes
Le registre est défini dans [`app/cognition/b11/external_data_assistance.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/external_data_assistance.py) :
- `SERVER_DOCUMENTARY_PACKET_REGISTRY_SCHEMA = "SERVER_DOCUMENTARY_PACKET_REGISTRY_V1"`
- `MAX_EXTERNAL_DATA_REGISTRY_ENTRIES = 32`
- `_EXTERNAL_DATA_SOURCE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")`
- `_EXTERNAL_DATA_PACKET_REGISTRY: Mapping[str, Any] = MappingProxyType({})`

### 2.2 Immutabilité Profonde et Validation à l'Enregistrement
`MappingProxyType` n'offrant qu'une vue immuable superficielle sur le dictionnaire de premier niveau, la fonction :

```python
def configure_external_data_packet_registry(
    entries: Mapping[str, Any] | None = None,
) -> Mapping[str, Any]
```

applique les règles strictes suivantes :
1. **Validation du conteneur :**
   - Si `entries is None`, le registre est réinitialisé à `MappingProxyType({})`.
   - Si `entries` n'est pas une instance de `Mapping` (ex. `list`, `tuple`, `set`, `int`, `str`), lève `ValueError("EXTERNAL_DATA_REGISTRY_INVALID_CONTAINER")`.
   - Si `len(entries) > MAX_EXTERNAL_DATA_REGISTRY_ENTRIES` (`32`), lève `ValueError("EXTERNAL_DATA_REGISTRY_BOUND_EXCEEDED")`.
2. **Validation des identifiants (`source_id`) :**
   - Chaque clé `k` doit vérifier `type(k) is str` et correspondre à `^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$`.
   - Toute clé contenant `..`, `/`, `\`, `:`, un espace, un caractère de contrôle ou un motif hostile/secret (`_UNSAFE_IDENTIFIER_PATTERNS` / `_contains_hostile_directive`) lève `ValueError("EXTERNAL_DATA_REGISTRY_INVALID_KEY")`.
3. **Validation et gel profond des entrées :**
   - Chaque valeur `v` doit être une instance de [`ExternalDataPacketV1`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/cognition/b11/external_data_assistance.py#L92) (dataclass `frozen=True` dont `extracted_claims` et `source_references` sont normalisés en `tuple` immuables de copies profondes) ou un objet de test serveur explicitement encapsulé/copié par `copy.deepcopy(v)` pour les tests de robustesse fail-closed (HTTP-06). Toute valeur `None` ou primitive arbitraire (`int`, `bool`, `str` nu) est refusée avec `ValueError("EXTERNAL_DATA_REGISTRY_INVALID_ENTRY")`.
   - Une copie profonde est effectuée lors de l'enregistrement (`configure_external_data_packet_registry`) **et** lors de chaque lecture (`resolve_server_external_data_packet`), garantissant qu'aucune mutation post-enregistrement ou post-résolution par l'appelant ne puisse altérer l'état du registre.

### 2.3 Lecture et Résolution Serveur
```python
def resolve_server_external_data_packet(
    source_id: str | None,
    *,
    registry: Mapping[str, Any] | None = None,
) -> ExternalDataPacketV1 | Any | None
```
- Si `source_id is None` ou `type(source_id) is not str` ou invalide selon `_ sanitize_source_id`: retourne `None`.
- Consulte `registry` (s'il est explicitement injecté, par exemple depuis `request.app.state.external_data_packet_registry`) ou à défaut la référence atomique `_EXTERNAL_DATA_PACKET_REGISTRY`.
- Retourne une copie indépendante (`copy.deepcopy`) de l'entrée si `source_id` est présent, ou `None` si `source_id` est absent du registre.

---

## 3. Cycle de Vie, Concurrence et Isolation du Registre (§4)

1. **Création & État par défaut :** À l'importation du module, `_EXTERNAL_DATA_PACKET_REGISTRY` est `MappingProxyType({})` (vide). Aucune requête réseau ni lecture disque implicite n'a lieu.
2. **Remplacement Atomique & Concurrence :**
   - `configure_external_data_packet_registry` construit intégralement un nouveau dictionnaire validé et gelé avant de réassigner la référence `_EXTERNAL_DATA_PACKET_REGISTRY = MappingProxyType(frozen_dict)`.
   - Les requêtes HTTP concurrentes lisent une référence immuable (`MappingProxyType`) et reçoivent une copie profonde de l'entrée résolue : aucune course critique (data race) ni mutation croisée entre requêtes concurrentes n'est possible.
3. **Isolation entre Instances ASGI et entre Tests :**
   - Une instance FastAPI (`app`) peut optionnellement porter `app.state.external_data_packet_registry` (prioritaire sur `_EXTERNAL_DATA_PACKET_REGISTRY` s'il est défini), permettant d'isoler deux instances d'application ASGI dans le même processus.
   - Pour les tests unitaires et d'intégration HTTP, `clear_external_data_packet_registry()` (ou `configure_external_data_packet_registry({})` en fixture `autouse` `try / finally`) garantit une isolation stricte sans fuite d'état entre tests (`GLOBAL_REGISTRY_CROSS_TEST_LEAK` prévenu).
4. **Absence d'endpoint public d'administration :** Aucune route HTTP ne permet d'appeler `configure_external_data_packet_registry`. Seul le code serveur de démarrage ou le harnais de test local côté serveur peut configurer le registre.

---

## 4. Contrat de l'Identifiant `external_data_source_id` (§5)

Dans [`BrodyChatRequest`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/routes/brody.py#L303) :
- **Nom du champ :** `external_data_source_id: str | None = Field(default=None, min_length=1, max_length=64, pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")`
- **Validation stricte de type et de format :**
  - Doit être `None` ou `type(v) is str` (les types `int`, `float`, `bool`, `list`, `dict` soumis dans le JSON client sont rejetés en `@model_validator(mode="before")` avant toute coercition implicite).
  - Longueur bornée : `1 <= len(v) <= 64`.
  - Alphabet : exclusivement `[A-Za-z0-9._-]`, premier caractère alphanumérique `[A-Za-z0-9]`.
  - **Interdictions strictes :** sous-chaîne `..` (traversée de chemin), séparateurs `/` ou `\`, caractère `:` (schéma URL `http:`, lecteur Windows `C:`, ou segment R14), espaces, caractères de contrôle, ou motifs de secrets/directives hostiles (`sk-`, `private_key`, `api_key`, `b8_sovereign`, `qwen_sovereign`, `kernel_mutation`, `override_authority`).
  - Toute violation déclenche une `ValidationError` Pydantic restituée en **HTTP 422 Unprocessable Entity**.

---

## 5. Politique des Cinq États de `external_data_source_id` (§6)

| État | Condition | Code HTTP | Exécution B11 (`verify_and_admit_external_data`) | Garde C274 | Comportement du Receipt (`external_data_receipt`) | Effet sur la Réponse |
|---|---|---|---|---|---|---|
| **`SOURCE_ID_ABSENT`** | `external_data_source_id is None` | `200 OK` | Non exécutée (`0` appel) | Nominale (bloque tout symbole inconnu) | **Omis** (`SAFE_OMISSION` : clé `external_data_receipt` absente de `cognitive_runtime_receipt`) | Comportement historique strictement inchangé |
| **`SOURCE_ID_INVALID`** | Format, longueur, type ou motif interdit (ex. `../x`, `http://x`, `""`, `123`) | `422 Unprocessable Entity` | Non exécutée (`0` appel) | Non atteinte (rejet d'entrée HTTP) | Aucun (erreur de validation FastAPI 422) | Requête refusée à la frontière Pydantic |
| **`SOURCE_ID_KNOWN`** | Identifiant valide présent dans le registre serveur | `200 OK` | **Exécutée** (`1` appel réel sur le paquet résolu) | Active : ouvre `DocumentaryResolutionContext` **uniquement** si `VERIFIED` ; bloque si `CONTRADICTED`, `UNKNOWN`, `INDETERMINATE`, `MALFORMED` | Présent (`M42_EXTERNAL_DATA_RECEIPT_V1`), reflétant le verdict B11 réel (`VERIFIED`, `CONTRADICTED`, `UNKNOWN`, `INDETERMINATE` ou `MALFORMED`) | Synthèse native si `VERIFIED` ; abstention C274 sinon |
| **`SOURCE_ID_UNKNOWN`** | Identifiant syntaxiquement valide mais absent du registre serveur | `200 OK` | **Non exécutée** (`0` appel : aucune fausse vérification sur une source inexistante) | Active : aucun `DocumentaryResolutionContext` créé, abstention C274 sur symbole inconnu | Présent et verrouillé en non-résolution : `verification_status="UNVERIFIED"`, `ground_truth_status="UNAVAILABLE"`, `accepted_claims_count=0`, `rejected_claims_count=0`, `unknown_claims_count=0`, `rejection_code="UNVERIFIED_CLAIMS"`, `source_id=<id>`, `declared_provenance="NONE"` | Abstention sûre ; jamais de promotion `VERIFIED` |
| **`SOURCE_ID_UNAVAILABLE`** | Entrée serveur corrompue / malformée ou erreur interne de résolution | `200 OK` | Exécutée en fail-closed ou interceptée par le bloc `except` du pipeline | Active : aucun `DocumentaryResolutionContext` créé | Présent en `RECEIPT_HOLD` : `verification_status="MALFORMED"`, `ground_truth_status="UNAVAILABLE"`, `accepted_claims_count=0`, `rejected_claims_count=1`, `unknown_claims_count=0`, `rejection_code="MALFORMED_PACKET"`, `declared_provenance="ERROR_MALFORMED"` | Abstention sûre ; zéro fuite d'exception |

---

## 6. Frontière Client et Rejet des Injections Documentaires (§7)

Dans [`BrodyChatRequest`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/routes/brody.py#L303), un validateur `@model_validator(mode="before")` inspecte le dictionnaire JSON brut avant toute construction :

```python
FORBIDDEN_CLIENT_DOCUMENTARY_KEYS = frozenset({
    "external_data_packet",
    "external_data_receipt",
    "verification_status",
    "ground_truth_status",
    "accepted_claims",
    "rejected_claims",
    "unknown_claims",
    "isolated_source_pins",
    "documentary_resolution_context",
    "external_data_registry",
})
```

- **Règle :** Si le payload JSON client contient l'une quelconque de ces clés, `BrodyChatRequest` lève `ValueError("EXTERNAL_DATA_SERVER_REGISTRY_ONLY")`, produisant immédiatement un **HTTP 422**.
- **Compatibilité des champs historiques :** Le modèle ne passe pas globalement à `extra="forbid"`, afin de ne casser aucun client historique envoyant des métadonnées bénignes ignorées, tout en opposant un refus HTTP 422 déterministe à toute tentative d'injection de paquet, de verdict B11 ou d'ancre de vérification.

---

## 7. Politique des Fastpaths et Interactions WIP (§8)

1. **Sans `external_data_source_id` (`None`) :**
   - Le pré-filtre `is_brody_capabilities_query`, le pré-filtre clé privée (`BRODY_V3_PRIVATE_KEY_PREFLIGHT`), le fastpath `compact`/`debug` (`BRODY_V3_FASTPATH`) et `_dissipation_lazy` conservent exactement leur comportement actuel.
2. **Avec `external_data_source_id` non `None` :**
   - Le pré-filtre de sécurité clé privée (`BRODY_V3_PRIVATE_KEY_PREFLIGHT`) reste prioritaire (sécurité R14).
   - En revanche, le court-circuit `is_brody_capabilities_query`, le court-circuit `BRODY_V3_FASTPATH` (`req.compact or req.debug`) et `_dissipation_lazy` sont **désactivés lorsque `req.external_data_source_id is not None`**, afin de garantir que toute requête demandant une résolution documentaire exécute obligatoirement la résolution serveur, [`run_brody_real_response_pipeline`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/brody_real_response_pipeline.py) et [`run_real_cognitive_join`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/brody_real_cognitive_join.py).
3. **Interaction avec les mécanismes WIP (`editorial_version`, `internal_observation_id`) :**
   - Dans le worktree où `internal_observation_id` est présent, une requête ne peut pas combiner simultanément `internal_observation_id` et `external_data_source_id` pour fabriquer une preuve hybride : les deux mécanismes restent séparés, et le patch F4-D4-C sur [`routes/brody.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/routes/brody.py) ne dépend d'aucun module WIP non suivi (`brody_editorial_composition.py`, `brody_internal_observation_adapter.py`).

---

## 8. Séparation des Sept Niveaux de Preuve HTTP (§11, §22)

1. **`SERVER_REGISTRY_RESOLVED`** : `resolve_server_external_data_packet` appelé et paquet récupéré depuis le registre serveur.
2. **`PIPELINE_B11_CALLED`** : `run_brody_real_response_pipeline` invoque réellement `verify_and_admit_external_data` sur le paquet résolu (lorsque `SOURCE_ID_KNOWN`).
3. **`B11_VERDICT_CALCULATED`** : Le verdict (`VERIFIED`, `CONTRADICTED`, `UNKNOWN`, `INDETERMINATE`, `MALFORMED`) et les compteurs sont dérivés par B11 et gouvernent `DocumentaryResolutionContext` + C274.
4. **`COGNITIVE_JOIN_RECEIPT_PROPAGATED`** : `run_real_cognitive_join` intègre et assainit `external_data_receipt` dans `_cog_receipt`.
5. **`R14_HTTP_RESPONSE_SANITIZED`** : La route `brody_chat` applique `_clean_public_diagnostic`, `scrub_secret_like_deep` et `safe_backend_response` sans fuite de 4e segment `:`, de chemin local ou de secret.
6. **`ASGI_RESPONSE_RECEIVED`** : Réponse HTTP 200/422 obtenue via `fastapi.testclient.TestClient(app).post("/api/brody/chat", json=...)`.
7. **`EXTERNAL_PROVIDER_LIVE_VERIFIED`** : **Non démontré (`NOT_PROVEN`)** dans ce périmètre offline borné (aucun fournisseur externe live n'est contacté).

---

`KX108_ONLY — UNKNOWN_COMPETENCE — MEMORY_WRITE_HOLD`
