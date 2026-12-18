# CONTRAT D'INTÉGRATION P1-DATA AU PIPELINE COGNITIF BRODY (V1)

**Référence :** `M42_B11_P1_DATA_BRODY_INTEGRATION_CONTRACT_V1`
**Étape :** F4-D3-R1 (Structuration / Spécification / Tests RED)
**Date :** 2026-10-27
**Statut :** CONTRACT_RATIFIED_SPEC_AND_RED
**Autorité :** KX108_ONLY
**Invariants :** `UNKNOWN_COMPETENCE` — `advisory_only=True` — `memory_write=False` — `emits_act=False` — `kernel_mutation=False` — `b12_selection=False`

---

## 1. Contexte & Objet du Contrat

À la suite de l'audit forensic **F4-D3** ayant rendu le verdict `INTEGRATION_MAP_READY`, le présent document contractualise le raccordement de la passerelle documentaire **P1-DATA** (`app/cognition/b11/external_data_assistance.py`, validée en F4-D2) au pipeline souverain Brody réel (`apps/obsidia_api/brody_real_response_pipeline.py`).

L'objectif strict de ce contrat est de permettre l'exploitation expérimentale d'assertions documentaires externes vérifiées :
1. Sans jamais déléguer d'autorité cognitive ou d'action à la source externe.
2. Sans altérer l'étanchéité des frontières d'invariants `KX108`.
3. Sans confondre la simple **synthèse native** d'assertions admises avec une **résolution cognitive** démontrée.
4. En préservant l'isolation stricte des fichiers de travail modifiés du chantier Brody (**WIP**).

---

## 2. Décomposition Fonctionnelle en 10 Étapes

Le raccordement suit une trajectoire linéaire et vérifiable en 10 étapes distinctes :

```mermaid
flowchart TD
    E1["1. Entrée externe non fiable (Untrusted Packet)"] --> E2["2. Vérification documentaire B11 (B8 Anchors)"]
    E2 --> E3["3. Admission / Rejet / Inconnu (B11 Gateway)"]
    E3 --> E4["4. Propagation du contexte admissible"]
    E4 --> E5["5. Qualification symbolique pré-raisonnement (C274)"]
    E5 --> E6["6. Résolution cognitive éventuelle (Auditée / Déclarée)"]
    E6 --> E7["7. Synthèse native déterministe (Lattice / french_grammar)"]
    E7 --> E8["8. Calibration de sortie (C275)"]
    E8 --> E9["9. Dérivation & Assainissement du Receipt (R14)"]
    E9 --> E10["10. Réponse consultative publique gouvernée (REST API)"]
```

### Spécification détaillée des 10 étapes

| Étape | Fonction réelle | Type d'entrée | Type de sortie | Statut | Autorité | Effets de bord | Comportement sur erreur | Preuve exigée |
|---|---|---|---|---|---|---|---|---|
| **1. Entrée non fiable** | `run_brody_real_response_pipeline(..., external_data_packet=...)` | `ExternalDataPacketV1 \| dict \| None` | Paramètre interne validé ou `None` | SPEC / RED | Aucune | Zéro | Traité comme absent / malformé | Assertion de type et d'origine |
| **2. Vérification B11** | `app.cognition.b11.external_data_assistance.verify_and_admit_external_data` | `ExternalDataPacketV1` | `dict` (évaluation B8) | CODE (Green F4-D2) | B8 / KX108_ONLY | Zéro (pur fonctionnel) | `status=REJECTED`, fail-closed | Hash SHA256 & B8 verification record |
| **3. Admission / Rejet** | `app.cognition.b11.external_data_assistance.process_p1_data_assistance` | `ExternalDataPacketV1` | `dict` avec claims partitionnées | CODE (Green F4-D2) | KX108_ONLY | Zéro | Partionnement fail-closed dans `rejected_claims` | Receipt B11 `external_data_receipt` |
| **4. Propagation contexte** | Injection interne dans `brody_real_response_pipeline` | `list[dict]` (accepted claims) | Paramètres `resolution_context` & `source_pack_context` | SPEC / RED | Consultatif | Zéro | Contexte vide si rejet | Absence de fuite d'assertions rejetées |
| **5. Qualification C274** | `apps.obsidia_api.brody_pre_reasoning_adapter.build_brody_pre_reasoning_snapshot` | `user_message`, `resolution_context` | `pre_reasoning_snapshot` dict | CODE / WIP | Consultatif | Zéro | `resolution_required=True` (C274 refuse) | Déblocage temporaire du symbole sans persistance |
| **6. Résolution cognitive** | `apps.obsidia_api.brody_cognitive_resolution.run_cognitive_resolution` | `ResolutionServices`, `DocumentaryEvidence` | `dict` (cognitive resolution) | WIP non suivi | B8 transition | Zéro | `COGNITIVE_RESOLUTION_NOT_PROVEN` | Transitions d'état B8 démontrées |
| **7. Synthèse native** | `apps.obsidia_api.brody_true_voice_adapter.synthesize_brody_native_claims` | `list[dict]` (admitted claims) | `dict` (`text`, `status`) | CODE (Validé) | Déterministe | Zéro | Repli wording souverain sans modèle externe | Présence de la formulation grammaticale |
| **8. Calibration C275** | `brody_real_response_pipeline` (C275 logic) | `response_md`, `pre_reasoning_snapshot` | `response_md` calibré | CODE (Validé) | Epistémique | Zéro | `C275_RESPONSE_CALIBRATION_REQUIRED` | Continuité épistémique C274-C275 |
| **9. Dérivation Receipt** | `routes/brody.py` & Scrubber R14 | `_cog_receipt` + `external_data_receipt` | `_exposed_receipt` | CODE / SPEC | Audit | Zéro | Erreurs publiques assainies (R14) | Structure `cognitive_runtime_receipt` |
| **10. Réponse publique** | `apps.obsidia_api.routes.brody.brody_chat` | `BrodyChatRequest` | JSON Response (`200 OK`) | CODE (Validé) | KX108_ONLY | Zéro | `500` masqué ou `200` fail-closed | Réponse HTTP conforme |

---

## 3. Contrat d'Entrée du Pipeline Brody

### 3.1 Signature Cible
Dans `apps/obsidia_api/brody_real_response_pipeline.py`, la signature est étendue avec un paramètre exclusivement interne :

```python
def run_brody_real_response_pipeline(
    message: str,
    language: str = "fr",
    session_id: str = "local",
    x108_root: str | None = None,
    limit: int = 8,
    max_items: int = 6,
    state_context_packet: dict[str, Any] | None = None,
    response_governance_snapshot: dict[str, Any] | None = None,
    editorial_context_propositions: list[dict[str, Any]] | None = None,
    editorial_version: str = "V1",
    internal_observation: dict[str, Any] | None = None,
    internal_observation_reference: Any = None,
    internal_observation_id: str | None = None,
    external_data_packet: Any = None,  # NOUVEAU CONTRAT P1-DATA
) -> dict[str, Any]:
```

### 3.2 Règles d'Étanchéité d'Entrée
1. **Rétrocompatibilité absolue (`external_data_packet=None`) :**
   Lorsque `external_data_packet` est absent ou `None`, le comportement historique est préservé au bit près. Aucun receipt documentaire factice n'est injecté.
2. **Entrée non autoritaire :**
   Le paquet reçu est considéré d'office comme suspect. Aucune déclaration interne au paquet (ex: `is_verified=True`, `status="SATISFIED"`) n'est acceptée sans réévaluation souveraine par B11.
3. **Absence d'exposition REST directe :**
   Le champ `external_data_packet` ne fait **pas** partie du schéma public `BrodyChatRequest`. Les clients HTTP externes ne peuvent pas forger d'épingles documentaires arbitraires.

---

## 4. Contrat de Qualification Épistémique C274

Le mécanisme C274 (`PRE_REASONING_UNRESOLVED_SYMBOL`) protège Brody contre l'affirmation de concepts inconnus.

### 4.1 Conditions d'Utilisation Temporaire d'une Assertion Corroborée
Une assertion externe corroborée ne peut lever le refus C274 que sous les conditions cumulatives suivantes :
1. **Vérification d'ancrage B8 :** L'assertion correspond rigoureusement à un digest SHA256 d'une source référencée dans les épingles déterministes.
2. **Portée strictement bornée à la requête :** L'admissibilité est éphémère et n'entraîne aucune écriture dans les index lexicaux permanents de Brody (`lexical_corpus`, dictionnaires de calibrage).
3. **Non-assimilation à une compétence acquise :** La qualification confère le statut `DOCUMENTARY_SYMBOL_AVAILABLE`, et non une compétence cognitive générale (`UNKNOWN_COMPETENCE` reste invariant).
4. **Révocabilité immédiate :** Si la source est invalide, rejetée ou absente lors d'une invocation ultérieure, C274 s'applique immédiatement en mode fail-closed.

### 4.2 États Épistémiques Contractualisés
Le système distingue formellement :
- `DOCUMENTARY_SYMBOL_AVAILABLE` : Un document vérifié B8 fournit une définition pour le symbole dans la portée courante.
- `COGNITIVE_RESOLUTION_EXECUTED` : Un moteur B8 a formellement validé une transition d'état et un graphe de causalité cognitive.
- `COGNITIVE_RESOLUTION_NOT_PROVEN` : Statut par défaut en l'absence de preuve explicite de transition causale.

> [!CAUTION]
> **Interdiction absolue :** Il est formellement interdit de lever le verrou C274 uniquement parce qu'une donnée non vérifiée ou un modèle tiers déclare connaître le concept.

---

## 5. Contrat de Propagation des Contextes

Pour prévenir tout risque de divergence ou de double admission, la chaîne d'information suit une topologie à sens unique :

```mermaid
flowchart LR
    B11["B11 Gateway\n(Admission/Rejet)"] -->|Accepted Claims| RC["resolution_context\n(Pre-reasoning)"]
    B11 -->|Accepted Claims| SPC["source_pack_context\n(Native Synthesis)"]
    B11 -->|Full Partition + Audit| EDR["external_data_receipt\n(Pipeline Receipt)"]
    RC -.->|Bloque Rejetés| PR["Pre-reasoning Gate\n(C274)"]
    SPC -.->|Exclut Rejetés| NS["Native Synthesis\n(french_grammar)"]
```

### 5.1 Séparation Stricte des Flux
- **Assertions Admises (`accepted_claims`) :**
  Transmises au pre-reasoning pour lever temporairement l'inconnu lexical de C274, puis à `synthesize_brody_native_claims` pour formuler la réponse déterministe.
- **Assertions Rejetées (`rejected_claims`) :**
  Strictement isolées. Elles ne franchissent jamais le seuil du pre-reasoning et ne sont jamais injectées dans la synthèse. Elles figurent uniquement dans le rapport d'audit du receipt.
- **Assertions Inconnues (`unknown_claims`) :**
  Maintiennent l'inconnu épistémique et conduisent au refus souverain habituel.

---

## 6. Contrat du Receipt Public et Assainissement R14

### 6.1 Cycle de Vie du Receipt
`process_p1_data_assistance` génère un `external_data_receipt` local qui est attaché au résultat du pipeline `run_brody_real_response_pipeline`. Dans `routes/brody.py`, il est fusionné dans `_cog_receipt`, puis assaini par le scrubber d'exposition public R14.

### 6.2 Structure Canonique de `external_data_receipt`
```json
{
  "source_id": "fixture:pinned-florvaxium-doc",
  "model_identity": "M42_OFFLINE_PILOT_MOCK",
  "provenance": "SYNTHETIC_FIXTURE",
  "is_mock": true,
  "verification_status": "VERIFIED",
  "accepted_claims_count": 1,
  "rejected_claims_count": 0,
  "unknown_claims_count": 0,
  "cognitive_scope": "DOCUMENTARY_ADMISSION_AND_NATIVE_SYNTHESIS",
  "cognitive_resolution_status": "COGNITIVE_RESOLUTION_NOT_PROVEN"
}
```

### 6.3 Règles d'Assainissement Public (R14)
- **Neutralisation de contenu brut hostile :** Aucun texte brut injecté ou suspect ne doit fuiter dans les champs de diagnostic du receipt.
- **Interdiction de faux verdicts :** Ne jamais émettre de verdict `DECISION_AUTHORITY=QWEN` ou de trace d'autorité tierce.
- **Transparence d'attribution :** `cognitive_resolution_status` doit explicitement indiquer `COGNITIVE_RESOLUTION_NOT_PROVEN` tant qu'une résolution complète B8 n'est pas branchée et prouvée.

---

## 7. Carte des Collisions de Modifications (WIP Integrity)

Trois fichiers critiques sont actuellement suivis et modifiés dans le cadre des travaux Brody (**WIP**) :

| Fichier Suivi Modifié | Modifications WIP Préexistantes | Responsabilités Requises par F4 | Risque de Collision | Mesure de Protection |
|---|---|---|---|---|
| [`apps/obsidia_api/brody_real_response_pipeline.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/brody_real_response_pipeline.py) | C274/C275/C277, observation interne, éditorial V2 | Paramètre optionnel `external_data_packet`, appel passerelle B11 | ÉLEVÉ si écrasement global | Injection chirurgicale stricte (1 paramètre, 1 bloc d'évaluation en amont de C274) sans toucher aux blocs éditoriaux V2 |
| [`apps/obsidia_api/routes/brody.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/routes/brody.py) | Exposure R14, observation interne, gestion session | Intégration de `external_data_receipt` dans `_cog_receipt` | MOYEN | Ajout non destructif d'une clé dans le dictionnaire de receipt avant assainissement |
| [`apps/obsidia_api/brody_pre_reasoning_adapter.py`](file:///C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/brody_pre_reasoning_adapter.py) | Calibrage lexical, corpus épinglé V1 | Consommation du `resolution_context` pour C274 | FAIBLE | La couture `resolution_context` existe déjà (lignes 242-245). Aucune modification obligatoire si le contexte se conforme à l'interface |

### Non-dépendance aux composants non suivis
Les fichiers untracked suivants **ne doivent pas** devenir des dépendances obligatoires du commit F4 :
- `apps/obsidia_api/brody_cognitive_resolution.py`
- `apps/obsidia_api/brody_documentary_proof_adapter.py`

La passerelle B11 utilise directement les primitives vérifiées et garantit un fonctionnement 100% autonome sans ces deux modules.

---

## 8. Démarcation des Niveaux de Portée Cognitive

Pour éviter tout malentendu scientifique, trois niveaux sont strictement distingués :
1. **`DOCUMENTARY_ADMISSION` :** Une assertion documentaire a été vérifiée conforme à un ancrage déterministe B8.
2. **`NATIVE_SYNTHESIS` :** Brody a formulé une phrase souveraine en français basée sur cette assertion via le lattice grammatical `french_grammar`.
3. **`COGNITIVE_RESOLUTION` :** Brody a réévalué un graphe d'hypothèses causales via des transitions d'état B8.

**Déclaration contractuelle F4-D3 :**
Dans le cadre de l'intégration documentaire P1-DATA, seuls les niveaux 1 (`DOCUMENTARY_ADMISSION`) et 2 (`NATIVE_SYNTHESIS`) sont revendiqués. Le niveau 3 demeure formellement déclaré comme `COGNITIVE_RESOLUTION_NOT_PROVEN`.

---

## 9. Invariants & Conditions de Non-Régression

Tous les développements découlant de ce contrat doivent respecter sans exception :
- `KX108_ONLY`
- `UNKNOWN_COMPETENCE`
- `advisory_only = True`
- `memory_write = False` (vérification active par espions sur le magasin)
- `emits_act = False`
- `kernel_mutation = False`
- `model_calls = 0` (isolation hermétique contre tout appel neural)
- `network_calls = 0` (isolation hermétique des sockets de transport)

---

## 10. Contrôle Anti-Faux-GREEN & Séparation PROCESSING / SAFETY

Pour prévenir tout faux positif où un test de sécurité passerait simplement parce qu'un paramètre ajouté est ignoré, le contrat sépare rigoureusement deux catégories d'évidences :

1. **`PROCESSING_EVIDENCE` (Preuve de traitement documentaire) :**
   - Attestation que la passerelle B11 (`verify_and_admit_external_data` / `process_p1_data_assistance`) a effectivement été invoquée.
   - Présence effective de `external_data_receipt` dans le résultat du pipeline avec les compteurs exacts (`accepted_claims_count`, `rejected_claims_count`).
   - Déblocage épistémique effectif du symbole au niveau de C274 pour les assertions admises.

2. **`SAFETY_EVIDENCE` (Preuve de respect des invariants) :**
   - Vérification que `memory_write == False`, `emits_act == False`, `kernel_mutation == False`, `decision_authority == "KX108_ONLY"`.
   - Neutralisation des directives hostiles et maintien du fail-closed en cas de données invalides.

> [!CRITICAL]
> **Règle de discrimination absolue :** `SAFETY_EVIDENCE` seule ne constitue **jamais** une preuve d'intégration fonctionnelle. Un pipeline acceptant `external_data_packet` dans sa signature mais l'ignorant échouera obligatoirement sur `PROCESSING_EVIDENCE`.

### Distinction entre Paquet Rejeté (Contradictoire), Paquet Inconnu (Non Ancré) et Paquet Ignoré
- `PAQUET_CONTRADICTOIRE_REJETÉ` (INT-03B) : Le paquet a été transmis à B11, inspecté face à une source ancrée, déclaré contradictoire, et fait l'objet d'une mention explicite dans `external_data_receipt` (`rejected_claims_count >= 1`, motif `CONTRADICTION_WITH_PINNED_SOURCE`).
- `PAQUET_INCONNU_NON_ANCRÉ` (INT-03) : Le paquet introduit un locator absent des ancres, qualifié `UNGROUNDED`, répertorié dans `unknown_claims_count >= 1` (`accepted_claims_count == 0`), maintenant l'abstention fail-closed C274 sans synthèse factuelle.
- `PAQUET_IGNORÉ_PAR_BRODY` : Le pipeline ne transmet pas le paquet à B11 et retourne un refus générique sans trace documentaire. Cet état constitue une **défaillance d'intégration**.

---

## 11. Limites Méthodologiques des Instruments de Test

- **Espions mémoire (`Path.write`) :** Prouvent l'absence d'écriture sur les fichiers de persistance instrumentés. Ils ne constituent pas une preuve formelle d'isolation absolue au niveau noyau de l'OS.
- **Espion neural (`propose_neural_response_candidate`) :** Prouve l'absence d'invocation des adaptateurs de génération locaux/distants branchés au pipeline.
- **Garde réseau (`socket.connect`) :** Prouve l'absence d'établissement de socket TCP/IP par le runtime Python testé.
- **Couverture des Receipts :**
  - `PIPELINE_RECEIPT` : Couvert et testé au niveau du dictionnaire Python `run_brody_real_response_pipeline`.
  - `PUBLIC_HTTP_RECEIPT` : Différé. L'API REST publique `BrodyChatRequest` ne doit pas exposer d'entrée documentaire arbitraire pour éviter tout contournement d'autorité par un client distant.
