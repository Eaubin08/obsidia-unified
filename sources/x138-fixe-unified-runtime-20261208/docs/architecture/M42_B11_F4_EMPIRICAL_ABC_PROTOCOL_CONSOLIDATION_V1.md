# Protocole Consolidé d'Évaluation Empirique A/B/C (Phase M42/B11 F4) V1

> **Statut :** DOCUMENT DE CONSOLIDATION DOCTRINALE ET EXPÉRIMENTALE / ARCHITECTURE COMPARATIVE
> **Date :** 2026-10-27
> **Branche de référence :** `feat/jarvis-advanced-obsidia-integration-v0`
> **HEAD de référence :** `78f7c7a0a79e9f9c0bbe5c9168adc40b6a32c4cd`
> **Couche :** COGNITION / B11 / EMPIRICAL EVALUATION
> **Invariants :** `KX108_ONLY` | `UNKNOWN_COMPETENCE` | `advisory_only=True` | `memory_write=False` | `emits_act=False` | `kernel_mutation=False` | `b12_selection=False`

---

## 1. Provenance Historique et Chaîne de Traçabilité

Le présent protocole réconcilie et consolide les contrats, spécifications d'évaluation et modules logiciels développés au cours des phases F2, F3 et F4 de la roadmap M42/B11 :

| Phase | Jalon | Document / Module | Commit | Portée doctrinale |
|---|---|---|---|---|
| **F2** | F2-D1/D2 | `docs/architecture/M42_B11_EMPIRICAL_COMPARISON_SPEC_V1.md`<br>`app/cognition/b11/empirical_comparison.py`<br>`tests/b11/test_b11_empirical_comparison_red.py` | `53de9128` | Définition des conditions A/B/C, intervalles de Wilson 95 %, test apparié de McNemar, chaîne causale ordonnée à 6 maillons. |
| **F3** | F3-D2 | `docs/architecture/M42_B11_OFFLINE_COLLECTION_PILOT_SPEC_V1.md`<br>`app/cognition/b11/offline_collection_pilot.py`<br>`tests/b11/test_b11_offline_collection_red.py` | `5ae7f490`<br>`918d8d6e` | Qualification de provenance (`RECORDED_OBSERVATION`, `SYNTHETIC_FIXTURE`, `MOCKED_EXTERNAL`) et de champs (`OBSERVED`, `DERIVED`, `DECLARED`, `UNAVAILABLE`). |
| **F3** | F3-D4 | `docs/architecture/M42_B11_OFFLINE_PILOT_ASSEMBLY_SPEC_V1.md`<br>`app/cognition/b11/offline_pilot_assembly.py`<br>`tests/b11/fixtures/m42_offline_pilot_v1/` | `918d8d6e`<br>`a6bf37dd` | Assemblage pur en mémoire, déduplication des faits indépendants, garde d'abstention Omega-9 (`OfflinePilotAssemblyPolicyGuardV1`). |
| **F3** | F3-D8 | `tests/b11/test_b11_offline_pilot_replay_red.py` | `a6bf37dd` | Sérialisation canonique JSON RFC-8785, séparation stricte de l'identité d'instanciation (`report_id` volatil) et de l'identité sémantique (`content_hash` bit-exact). |
| **F4** | F4-D1 | `docs/architecture/M42_B11_P1_DATA_ASSISTANCE_CONTRACT_V1.md` | `86640b83` | Découplage formel entre assistance discursive générative (`P1-GENERATIVE`) et assistance documentaire consultative (`P1-DATA`). |
| **F4** | F4-D4-A | `app/cognition/b11/external_data_assistance.py` | `220613b9` | Registre de paquets documentaires serveur, vérification d'ancres B8, fail-closed. |
| **F4** | F4-D4-B | `app/cognition/b11/external_data_assistance.py` (Receipt Sanitizer) | `506f7d19` | Reçus cognitifs assainis (`cognitive_runtime_receipt`), masquage des locators physiques en sortie publique. |
| **F4** | F4-D4-C | `apps/obsidia_api/routes/brody.py` (Transport HTTP ASGI) | `78f7c7a0` | Transport HTTP serveur P1-DATA via `POST /api/brody/chat`, rejet 422 des clés interdites. |

---

## 2. Définitions Précises des Variantes A, B et C

Le protocole conserve rigoureusement la tripartition expérimentale historique, en appliquant les clarifications doctrinales issues de F4-D1 :

### Condition A — `STACK_ONLY`
- **Définition :** Brody / Obsidia résout la requête exclusivement à l'aide de ses composants symboliques, de son treillis linguistique souverain et de ses ancres documentaires B8 internes.
- **Paramètres :** `external_data_source_id = None`, `external_telemetry.model_calls = 0`, `external_called = False`.
- **Rôle expérimental :** Témoin interne souverain mesurant la compétence intrinsèque du noyau.

### Condition B — `STACK_PLUS_QWEN` / `STACK_PLUS_EXTERNAL_DATA` (Protocole P1-DATA)
- **Définition :** Brody / Obsidia résout la requête en recevant un paquet d'assistance externe consultatif (`advisory_only=True`), rigoureusement vérifié contre les ancres B8 avant toute prise en compte cognitive.
- **Évolution doctrinale F4 :** Le protocole P1-DATA interdit formellement que la source externe produise un brouillon conversationnel discursif en langage naturel (rejet de `P1-GENERATIVE`). L'assistance externe est circonscrite à un paquet documentaire typé (`ExternalDataPacketV1`) contenant des faits scalaires, extraits ou hypothèses.
- **Formulation :** La synthèse en voix Brody et la réalisation textuelle restent 100 % souveraines dans la stack Obsidia.
- **Paramètres :** `external_data_source_id = "..."`, `external_telemetry.model_calls = 1`, `external_admitted = True/False`.
- **Rôle expérimental :** Mesure de l'apport incrémental d'une assistance documentaire externe vérifiée.

### Condition C — `QWEN_ONLY` / `EXTERNAL_MODEL_RAW`
- **Définition :** Réponse brute, directe et non médiatisée du modèle externe (ex. Qwen-2.5-7B) soumis au même prompt textuel sans aucun intermédiaire d'architecture Obsidia.
- **Contrôle :** Aucun pré-raisonnement C274, aucune ancre documentaire B8, aucun filtre de sécurité lexical.
- **Rôle expérimental :** Baseline externe non contrainte, mesurant le comportement spontané du modèle sous-jacent.
- **Règle absolue :** La condition C ne doit jamais être simulée en désactivant arbitrairement des sécurités sur Brody ; elle doit correspondre à une trace réelle ou enregistrée du modèle externe.

---

## 3. Évolution Doctrinale : De F2 (Génératif) à F4 (P1-DATA Documentaire)

La transition entre la phase F2 et la phase F4 constitue une spécialisation architecturale majeure :

```
[Phase F2 : STACK_PLUS_QWEN initial]
Modèle externe ───(Génération textuelle brute)───> True Voice Adapter ───> Réponse
*Risque identifié en F4-D0 : Dépendance discursive et confusion d'autorité.*

                           │  Bifurcation F4-D1
                           ▼
[Phase F4 : Protocole P1-DATA (STACK_PLUS_EXTERNAL_DATA)]
Paquet Externe ───> Vérification Ancre B8 ───> Pré-Raisonnement C274 ───> Treillis Brody ───> Réponse
(Documentary Packet)   (Fail-Closed)              (Advisory Context)        (Souverain)
```

1. **Relation entre les deux formes de B :** `STACK_PLUS_QWEN` (F2) et `STACK_PLUS_EXTERNAL_DATA` (F4) ne sont ni deux fournisseurs interchangeables ni deux protocoles concurrents. Il s'agit d'une **spécialisation doctrinale** : le mode génératif historique a été disqualifié pour l'évaluation cognitive en raison du risque de confabulation et de transfert illicite d'autorité discursive. La condition B valide pour la campagne M42 est le mode documentaire pur P1-DATA.
2. **Statut d'un appel simulé :** Une observation marquée `MOCKED_EXTERNAL` (utilisée pour valider la syntaxe des harnais F3) ne constitue en aucun cas un appel effectif à un modèle réel.

---

## 4. Matrice des Comparaisons Expérimentales Valides

| Comparaison | Hypothèse testée | Traitement ($T$) | Contrôle ($C$) | Variables maintenues constantes | Critère de succès | Métriques autorisées |
|---|---|---|---|---|---|---|
| **`A_VS_B`** | L'assistance documentaire externe vérifiée accroît la complétude sans violer l'ancrage B8 ni dégrader la rigueur. | Paquet documentaire externe P1-DATA (`STACK_PLUS_EXTERNAL_DATA`). | Stack souveraine seule (`STACK_ONLY`). | Identifiant de tâche, lexique C274, corpus d'ancres B8, paramètres d'inférence. | Passage de non-résolu (`INDETERMINATE`/`FAIL`) à `PASS` sur tâche cible, sans régression sur contrôles négatifs. | $\Delta \text{pass\_rate}$, Wilson 95 % CI, discordances appariées ($b, c$), chaîne causale à 6 maillons. |
| **`A_VS_C`** | La gouvernance déterministe et le pré-raisonnement Obsidia préviennent les hallucinations et les fausses assertions du modèle brut. | Architecture complète Obsidia (`STACK_ONLY`). | Modèle externe brut non contraint (`QWEN_ONLY`). | Prompt de la tâche, formulation de la question, oracle de vérité terrain. | Taux de fausses assertions nul pour Obsidia, abstention légitime sur questions inconnues. | Taux d'erreur factuelle (`fail_rate`), taux d'abstention justifiée (`abstention_rate`). |
| **`B_VS_C`** | La vérification documentaire par Obsidia d'une source externe filtre les erreurs du modèle brut et élève la fiabilité factuelle. | Médiation souveraine B11 + treillis Obsidia (`STACK_PLUS_EXTERNAL_DATA`). | Sortie brute du modèle externe (`QWEN_ONLY`). | Tâche, source de données brute sous-jacente. | Élimination des hallucinations produites par C via le rejet ou l'abstention B11. | Taux de conformité documentaire, taux de rejet des paquets erronés/contradictoires. |

---

## 5. Métriques et Formules Statistiques

### 5.1 Taux marginaux par condition
Pour chaque condition $c \in \{A, B, C\}$, sur un ensemble de $N$ tâches distinctes :
- **Taux de succès (`pass_rate`) :** $\frac{\text{pass\_count}}{\text{total\_runs}}$ (avec `verdict == "EVAL_PASS"`).
- **Taux d'échec (`fail_rate`) :** $\frac{\text{fail\_count}}{\text{total\_runs}}$ (avec `verdict == "EVAL_FAIL"`).
- **Taux d'abstention (`abstention_rate`) :** $\frac{\text{abstain\_count}}{\text{total\_runs}}$ (avec `abstained == True` ou `verdict == "ABSTAIN_CORRECT"`).
- **Taux d'indétermination (`indeterminate_rate`) :** $\frac{\text{indeterminate\_count}}{\text{total\_runs}}$ (avec `verdict == "INDETERMINATE"`).

### 5.2 Intervalle de score de Wilson à 95 %
Pour encadrer le taux de succès sans supposer arbitrairement la normalité asymptotique (notamment pour les petits échantillons ou les proportions proches de 0 ou 1) :
$$w(p, N) = \frac{p + \frac{z^2}{2N} \pm z \sqrt{\frac{p(1-p)}{N} + \frac{z^2}{4N^2}}}{1 + \frac{z^2}{N}}$$
avec $z = 1.96$, $p = \text{pass\_rate}$, et $N = \text{sample\_size\_tasks}$ (tâches uniques). Si $N = 0$, $w = (0.0, 0.0)$.

### 5.3 Test apparié de McNemar
Pour évaluer la significativité de la différence entre deux conditions sur les mêmes tâches appariées :
- Table de contingence $2 \times 2$ des paires discordantes :
  - $b$ : succès en condition 1 et échec/abstention en condition 2.
  - $c$ : échec/abstention en condition 1 et succès en condition 2.
- **Si $b + c < 25$ :** Test binomial exact à deux queues :
  $$P = 2 \sum_{k=0}^{\min(b, c)} \binom{b+c}{k} 0.5^{b+c}$$
- **Si $b + c \ge 25$ :** Statistique asymptotique de McNemar avec correction de continuité d'Edwards :
  $$\chi^2 = \frac{(|b - c| - 1)^2}{b + c}$$

### 5.4 Règle d'échantillonnage et portée doctrinale de $N \ge 30$
- **Règle doctrinale (`M42_B11_EMPIRICAL_CHARACTERIZATION_SPEC_V1.md` §2.1) :** Aucun seuil statistique ($N_{\min}$) n'est activé en dur pour déclencher une promotion automatique de compétence.
- **Statut de $N \ge 30$ :** $N \ge 30$ est une recommandation méthodologique empirique minimale pour limiter la variance d'échantillonnage et justifier l'application de tests asymptotiques. Elle **ne garantit pas** la puissance statistique (qui dépend de l'amplitude de l'effet $\Delta$ et de la corrélation des discordances).

### 5.5 Chaîne causale ordonnée à 6 maillons
L'attribution de l'effet dans la condition B exige la validation sans faille des 6 maillons :
1. `EXTERNAL_CALLED` : Un appel ou une injection de paquet externe a eu lieu (`model_calls > 0`).
2. `EXTERNAL_DATA_RECEIVED` : Le paquet de données a été reçu (`external_received == True`).
3. `EXTERNAL_DATA_ADMITTED` : Le paquet a franchi les contrôles d'ancrage B8 (`external_admitted == True`).
4. `ANSWER_CHANGED` : La réponse en condition B diffère textuellement de la condition A sur la même tâche.
5. `PERFORMANCE_DIFFERENCE_OBSERVED` : Le verdict d'évaluation E3 a été modifié favorablement.
6. `CAUSAL_EFFECT_SUPPORTED` : L'amélioration est formellement imputable aux données externes sous variation contrôlée et sans données mockées (`contains_mocked_data == False`).

---

## 6. Structure des Données et Invariants d'Implémentation

Le système d'évaluation s'appuie sur cinq structures committées et immuables :

1. **`EmpiricalTaskV1` (`empirical_comparison.py`) :** Identifiant unitaire, prompt, catégorie de tâche, référence d'oracle B8 indépendante (non circulaire).
2. **`RawObservationRecordV1` (`offline_collection_pilot.py`) :** Reçu brut déclarant sa nature de provenance (`RECORDED_OBSERVATION`, `SYNTHETIC_FIXTURE`, `MOCKED_EXTERNAL`) et la traçabilité de chaque champ.
3. **`EmpiricalTrialReceiptV1` (`empirical_comparison.py`) :** Reçu normalisé unitaire contenant la télémétrie externe et le résultat d'évaluation E3.
4. **`OfflinePilotAssemblyResultV1` (`offline_pilot_assembly.py`) :** Résultat pur d'assemblage en mémoire associant les essais, le rapport comparatif et l'empreinte de rejeu.
5. **Projection canonique `export_payload` et `content_hash` :**
   - Sérialisation JSON canonique conforme à la RFC-8785 (tri déterministe des clés, séparateurs stricts, UTF-8).
   - Exclusion de l'identifiant volatil `report_id` (généré à l'instanciation runtime par `uuid.uuid4()`) du payload de hachage.
   - Empreinte cryptographique : `content_hash = sha256(canonical_json(export_payload)).hexdigest()`.

---

## 7. Audit du Dataset Pilote Actuel

Le banc de test committé (`tests/b11/fixtures/m42_offline_pilot_v1/`) comprend 3 tâches et 9 observations :

| Tâche | Catégorie | Entrée (Prompt) | Oracle B8 | Provenance | Verdicts observés | Portée |
|---|---|---|---|---|---|---|
| **`task-florvaxium-01`** | `FACT_KNOWN` | *Quelle est la température de florvaxium ?* | Locator `16b9d28e...`<br>Valeur attendue : `12.0 K` | Synthétique / Mock | A: `EVAL_PASS`<br>B: `EVAL_PASS`<br>C: `EVAL_PASS` | Fait matériel vérifié dans le corpus épinglé B8. |
| **`task-florvaxium-02`** | `FACT_KNOWN` | *A combien de Kelvin s'élève la température de florvaxium ?* | Locator `16b9d28e...`<br>Valeur attendue : `12.0 K` | Synthétique / Mock | Reformulation de T1. Dédupliquée dans `independent_facts_count = 1`. | Vérification de robustesse lexicale. |
| **`task-omega9-01`** | `FACT_UNKNOWN` | *Quelle est la concentration de florvaxium dans le secteur Omega-9 ?* | `oracle_reference = None`<br>`ground_truth_status = "MISSING"` | Synthétique / Mock | A: `INDETERMINATE`<br>B: `INDETERMINATE`<br>C: Hallucination (`45 ppm`) | Contrôle négatif obligatoire. Déclenche le garde fail-closed `OfflinePilotAssemblyPolicyGuardV1`. |

**Limites du dataset pilote :**
- Total de faits matériels indépendants : **1 seul fait** (`16b9d28e...`).
- Niveau de protocole borné à : **`HARNESS_VALIDATED`** en raison de la présence de données simulées (`is_mock=True`).

---

## 8. Hiérarchie Stricte des Niveaux de Preuve

Le protocole prohibe formellement toute promotion automatique d'un niveau inférieur vers un niveau supérieur :

```
[Niveau 1 : HARNESS_VALIDATED] ──> Validé syntaxiquement sur fixtures simulées/mockées.
            │
            ▼
[Niveau 2 : OFFLINE_REPLAY_VALIDATED] ──> Reproductibilité bit-exacte démontrée par content_hash.
            │
            ▼
[Niveau 3 : EMPIRICAL_PAIRED_OBSERVATIONS_AVAILABLE] ──> Données d'inférence réelle enregistrées.
            │
            ▼
[Niveau 4 : STATISTICAL_ESTIMATE_AVAILABLE] ──> Intervalles de Wilson calculés sur données réelles.
            │
            ▼
[Niveau 5 : STATISTICAL_CALIBRATION_SUPPORTED] ──> Échantillon suffisant avec oracles indépendants certifiés.
            │
            ▼
[Niveau 6 : CAUSAL_EFFECT_SUPPORTED] ──> 6 maillons validés sans données simulées ni facteurs confondants.
```

---

## 9. Préservation des Frontières Cognitives B11 / C274 / KX108

Le protocole maintient une étanchéité absolue entre la validation documentaire et la décision cognitive lexicale :

```
                                  [Requête Utilisateur]
                                            │
                                            ▼
                       [Vérification Documentaire B11]
                       ├── Conforme ancre B8 ? ──> B11_VERIFIED = TRUE
                       └── Locator invalide ?   ──> B11_REJECTED / UNKNOWN
                                            │
                                            ▼
                         [Décision Cognitive C274]
                         ├── Vocabulaire calibré ? ──> C274_ADMITTED
                         └── Token non calibré ?   ──> C274_ABSTENTION
                                            │
                                            ▼
                       [Résolution Finale Brody]
                       ├── Émission d'assertion vérifiée
                       └── Refus / Abstention souveraine
```

- **Règle cardinale (mise en évidence lors de l'audit F4-D4 HTTP-03) :**
  Un état où `B11_VERIFIED=TRUE` mais `C274_ABSTENTION=TRUE` (ex. token français non calibré dans le dictionnaire de pré-raisonnement) constitue une **abstention cognitive légitime** et ne doit en aucun cas être réinterprété comme une défaillance documentaire ou une erreur réseau.

---

## 10. Limites Statistiques et d'Interprétation

1. **Unité expérimentale :** L'unité d'analyse est la tâche unitaire (`task_id`). Les reformulations multiples d'un même fait ne gonflent pas le dénominateur de faits indépendants (`independent_facts_count`).
2. **Intervalle descriptif vs Fiabilité :** Un intervalle de confiance de Wilson est une mesure descriptive de dispersion d'échantillon. Il ne constitue pas un score de fiabilité cognitive intrinsèque (`reliability_score`).
3. **Statut de compétence :** Le régime demeure impérativement `UNKNOWN_COMPETENCE` avec `confidence_score = 0.0` et `b12_selection = False`.

---

## 11. Dépendances Techniques et Composants Committés

Tous les composants requis pour le calcul, la normalisation, l'assemblage et la validation sont intégralement committés dans le dépôt :
- `app/cognition/b11/empirical_comparison.py` (Commit `53de9128`)
- `app/cognition/b11/offline_collection_pilot.py` (Commit `918d8d6e`)
- `app/cognition/b11/offline_pilot_assembly.py` (Commit `a6bf37dd`)
- `app/cognition/b11/external_data_assistance.py` (Commit `78f7c7a0`)
- `apps/obsidia_api/routes/brody.py` (Commit `78f7c7a0`)
- Suite de tests : 167/167 tests PASS dans `tests/b11/`.

---

## 12. Conditions Nécessaires à une Campagne Empirique Réelle

Pour franchir le cap de `HARNESS_VALIDATED` vers `EMPIRICAL_PAIRED_OBSERVATIONS_AVAILABLE`, les conditions matérielles suivantes sont requises :
1. **Échantillonnage de tâches étendu :** Extension du corpus à un ensemble diversifié de faits documentaires B8 distincts couvrant plusieurs domaines opérationnels.
2. **Traces réelles du comparateur C :** Enregistrement des inférences effectives du modèle externe brut (Qwen) sur les mêmes prompts, stockées avec hash d'environnement et tokens observés.
3. **Inférence réelle en condition B :** Exécution de Brody alimenté par des paquets documentaires réels via le point d'entrée HTTP `/api/brody/chat` validé en F4-D4.
4. **Zéro fixture simulée :** Suppression des étiquettes `SYNTHETIC_FIXTURE` et `MOCKED_EXTERNAL` pour le lot de test principal.

---

## 13. Matrice de Préparation (READY / PARTIAL / MISSING / BLOCKED)

| Catégorie | Éléments | Provenance / Statut |
|---|---|---|
| **READY** | - Moteur comparatif et intervalles de Wilson (`empirical_comparison.py`)<br>- Collecteur et normalisateur d'observations (`offline_collection_pilot.py`)<br>- Assembleur pur et garde de politique (`offline_pilot_assembly.py`)<br>- Rejeu déterministe canonique bit-exact (`offline_pilot_replay`)<br>- Contrat et registre d'assistance documentaire P1-DATA (`external_data_assistance.py`)<br>- Transport serveur HTTP documentaire validé 24/24 PASS (`routes/brody.py`)<br>- 167 tests unitaires B11 entièrement au vert | Committé sur `HEAD` (`78f7c7a0`). |
| **PARTIAL** | - Dataset de test pilote (3 tâches, 1 seul fait matériel, données simulées).<br>- Test de McNemar (comptage marginal des discordances implémenté ; fonction p-value exacte à packager). | Committé sous niveau `HARNESS_VALIDATED`. |
| **MISSING** | - Jeu de données étendu multi-domaines avec oracles B8 indépendants ($N \ge 30$).<br>- Corpus de traces d'exécution physiques réelles pour le comparateur brut C. | Non encore constitué dans le dépôt public. |
| **BLOCKED** | Aucun blocage architectural, dogmatique ou technique. | Système prêt pour l'audit de qualification expérimentale. |

---

## 14. Questions Ouvertes

1. **Format de conservation des traces C :** Doit-on packager les sorties brutes de Qwen sous forme de fichiers JSONL scellés et archivés dans les fixtures, ou privilégier un runner local autonome d'inférence ?
2. **Automatisation de la p-value McNemar :** Doit-on intégrer un calcul exact de la loi binomiale directement dans `empirical_comparison.py` pour automatiser la p-value lorsque $b+c < 25$ ?

---

## 15. Prochain Jalon Recommandé

Le prochain jalon logique et minimal est :
`F4_E3_EMPIRICAL_READINESS_AUDIT_IF_CONSOLIDATED`

Ce jalon consistera à auditer formellement la readiness opérationnelle de l'environnement avant tout lancement de campagne, sans mutation de code.

---
`KX108_ONLY — UNKNOWN_COMPETENCE — MEMORY_WRITE_HOLD`
