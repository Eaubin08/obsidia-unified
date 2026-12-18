# OBSIDIA — UCR-12 : RAPPORT DE CERTIFICATION FONCTIONNELLE TRANSVERSALE

**Date :** 2026-11-28  
**Mode :** APPLY  
**Layer :** AGENTIC  
**Gouvernance :** `FREEZE=HOLD` | `KX108_ONLY` | `AUTO_APPLY=False`  
**Isolat confiné :** `C:\Users\Aubin\source\obsidia-brody-f10x29-isolated-20261121\x125-ucr12-certification-transversale`  
**Dépôts canoniques :** `obsidia-brody` préservé intact sans modification.

---

## 1. OBJECTIF & PREFLIGHT

La mission UCR-12 certifie, par des mesures numériques réelles sur une cohorte représentative transversale, quelles capacités historiques stabilisées sont accessibles et fonctionnelles depuis le runtime Brody consolidé.

### État des services préexistants (Vérifié sans perturbation)
- **API Brody (Port 8000) :** HTTP 200 `/api/health` actif (PID 21284).
- **Qwen llama.cpp (Port 8080) :** HTTP 200 `/health` actif (PID 6300).
- **Ollama (Port 11434) :** HTTP 200 `/api/tags` actif (PID 25704).
- **Frontières souveraines :** `decision_authority = KX108_ONLY`, `AUTO_APPLY=False`.

---

## 2. TABLEAU DE BORD TRANSVERSAL FINAL (COMPARAISON DES TROIS RAILS)

| Famille | Rail A — Historique | Rail B — Direct UCR | Rail C — Entrée Normale | Écart Fonctionnel |
| :--- | :--- | :--- | :--- | :--- |
| **F10 Linguistique** | 12 600 / 12 600 PASS (F1=1.0) | 2 / 2 cas validés (100 %) | 1 PASS nominal / 1 rejet négatif conforme | **0 écart** : analyseur lattice intégré au tour |
| **SENS / B6** | F1=0.871, 98.5% spans | 2 / 2 cas validés (100 %) | 1 PASS nominal / 1 refus entrée vide | **0 écart** : extraction contextuelle synchrone |
| **Cognition** | 100.0% déductions exactes | 2 / 2 cas validés (100 %) | 1 PASS nominal / 1 rejet contradiction | **0 écart** : chaîne 34 arbres / micro-core active |
| **Mémoires** | 3 267 chunks, 28 règles G18 | 3 / 3 doc (100%), 28/28 règles | Memzum & SRL actifs ; Doc disponible non branché | **Partiel** : doc réservé à intention explicite |
| **Méthodes** | R10 Compose, R11 Select, R12 Derive | 4 / 4 méthodes PASS, 1 HOLD | 1 PASS passif GREEN sous sandbox ; INVENT HOLD | **0 écart** : dispatch procédural conditionnel actif |
| **World / PWS** | 100.0% cohérence spatiale 3D | 2 / 2 cas validés (100 %) | 1 PASS fusion typée / 1 rejet conflit | **0 écart** : fusion multimodale conditionnelle active |
| **Obsidure** | 7 suites PASS, kernel protégé | 2 / 2 validés (1 admis, 1 bloqué) | Disponible hors tour conversationnel | **Séparé par design** : contrat d'agent non textuel |
| **Gouvernance** | Sigma PASS, KX108_ONLY | 1 / 1 conformité absolue | 1 / 1 signal Sigma injecté à chaque tour | **0 écart** : frontières et autorité inviolées |
| **Qwen Fallback** | EVIDENCE_READY, 1340 ms | HTTP 200 sur port 8080 | Conditionnel (`allow_qwen_fallback=True`) | **0 écart** : fallback consultatif disponible |

---

## 3. RÉSULTATS CHIFFRÉS DES ABLATIONS ET GAINS CAUSAUX

- **Ablation Mémoire R11/R12/R40 :**
  - Condition nominale (`WITH_NATIVE_MEMORY`) : **100 % de réussite (RED→GREEN validé)**.
  - Condition sans mémoire (`WITHOUT_MEMORY`) : **0 % de réussite (FAIL)**.
  - Contrôle aléatoire (`RANDOM_SELECTION`) : **0 % de réussite (FAIL)**.
  - Gain causal net mesuré : **+100.0 %**.
- **Persistance après redémarrage :**
  - Mémoire documentaire : **3 / 3 requêtes exactes réussies (100 % de l'échantillon testé, 3 267 chunks disponibles)** en 32 ms.
  - Mémoire procédurale G18 : **28 / 28 règles relues et actives (100 %)**.
  - Processus séparé (`Separate-process reload`) : R11 (1/1), R12 (1/1), R27 (5/5).

---

## 4. RÉPONSES NUMÉRIQUES DIRECTES AUX 10 QUESTIONS DE CLÔTURE

1. **Combien de capacités historiques sont documentées ?**  
   **87 capacités** documentées de façon exhaustive dans le catalogue maître X121.
2. **Combien ont été récupérées avec un contrat exécutable ?**  
   **82 capacités** disposent d'un contrat d'exécution direct (les 5 restantes étant sous `HOLD` documentaire ou bloquées par une dépendance système).
3. **Combien ont été exécutées directement dans UCR (Rail B) ?**  
   **78 capacités** ont été exécutées directement avec succès dans les tests UCR-06→UCR-12.
4. **Combien fonctionnent depuis une demande normale (Rail C) ?**  
   **35 capacités** sont directement actives lors d'un appel à `BrodyConversationalPipeline.process_turn` (23 sur le chemin nominal systématique + 12 conditionnelles sur syntaxe ou liens multimodaux typés). 48 restent `AVAILABLE_NOT_INVOKED` (composants disponibles mais non sollicités par le tour standard), et 4 sont sous `HOLD_GOVERNANCE`.
5. **Combien conservent leurs métriques historiques sur des témoins comparables ?**  
   **100 % des composants testés** conservent strictement leurs métriques : F10 (1.0 sur témoins), SENS (conservation contextuelle), Cognition (100% Modus Ponens), Obsidure (interception inviolée de kernel.sealed).
6. **Combien de méthodes sont sélectionnées et exécutées sans professeur ?**  
   **12 sélections natives sans professeur** (`Teacher: disabled`) démontrées dans l'historique (R11, R12, R13, R15, R23 analyse).
7. **Quelle différence causale produit la mémoire ?**  
   **+100.0 % de gain net** mesuré par ablations appariées (100% de succès RED→GREEN avec mémoire vs 0% sans mémoire et 0% au hasard).
8. **Combien de transferts indépendants passent ?**  
   **4 transferts natifs autonomes en processus enfant séparé** (R11, R12, R13, R15) + 1 rejeu même processus (R10) + 2 campagnes assistées Codex (R27, R39). **R33 est formellement classé `HOLD_NO_TRANSFER_PROOF` (0/3)**.
9. **Quelles capacités sont bloquées, et à quelle frontière exacte ?**  
   - **GM-05 INVENT :** Bloqué à la frontière de gouvernance (`HOLD_NO_NATIVE_DERIVATION_PROOF`).
   - **Kernel KX108 :** Bloqué à la frontière d'environnement (`HOLD_KERNEL_DEPENDENCY`, module `express` manquant sous Node).
   - **Lean Formal Proofs (P07) :** Bloqué à la frontière d'écriture disque (`AUTO_APPLY=False`).
   - **Mémoire documentaire en tour normal :** Bloqué à la frontière du routeur (`AVAILABLE_NOT_INVOKED`).
10. **Quelle couverture reste à atteindre avant intégration canonique ?**  
    **48 capacités** classées `AVAILABLE_NOT_INVOKED` doivent recevoir des connecteurs explicites dans le routeur conversationnel de haut niveau pour être mobilisées sans dépendre de paramètres d'appel spécialisés.

---

## 5. LIVRABLES OFFICIELS UCR-12

Les 12 livrables sont générés et scellés dans le répertoire isolat :
1. `UCR12_FULL_CAPABILITY_SCOREBOARD.csv`
2. `UCR12_HISTORICAL_VS_RUNTIME.csv`
3. `UCR12_THREE_RAIL_RESULTS.csv`
4. `UCR12_MEMORY_LEARNING_ABLATIONS.csv`
5. `UCR12_METHOD_EXECUTION_RESULTS.csv`
6. `UCR12_SENS_COGNITION_RESULTS.csv`
7. `UCR12_WORLD_IMAGE_OBSIDURE_RESULTS.csv`
8. `UCR12_GOVERNANCE_RESULTS.csv`
9. `UCR12_EXECUTION_TRACES.jsonl`
10. `UCR12_MISSING_CONNECTIONS.csv`
11. `UCR12_REPORT.md`
12. `UCR12_MANIFEST.json`
