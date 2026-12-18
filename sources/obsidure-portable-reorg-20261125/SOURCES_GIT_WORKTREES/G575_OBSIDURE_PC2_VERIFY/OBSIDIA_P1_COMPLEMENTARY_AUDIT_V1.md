# AGY 1 — OBSIDIA : RAPPORT COMPLÉMENTAIRE DE CLÔTURE DES TROIS ÉCARTS (V1)

**Date :** 10 Novembre 2026  
**Branche active :** `repair/obsidia-agent-calibration-v1` (worktree isolé)  
**Base commit :** `967d9376f`  
**Tests de régression :** **202 / 202 PASS (100%)**  
**Scellés & Kernel KX108 :** Strictement intacts. Aucun push, aucun merge.

---

## 1. VERDICT 1 — INCIDENT COCKPIT, RÈGLES DU TERMINAL ET PROCESSUS WINDOWS

### 1.1. Reproduction du Véritable Incident Cockpit
L'injection d'un état où le port 8000 répond sur `/domains` mais échoue sur `/evaluate` (`SIGMA_DOMAINS = UP`, `SIGMA_EVALUATE = DOWN`) a révélé un **défaut effectif dans l'algorithme de calcul d'état du terminal** [`scripts/obsidia_cli.py:_compute_terminal_state`](file:///C:/Users/User/.codex/visualizations/2026/10/16/01a14555-4da0-79f3-a5bc-76c3d8477dc6/p5_blockers_20261105/isolated_calibration_repair/scripts/obsidia_cli.py#L200-L220) :

#### Comportement avant correctif (Anomalie démontrée)
```python
sigma_up = any(network.get(k, {}).get("status") == "UP" for k in ("sigma_domains", "sigma_evaluate"))
if api_up and (sigma_up or gates_ok) and corpus_ok:
    return "READY"
```
- Puisque `sigma_domains == "UP"`, `sigma_up` valait `True`.
- De surcroît, la présence des fichiers locaux `scripts/gates` validait `gates_ok == True`.
- **Résultat erroné généré au cockpit :**
  ```text
  SIGMA_DOMAINS             : UP
  SIGMA_EVALUATE            : DOWN
  ...
  TERMINAL                  : READY  (organes critiques accessibles)
  ```
  Le terminal affichait `READY (organes critiques accessibles)` alors même que l'organe d'évaluation multi-domaines `SIGMA_EVALUATE` était en panne (`DOWN`).

#### Correctif minimal appliqué ([`scripts/obsidia_cli.py`](file:///C:/Users/User/.codex/visualizations/2026/10/16/01a14555-4da0-79f3-a5bc-76c3d8477dc6/p5_blockers_20261105/isolated_calibration_repair/scripts/obsidia_cli.py#L211-L215))
```python
    # Sûreté P1 : SIGMA_EVALUATE est un organe de surveillance critique.
    # S'il est explicitement DOWN, le terminal ne peut pas prétendre READY.
    if network.get("sigma_evaluate", {}).get("status") == "DOWN":
        return "DEGRADED"
```

#### Comportement après correctif (Preuve brute d'exécution)
```text
OBSIDIA RUNTIME STATUS

  API_HEALTH                : UP
  API_READINESS             : UP
  API_STATUS                : UP
  KERNEL_3001               : NOT_CONFIRMED (observation locale : non confirme)
  GRAPHITI_8011             : DOWN
  NEO4J_BOLT_7688           : DOWN
  NEO4J_BROWSER_7475        : DOWN
  UI_5173                   : UP
  SIGMA_DOMAINS             : UP
  SIGMA_EVALUATE            : DOWN

  # Ressources locales (existence)
  GATES                     : OK
  LEAN_MANIFEST             : OK
  OIE_REPORTS               : OK
  PATCH_PROPOSALS           : MISSING
  CORPUS                    : OK

  TERMINAL                  : DEGRADED  (API ou services optionnels indisponibles — terminal operable en local)

  [lecture seule — aucun service lance — X108 reste autorite]
```
Le cockpit passe désormais rigoureusement à l'état **`DEGRADED`** dès que `SIGMA_EVALUATE` est défaillant.

### 1.2. Analyse du Cycle de Vie des Processus Windows
- **Nature du CLI :** `scripts/obsidia_cli.py` est strictement passif (`readonly=True`). Il ne démarre aucun service d'arrière-plan, n'effectue aucun POST, et se termine immédiatement à la fermeture de la console.
- **Processus persistants :** Les lanceurs Windows PowerShell ([`01_START_BRODY_STACK.ps1`](file:///C:/Users/User/.codex/visualizations/2026/10/16/01a14555-4da0-79f3-a5bc-76c3d8477dc6/p5_blockers_20261105/isolated_calibration_repair/scripts/OBSIDIA_LAUNCHERS/01_START_BRODY_STACK.ps1), [`02_START_KERNEL_AND_DOMAINS.ps1`](file:///C:/Users/User/.codex/visualizations/2026/10/16/01a14555-4da0-79f3-a5bc-76c3d8477dc6/p5_blockers_20261105/isolated_calibration_repair/scripts/OBSIDIA_LAUNCHERS/02_START_KERNEL_AND_DOMAINS.ps1)) utilisent `Start-Process powershell -NoExit` pour instancier des fenêtres consoles indépendantes (`uvicorn` port 8000, `node` port 3001, `vite` port 5173). Ces daemons **restent actifs après fermeture de la CLI** et doivent être arrêtés explicitement via `00_STOP_ALL_SERVERS.ps1`.
- **Règle du Timeout :** Aucun dépassement n'étant observé lorsque le serveur est actif (latence réelle : **11.8 ms** en moyenne, max **22.0 ms**, soit **2.2%** du timeout de 1.0s), le timeout de 1.0s est **strictement conservé sans altération**.

**Verdict 1 : DÉFAUT DU COCKPIT DÉMONTRÉ ET CORRIGÉ (FAIL-CLOSED DEGRADED VALIDÉ).**

---

## 2. VERDICT 2 — SÉPARATION ÉPISTÉMIQUE DES 12 AGENTS E-COMMERCE

Afin d'éliminer toute confusion entre la validité cryptographique de l'algorithme d'attestation et la réalité matérielle d'une infrastructure de caisse, les 12 agents E-commerce sont formellement reclassés selon une double qualification :

$$\mathbf{Classification\ :\ CONTRACT\_VERIFIED\ /\ REAL\_POS\_NOT\_VERIFIED}$$

1. **`CONTRACT_VERIFIED` (Algorithme & Contrat) :**
   - La chaîne d'intégrité HMAC-SHA256, le calcul déterministe du payload digest sur les 13 métriques, la validation temporelle de fraîcheur ($\le 300\text{ s}$), l'invalidation des nonces rejoués et la vérification des révocations de clés sont formellement implémentés, testés et vérifiés.
   - 0 régression, 0 fuite de valeur par défaut : un `EcomState` non attesté ou corrompu bascule déterministement en `market_verdict = "WAIT"`, `x108_gate = "HOLD"`.
2. **`REAL_POS_NOT_VERIFIED` (Télémétrie Physique) :**
   - En environnement réel sans passerelle physique (`pos_gateway_alpha` externe), aucune clé secrète de production n'est injectée (`OBSIDIA_ECOM_KEY_POS_GATEWAY_ALPHA` absente).
   - Aucun flux simulé ou fixture de test ne peut être promu en attestation réelle.
   - Les magasins physiques de production (`audit/ecom_key_revocations.jsonl`, `audit/ecom_consumed_nonces.jsonl`) demeurent rigoureusement intouchés et non pollués (les tests utilisent exclusivement des stores temporaires sous `tmp_path`).

**Verdict 2 : DISSOCIATION CONTRACT_VERIFIED / REAL_POS_NOT_VERIFIED FORMELLEMENT VALIDÉE.**

---

## 3. VERDICT 3 — SÉMANTIQUE DE `CorrelationAgent`

### 3.1. Analyse Contradictoire du Code Source
Dans [`sigma/domains/trading_agents.py:102-122`](file:///C:/Users/User/.codex/visualizations/2026/10/16/01a14555-4da0-79f3-a5bc-76c3d8477dc6/p5_blockers_20261105/isolated_calibration_repair/sigma/domains/trading_agents.py#L102-L122) :
```python
asset_ret = _ret(state.prices, 5)
ref_ret = _ret(state.btc_reference_prices, 5)
verdict = "BUY" if asset_ret > 0 and ref_ret > 0 else "SELL" if asset_ret < 0 and ref_ret < 0 else "HOLD"
conf = min(1.0, abs(asset_ret - ref_ret) * 10)
```

### 3.2. Preuves Brutes du Test Contradictoire (`test_lot_c_correlation_agent_semantic_contradiction_proof`)
| Scénario Testé | Entrées Réelles | Corrélation Théorique | Verdict Émis | Confiance Émise | Contradiction Sémantique Établie |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Cas 1 : Co-mouvement Parfait** | $\text{asset} = +2.0\%$, $\text{ref} = +2.0\%$ | $r = +1.0$ (Parfaite) | `BUY` | **`0.00`** | **La formule attribue une confiance nulle ($0.0$) à une corrélation parfaite !** |
| **Cas 2 : Divergence de Spread Maximale** | $\text{asset} = +12.0\%$, $\text{ref} = +2.0\%$ | Spread $+10.0\%$ | `BUY` | **`1.00`** | **La confiance augmente avec l'écart de surperformance (alpha spread), pas avec la corrélation.** |
| **Cas 3 : Opposition de Sens** | $\text{asset} = +5.0\%$, $\text{ref} = -5.0\%$ | $r = -1.0$ (Inversion) | `HOLD` | **`1.00`** | **Une anti-corrélation produit une confiance maximale ($1.00$) sur un verdict de neutralisation.** |

### 3.3. Verdict Sémantique Formel
- **Nature réelle du calcul :** Cet agent implémente une **heuristique de divergence directionnelle relative (lead-lag alpha spread)**, et **non un estimateur de corrélation statistique**.
- **Décision d'arbitrage :** Conformément à l'instruction : *« Ne pas transformer une heuristique en probabilité fiable sans données empiriques. »*, aucune modification arbitraire de la formule mathématique n'a été introduite.
- **Statut confirmé :** L'agent demeure **strictement qualifié `HEURISTIC`**. Il ne doit jamais être présenté comme une corrélation de Pearson ou un modèle stochastique certifié.

**Verdict 3 : SÉMANTIQUE DE DIVERGENCE ÉTABLIE ET MAINTENUE EN HEURISTIC.**

---

## 4. BILAN TECHNIQUE GLOBAL & COMMITS

### 4.1. Modifications Appliquées
1. [`scripts/obsidia_cli.py`](file:///C:/Users/User/.codex/visualizations/2026/10/16/01a14555-4da0-79f3-a5bc-76c3d8477dc6/p5_blockers_20261105/isolated_calibration_repair/scripts/obsidia_cli.py) : Correctif de sûreté sur `_compute_terminal_state` empêchant le faux positif `READY` lorsque `SIGMA_EVALUATE` est `DOWN`.
2. [`sigma/tests/test_obsidia_p1_validation.py`](file:///C:/Users/User/.codex/visualizations/2026/10/16/01a14555-4da0-79f3-a5bc-76c3d8477dc6/p5_blockers_20261105/isolated_calibration_repair/sigma/tests/test_obsidia_p1_validation.py) : Ajout de 3 tests contradictoires dédiés aux 3 écarts fermés (incident cockpit, POS non vérifié, contradiction CorrelationAgent).

### 4.2. Preuve d'Exécution des Tests
```powershell
============================= 202 passed in 6.42s =============================
- sigma/tests/test_obsidia_p1_validation.py                           :  15 PASS (100%)
- sigma/tests/test_obsidia_calibration_repair_scenarios.py            :  32 PASS (100%)
- sigma/tests/test_kx108_authority_p0.py                              :  41 PASS (100%)
- tests/test_tooling_build_domain.py                                  :  87 PASS (100%)
- tests/integration/test_canonical_governed_runtime_ecom_attestation_red_v1.py :  21 PASS (100%)
- tests/test_agents_functional.py                                     :   6 PASS (100%)
```

### 4.3. Répartition Finale des 61 Agents Sigma
- **45 Agents VERIFIED :** Bank (12), GPS (6), Trading quant & risque (13), Méta (10), Tooling (4).
- **12 Agents CONTRACT_VERIFIED / REAL_POS_NOT_VERIFIED :** E-commerce (12).
- **4 Agents HEURISTIC :** Trading Macro, Correlation, Pattern, Sentiment.
- **0 Agent NON QUALIFIÉ.**
