# Feuille de Route de Convergence et Rapprochement — Obsidia & Brody

Ce document décrit le plan d'action méthodique en **sept lots progressifs** permettant de réunir l'intégralité des capacités de Brody et de ses organes satellites dans le dépôt officiel `obsidia-brody-LLm--nouveau-genre-convergence-`.

Il articule les acquis des **neuf audits historiques** avec les portes d'admissibilité strictes et la vision stratégique **Oxygène 2026–2030 (C0 à C9)**.

---

## 1. Principes directeurs de la réunification

La convergence obéit à quatre règles absolues fondées sur l'approche *ex ante* d'Etienne Aubin :
1. **Zéro réécriture redondante :** ne développer aucun composant redondant pour des fonctionnalités déjà éprouvées dans les dépôts historiques de l'écosystème.
2. **Préservation absolue des producteurs :** aucun commit, aucune modification et aucun rebase n'est effectué directement sur les dépôts sources ou les worktrees historiques, qui demeurent en lecture seule souveraine.
3. **Validation séquentielle par portes (Gates) :** chaque lot doit franchir avec succès 100 % de ses tests d'admissibilité avant l'amorçage du lot suivant.
4. **Rollback automatique :** tout échec constaté sur une porte de validation entraîne l'arrêt immédiat et le retour au tag certifié précédent.

---

## 2. Graphe de dépendances des 7 lots de convergence

```mermaid
flowchart TD
    L1["Lot 1 : Socle Architectural & Hygiène Git\n(Publication Gate, Chemins relatifs, .gitignore)"]
    L2["Lot 2 : Moteur Linguistique Natif\n(F1–F9, Advisory F8, Phonétique F9)"]
    L3["Lot 3 : Mémoire Native, Suffisance & Clôture 4A1\n(Contexte B6, Graphe relationnel, Ledger append-only)"]
    L4["Lot 4 : Raisonnement Avancé sur Indices\n(Generic Evidence Reasoner V2 issu de X108)"]
    L5["Lot 5 : Moteur Éditorial Studio E11\n(Composition longue, Contrôle de style, Gabarits)"]
    L6["Lot 6 : Interface Vocale Temps Réel\n(Faster-Whisper, Kokoro-82M TTS, Wake Word)"]
    L7["Lot 7 : Intégration Finale & Banc d'Autonomie\n(API Gateway, Fallback loopback tracé, Benchmark 50 scénarios)"]

    L1 --> L2
    L2 --> L3
    L3 --> L4
    L3 --> L5
    L2 --> L6
    L4 --> L7
    L5 --> L7
    L6 --> L7
```

---

## 3. Détail des lots et portes de validation

### Lot 1 : Socle Architectural, Hygiène et Publication Gate
* **Objectif :** Établir la structure d'accueil du dépôt, expurgée de tout secret, de tout chemin local absolu et de tout fichier binaire volumineux excédant les limites Git.
* **Composants intégrés :**
  - Fichier `.gitignore` certifié (exclusion des fichiers `.env`, `*.db`, caches Python).
  - Gestionnaire de chemins dynamiques relatifs (`brody/core/paths.py`).
  - Script d'amorçage et de téléchargement de la base lexicale (`scripts/bootstrap_lexicon.py`) adossé aux releases (`lexicon.db` pesant ~300 Mo décompressée et ~180 Mo compressée).
  - Structure de configuration standard (`pyproject.toml`, `requirements.txt`).
  - Mentions légales et attributions de licences tierces (`LICENSE`, `LEGAL_NOTICES.md` couvrant FreeDict GPL et UniMorph CC-BY-SA).
* **Porte de validation (Gate 1) :**
  - `git push --dry-run` : validé sans alerte de taille de fichier (> 100 Mo).
  - Scan de secrets : 0 secret, jeton d'API ou clé privée détecté.
  - Scan de chemins locaux : 0 occurrence de chemins absolus machine.
* **Procédure de Rollback :** Réinitialisation sur le commit initial `608b08e7`.

---

### Lot 2 : Cœur Linguistique Natif Brody (F1–F9, F8, F9)
* **Objectif :** Rapatrier l'intégralité du pipeline d'analyse grammaticale déterministe, de lemmatisation et de transcription phonétique.
* **Composants intégrés :**
  - Analyseur syntaxique et morphologique FR/EN (`brody/linguistic/analyzer.py`, `morphology.py`).
  - Moteur de reconnaissance des fonctions grammaticales F6 (`brody/linguistic/syntax.py`).
  - Détecteur d'ambiguïtés structurelles F7 (`brody/linguistic/ambiguity.py`).
  - Moteur consultatif de correction grammaticale F8 (`brody/linguistic/grammar_advisory.py`).
  - Synthétiseur phonétique bilingue FreeDict F9 (`brody/linguistic/phonetics.py`).
  - *Gestion de F10a :* le test d'homographe objet ambigu (`test_native_named_object_f10a.py`) est maintenu en branche d'étude isolée en statut HOLD pour prévenir toute instabilité sur le tronc commun.
* **Porte de validation (Gate 2) :**
  - Exécution de la suite de tests linguistiques : **52 tests unitaires validés à 100 % PASS**.
  - Intégrité lexicale : connexion en lecture seule vérifiée sur la base SQLite unifiée (`PRAGMA query_only=ON`).
* **Procédure de Rollback :** Annulation du commit Lot 2 ; préservation du socle Lot 1.

---

### Lot 3 : Mémoire Native, 8 Fondations et Clôture 4A1
* **Objectif :** Intégrer la mémoire épisodique, la mémoire de travail scellée, le graphe relationnel natif et le protocole d'immutabilité cryptographique.
* **Composants intégrés :**
  - Mémoire de travail et registre d'états scellés par SHA-256 (`brody/memory/working_memory.py`).
  - Assembleur de contexte multi-sources B6 (`brody/context/b6_assembler.py`).
  - Évaluateur d'autosuffisance locale (`brody/cognition/memory_sufficiency.py`).
  - Résolveur d'anaphores et de coréférences conversationnelles (`brody/context/coreference_resolver.py`).
  - Protocole de clôture d'écriture et journal append-only scellé (porté depuis `obsidia-4a1-pc-v2-write-closure-v1`).
  - Intégration des contrats des 8 fondations de la mémoire vivante (temporelle, graphe relationnel avec relations typées, 34 arbres, ARS/ARD, fourmis/abeilles).
* **Porte de validation (Gate 3) :**
  - **24 tests de mémoire et de contexte validés à 100 % PASS**.
  - Test d'intégrité append-only : vérification de l'inviolabilité sur 1 000 transactions d'écriture simulées.
* **Procédure de Rollback :** Retour au tag de fin de Lot 2.

---

### Lot 4 : Raisonnement Avancé sur Indices (Generic Evidence Reasoner V2)
* **Objectif :** Enficher le raisonneur déductif multi-hypothèses issu du worktree X108 pour traiter les requêtes logiques complexes sans modèle externe.
* **Composants intégrés :**
  - Rapatriement de `generic_evidence_reasoner_v2.py` depuis le worktree `GPS_CTTC_REPLAY`.
  - Adaptateur de contraintes logiques et de propagation de confiance bornée.
  - Moteur d'élimination des contradictions formelles.
* **Porte de validation (Gate 4) :**
  - Validation des scénarios de déduction formelle sur prémisses : 100 % PASS.
  - Respect strict de non-action souveraine : 0 émission de directives impératives `[ACT]`.
* **Procédure de Rollback :** Retour au tag de fin de Lot 3.

---

### Lot 5 : Moteur Éditorial et Qualité Rédactionnelle (Studio E11)
* **Objectif :** Rapatrier les capacités de composition longue et de régulation stylistique d'Obsidia Studio.
* **Composants intégrés :**
  - Moteur de composition éditoriale E11 v1/v2 depuis `obsidia-studio-recovery-v1`.
  - Intégration des fixtures et gabarits de validation `passe10e2`.
  - Métriques de cohérence stylistique, ton et fluidité textuelle sans hallucination.
* **Porte de validation (Gate 5) :**
  - Exécution des tests éditoriaux sur les jeux de test `passe10e2` : 100 % PASS.
  - Score de conformité stylistique supérieur à 0,85 sur les gabarits de référence.
* **Procédure de Rollback :** Retour au tag de fin de Lot 4.

---

### Lot 6 : Interface Vocale Temps Réel (JarJar Pipeline)
* **Objectif :** Équiper Brody de son interface auditive bidirectionnelle native à faible latence.
* **Composants intégrés :**
  - Adaptateurs Faster-Whisper pour la reconnaissance vocale locale.
  - Synthèse neuronale Kokoro-82M TTS pour l'élocution fluide.
  - Détecteur de mot d'éveil OpenWakeWord.
  - Mécanisme de repli gracieux (*graceful degradation*) lorsque aucun matériel audio n'est connecté.
* **Porte de validation (Gate 6) :**
  - Latence de boucle complète entrée audio → transcription → réponse True Voice < 800 ms.
  - Stabilité en environnement headless (sans micro physique) : 0 plantage.
* **Procédure de Rollback :** Retour au tag de fin de Lot 5.

---

### Lot 7 : Intégration Finale, Fallback Qwen Tracé et Banc d'Autonomie
* **Objectif :** Valider la boucle conversationnelle complète sur l'API FastAPI et exécuter la première campagne de mesure objective de l'autonomie native.
* **Composants intégrés :**
  - Point d'entrée unifié `POST /api/brody/chat` sous FastAPI.
  - Routeur de fallback loopback local (`http://localhost:${LOCAL_MODEL_PORT}/v1`) avec désactivation par défaut et autorité nulle (`qwen_authority: NONE`).
  - Déploiement du banc d'essai d'autonomie en 50 scénarios (`AGY_BRODY_AUTONOMY_BENCHMARK_PLAN_V1.md`) répartis en cas nominaux, inédits, négatifs et adversariaux.
* **Porte de validation (Gate 7) :**
  - Suite globale d'intégration : 100 % PASS sur l'ensemble des tests de non-régression.
  - Établissement des métriques officielles d'autonomie native ($R_{nat}$ et $T_{qwen}$).
* **Procédure de Rollback :** Retour au tag de fin de Lot 6.

---

## 4. Articulation avec la Feuille de Route Stratégique Oxygène 2026–2030 (C0 à C9)

| Couche | Intitulé de la couche | Période indicative | Rôle et correspondance avec la convergence |
| :---: | :--- | :---: | :--- |
| **C0** | **Cœur Privé & Preuves** | 2025 – Mi 2026 | Lois constitutionnelles inviolables, 20 modules Lean 4 (0 sorry), kernel KX108. |
| **C1** | **Démonstration Locale** | Mi 2026 | Prototypes d'exécution sur PC ordinaire, benchmarks du routeur AMD. |
| **C2** | **Interface & Dialogue** | Fin 2026 | **Convergence actuelle (Lots 1 à 7)** : Brody unifié, True Voice, SENS, F1-F10. |
| **C3** | **Services Métier Trinity** | 2027 | Noyau multi-domaine unifié : Aviation / GPS, Banque, Trading. |
| **C4** | **Moteur Public Open-Core** | 2027 | Dépôt public de convergence stabilisé, contrats d'interfaces ouverts. |
| **C5** | **Agents Spécialisés** | 2027 – 2028 | Déploiement de Studio E11, éducation progressive d'Oxygène, mémoires sectorielles. |
| **C6** | **Industrialisation Produits** | 2028 | Solutions embarquées sur matériel modeste sans dépendance cloud. |
| **C7** | **Plateforme Distribuée** | 2028 – 2029 | Réseau d'organismes coopératifs sous sentinelles Asimov distribuées. |
| **C8** | **Ambition AGI** | 2029 | Organisme cognitif complet combinant abstention loyale et continuité temporelle. |
| **C9** | **Civilisation Cognitive** | 2030 | Symbiose cognitive éthique, souveraine et durable entre l'humain et la machine. |
