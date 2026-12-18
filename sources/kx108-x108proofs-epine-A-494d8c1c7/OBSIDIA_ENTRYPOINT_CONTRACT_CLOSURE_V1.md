# AGY 1 — CLÔTURE DES CHEMINS D'ENTRÉE OBSIDIA & CONSISTANCE DES CONTRATS (V1)
**Date :** 10 Novembre 2026  
**Branche :** `repair/obsidia-agent-calibration-v1` (worktree isolé)  
**Base commit :** `571389ce748c9cb2d9d85a82f882dc841f7c0529`  
**Commit SHA :** `5532b1da0ce0c714c3c9b1ed95287b7a011950e8`  
**Périmètre :** Confinement strict de la simulation, harmonisation des schémas d'entrée, scellage infalsifiable des métadonnées internes, gouvernance souveraine KX108.

---

## 1. CONTRAT FORMEL D'ADMISSION ET D'ISOLATION

> ### « Aucun point d'entrée, adaptateur, route API ou mutation post-initialisation ne peut injecter de mesures synthétiques favorables dans un chemin réel, ni convertir une entrée non conforme en autorisation ALLOW. »

---

## 2. RÉSOLUTION DÉTAILLÉE DES TROIS DÉFAUTS P0

### DÉFAUT 1 — Confinement Strict du Mode Simulation
- **Problème identifié :** `build_bank_state(payload, *, simulation=True)` activait historiquement la simulation par défaut, injectant `DEFAULT_BANK_STATE` (dont `fraud_score=0.05`, `behavior_shift_score=0.10`). Les routes API `live_kernel_bridge.py` et `brody_monitoring.py` appelaient `build_bank_state` sans argument `simulation`, risquant de contaminer des flux réels ou monitorés avec des stubs favorables.
- **Corrections apportées :**
  1. Signature des adaptateurs harmonisée en mode fail-closed :
     - `build_bank_state(payload, *, simulation: bool = False)`
     - `build_gps_state(payload, *, simulation: bool = False)`
     - `build_trading_state(payload, *, simulation: bool = False)`
  2. Chaque route API et runtime périphérique déclare explicitement son mode :
     - `apps/obsidia_api/routes/live_kernel_bridge.py` : `simulation=payload.simulation` (défaut `False`).
     - `apps/obsidia_api/routes/brody_monitoring.py` : `simulation=payload.simulation` (défaut `False`).
     - `periphery/brody_runtime/f32_full_runtime_integration_readonly_packet.py` : `simulation=False` explicite.
  3. Preuve par test (`test_defaut_1_unsimulated_path_never_receives_synthetic_favorable_defaults`) :
     - Un payload incomplet `{"amount": 50.0}` sur un chemin non simulé ne reçoit aucun stub.
     - `fraud_score` reste qualifié `UNMEASURED`, `x108_gate = "BLOCK"`, ticket `None`.

### DÉFAUT 2 — Clôture des Divergences de Schémas d'Entrée
- **Problème identifié :** Le payload comportant `unknown_key="INJECTED"` était rejeté par le CLI (`validate_bank_payload`), mais acceptait une instanciation permissive via SDK (`evaluate.py`), constructeur direct (`BankState`) et adaptateur, produisant indûment `ALLOW`.
- **Corrections apportées :**
  1. Les constructeurs `BankState` et `UniversalBase` séparent strictement les champs déclarés (`f_names`) des champs non déclarés :
     - `self._explicit_fields = frozenset(k for k in explicit if k in declared_set)`
     - `self._unknown_fields = frozenset(k for k in kwargs if k not in declared_set)`
  2. L'agent de contexte (`TransactionContextAgent`) détecte la présence de `_unknown_fields` et émet un vote `HOLD` avec `measure_valid=False` et `unknowns=["UNDECLARED_FIELD_<k>"]`.
  3. KX108 (`GuardX108`) intercepte la mesure non qualifiée et impose `x108_gate = "HOLD"` sans ticket d'exécution.
  4. Preuve par test (`test_defaut_2_entrypoints_divergence_closure_injected_unknown_fields_never_allow`) :
     - Les 4 chemins d'entrée sont testés avec le même payload injecté.
     - CLI : rejet immédiat (`Unknown bank fields`).
     - SDK, Constructeur direct, Adaptateur : tous convergent vers `x108_gate = "HOLD"`, ticket `None`.
     - Aucune entrée non conforme ne peut produire `ALLOW`.

### DÉFAUT 3 — Infalsifiabilité Absolue des Métadonnées Internes
- **Problème identifié :** `_explicit_fields` et `_initial_telemetry` risquaient d'être altérés après initialisation pour déjouer le détecteur de falsification (`TAMPERED_POST_INIT`).
- **Cinq scénarios d'attaque testés et sécurisés (`test_defaut_3_metadata_immutability_separate_5_attack_scenarios`) :**
  1. `s._explicit_fields.add(...)` : `_explicit_fields` est un `frozenset` immuable $\implies$ lève `AttributeError`.
  2. `s._explicit_fields = frozenset(...)` : `UniversalBase.__setattr__` bloque toute réassignation sur état scellé (`_sealed=True`) $\implies$ lève `AttributeError`.
  3. Modification interne du dictionnaire de référence : `_initial_telemetry` est encapsulé dans `types.MappingProxyType` en lecture seule $\implies$ lève `TypeError: 'mappingproxy' object does not support item assignment`.
  4. Remplacement de `s._initial_telemetry = ...` : Bloqué par `UniversalBase.__setattr__` $\implies$ lève `AttributeError`.
  5. Attaque par désynchronisation (modification d'une mesure puis tentative de synchronisation de la référence) :
     - La référence figée dans `MappingProxyType` ne peut être altérée.
     - `qualify_bank_measure(s, "fraud_score")` compare `s.fraud_score` à `s._initial_telemetry["fraud_score"]`.
     - Divergence détectée immédiatement : statut `TAMPERED_POST_INIT`, agent émet `HOLD`, pipeline verrouillé en `HOLD/BLOCK`.

---

## 3. TABLEAU FINAL DES CHEMINS D'ENTRÉE

| ENTRYPOINT | SIMULATION_MODE | SCHEMA | MEASURE_PRESENCE | MUTATION | GATE | PROOF | STATUS |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CLI `sigma/run_pipeline.py`** | `simulation=False` (Strict) | Strict membrane (`validate_bank_payload`) | Explicite JSON, rejet si omission critique | Processus OS isolé | Fail-closed (`Exit 1` ou `BLOCK/HOLD`) | Rejet amont déterministe | **CLEAN / CLOSED** |
| **SDK `sigma/evaluate.py`** | `simulation=False` (In-Process) | Fail-closed (`_unknown_fields` $\to$ `HOLD`) | `_explicit_fields` déclarés uniquement | MappingProxy immuable | `x108_gate = "HOLD"` sans ticket | Ticket `None`, raison d'audit | **CLEAN / CLOSED** |
| **Constructeur direct `BankState`** | `simulation=False` (In-Process) | Fail-closed (`_unknown_fields` $\to$ `HOLD`) | `_explicit_fields` frozenset | Sealed `__setattr__` + Proxy | `x108_gate = "HOLD"` sans ticket | `TAMPERED_POST_INIT` infalsifiable | **CLEAN / CLOSED** |
| **Adaptateur `bank_adapter.py`** | `simulation=False` par défaut (`True` opt-in tests) | Fail-closed en prod (`simulation=False`) | `payload` transmis sans stubs synthétiques | Proxy lecture seule | `x108_gate = "BLOCK"` ou `"HOLD"` | Aucun défaut favorable injecté | **CLEAN / CLOSED** |
| **Adaptateur `gps_adapter.py`** | `simulation=False` par défaut (`True` opt-in tests) | Canonical GPS schema | `payload` sans stubs synthétiques en prod | Proxy lecture seule | `x108_gate = "HOLD"` | Aucune injection synthétique | **CLEAN / CLOSED** |
| **Adaptateur `trading_adapter.py`** | `simulation=False` par défaut (`True` opt-in tests) | Canonical Trading series | `payload` sans séries synthétiques en prod | Proxy lecture seule | `x108_gate = "HOLD"` | Séries réelles impératives | **CLEAN / CLOSED** |
| **Route API `live_kernel_bridge.py`** | `simulation=payload.simulation` (`False` par défaut) | Transport-only (Pass-through) | Télémétrie brute validée par Kernel | Non exécutable dans l'API | Décision déléguée à KX108 Kernel | `source="LIVE_KERNEL_BRIDGE"` | **CLEAN / CLOSED** |
| **Route API `brody_monitoring.py`** | `simulation=payload.simulation` (`False` par défaut) | Monitored state | Télémétrie brute sans defaults | Immuable | Non souverain (`REAL_BACKEND`) | Capture d'audit lecture seule | **CLEAN / CLOSED** |

---

## 4. VALIDATION ET NON-RÉGRESSION

- **Tests unitaires et régressions :** **177 / 177 tests PASS** en 18.78s.
  - `sigma/tests/test_kx108_authority_p0.py` : 41/41 PASS.
  - `sigma/tests/test_obsidia_calibration_repair_scenarios.py` : 32/32 PASS (dont scénarios spécifiques Défauts 1, 2, 3).
  - `sigma/tests/test_gps_fail_closed.py` : 4/4 PASS.
  - `sigma/tests/test_gps_semantics.py` : 5/5 PASS.
  - `sigma/tests/test_gps_smoke.py` : 1/1 PASS.
  - `sigma/tests/test_sigma_smoke.py` : 3/3 PASS.
  - `tests/test_agents_functional.py` : 6/6 PASS.
  - Suites d'intégration canoniques (ponts sigma, tickets OS3, pipelines v3/v4, runtime gouverné) : 85/85 PASS.
- **Pack étendu de fuzzing sécurité Bank :** **74 / 74 cas PASS** (0 failed, 0 unsafe allow, 23 clean rejections, 50 safe non-allows, 1 replay stable).
- **Intégrité souveraine :**
  - Aucun push, aucun merge vers `main`.
  - Noyau `engine/`, `obsidia_core/` et scellés Merkle intacts.
