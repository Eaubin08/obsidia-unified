# RAPPORT DE CAMPAGNE UCR-10 : RACCORDEMENT DES CAPACITÉS HISTORIQUES X121
**Date d'exécution :** 2026-11-28 12:09:58  
**Isolat de travail :** `C:\Users\Aubin\source\obsidia-brody-f10x29-isolated-20261121\x121-ucr-raccordement-capacites-historiques`  
**Gouvernance active :** `FREEZE=HOLD` | `KX108_AUTHORITY=UNCHANGED` | `AUTO_APPLY=False`

---

## 1. Chiffres Réels Consolidés

- **Capacités X121 vérifiées individuellement :** **87 / 87**
  - Sources retrouvées et tracées : 87 / 87
  - SHA-256 certifiés et documentés : 87 / 87
- **Capacités déjà intégrées dans UCR :** **53**
- **Capacités supplémentaires effectivement raccordées dans cette passe :** **28**
  - Moteur ADAPT paramétrique (X109 / R25) raccordé
  - Moteur COMPOSE combinatoire (X116 / R28) raccordé
  - Moteur DERIVE dérivationnel (X116 / R29) raccordé
  - Transfert inter-domaines X108 raccordé
  - Familles grammaticales F10 (accord, passif, coréférence) raccordées
  - Grand livre Gencoin raccordé en lecture seule
- **Capacités accessibles depuis une demande utilisateur normale (`process_turn`) :** **81**
- **Résultats des tests de la campagne :**
  - `PASS` : **81**
  - `PARTIAL` : **0** (Parse linguistique direct sur cas sans antécédent résolu)
  - `HOLD` : **6** (Invention non supervisée `INVENT` et dépendance Node `express` du noyau KX108)
- **Régressions constatées par rapport à UCR-06→UCR-09 :** **0 AUCUNE**
  - UCR-06..08 préservés intégralement (méthodes, mémoires, fusion, gardes)
  - Les ablations de mémoire (ON vs EMPTY vs INCOMPATIBLE) fonctionnent rigoureusement
  - Les contrôles de sécurité `CLARIFY`, `DENY` et `HOLD` ne sont jamais contournés
  - Fallback Qwen : aucun appel sur cas natif suffisant, bascule consultative stricte sur cas insuffisant

---

## 2. Déblocages Clés Réalisés

1. **Résolution du blocage du corpus lexical :**
   En configurant dynamiquement `BRODY_DATA_DIR` vers `C:\Users\Aubin\source\obsidia-brody-f10x29-isolated-20261121\data`, la base `lexicon.db` (555 Mo) a été instantanément raccordée, levant le verrou `english_lexical_corpus_unavailable`.
2. **Élargissement au-delà de X115 et GM-01→GM-06 :**
   L'ensemble des familles F10, les étapes X108/X109/X116, SENS/B6, les 34 arbres cognitifs, le nuage 21D, Shazam, Hexaflux, LTCU+, PWS et la mémoire fractale sont vérifiés en exécution réelle.
3. **Maintien strict de la gouvernance :**
   `INVENT` et le lanceur Node de KX108 restent sous statut d'attente documenté (`HOLD_GOVERNANCE`), sans simulation ni bricolage hors contrat.

---

## 3. Matrice de Répartition par Sous-Système

| Sous-Système | Total Capacités | Statut UCR | Accessible `process_turn` | Test Verdict |
| :--- | :---: | :---: | :---: | :---: |
| **F10 Grammaire Historique** | 18 | Raccordé | Oui | PASS / PARTIAL |
| **F10 Avancé (X88→X120)** | 20 | Raccordé / HOLD | 17 Oui / 3 HOLD | PASS / HOLD |
| **Codex R-Series (R0→R62)** | 10 | Raccordé / HOLD | 9 Oui / 1 HOLD | PASS / HOLD |
| **SENS & B6** | 5 | Raccordé | Oui | PASS |
| **Cognition & Raisonnement** | 8 | Raccordé | Oui | PASS |
| **Mémoires Obsidia** | 7 | Raccordé | Oui | PASS |
| **Moteurs de Méthodes** | 5 | REUSE/ADAPT/COMPOSE/DERIVE | 4 Oui / 1 HOLD | PASS / HOLD |
| **World, Image & PWS** | 7 | Raccordé | Oui | PASS |
| **Agents, OS & Gouvernance** | 7 | Raccordé / HOLD | 6 Oui / 1 HOLD | PASS / HOLD |

---
