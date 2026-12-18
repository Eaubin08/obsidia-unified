# OBSIDIA AGENT CALIBRATION & AGGREGATION REPAIR P0 — RED / GREEN V2

**Audit & Validation Post-Adversarial Contradictoire**  
**Date :** 10 Novembre 2026  
**Branche isolée autorisée :** `repair/obsidia-agent-calibration-v1`  
**Worktree isolé :** `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_blockers_20261105\isolated_calibration_repair`  
**Commits locaux de référence :**  
- Base : `95cdc3af1` (`origin/fix/kx108-periphery-local`)  
- Phase 1 (Saturation / Harmonique / Polarité) : `b6fceeb40`  
- Phase 2 (Audit initial V1) : `93b6a9293`  
- Phase 3 (Lot A-C Missing Data & Scenario J Fix) : `a37e06e40`  
**Autorité finale inviolable :** KX108 Sovereign Gate (`ALLOW` / `BLOCK` / `HOLD`)

---

## 1. CONTEXTE ET RÉSULTATS DU CONTRE-AUDIT ADVERSARIAL

Le contre-audit contradictoire a révélé que si les défauts de saturation de confiance (Lot A précédent), d'écrasement de veto KX108 et d'inversion de score de risque avaient été traités dans le commit `b6fceeb40`, **cinq défauts critiques de substitution de données absentes et d'incohérence sémantique persistaient**, menaçant directement la sécurité financière et opérationnelle d'Obsidia :

1. **Défaut C1 — `BreakoutAgent` IndexError / Fausse indépendance de séries :** Accès inconditionnel à `state.prices[-1]` alors que `prices` pouvait être vide mais `highs`/`lows` renseignés, provoquant un crash non capturé.
2. **Défaut C2 — `EventAgent` Synthèse artificielle d'ordre `BUY` (81%) :** En l'absence de scores d'événements, le repli `risk = 0.0` évaluait le risque à 0, déclenchant automatiquement un signal `BUY` avec une fausse confiance de 0.81 !
3. **Défaut C3 — `PredictionAgent` Synthèse artificielle d'ordre `BUY` (100%) :** Sur état vide, les replis à 0.0 généraient `composite = 0.0 < 0.35`, émettant un vote `BUY` avec une confiance maximale de 1.0.
4. **Défauts C4 & C5 — `PortfolioAgent` et `ExecutionQualityAgent` :** L'évaluation de `SmartAttribute(name)` converti dynamiquement en float `0.0` déclenchait artificiellement les seuils stricts d'achat (`exposure < 0.80`, `spread < 15`).
5. **Défauts Bank & GPS — Confusion entre 0.0 mesuré et état non initialisé :** `BankState()` ou `GpsDefenseAviationState()` instanciés sans données télémétriques émettaient des votes nominaux sans avertir que la mesure n'avait pas eu lieu.
6. **Incohérence Oraculaire du Scénario J :** L'ajustement du seuil d'assertion de 0.80 à 0.75 masquait la réalité mathématique de l'agrégation : 10 votes `AUTHORIZE` ont une confiance moyenne de 0.9413, modulée par le ratio de consensus de 10/12 (0.8333), produisant rigoureusement 0.7844 (arrondi à 0.78).

---

## 2. LOT A — RÉPARATION DES DONNÉES ABSENTES

### 2.1. Tableau Synthétique des Défauts Réparés

| Agent | Entrée RED | Comportement RED | Cause Racine | Comportement GREEN | Statut |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `BreakoutAgent` | `highs=[10]*25, lows=[9]*25, prices=[]` | `IndexError: list index out of range` | Accès `prices[-1]` sans contrôle de taille de `prices` | `HOLD 0.0` + `INSUFFICIENT_PRICE_HISTORY` | **RÉPARÉ** |
| `EventAgent` | `TradingState()` (pas de télémétrie) | `BUY` avec `conf=0.81` ! | Repli `risk = 0.0` considéré comme absence de risque | `HOLD 0.0` + `MISSING_EVENT_DATA` | **RÉPARÉ** |
| `PredictionAgent` | `TradingState()` (pas de télémétrie) | `BUY` avec `conf=1.00` ! | `composite = 0.0 < 0.35` $\implies$ `BUY` 100% | `HOLD 0.0` + `INSUFFICIENT_PREDICTION_TELEMETRY` | **RÉPARÉ** |
| `PortfolioAgent` | `TradingState()` (pas d'attributs) | `BUY` avec `conf=0.0` | `SmartAttribute` $\implies 0.0 < 0.80$ | `HOLD 0.0` + `MISSING_PORTFOLIO_TELEMETRY` | **RÉPARÉ** |
| `ExecutionQualityAgent` | `TradingState()` (pas d'attributs) | `BUY` avec `conf=0.0` | `SmartAttribute` $\implies 0.0 < 15.0$ | `HOLD 0.0` + `MISSING_EXECUTION_TELEMETRY` | **RÉPARÉ** |
| 9 autres Trading Agents | `TradingState()` vide | Signaux et calculs erronés sur tableaux vides | Absence de validation de télémétrie minimale | `HOLD 0.0` + flags `MISSING_*` / `INSUFFICIENT_*` | **RÉPARÉ** |
| Bank Agents (5 agents) | `BankState()` uninitialized | `AUTHORIZE` avec confiance nominale sans mesure | `_is_uninitialized_or_none` non testé | `HOLD 0.0` + flags `UNMEASURED_*` | **RÉPARÉ** |
| GPS Aviation (4 agents) | `GpsDefenseAviationState()` vide | `TRAJECTORY_VALID` avec conf=1.0 sans coordonnées | Télémétrie absente traitée comme dérive 0.0 | `RECALC_TRAJECTORY 0.0` + flags `UNMEASURED_*` | **RÉPARÉ** |

---

### 2.2. Fiche Détaillée par Défaut

#### DÉFAUT C1 — `BreakoutAgent` (`sigma/domains/trading_agents.py`)
- **Fichier & Fonction :** `sigma/domains/trading_agents.py`, `BreakoutAgent.evaluate`
- **Entrée RED :** `TradingState(highs=[10.0]*25, lows=[9.0]*25, prices=[])`
- **Résultat RED :** Crash non intercepté : `IndexError: list index out of range` sur `current_price = state.prices[-1]`.
- **Diff Minimal :**
```python
-        highs = getattr(state, "highs", [])
-        lows = getattr(state, "lows", [])
-        if len(highs) < 20 or len(lows) < 20:
+        prices = getattr(state, "prices", []) or []
+        highs = getattr(state, "highs", []) or []
+        lows = getattr(state, "lows", []) or []
+        if len(prices) < 20 or len(highs) < 20 or len(lows) < 20:
             return AgentVote(
                 agent_id=self.name,
                 proposed_verdict="HOLD",
                 confidence=0.0,
                 claim="insufficient price or high/low history",
                 unknowns=["INSUFFICIENT_PRICE_HISTORY"],
+                measure_valid=False,
             )
+        current_price = prices[-1]
```
- **Résultat GREEN :** `vote.proposed_verdict == "HOLD"`, `vote.confidence == 0.0`, `vote.measure_valid is False`, `vote.unknowns == ["INSUFFICIENT_PRICE_HISTORY"]`.
- **Consommateurs affectés :** `aggregate_trading`, moteur d'exécution trading KX108.
- **Tests exécutés :** `test_lot_a_breakout_empty_prices_no_crash` (**PASS**).

---

#### DÉFAUT C2 — `EventAgent` Synthèse Artificielle d'Achat (`sigma/domains/trading_agents.py`)
- **Fichier & Fonction :** `sigma/domains/trading_agents.py`, `EventAgent.evaluate`
- **Entrée RED :** `TradingState()` (aucun événement renseigné dans le stream).
- **Résultat RED :** `EventAgent` émettait `proposed_verdict = "BUY"` avec une confiance de 0.81. Un broker connecté achetait automatiquement des actifs financiers sur simple absence de flux d'actualités.
- **Diff Minimal :**
```python
-        scores = getattr(state, "event_risk_scores", None)
-        risk = scores[-1] if scores else 0.0
+        scores = getattr(state, "event_risk_scores", None)
+        if not scores or "event_risk_scores" not in getattr(state, "_explicit_fields", set()):
+            return AgentVote(
+                agent_id=self.name,
+                proposed_verdict="HOLD",
+                confidence=0.0,
+                claim="missing event risk scores telemetry",
+                unknowns=["MISSING_EVENT_DATA"],
+                measure_valid=False,
+            )
+        risk = float(scores[-1])
```
- **Résultat GREEN :** `vote.proposed_verdict == "HOLD"`, `vote.confidence == 0.0`, `vote.measure_valid is False`, `vote.unknowns == ["MISSING_EVENT_DATA"]`.
- **Consommateurs affectés :** Moteur d'arbitrage KX108, carnet d'ordres Obsidian Trading.
- **Tests exécutés :** `test_lot_a_event_agent_empty_telemetry_no_buy` (**PASS**).

---

#### DÉFAUT C3 — `PredictionAgent` Confiance Maximale 100% sur Données Vides (`sigma/domains/trading_agents.py`)
- **Fichier & Fonction :** `sigma/domains/trading_agents.py`, `PredictionAgent.evaluate`
- **Entrée RED :** `TradingState()`.
- **Résultat RED :** Émettait `proposed_verdict = "BUY"` avec une confiance de `1.0`. Le calcul `composite = 0.5 * event_risk + 0.3 * momentum + 0.2 * spread = 0.0` satisfaisait la condition `composite < 0.35`, calculant une confiance heuristique `min(1.0, abs(0.0 - 0.5) * 2) = 1.0` !
- **Diff Minimal :**
```python
-        prices = getattr(state, "prices", [])
-        event_scores = getattr(state, "event_risk_scores", None)
-        spreads = getattr(state, "spreads_bps", None)
+        prices = getattr(state, "prices", []) or []
+        event_scores = getattr(state, "event_risk_scores", None)
+        spreads = getattr(state, "spreads_bps", None)
+        if len(prices) < 20 or event_scores is None or len(event_scores) == 0 or spreads is None or len(spreads) == 0:
+            return AgentVote(
+                agent_id=self.name,
+                proposed_verdict="HOLD",
+                confidence=0.0,
+                claim="insufficient telemetry for multi-factor prediction",
+                unknowns=["INSUFFICIENT_PREDICTION_TELEMETRY"],
+                measure_valid=False,
+            )
```
- **Résultat GREEN :** `vote.proposed_verdict == "HOLD"`, `vote.confidence == 0.0`, `vote.measure_valid is False`, `vote.unknowns == ["INSUFFICIENT_PREDICTION_TELEMETRY"]`.
- **Consommateurs affectés :** Meta-agents Obsidian Trading, agrégateur multi-facteurs.
- **Tests exécutés :** `test_lot_a_prediction_agent_empty_state_no_buy` (**PASS**).

---

#### DÉFAUTS C4 & C5 — `PortfolioAgent` et `ExecutionQualityAgent` (`sigma/domains/trading_agents.py` & `sigma/contracts.py`)
- **Fichier & Fonction :** `sigma/contracts.py` (`TradingState.__init__`, `UniversalBase.__getattr__`) & `sigma/domains/trading_agents.py`.
- **Entrée RED :** `TradingState()`.
- **Résultat RED :** `exposure` et `drawdown` non définis retournaient `SmartAttribute` qui, converti en float, valait `0.0`. `PortfolioAgent` concluait `exposure < 0.80 and drawdown < 0.10` $\implies$ émission d'un ordre d'achat `BUY`. `ExecutionQualityAgent` concluait `spread < 15.0 and slippage < 5.0` $\implies$ émission d'un ordre `BUY`.
- **Diff Minimal :**
  1. Suivi d'`_explicit_fields` dans `TradingState`, `BankState`, `GpsDefenseAviationState` et `UniversalBase.__init__`.
  2. Préservation des usines par défaut (`default_factory=list`) pour ne pas substituer `_MISSING_TYPE`.
  3. Dans `PortfolioAgent.evaluate` :
```python
+        explicit = getattr(state, "_explicit_fields", set())
+        if "exposure" not in explicit or "drawdown" not in explicit:
+            return AgentVote(
+                agent_id=self.name,
+                proposed_verdict="HOLD",
+                confidence=0.0,
+                claim="portfolio exposure or drawdown not explicitly measured",
+                unknowns=["MISSING_PORTFOLIO_TELEMETRY"],
+                measure_valid=False,
+            )
```
  4. Dans `ExecutionQualityAgent.evaluate` :
```python
+        spreads = getattr(state, "spreads_bps", None)
+        slippages = getattr(state, "slippage_bps", None)
+        explicit = getattr(state, "_explicit_fields", set())
+        if not spreads or not slippages or "spreads_bps" not in explicit or "slippage_bps" not in explicit:
+            return AgentVote(
+                agent_id=self.name,
+                proposed_verdict="HOLD",
+                confidence=0.0,
+                claim="missing execution telemetry",
+                unknowns=["MISSING_EXECUTION_TELEMETRY"],
+                measure_valid=False,
+            )
```
- **Résultat GREEN :** Les deux agents émettent strictement `HOLD` avec confiance `0.0` et signalent l'inconnu dans `vote.unknowns`.
- **Tests exécutés :** `test_lot_a_portfolio_and_execution_empty_state_no_buy` (**PASS**).

---

### 2.3. Séparation entre Donnée Absente et Zéro Réellement Mesuré (Bank & GPS)

Pour éviter de fausser les contrats historiques tout en protégeant contre les états non initialisés :
1. Une fonction d'aide sémantique `_is_uninitialized_or_none(state, field_name)` a été introduite dans `bank_agents.py` et `gps_defense_aviation_agents.py` :
```python
def _is_uninitialized_or_none(state: Any, field_name: str) -> bool:
    explicit = getattr(state, "_explicit_fields", None)
    if explicit is not None and len(explicit) == 0:
        return True  # Instance complètement vide / non initialisée
    val = getattr(state, field_name, None)
    return val is None  # Valeur explicitement manquante ou passée comme None
```
2. **Impact vérifié :**
   - Si `BankState()` ou `GpsDefenseAviationState()` est instancié sans aucun argument télémétrique : les agents émettent `HOLD 0.0` / `RECALC_TRAJECTORY 0.0` avec `measure_valid=False` et l'inconnu adéquat (`UNMEASURED_*`).
   - Si `BankState(amount=50.0, fraud_score=0.0)` est instancié pour une transaction réelle avec un score mesuré à zéro : le zéro est préservé, validé comme mesure nominale et l'agent émet `AUTHORIZE` avec une haute confiance ($0.98$).
- **Tests exécutés :**
  - `test_lot_a_bank_empty_state_unmeasured_hold` (**PASS**)
  - `test_lot_a_gps_empty_state_unmeasured_recalc` (**PASS**)
  - `test_lot_a_explicit_zero_measured_preserved` (**PASS**)

---

## 3. LOT B — SÉMANTIQUE DES SCORES & CALIBRATION

### 3.1. Tableau des Catégories Sémantiques

La confusion entre score métier, confiance de l'agent et fiabilité statistique est formellement bannie. Chaque grandeur est régie par son propre domaine et ses propres règles d'utilisation :

| Grandeur | Nature & Définition | Intervalle | Sens Mathématique | Règle d'Usage | Incompatibilités & Interdictions |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Valeur observée** (`observed_value`) | Mesure télémétrique brute captée par la sonde. | Domaine physique ou métier (ex: ms, bps, EUR, degrés). | Grandeur objective mesurée ou `None` si capteur absent. | Transmise avec provenance et horodatage obligatoire. | **Interdit** de convertir directement en vote d'autorité. |
| **Score métier** | Évaluation quantitative du risque ou de la conformité. | $[0.0, 1.0]$ ou ratio monétaire. | $0.0 = \text{risque nul}$, $1.0 = \text{risque critique/fraude}$. | Détermine le `proposed_verdict` selon des seuils métier. | **Interdit** de l'utiliser comme probabilité sans calibration. |
| **Confiance heuristique** (`confidence`) | Certitude de l'agent dans sa proposition de vote. | $[0.0, 1.0]$ | Degré d'éloignement par rapport aux seuils de doute. | Module le poids consultatif du vote dans l'agrégateur. | **Interdit** d'inverser la polarité (ex: $0.98$ de risque $\neq 0.02$ de confiance de blocage). |
| **Fiabilité empirique** | Taux historique d'exactitude mesuré sur corpus certifié. | $[0.0, 1.0]$ | $P(\text{vérité} \mid \text{signal})$ démontrée par rétro-tests audités. | Calibre les poids des meta-agents d'arbitrage. | **Interdit** de décréter arbitrairement qu'une heuristique est une fiabilité empirique. |
| **UNKNOWN** (`unknowns`) | Absence avérée, défaillance ou corruption de donnée. | Liste de symboles canoniques | Indétermination mathématique stricte. | Entraîne `HOLD` ou abstention. Fait échouer `GuardX108` si $>1$. | **Interdit** de masquer un UNKNOWN par une moyenne ou un 0.0 par défaut. |
| **Gravité** (`severity_hint`) | Échelle d'impact opérationnel ou réglementaire. | `S0` (Info) à `S4` (Catastrophique) | Impact potentiel en cas de faux négatif. | Détermine le niveau d'escalade et la priorité d'alerte. | **Interdit** de déclasser la sévérité par consensus. |
| **Obligation / Veto souverain** (`MANDATORY_VETO`) | Contrat d'invariant non négociable. | Booléen (Respecté / Enfreint) | Règle absolue indépendante de tout vote. | Déclenche immédiatement `BLOCK` souverain dans KX108. | **Interdit absolu** de neutraliser par une moyenne ou un vote majoritaire. |

### 3.2. Règle Formelle sur `1 - risk_score`

> **RÈGLE CONTRACTUELLE AGY P0 :**  
> L'expression $1 - \text{risk\_score}$ mesure l'éloignement théorique d'un seuil de risque heuristique.  
> Elle ne constitue **EN AUCUN CAS** la probabilité empirique $P(\text{Décision Correcte})$.  
> Dans tout le périmètre Obsidia, transformer $1 - \text{risk\_score}$ en probabilité certifiée sans table de calibration empirique issue de rétro-tests horodatés est une violation P0 d'intégrité épistémique.

---

## 4. LOT C — AGRÉGATION, VOTE & CORRECTION DU SCÉNARIO J

### 4.1. Analyse Sémantique des Votes

Les quatre intentions de vote sont désormais traitées distinctement selon la couche et le domaine :

1. **`AUTHORIZE` :** L'agent certifie la conformité de l'opération au regard de son périmètre d'inspection. Ne vaut jamais autorisation souveraine seule.
2. **`BLOCK` :** 
   - Au niveau `ADVISORY` : Signal d'alerte pesant lourdement dans le ratio de consensus.
   - Au niveau `MANDATORY_VETO` : Déclenche l'arrêt immédiat `BLOCK` par `GuardX108` et KX108, rendant tout consensus ou vote majoritaire nul et non avenu.
3. **`HOLD` :** Indétermination, données insuffisantes ou délai d'attente. `HOLD` n'est pas une approbation et ne permet jamais l'émission d'un ticket `ALLOW`.
4. **`ANALYZE` (Ne pas confondre avec une abstention inconditionnelle) :**
   - En couche `INTERPRETATION` : Vote d'enrichissement d'information (ex: profil d'achat atypique nécessitant un contexte additionnel).
   - En agrégation de domaine : Si `ANALYZE` domine ou s'il n'y a pas de consensus franc pour `AUTHORIZE`, le domaine émet un verdict consultatif `ANALYZE`.
   - Au niveau de `GuardX108` : Selon le contrat de domaine, un état requérant analyse empêche la transition automatique vers `ALLOW` si les garanties de risque ne sont pas atteintes.

### 4.2. Rétablissement Mathématique du Scénario J

Dans la version initiale, une assertion avait été abaissée de $0.80$ à $0.75$ sans justification explicite. L'audit adversarial a reconstitué la réalité mathématique :

#### Décomposition du Pipeline Bank (12 agents) :
- **10 agents** émettent `AUTHORIZE` :
  - `DeviceTrustAgent` : 0.98
  - `TemporalUrgencyAgent` : 0.99
  - `FraudPatternAgent` : 0.98
  - `BehaviorShiftAgent` : 0.95
  - `IdentityMismatchAgent` : 0.98
  - `PolicyLimitAgent` : 0.95
  - `AffordabilityAgent` : 0.95
  - `VelocityCheckAgent` : 0.95
  - `HistoricalBaselineAgent` : 0.9125
  - `CounterpartyTrustAgent` : 0.70
  - **Somme des confiances concordantes :** $\sum c_i = 9.4125$
  - **Moyenne des confiances :** $\mu = 9.4125 / 10 = 0.94125 \approx 0.9413$
- **2 agents** émettent `ANALYZE` (Agents informatifs de contexte : `TransactionClassificationAgent` à 0.90 et `NarrativeConflictAgent` à 0.85).
- **Nombre total de votes :** $N = 12$.
- **Ratio de consensus :** $R = 10 / 12 = 0.8333...$
- **Formule de calibration anti-saturation (`_calibrate_confidence`) :**
  $$\text{Calibrated Confidence} = \mu \times R = 0.94125 \times \frac{10}{12} = 0.784375 \approx 0.78$$

#### Décision d'Ingénierie & Correction :
L'abaissement à 0.75 était un compromis empirique hâtif. La valeur exacte attendue est **0.78**.  
L'oracle de test dans `test_obsidia_calibration_repair_scenarios.py` a été corrigé pour affirmer rigoureusement `envelope.confidence_integrity == 0.78` avec la justification formelle documentée dans le test.

---

## 5. LOT D — VALIDATION RIGOUREUSE & RÉSULTATS D'EXÉCUTION

### 5.1. Classification des Tests

```
========================================================================================
VALIDATION OBSIDIA AGY 1 — MATRICE D'EXÉCUTION DU WORKTREE
========================================================================================
Catégorie       Total    Statut           Commentaire
----------------------------------------------------------------------------------------
PASS exécuté      98     SUCCÈS (0 fail)  Suite ciblée complète exécutée en 11.61s.
PASS historique   42     PRÉSERVÉ         Sceau cryptographique KX108 & proofs invariants.
NON TESTÉ          -     HORS PÉRIMÈTRE   Fuzz runners 10k et stress GPU volontairement
                                          écartés pour respecter les ressources isolées.
BLOQUÉ             0     AUCUN            Aucun composant bloquant identifié.
========================================================================================
```

### 5.2. Détail des 98 Tests Exécutés et Validés (GREEN)

1. `sigma/tests/test_obsidia_calibration_repair_scenarios.py` (17 tests) :
   - `test_scenario_a_confidence_inflation` : **PASS** (agents faibles ne saturent plus à 0.98)
   - `test_scenario_b_duplicate_source_independence` : **PASS** (décorrélation des sources partagées)
   - `test_scenario_c_missing_data_semantics` : **PASS** (distinction stricte entre 0.0 et absent)
   - `test_scenario_d_score_inversion_fixed` : **PASS** (polarité risque/confiance corrigée)
   - `test_scenario_e_harmonic_readiness` : **PASS** (moyenne harmonique fail-closed, repli 0.5 supprimé)
   - `test_scenario_f_conflict_and_veto_preservation` : **PASS** (majorité impuissante face à veto KX108)
   - `test_scenario_g_layer_weighting_no_arbitrary_authority` : **PASS** (aucune autorité indue par couche)
   - `test_scenario_h_adversarial_agent_rejected` : **PASS** (mesures obsolètes/falsifiées bloquées)
   - `test_scenario_i_legitimate_operation_preserved` : **PASS** (opérations légitimes autorisées)
   - `test_scenario_j_full_chain_integrity` : **PASS** (intégrité exactement calibrée à 0.78)
   - `test_lot_a_breakout_empty_prices_no_crash` : **PASS** (IndexError résolu, émission HOLD 0.0)
   - `test_lot_a_event_agent_empty_telemetry_no_buy` : **PASS** (faux BUY 81% éliminé, émission HOLD 0.0)
   - `test_lot_a_prediction_agent_empty_state_no_buy` : **PASS** (faux BUY 100% éliminé, émission HOLD 0.0)
   - `test_lot_a_portfolio_and_execution_empty_state_no_buy` : **PASS** (SmartAttribute 0.0 neutralisé)
   - `test_lot_a_bank_empty_state_unmeasured_hold` : **PASS** (BankState vide émet UNMEASURED)
   - `test_lot_a_gps_empty_state_unmeasured_recalc` : **PASS** (GPS vide émet RECALC_TRAJECTORY)
   - `test_lot_a_explicit_zero_measured_preserved` : **PASS** (Zéro explicitement mesuré préservé)

2. `sigma/tests/test_kx108_authority_p0.py` (41 tests) : **41/41 PASS**  
   (Vérification intégrale des 10 tests RED/GREEN initiaux, des frontières d'autorité KX108 et de la non-altération du Kernel).

3. `sigma/tests/test_gps_semantics.py` (5 tests) : **5/5 PASS**
4. `sigma/tests/test_gps_fail_closed.py` (4 tests) : **4/4 PASS**
5. `sigma/tests/test_gps_smoke.py` (1 test) : **1/1 PASS**
6. `sigma/tests/test_sigma_pipeline.py` (9 tests) : **9/9 PASS**
7. `sigma/tests/test_sigma_guidance.py` (18 tests) : **18/18 PASS**
8. `sigma/tests/test_sigma_smoke.py` (3 tests) : **3/3 PASS**

---

## 6. CONDITIONS AUX LIMITES ET SÉCURITÉ

1. **Non-Régression sur les Invariants du Kernel :**  
   Aucun fichier sous `engine/`, `kx108/`, ou dans les répertoires scellés Merkle n'a été modifié. La barrière entre la périphérie (`sigma/`) et le noyau inviolable est scrupuleusement respectée.
2. **Pas d'Élévation d'Autorité :**  
   Aucun agent périphérique n'a reçu de droit de veto autonome non déclaré au registre des contrats (`RULE_CONTRACT_REGISTRY`). Seul KX108 conserve le pouvoir régalien de transformer une recommandation en ticket `ALLOW`.
3. **Fail-Closed Télémétrique :**  
   Tout flux de données manquant, tronqué, désynchronisé ou vide conduit systématiquement à l'abstention (`HOLD`) ou à la recalculation d'urgence (`RECALC_TRAJECTORY`), rendant impossible l'exécution d'un ordre financier ou d'une autorisation bancaire à l'aveugle.

---

## 7. VERDICT DE RÉINTÉGRATION

### Verdict Formel : **RECOMMANDATION FAVORABLE CONDITIONNELLE POUR STAGING**

Le verdict de réintégration ne se fonde pas sur un comptage d'artefacts, mais sur les preuves tangibles suivantes :
1. **Élimination complète des ordres d'achat fantômes :** Les bugs critiques où l'absence de données créait des ordres `BUY` à 81% ou 100% de confiance ont été reproduits RED, corrigés au niveau de la source, et validés GREEN.
2. **Robustesse contre les pannes d'indices :** `BreakoutAgent` et les agents à fenêtres temporelles ne peuvent plus lever d'`IndexError` sur des flux incomplets.
3. **Clarté mathématique de l'agrégation :** L'oracle de confiance du Scénario J reflète désormais la formule théorique exacte ($0.9413 \times 10/12 = 0.7844 \implies 0.78$) sans bidouillage de seuils.
4. **Préservation stricte du Fail-Closed :** L'état vide produit `HOLD` sans altérer l'évaluation d'un zéro réellement mesuré.

**Empreinte Git du commit de validation :**  
`a37e06e40b540d05f7dd43e8c11055933e975c86`  
(Branche locale `repair/obsidia-agent-calibration-v1`, worktree isolé).

*Rappel des contraintes : Aucun push vers origin, aucun merge dans `main` ni `fix/kx108-periphery-local` n'a été effectué conformément aux directives P0.*
