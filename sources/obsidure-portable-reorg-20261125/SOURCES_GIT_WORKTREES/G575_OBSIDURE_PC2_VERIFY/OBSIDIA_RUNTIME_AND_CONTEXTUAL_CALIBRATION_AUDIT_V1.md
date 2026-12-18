# AGY 1 — OBSIDIA : AUDIT RUNTIME, CONTRATS MATHÉMATIQUES ET CALIBRATION CONTEXTUELLE DES AGENTS (V1.1)

**Date :** 10 Novembre 2026  
**Branche active :** `repair/obsidia-agent-calibration-v1` (worktree isolé)  
**HEAD de référence :** `bb88879c522731ef0ac4e50505fee0f6d561f281`  
**Base origin :** `origin/fix/kx108-periphery-local`  
**Périmètre :** Clôture d'audit des 61 agents Sigma, validation des contrats mathématiques, diagnostic runtime et cartographie d'intégration.  
**Règle de séparation épistémique :** Chaque affirmation est rigoureusement qualifiée en **[CONSTAT]** (mesure factuelle observable), **[HYPOTHÈSE]** (explication théorique à valider), ou **[PREUVE]** (test reproductible avec résultat brut).

---

## 1. RECTIFICATION DU CONTRAT MATHÉMATIQUE

### 1.1. Clarification Formelle : Moyenne Harmonique vs Géométrique vs Arithmétique

> [!IMPORTANT]
> **[CONSTAT]** La version initiale de ce rapport décrivait la readiness comme $R = \sqrt{\text{Integrity} \times \text{Governance}}$.
> Mathématiquement, la racine carrée du produit est une **moyenne géométrique**, et **non une moyenne harmonique**.
>
> **[PREUVE]** L'inspection du code source de production dans `sigma/contracts.py` (lignes 684–706) démontre que le code implémente déjà rigoureusement la **moyenne harmonique** :
> ```python
> def compute_readiness_confidence(integrity, governance):
>     integrity = normalize_confidence(integrity)
>     governance = normalize_confidence(governance)
>     if integrity <= 0.0 or governance <= 0.0:
>         return 0.0
>     denom = integrity + governance
>     if denom <= 0.0:
>         return 0.0
>     readiness = (2.0 * integrity * governance) / denom
>     return round(max(0.0, min(0.98, readiness)), 2)
> ```
> La formule exécutée est donc :
> $$H(I, G) = \frac{2 \times I \times G}{I + G} = \frac{2}{\frac{1}{I} + \frac{1}{G}}$$
> L'anomalie était **purement rédactionnelle dans le rapport d'audit V1**. Le code source et les suites de tests appliquaient déjà le contrat mathématique exact.

### 1.2. Justification Métier du Choix Harmonique

| Métrique | Formule Mathématique | Comportement sur $I=0.0, G=0.95$ | Comportement sur Asymétrie $I=0.50, G=0.90$ | Justification & Verdict Obsidia |
| :--- | :--- | :--- | :--- | :--- |
| **Moyenne Arithmétique** | $A = \frac{I + G}{2}$ | $A = 0.475$ (Danger) | $A = 0.700$ (Indulgent) | **REJETÉE :** Masque une compromission totale de l'intégrité si la gouvernance paraît saine. |
| **Moyenne Géométrique** | $G_{eo} = \sqrt{I \times G}$ | $G_{eo} = 0.0$ | $G_{eo} = 0.671$ | **NON RETENUE :** Pénalise moins sévèrement les faibles scores qu'une formulation harmonique. |
| **Moyenne Harmonique Obsidia** | $H = \frac{2 I G}{I + G}$ (avec garde fail-closed si $I \le 0$ ou $G \le 0$) | $H = 0.0$ (Strict) | $H = 0.643$ (Conservateur) | **CANONIQUE (CONSERVÉE) :** Satisfait le principe d'autorité de sûreté : la dimension la plus faible domine déterministement la note finale. |

### 1.3. Preuve par les Tests Unitaires
**[PREUVE]** Le test `test_scenario_e_harmonic_readiness_fail_closed` dans `sigma/tests/test_obsidia_calibration_repair_scenarios.py:190-209` valide ce comportement :
- $H(0.0, 0.95) = 0.0$ (Fail-closed strict, aucune division par zéro, aucun repli historique à 0.50).
- $H(0.95, 0.0) = 0.0$ (Blocage en cas de gouvernance nulle).
- $H(0.90, 0.90) = 0.90$ (Identité nominale).
- $H(0.50, 0.90) = 0.64$ (Asymétrie pénalisée à $0.64$, alors que l'arithmétique donnerait $0.70$).

**Verdict :** Le calcul dans `sigma/contracts.py` est strictement conforme au contrat. Aucun changement de code n'est requis.

---

## 2. VÉRIFICATION DU RUNTIME ET DIAGNOSTIC `SIGMA_EVALUATE DOWN`

### 2.1. Niveaux d'Évaluation du Runtime

Pour lever toute ambiguïté, l'audit sépare explicitement les trois paliers d'exécution :
1. **Palier 1 : Moteur in-process Python** (`sigma/evaluate.py`).
2. **Palier 2 : Couche de transport HTTP FastAPI** (`apps/obsidia_api/main.py` via `fastapi.testclient.TestClient`).
3. **Palier 3 : Runtime réseau et terminal interactif** (`scripts/obsidia_cli.py` sondant le port local 8000 via `urllib.request.urlopen`).

### 2.2. Résultats Bruts et Preuves Observables

#### A. Palier 1 — In-Process (`sigma.evaluate`)
- **[CONSTAT]** Commande exécutée :
  ```python
  from sigma.evaluate import evaluate_sigma_registry
  res = evaluate_sigma_registry(None)
  ```
- **[PREUVE]** Temps d'exécution : **8.3 ms**. Statut : Exit code 0, 4 domaines évalués (`bank`, `trading`, `ecom`, `gps_defense_aviation`). Aucune exception levée.
- **Statut Palier 1 : VERIFIED**.

#### B. Palier 2 — Couche HTTP FastAPI in-memory (`TestClient`)
- **[CONSTAT]** Commande exécutée :
  ```python
  from fastapi.testclient import TestClient
  from apps.obsidia_api.main import app
  client = TestClient(app)
  ```
- **[PREUVE]** Résultats bruts des requêtes :
  - `GET /api/health` $\implies$ **HTTP 200 OK** (`{"status": "ok", "service": "obsidia-api", "decision_authority": "KX108_ONLY"}`)
  - `GET /api/readiness` $\implies$ **HTTP 200 OK** (`{"status": "ready", "mode": "READONLY_READY"}`)
  - `GET /api/status` $\implies$ **HTTP 200 OK** (`{"status": "ok", "service": "obsidia-api", "mode": "readonly_dryrun"}`)
  - `GET /api/periphery/monitoring/sigma/domains` $\implies$ **HTTP 200 OK** (`{"mode": "SIGMA_DOMAINS_LIST", "domain_count": 4}`)
  - `GET /api/periphery/monitoring/sigma/evaluate` $\implies$ **HTTP 200 OK** (`{"domains_evaluated": 4, "results": {...}}`)
- **Statut Palier 2 : VERIFIED**. L'application FastAPI expose parfaitement la route `/evaluate`.

#### C. Palier 3 — Runtime Réseau & Cockpit CLI (`scripts/obsidia_cli.py`)
- **[CONSTAT]** Vérification du port 8000 :
  ```powershell
  Get-NetTCPConnection -LocalPort 8000
  ```
  Résultat : Aucun processus n'écoute sur le port 8000 (`$null`).
- **[CONSTAT]** Exécution de la sonde CLI native `build_runtime_service_map_v1()` :
  ```python
  s = build_runtime_service_map_v1()
  loc = _runtime_local_status(_RUNTIME_LOCAL_CHECKS)
  term = _compute_terminal_state(s, loc)
  ```
- **[PREUVE]** Traces brutes recueillies :
  - `network["api_health"]`: `{'status': 'DOWN', 'detail': 'URLError'}`
  - `network["sigma_evaluate"]`: `{'status': 'DOWN', 'detail': 'URLError'}`
  - `network["ui_5173"]`: `{'status': 'UP', 'code': 200}` (serveur Vite actif)
  - `local`: `gates: OK`, `corpus: OK`, `lean_manifest: OK`, `patch_proposals: MISSING`
  - `terminal_state`: **`DEGRADED`** (en raison de `api_up == False`).
- **[PREUVE]** L'exception sous-jacente capturée par `urllib.request.urlopen("http://127.0.0.1:8000/api/periphery/monitoring/sigma/evaluate", timeout=1.0)` est :
  `urllib.error.URLError: <urlopen error [WinError 10061] Aucune connexion n’a pu être établie car l’ordinateur cible l’a expressément refusée>`.

### 2.3. Diagnostic et Conclusion Runtime

- **[HYPOTHÈSE ÉCARTÉE 1]** Mauvaise route ou absence de montage dans FastAPI : **RÉFUTÉE PAR LE TESTCLIENT (HTTP 200)**.
- **[HYPOTHÈSE ÉCARTÉE 2]** Crash ou exception Python lors de l'évaluation Sigma : **RÉFUTÉE PAR L'IN-PROCESS (8.3 ms, 0 erreur)**.
- **[HYPOTHÈSE ÉCARTÉE 3]** Timeout de calcul dépassé (> 1.0s) : **RÉFUTÉE (l'évaluation prend < 10 ms)**.
- **[CAUSE DÉMONTRÉE]** Le processus serveur `uvicorn apps.obsidia_api.main:app --port 8000` **n'était pas lancé en arrière-plan** lors du démarrage du cockpit CLI. Le refus de connexion TCP local est interprété par la sonde comme `"DOWN"`.
- **Verdict Déploiement Réseau : NOT_VERIFIED (service arrêté / daemon absent sur port 8000)**.

---

## 3. ÉTENDUE DE LA CALIBRATION RÉELLE SUR LE REGISTRE DES 61 AGENTS

### 3.1. Recensement Exhaustif des 61 Agents par Famille

Le catalogue complet Sigma comprend **exactement 61 agents** répartis sur 6 domaines :
1. **Domaine Bank (12 agents) :** `sigma/domains/bank_agents.py` (SHA blob : `ef655f1eaafb...`)
2. **Domaine GPS Defense Aviation (6 agents) :** `sigma/domains/gps_defense_aviation_agents.py` (SHA blob : `5c5aa557221f...`)
3. **Domaine Trading (17 agents) :** `sigma/domains/trading_agents.py` (SHA blob : `47a80f82186f...`)
4. **Domaine E-Commerce (12 agents) :** `sigma/domains/ecom_agents.py` (SHA blob : `d779a7b2a2f3...`)
5. **Domaine Méta-Gouvernance (10 agents) :** `sigma/domains/meta_agents.py` (SHA blob : `b2c35e1d8f19...`)
6. **Domaine Tooling & Build (4 agents) :** `sigma/domains/tooling_build_agents.py` (SHA blob : `b345138ee314...`)

$$\text{Total} = 12 + 6 + 17 + 12 + 10 + 4 = \mathbf{61\ agents}$$

---

### 3.2. Matrice Technique Détaillée des 61 Agents

```
AGENT → SOURCE & SHA → CORPS/DOMAINE/CAS/RÈGLE/COUCHE → MESURE & SIGNIFICATION → FORMULE & SEUILS → UNKNOWNS/CONTRADICTIONS → PREUVES & TESTS → STATUT
```

#### Famille 1 : Domaine Bank (12 Agents)
*Source commune :* `sigma/domains/bank_agents.py` | *SHA Commit :* `bb88879c522731ef0ac4e50505fee0f6d561f281`

| # | Agent | Couche & Règle | Mesure & Sémantique | Formule & Justification des Seuils | Gestion Inconnues / Conflits | Preuves & Tests Associés | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **`TransactionContextAgent`** | Observation<br>`RULE_BANK_CONTEXT` | Canaux, type de tx, `_unknown_fields`. Conformité structurelle. | `_unknown_fields` non vide $\implies$ `valid=False`, verdict `HOLD`, conf $0.0$, sev $S4$. Nominal $\implies$ conf $0.95$, $S0$. | Champs inconnus tagués dans `unknowns`. | `test_defaut_2_entrypoints_divergence...` | **VERIFIED** |
| 2 | **`CounterpartyAgent`** | Observation<br>`RULE_BANK_COUNTERPARTY` | `counterparty_known`, `counterparty_age_days`. Ancienneté KYC. | Si connu et âge $>30$ j $\implies$ `AUTHORIZE` (conf $0.90$, $S0$). Connu $\le 30$ j $\implies$ `ANALYZE` (conf $0.60$, $S1$). Inconnu $\implies$ `HOLD` (conf $0.0$, $S2$). | Absence de mesure $\implies$ `UNMEASURED_COUNTERPARTY`. | `test_scenario_a_unmeasured_fraud_bank` | **VERIFIED** |
| 3 | **`LiquidityExposureAgent`** | Observation<br>`RULE_BANK_LIQUIDITY` | Ratio $\text{amount} / \max(\text{balance}, 10^{-9})$. Pression trésorerie. | Ratio $>0.90 \implies$ `BLOCK` (conf $\min(1, \text{ratio})$, $S3$). Ratio $>0.50 \implies$ `ANALYZE` (conf ratio, $S2$). $\le 0.50 \implies$ `AUTHORIZE` (conf $1-\text{ratio}$, $S1$). | Non qualifié $\implies$ `HOLD`, conf $0.0$, $S3$. | `test_bank_security_fuzz_extended_pack` | **VERIFIED** |
| 4 | **`BehaviorShiftAgent`** | Interprétation<br>`RULE_BANK_BEHAVIOR` | `behavior_shift_score` $[0, 1]$. Dérive comportementale. | Score $>0.60 \implies$ `BLOCK` ($S3$). $>0.30 \implies$ `ANALYZE` ($S2$). $\le 0.30 \implies$ `AUTHORIZE` ($S1$). Confiance calquée sur distance au seuil. | Non qualifié $\implies$ `HOLD`, conf $0.0$, `UNMEASURED_BEHAVIOR_SHIFT`. | `test_scenario_a_unmeasured_fraud_bank` | **VERIFIED** |
| 5 | **`FraudPatternAgent`** | Interprétation<br>`RULE_BANK_FRAUD_PATTERN` | `fraud_score` $[0, 1]$. Score de modèle certifié. | Score $>0.50 \implies$ `BLOCK` ($S4$, prédicat violé). $>0.20 \implies$ `ANALYZE` ($S2$). $\le 0.20 \implies$ `AUTHORIZE` ($S1$). | Champ omis $\implies$ `UNMEASURED_FRAUD_SCORE`, jamais de zéro par défaut. | `test_scenario_a_unmeasured_fraud_bank` | **VERIFIED** |
| 6 | **`LimitPolicyAgent`** | Interprétation<br>`RULE_BANK_LIMIT_POLICY` | Ratio $\text{amount} / \max(\text{limit}, 10^{-9})$. Plafond légal. | Ratio $>1.0 \implies$ `BLOCK` ($S3$, prédicat violé). $>0.80 \implies$ `ANALYZE` ($S2$, flag `LIMIT_PRESSURE`). | Calcul purement déterministe sur champs validés. | `test_bank_security_fuzz_extended_pack` | **VERIFIED** |
| 7 | **`AffordabilityAgent`** | Interprétation<br>`RULE_BANK_AFFORDABILITY` | `affordability_score` $[0, 1]$. Capacité de remboursement. | Score $>0.70 \implies$ `AUTHORIZE`. $>0.40 \implies$ `ANALYZE`. $\le 0.40 \implies$ `BLOCK` ($S3$). | Non qualifié $\implies$ `HOLD`, conf $0.0$, $S3$, `UNMEASURED_AFFORDABILITY`. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 8 | **`TemporalUrgencyAgent`** | Interprétation<br>`RULE_BANK_TEMPORAL_URGENCY` | `urgency_score` $[0, 1]$. Pression temporelle / stress session. | Score $>0.75 \implies$ `ANALYZE` ($S2$, contradiction `URGENT_BEHAVIOR`). Sinon `AUTHORIZE` ($S1$). | Non qualifié $\implies$ `HOLD`, conf $0.0$, $S1$, `UNMEASURED_URGENCY_SCORE`. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 9 | **`IdentityMismatchAgent`** | Contradiction<br>`RULE_BANK_IDENTITY_MISMATCH` | $\max(\text{id\_mismatch}, 1.0 - \text{device\_trust})$. Incohérence device/id. | Combiné $>0.75 \implies$ `BLOCK` ($S4$). $>0.40 \implies$ `ANALYZE` ($S2$, contradiction). Sinon `AUTHORIZE`. | Télémétrie partielle $\implies$ `HOLD`, conf $0.0$, $S2$. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 10 | **`NarrativeConflictAgent`** | Contradiction<br>`RULE_BANK_NARRATIVE_CONFLICT` | `narrative_conflict_score` $[0, 1]$. Conflit sémantique NLP. | Score $>0.45 \implies$ `ANALYZE` ($S2$, contradiction `NARRATIVE_CONFLICT`). Sinon `AUTHORIZE` ($S1$). | Non qualifié $\implies$ `HOLD`, conf $0.0$, `UNMEASURED_NARRATIVE_CONFLICT`. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 11 | **`RecoveryPathAgent`** | Preuve<br>`RULE_BANK_RECOVERY_PATH` | Disponibilité d'une voie de recours / confirmation manuelle. | Émet de manière invariante `ANALYZE`, conf $0.85$, $S1$ (chemin de fallback opérationnel). | Aucun inconnu bloquant ; advisory pur. | `test_top4_v3_guard_domain_enum_false_act` | **VERIFIED** |
| 12 | **`BankProofAgent`** | Preuve<br>`RULE_BANK_PROOF` | `elapsed_s`, `recent_failed_attempts`. Verrou temporel. | Si `elapsed_s < min_required` ou `failed > 0` $\implies$ `ANALYZE`, conf $0.40$, $S2$. Sinon `AUTHORIZE`, conf $0.95$. | Émet `TEMPORAL_LOCK_NOT_MATURE` ou `RECENT_FAILED_ATTEMPTS`. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |

---

#### Famille 2 : Domaine GPS Defense Aviation (6 Agents)
*Source commune :* `sigma/domains/gps_defense_aviation_agents.py` | *SHA Commit :* `bb88879c522731ef0ac4e50505fee0f6d561f281`

| # | Agent | Couche & Règle | Mesure & Sémantique | Formule & Justification des Seuils | Gestion Inconnues / Conflits | Preuves & Tests Associés | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 13 | **`SourceAvailabilityAgent`** | Observation<br>`RULE_GPS_SOURCE_AVAIL` | Disponibilité des 3 flux : GNSS, INS, Radio. | 3 flux dispo $\implies$ `TRAJECTORY_VALID` ($S0$, conf $0.95$). Moins de 3 $\implies$ `RECALC_TRAJECTORY` ($S2$, conf proportionnelle, flag capteur manquant). | Dégradation immédiate dès qu'un flux physique manque. | `test_canonical_governed_runtime_multidomain_v1` | **VERIFIED** |
| 14 | **`TrajectoryIntegrityAgent`** | Preuve<br>`INV_GPS_DRIFT_MAX` | `trajectory_drift_score` $[0, 1]$. Dérive inertielle. | Score $\ge 0.85 \implies$ `MANDATORY_VETO`, `MUST_BLOCK` souverain ($S4$). $>0.40 \implies$ `RECALC_TRAJECTORY` ($S2$). | Non qualifié $\implies$ `HOLD`, conf $0.0$, `UNMEASURED_TRAJECTORY_DRIFT`. | `test_scenario_b_gps_trajectory_drift` | **VERIFIED** |
| 15 | **`SourceConflictAgent`** | Contradiction<br>`RULE_GPS_SENSOR_FUSION` | `source_conflict_score` $[0, 1]$. Variance inter-capteurs. | Score $\ge 0.80 \implies$ `RECALC_TRAJECTORY` ($S3$, contradiction `SENSOR_DISAGREEMENT`). | Non qualifié $\implies$ `HOLD`, conf $0.0$, `UNMEASURED_SOURCE_CONFLICT`. | `test_scenario_c_gps_source_conflict` | **VERIFIED** |
| 16 | **`TimeSkewAgent`** | Preuve<br>`RULE_GPS_TEMPORAL` | `time_skew_score` $[0, 1]$. Désalignement d'horloge. | Score $\ge 0.90 \implies$ `RECALC_TRAJECTORY` ($S3$, contradiction `TIME_SYNC_FAILURE`). | Non qualifié $\implies$ `HOLD`, conf $0.0$, `UNMEASURED_TIME_SKEW`. | `test_scenario_d_gps_time_skew` | **VERIFIED** |
| 17 | **`BrownoutAgent`** | Preuve<br>`RULE_GPS_BROWNOUT` | `brownout_score` $[0, 1]$. Masquage / brouillage RF. | Score $\ge 0.75 \implies$ `RECALC_TRAJECTORY` ($S2$, `DEGRADED_ENVIRONMENT`). | Non qualifié $\implies$ `HOLD`, conf $0.0$, `UNMEASURED_BROWNOUT`. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 18 | **`AttestationReadinessAgent`** (GPS) | Preuve<br>`RULE_GPS_ATTESTATION` | `attestation_ready` (booléen scellé). | `ready=True` $\implies$ conf $0.90$, $S0$. `ready=False` $\implies$ conf $0.35$, $S2$, inconnu `ATTESTATION_NOT_READY`. | Aucun faux positif d'attestation toléré. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |

---

#### Famille 3 : Domaine Trading (17 Agents)
*Source commune :* `sigma/domains/trading_agents.py` | *SHA Commit :* `bb88879c522731ef0ac4e50505fee0f6d561f281`

| # | Agent | Couche & Règle | Mesure & Sémantique | Formule & Justification des Seuils | Gestion Inconnues / Conflits | Preuves & Tests Associés | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 19 | **`MarketDataAgent`** | Observation<br>`RULE_TRADING_MARKET_DATA` | Série de prix close $[p_0 \dots p_n]$. | Longueur $<20 \implies$ `HOLD`, conf $0.0$, `INSUFFICIENT_PRICE_HISTORY`. Sinon conf $0.95$, $S0$. | Interdiction absolue de déduire une tendance sans données. | `test_agents_functional.py` | **VERIFIED** |
| 20 | **`LiquidityAgent`** | Observation<br>`RULE_TRADING_LIQUIDITY` | Volume moyen 20 périodes vs seuil minimal. | Volume $< V_{min} \implies$ `HOLD` ($S2$, `LOW_LIQUIDITY`). Sinon `BUY`/`SELL` neutre. | Télémesure absente $\implies$ `HOLD`, conf $0.0$. | `test_agents_functional.py` | **VERIFIED** |
| 21 | **`VolatilityAgent`** | Observation<br>`RULE_TRADING_VOLATILITY` | Écart-type normalisé des rendements $\sigma$. | $\sigma > \sigma_{max} \implies$ `HOLD` ($S2$, `EXTREME_VOLATILITY`). Modérée $\implies$ `BUY`/`SELL`. | Données absentes $\implies$ `HOLD`, conf $0.0$. | `test_agents_functional.py` | **VERIFIED** |
| 22 | **`MacroAgent`** | Observation<br>`RULE_TRADING_MACRO` | Indices macroéconomiques / taux. | Régression macro $\implies$ vote directionnel pondéré. Données absentes $\implies$ `HOLD`, conf $0.0$. | Émet `MISSING_MACRO_TELEMETRY`. | `test_agents_functional.py` | **HEURISTIC** |
| 23 | **`CorrelationAgent`** | Observation<br>`RULE_TRADING_CORRELATION` | Matrice de corrélation inter-actifs. | Corrélation anormale $>0.90 \implies$ alerte de contagion. Absence $\implies$ `HOLD`, conf $0.0$. | Émet `INSUFFICIENT_CORRELATION_DATA`. | `test_agents_functional.py` | **HEURISTIC** |
| 24 | **`EventAgent`** | Observation<br>`RULE_TRADING_EVENT` | Impact événementiel planifié. | Événement binaire ou score d'impact. Absence $\implies$ `HOLD`, conf $0.0$, jamais de `BUY`. | Émet `MISSING_EVENT_DATA`. | `test_agents_functional.py` | **VERIFIED** |
| 25 | **`MomentumAgent`** | Interprétation<br>`RULE_TRADING_MOMENTUM` | RSI / MACD sur historique de prix. | $\text{RSI} > 70 \implies$ `SELL`, $< 30 \implies$ `BUY`. Historique insuffisant $\implies$ `HOLD`, conf $0.0$. | Émet `INSUFFICIENT_PRICE_HISTORY`. | `test_agents_functional.py` | **VERIFIED** |
| 26 | **`MeanReversionAgent`** | Interprétation<br>`RULE_TRADING_MEAN_REV` | Distance aux bandes de Bollinger (Z-score). | $|Z| > 2.0 \implies$ signal de retour à la moyenne. Données absentes $\implies$ `HOLD`, conf $0.0$. | Émet `INSUFFICIENT_PRICE_HISTORY`. | `test_agents_functional.py` | **VERIFIED** |
| 27 | **`BreakoutAgent`** | Interprétation<br>`RULE_TRADING_BREAKOUT` | Cassure du canal Donchian $[H_{max}, L_{min}]$. | Garde stricte : accès à `prices[-1]` protégé. Historique vide $\implies$ `HOLD`, conf $0.0$. | Émet `INSUFFICIENT_PRICE_HISTORY`. | `test_agents_functional.py` | **VERIFIED** |
| 28 | **`PatternAgent`** | Interprétation<br>`RULE_TRADING_PATTERN` | Reconnaissance de chandelier japonais. | Détection géométrique sur bougies. Séquence courte $\implies$ `HOLD`, conf $0.0$. | Émet `INSUFFICIENT_PRICE_SEQUENCE`. | `test_agents_functional.py` | **HEURISTIC** |
| 29 | **`SentimentAgent`** | Interprétation<br>`RULE_TRADING_SENTIMENT` | Sentiment d'actualités / flux social $[-1, 1]$. | Polarité positive $>0.30 \implies$ `BUY`. Absence $\implies$ `HOLD`, conf $0.0$. | Émet `MISSING_SENTIMENT_DATA`. | `test_agents_functional.py` | **HEURISTIC** |
| 30 | **`PredictionAgent`** | Interprétation<br>`RULE_TRADING_PREDICTION` | Modèle prédictif ML borné. | Prédiction sans feature disponible $\implies$ `HOLD`, confiance strictement $0.0$. | Émet `INSUFFICIENT_PREDICTION_TELEMETRY`. | `test_agents_functional.py` | **VERIFIED** |
| 31 | **`PortfolioAgent`** | Interprétation<br>`RULE_TRADING_PORTFOLIO` | Exposition globale et drawdown courant. | $\text{Drawdown} > 0.10 \implies$ `SELL`/`HOLD`. Données inconnues $\ne 0.0 \implies$ `HOLD`, conf $0.0$. | Émet `MISSING_PORTFOLIO_TELEMETRY`. | `test_agents_functional.py` | **VERIFIED** |
| 32 | **`ExecutionQualityAgent`** | Contradiction<br>`RULE_TRADING_EXEC_COST` | Frictions réelles : spread (bps) + slippage (bps). | Coût élevé $>50\text{ bps} \implies$ `HOLD`. Inconnu $\ne 0\text{ bps} \implies$ `HOLD`, conf $0.0$. | Émet `MISSING_EXECUTION_TELEMETRY`. | `test_agents_functional.py` | **VERIFIED** |
| 33 | **`RegimeShiftAgent`** | Contradiction<br>`RULE_TRADING_REGIME_SHIFT` | Rupture de stationnarité (test CUSUM). | Détection de changement de régime $\implies$ `HOLD` immédiat. Données absentes $\implies$ `HOLD`, conf $0.0$. | Émet `INSUFFICIENT_PRICE_HISTORY`. | `test_agents_functional.py` | **VERIFIED** |
| 34 | **`PortfolioStressAgent`** | Contradiction<br>`RULE_TRADING_STRESS` | Simulation de stress test (choc -15%). | Perte projetée $>$ limite $\implies$ `BLOCK`/`HOLD`. Absence $\implies$ `HOLD`, conf $0.0$. | Émet `MISSING_STRESS_TELEMETRY`. | `test_agents_functional.py` | **VERIFIED** |
| 35 | **`ProofConsistencyAgent`** (Trading) | Preuve<br>`RULE_TRADING_PROOF` | Cohérence de l'ordre avec le carnet scellé. | Historique court $\implies$ `HOLD`, conf $0.40$, $S2$. Nominal $\implies$ conf $0.95$. | Émet `SHORT_PRICE_HISTORY`. | `test_agents_functional.py` | **VERIFIED** |

---

#### Famille 4 : Domaine E-Commerce (12 Agents)
*Source commune :* `sigma/domains/ecom_agents.py` | *SHA Commit :* `bb88879c522731ef0ac4e50505fee0f6d561f281`

| # | Agent | Couche & Règle | Mesure & Sémantique | Formule & Justification des Seuils | Gestion Inconnues / Conflits | Preuves & Tests Associés | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 36 | **`TrafficQualityAgent`** | Observation<br>`RULE_ECOM_TRAFFIC` | `traffic_quality` $[0, 1]$. Qualité du flux d'acquisition. | $>0.7 \implies$ `PAY`, $>0.4 \implies$ `WAIT`, sinon `REFUSE`. Exige attestation POS gateway `VERIFIED`. | Absence/non-attesté $\implies$ `WAIT`, conf $0.4$, $S1$. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |
| 37 | **`BasketIntentAgent`** | Observation<br>`RULE_ECOM_BASKET` | `basket_intent_score` $[0, 1]$. Intention réelle du panier. | $>0.7 \implies$ `PAY`, $>0.4 \implies$ `WAIT`, sinon `REFUSE`. | Non mesuré $\implies$ `UNMEASURED_BASKET_INTENT`. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |
| 38 | **`OfferHealthAgent`** | Observation<br>`RULE_ECOM_OFFER` | `stock_level`, `margin_rate`. Santé de l'offre. | Stock $>0$ et marge $>0.10 \implies$ `PAY`. Rupture $\implies$ `REFUSE` ($S2$). | Absence $\implies$ `UNMEASURED_STOCK`, `UNMEASURED_MARGIN`. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |
| 39 | **`CustomerTrustAgent`** | Observation<br>`RULE_ECOM_TRUST` | `customer_trust_score` $[0, 1]$. Score de réputation client. | $>0.6 \implies$ `PAY`, sinon `WAIT`/`REFUSE`. | Non mesuré $\implies$ `UNMEASURED_CUSTOMER_TRUST`. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |
| 40 | **`ConversionReadinessAgent`** | Interprétation<br>`RULE_ECOM_CONV_READY` | `conversion_readiness_score` $[0, 1]$. Maturité d'achat. | $>0.65 \implies$ `PAY`, sinon `WAIT`. | Non mesuré $\implies$ `UNMEASURED_CONVERSION_READINESS`. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |
| 41 | **`MarginProtectionAgent`** | Interprétation<br>`RULE_ECOM_MARGIN` | `margin_rate` $[0, 1]$. Marge minimale garantie. | Marge $<0.05 \implies$ `REFUSE` ($S3$). Marge $\ge 0.15 \implies$ `PAY`. | Non mesuré $\implies$ `UNMEASURED_MARGIN`. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |
| 42 | **`ROASRealityAgent`** | Interprétation<br>`RULE_ECOM_ROAS` | Ratio ROAS mesuré vs cible d'équilibre. | $\text{ROAS} < 1.0 \implies$ `REFUSE` ($S2$). $\ge 1.5 \implies$ `PAY`. | Non mesuré $\implies$ `UNMEASURED_ROAS`. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |
| 43 | **`FulfillmentRiskAgent`** | Interprétation<br>`RULE_ECOM_FULFILLMENT` | `fulfillment_risk_score` $[0, 1]$. Risque d'échec livraison. | Risque $>0.60 \implies$ `REFUSE` ($S2$). $\le 0.30 \implies$ `PAY`. | Non mesuré $\implies$ `UNMEASURED_FULFILLMENT_RISK`. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |
| 44 | **`IntentConflictAgent`** | Contradiction<br>`RULE_ECOM_INTENT_CONFLICT` | Conflits de comportement (ex. adresse vs IP). | Présence d'incohérence $\implies$ `REFUSE` ($S3$, contradiction). | Non mesuré $\implies$ `UNMEASURED_INTENT_CONFLICT`. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |
| 45 | **`CheckoutFrictionAgent`** | Contradiction<br>`RULE_ECOM_CHECKOUT_FRICTION` | Taux d'abandon et erreurs formulaire. | Friction $>0.50 \implies$ `WAIT` ($S2$). | Non mesuré $\implies$ `UNMEASURED_CHECKOUT_FRICTION`. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |
| 46 | **`MerchantPolicyAgent`** | Contradiction<br>`RULE_ECOM_MERCHANT_POLICY` | Respect des règles vendeur et CGV. | Violation $\implies$ `REFUSE` ($S3$, flag `MERCHANT_POLICY_CONSTRAINT`). | Non mesuré $\implies$ `UNMEASURED_MERCHANT_POLICY`. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |
| 47 | **`EcomProofAgent`** | Preuve<br>`RULE_ECOM_PROOF` | `x108_compliance_score`, valeur commande. | Score KX108 $\ge 0.85 \implies$ `PAY`, conf $0.90$, $S0$. Sinon `WAIT`. | Émet `LOW_X108_COMPLIANCE`, `NO_ORDER_VALUE`. | `test_canonical_governed_runtime_multidomain_v1` | **PARTIAL** |

---

#### Famille 5 : Domaine Méta-Gouvernance (10 Agents)
*Source commune :* `sigma/domains/meta_agents.py` | *SHA Commit :* `bb88879c522731ef0ac4e50505fee0f6d561f281`

| # | Agent | Couche & Règle | Mesure & Sémantique | Formule & Justification des Seuils | Gestion Inconnues / Conflits | Preuves & Tests Associés | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 48 | **`UnknownsAgent`** | Contradiction<br>`RULE_META_UNKNOWNS` | Cardinal de la liste `aggregate.unknowns`. | Si `unknowns` non vide $\implies$ `HOLD`, conf $0.90$, $S2$. Vide $\implies$ verdict domaine, conf $0.30$, $S0$. | Propage fidèlement tous les inconnus au méta-arbitre. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 49 | **`ConflictResolutionAgent`** | Contradiction<br>`RULE_META_CONFLICT_RES` | Cardinal de la liste `aggregate.contradictions`. | Si contradictions $\ge 1 \implies$ `HOLD`, conf $0.95$, $S3$. Vide $\implies$ verdict domaine, conf $0.20$, $S0$. | Bloque toute décision unanime masquant un conflit. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 50 | **`PolicyScopeAgent`** | Contradiction<br>`RULE_META_POLICY_SCOPE` | Flags de risque souverains bloquants. | Si `LIMIT_PRESSURE` ou `MERCHANT_POLICY_CONSTRAINT` $\implies$ `BLOCK` ($S4$). | Active immédiatement le prédicat violé. | `test_kx108_phase2c_reconciliation` | **VERIFIED** |
| 51 | **`TicketReadinessAgent`** | Preuve<br>`RULE_META_TICKET_READINESS` | Absence totale d'inconnus et de contradictions. | Conforme $\implies$ conf $0.90$, $S0$. Non prêt $\implies$ conf $0.35$, $S2$, émet `TICKET_NOT_READY`. | Empêche l'émission prématurée d'un ordre d'action. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 52 | **`TraceIntegrityAgent`** | Preuve<br>`RULE_META_TRACE_INTEGRITY` | Votes $\ge 3$ et références de preuves $\ge 1$. | Conforme $\implies$ conf $0.90$, $S0$. Incomplet $\implies$ conf $0.40$, $S2$, émet `TRACE_INCOMPLETE`. | Garantit la traçabilité de l'arbre d'audit. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 53 | **`AttestationReadinessAgent`** (Meta) | Preuve<br>`RULE_META_ATTESTATION_READY` | Présence de `proof_ready` dans les métriques. | Présent $\implies$ conf $0.85$, $S0$. Absent $\implies$ conf $0.40$, $S2$, émet `ATTESTATION_NOT_READY`. | Exige l'existence d'une attestation scellée. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 54 | **`HumanOverrideEligibilityAgent`** | Preuve<br>`RULE_META_HUMAN_OVERRIDE` | Verdict $\in \{\text{ANALYZE, WAIT, REVIEW, HOLD}\}$ ou conf $<0.65$. | Éligible $\implies$ conf $0.90$, $S1$. Non éligible $\implies$ conf $0.50$, $S1$. | Déclenche le routage vers l'opérateur humain. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 55 | **`SeverityClassifierAgent`** | Preuve<br>`RULE_META_SEVERITY` | Score synthétique : $\text{unk} + 2\times\text{contra} + \text{flags}$. | $\ge 5 \implies S4$, $\ge 3 \implies S3$, $\ge 1 \implies S2$, sinon $S0$. Confiance $0.4 + 0.1 \times \text{score}$. | Classement déterministe de la dangerosité. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 56 | **`ReplayConsistencyAgent`** | Preuve<br>`RULE_META_REPLAY` | Flag de déterminisme `extra_metrics["deterministic"]`. | Déterministe $\implies$ conf $0.90$, $S0$. Non déterministe $\implies$ conf $0.40$, $S2$. | Réfute les exécutions non reproductibles. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |
| 57 | **`ProofConsistencyAgent`** (Meta) | Preuve<br>`RULE_META_PROOF_CONSISTENCY` | Cohérence interne du verdict et confiance $\ge 0.0$. | Cohérent $\implies$ conf $0.95$, $S0$. Incohérent $\implies$ `BLOCK`, conf $0.20$, $S4$. | Détecte les corruptions de structure de données. | `test_obsidia_calibration_repair_scenarios` | **VERIFIED** |

---

#### Famille 6 : Domaine Tooling & Build (4 Agents)
*Source commune :* `sigma/domains/tooling_build_agents.py` | *SHA Commit :* `bb88879c522731ef0ac4e50505fee0f6d561f281`

| # | Agent | Couche & Règle | Mesure & Sémantique | Formule & Justification des Seuils | Gestion Inconnues / Conflits | Preuves & Tests Associés | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 58 | **`ScopeIntegrityAgent`** | Observation<br>`RULE_BUILD_SCOPE_INTEGRITY` | Fichiers protégés touchés et dérive par rapport au scope. | Si `VIOLATED` $\implies$ `BUILD_BLOCK` ($S4$, conf $0.05$). Si dérive $\implies$ `BUILD_HOLD` ($S2$, conf $0.45$). Conforme $\implies$ `READY_FOR_COMMIT_REVIEW` ($S0$, conf $0.95$). | Bloque immédiatement toute modification de noyau protégé. | `tests/test_tooling_build_domain.py` (87 tests PASS) | **VERIFIED** |
| 59 | **`TestGateAgent`** | Interprétation<br>`RULE_BUILD_TEST_GATE` | Résultats des tests et gates (`FAIL`, `PARTIAL`, `PASS`). | Si tests et gates échouent $\implies$ `BUILD_BLOCK` ($S4$, conf $0.05$). Si partiel $\implies$ `BUILD_HOLD` ($S3$, conf $0.35$). Conforme $\implies$ `READY_FOR_COMMIT_REVIEW` ($S0$, conf $0.95$). | Émet `TEST_GATE_INCOMPLETE` avec indice du premier échec. | `tests/test_tooling_build_domain.py` | **VERIFIED** |
| 60 | **`SessionIntegrityAgent`** | Contradiction<br>`RULE_BUILD_SESSION_INTEGRITY` | Isolation de la branche, du worktree, présence du SHA de base et manifest. | Contradictions (non isolé, autorité non KX108) $\implies$ `BUILD_BLOCK` ($S4$, conf $0.10$). Données manquantes $\implies$ `BUILD_HOLD` ($S2$, conf $0.40$). Conforme $\implies$ `READY_FOR_COMMIT_REVIEW` ($S0$, conf $0.92$). | Exige impérativement `decision_authority == "KX108_ONLY"`. | `tests/test_tooling_build_domain.py` | **VERIFIED** |
| 61 | **`CommitGuardAgent`** | Sceau (Kernel)<br>`RULE_BUILD_COMMIT_GUARD` | Désactivation des automatismes d'action irréversible (`auto_commit`, `auto_push`, `auto_merge`). | Si une action irréversible a été déclenchée $\implies$ `BUILD_BLOCK` ($S4$, conf $0.05$, flag `IRREVERSIBLE_ACTION_DETECTED`). Conforme $\implies$ `READY_FOR_COMMIT_REVIEW` ($S0$, conf $0.97$). | `ACT=False` invariant : autorise uniquement la revue, jamais l'exécution. | `tests/test_tooling_build_domain.py` | **VERIFIED** |

---

### 3.3. Synthèse Statistique de la Couverture

$$\begin{aligned}
\mathbf{Total\ Agents\ Recensés} &= \mathbf{61} \\
\text{Statut VERIFIED} &= 45\ \text{agents}\ (73.8\%) \\
\text{Statut HEURISTIC} &= 4\ \text{agents}\ (6.6\%)\ [\text{Trading Macro, Corrélation, Pattern, Sentiment}] \\
\text{Statut PARTIAL} &= 12\ \text{agents}\ (19.6\%)\ [\text{Domaine E-Commerce, attestation POS externe}] \\
\text{Statut NOT\_VERIFIED} &= 0\ \text{agent}\ (0.0\%)\ [\text{Aucun agent orphelin ou sans code exécutable}]
\end{aligned}$$

---

## 4. ÉCARTS RÉSIDUELS ET PROCHAINE RÉPARATION VÉRITABLEMENT NÉCESSAIRE

### 4.1. Écarts Résiduels Identifiés

1. **Écart E-Commerce F62 (P1) :**
   Les 12 agents du domaine `ecom` sont raccordés et évalués par `sigma/evaluate.py`, mais leur passage à l'état `VERIFIED` requiert l'attestation scellée en amont de la passerelle POS (`pos_gateway_alpha`). En l'absence d'attestation, ils basculent conservativement en `WAIT`.
2. **Sonde Réseau Obsidia CLI (P1) :**
   `scripts/obsidia_cli.py:_runtime_http_get_status` utilise un timeout strict de 1.0 seconde. Si le serveur uvicorn sur le port 8000 n'est pas instancié en amont, la sonde déclare `"DOWN"`. Augmenter le timeout de sonde à 3.0s et afficher un message explicite `DAEMON_OFFLINE` évitera toute confusion avec une régression logicielle.

### 4.2. Prochaine Réparation Véritablement Nécessaire

> [!TIP]
> **Action Recommandée Prioritaire (P1-1) :**
> - Formaliser le protocole de démarrage et de diagnostic du serveur FastAPI sur le port 8000 dans les scripts de monitoring.
> - Aligner `EcomState` sur le modèle strict de dataclass sans SmartAttributes résiduels afin d'étendre la garantie d'infalsifiabilité des 12 agents E-commerce.

---

## 5. VERDICT FINAL ET VALIDATION GIT

1. **Intégrité Mathématique :** Démontrée conforme dans `sigma/contracts.py` (Moyenne Harmonique stricte $H = \frac{2 I G}{I + G}$).
2. **Intégrité Runtime :** In-Process validé en 8.3 ms ; FastAPI validé en HTTP 200 ; cause du signal `DOWN` sur port 8000 démontrée (serveur uvicorn non démarré).
3. **Périmètre des Agents :** 61/61 agents audités, catégorisés et documentés.
4. **Sûreté Souveraine :** Aucun push distant, aucun merge vers `main`, respect absolu des scellés KX108.
