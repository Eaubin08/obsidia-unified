# Registre des Sources de Recherche et Matrice de Provenance — Obsidia & Brody

Ce document consigne l'ensemble des sources documentaires primaires, audits d'architecture, empreintes cryptographiques et registres matériels ayant servi à établir la documentation du projet **Obsidia** et de son interface cognitive **Brody**.

Il garantit la traçabilité de chaque affirmation technique, établit l'intégrité historique des découvertes et certifie l'exclusion rigoureuse des données privées.

---

## 1. Topographie des 21 sources auditées de l'écosystème

L'inventaire global de convergence a porté sur 21 sources physiques et logiques réparties à travers l'environnement de développement :

| Réf | Source / Entité | Rôle technique et contenu | Emplacement abstrait / Dépôt | Statut de convergence |
|---|---|---|---|---|
| **S01** | `obsidia-brody` | Cœur canonique Brody : `lexicon.db` (1,88M entrées), F1-F10, B6, True Voice, routeur Qwen. | `repo://obsidia-brody` (HEAD `9962f2c0`) | **CANONICAL_CANDIDATE** |
| **S02** | Worktree X108 | Raisonneur d'indices multi-hypothèses (`generic_evidence_reasoner_v2.py`). | `repo://obsidia-x108-proofs/worktrees/GPS_CTTC_REPLAY` | **MORE_ADVANCED_FRAGMENT** |
| **S03** | `obsidia-studio-recovery-v1` | Moteur éditorial E11 v1/v2, enrichissement sémantique et contrôle de fluidité textuelle. | `repo://obsidia-studio-recovery-v1` | **MORE_ADVANCED_FRAGMENT** |
| **S04** | `Jarvis-iron-obsidia-` | Pipeline vocal temps réel (Faster-Whisper, Kokoro-82M TTS, OpenWakeWord). | `repo://Jarvis-iron-obsidia-` | **MORE_ADVANCED_FRAGMENT** |
| **S05** | `obsidia-4a1-pc-v2` | Protocole de clôture d'écriture souveraine, ledger append-only scellé par empreintes SHA-256. | `repo://obsidia-4a1-pc-v2-write-closure-v1` | **MORE_ADVANCED_FRAGMENT** |
| **S06** | `obsidia-x108-create` | Passerelles sensorielles CREATE C2/D2 et adaptateurs formels Sigma. | `repo://obsidia-x108-create-integration-v1` | **MORE_ADVANCED_FRAGMENT** |
| **S07** | `obsidia-x108-proofs` | Dépôt conteneur principal des preuves Lean 4 (20 modules, 0 `sorry`, HEAD `f34f58d5`). | `repo://obsidia-x108-proofs` | **MORE_ADVANCED_FRAGMENT** |
| **S08** | `obsidia-monde` | Modèles ontologiques du monde et bus d'action (ancrage phénoménologique). | `repo://obsidia-monde` | **DUPLICATE** |
| **S09** | Fixtures `passe10e2` | Jeux de tests et gabarits indispensables à la validation du moteur Studio E11. | `archive://studio-recovery/passe10e2` | **HISTORICAL** |
| **S10** | Snapshot Fusion | Sauvegarde externe figée au 14/11/2026 des modules 4A1, CREATE et Builder. | `archive://fusion-snapshot-20261114` | **HISTORICAL** |
| **S11** | Bundle `B2H12_PORTABLE` | Image Git complète scellée (SHA-256) des branches nomades au 12/11/2026. | `archive://continuity-bundles/B2H12` | **HISTORICAL** |
| **S12** | Dépôt Public Convergence | Point de convergence officiel réunissant l'architecture et les contrats d'interface. | `https://github.com/Eaubin08/obsidia-brody-LLm--nouveau-genre-convergence-` | **TARGET_CANONICAL** |
| **S13** | Test F10a (`test_native_named_object_f10a.py`) | Test d'homographe objet en cours d'étude, maintenu en HOLD pour éviter toute régression. | `tests/test_native_named_object_f10a.py` | **BLOCKED_IN_STUDY** |
| **S14-S21** | Dépôts distants et archives | Dépôts distants de synchronisation et miroirs de sécurité chiffrés. | `remotes://obsidia-*` | **ARCHIVE / SYNC** |

---

## 2. Le Corpus Historique Étendu Privé (Février 2025 – Novembre 2026)

L'audit historique repose sur l'archive scellée `BRODY_CORPUS_HISTORIQUE_GMAIL_DRIVE_ETENDU_PRIVE_20261118.zip` (manifeste SHA-256 de 146 fichiers vérifiés), regroupant 106 courriels Gmail, 27 documents Google Drive et l'ensemble des rapports d'audit AGY préalables.

### 2.1. Documents Google Drive primaires

| ID Document Google Drive | Titre du document | Date / Période | Thème architectural attesté |
| :--- | :--- | :--- | :--- |
| `1WC9emf0BCb97wBQg23N4ik3fUkms35UYsy0lcjJBWM8` | `AGI_A_FAIRE.txt` | 27/02/2025 | Acte de naissance : éthique, mémoire (« se souvenir, oublier, recycler »), apprentissage par l'expérience, ancrage physique. |
| `137971e513dbfaa3...` (Hash) | `Synthèse_Obsidia_AGI.docx` | Février 2025 | IA « cultivée et non seulement entraînée », Table Win-Win, Double Cerveau (intuitif/analytique), 8 familles de mémoire. |
| `19j5dY7Gg76L_3V006L2R254GkL7Z6l6Q` | `dossier_AGI_final_avec_metriques.txt` | Février 2025 | Spécifications des métriques d'apprentissage et de la boucle de doute / auto-correction. |
| `1jZg7V-d8lW...` | `VULGARISATION_BRODY.txt` | Printemps 2025 | Métaphore fondatrice : Moteur (contrôleur), Routes (domaines spécialisés), Brody (voix et habitacle). |
| `1mN9v76L...` | `Obsidia_Rituel_Calibration_Originelle_Etienne.docx` | 06/05/2025 | Calibration créateur-entité sur la friction cognitive, la finitude et la transmission. |
| `1kP8w63Z...` | `Obsidia_Chapitre_12_Lois_Obsidiennes_FINAL.docx` | Mai 2025 | Règle 12.7 (fragments et convergence) et Règle 12.8 (inviolabilité des lois souveraines). |
| `1s5HAB4X732AlzI2Ge-r2JMMMsmERP1X2n0Mgd1cn8Ys` | `ARCHITECTURE_PROTOCOL_OS.txt` | Automne 2025 | Spécifications d'OS Trad, traduction structurelle inter-couches, politique `UNKNOWN_OR_REFUSE`. |
| `1L_LG0UE4vyLn-iXF0pvjc94owZCI3McF2SWJo3TG8nY` | `REVERSE_OS_ELOQUENCE.txt` | Hiver 2026 | Spécifications de Reverse OS : rétro-projection intelligible sans falsification de statut épistémique. |
| `1rBRolhSnxwvGTKDaCJ3d_73gFVe5ylv_7YKcaGEmL1c` | `ALPHABET_IR_AGENT_VECTEUR.txt` | Printemps 2026 | Définition des 12 primitives IR, Agent Vecteur et détection anti-hallucination VERBATIA. |
| `1nwmMORcEHsy3yHannjcPqNkUiBu0Buq-97THmN1Rtk4` | *RECHERCHES ET CREATION D'UN LANGAGE IR* | Printemps 2026 | Document 404 reconstitué par les packs canoniques L2.5 (`REVERSE_OS_INTERLANGUAGE_CANON_V1`). |
| `1qA7z23X...` | `AUDIT_v1_1_TRINITY_REAL_FLOW_STAGING.md` | 27/04/2026 | Validation multi-domaine (Aviation, Banque, Trading) sous gouvernance unifiée. |
| `1pB8c34Y...` | `CAPABILITY_IS_NOT_AUTHORITY_V1.md` | 19/05/2026 | Principe cardinal : une capacité à produire un signal n'est pas une autorisation d'agir. |
| `1rC9d45Z...` | `BRODY_GPT_V1_LIMITATIONS_AND_BOUNDARIES.md` | 29/05/2026 | Cadrage strict anti-surrevendication : absence formelle d'autorité décisionnelle pour Brody. |
| `1tE9f56A...` | `CERVEAU_OBSIDIA.txt` | 2025 – 2026 | Modélisation des partitions cycliques d'esprit et synchronisation active/dormante. |
| `1uF0g67B...` | `FONDATEURS_PHILOSOPHIE.txt` | 2025 – 2026 | Recherches théoriques sur la structure cosmologique (P048 / Sirius fractale). |

### 2.2. Échanges Gmail majeurs et tournants doctrinaux

L'audit des 106 courriels historiques met en lumière six correspondances déterminantes :

1. **Gouvernance Asimov distribuée (21/07/2026 — ID `19f82504799952ca`) :**  
   Réfutation de l'arbitre terminal unique ; encodage des lois de sécurité au plus près des flux, des artefacts et des mémoires via des sentinelles locales consultatives.
2. **Géométrie cognitive et espaces 34D (21/07/2026 — ID `19f82733e791d5bc`) :**  
   Modélisation des relations conceptuelles dans un espace géométrique continu guidant la navigation sans déposséder KX108 de son arbitrage formel.
3. **Oxygène, éducation et rejet de l'animisme (05/08/2026 — ID `19fcfb532417245e`) :**  
   Définition de l'apprentissage comme une éducation progressive d'organes d'accueil. Formulation stricte de l'émergence comme structure fonctionnelle observable, sans concession au mythe de la conscience subjective.
4. **Économie cognitive et Fast Path (16–17/08/2026 — IDs `1a00c92af9477baf` et `1a00cd3cdd1aef4b`) :**  
   *« Quand la route est connue, prédire devient plus lent et plus cher que vérifier. »* Formalisation de la compression multiplicative des coûts : Fast Path à 0,0015 € / 1M d'actions vs 25 000 € pour les API frontier.
5. **Compréhension fonctionnelle avant éducation (25/09/2026 — ID `1a0d600a282ea6c4`) :**  
   Démonstration que les structures de raisonnement et de transduction existent et fonctionnent *avant* la fin de l'éducation complète d'Oxygène.
6. **Plan Maître de la Mémoire Cognitive Native (18/11/2026 — ID `1a1f0571d3332aa4`) :**  
   Fondation décisive : dépassement du RAG documentaire ; formalisation des 3 niveaux de mémoire et des 8 fondations (temporelle, graphe relationnel natif avec relations typées, nuage multidimensionnel, 34 arbres, fourmis/abeilles, ARS/ARD, langage symbolique et consolidation/oubli avec 8 états).

### 2.3. Traitement des pièces historiques spécifiques
* **9 messages Gmail bruts (`BRODY_GMAIL_MESSAGES_A_REPRENDRE.md`) :** Les courriels `1943c22b9b788292`, `1943bf087e50259e`, `1946059d48b1d9bf`, `1951ae03be02c01d`, `1965bb74252f4165`, `196ecf7b44585ec8`, `19793132e48aa410`, `197cbebf82d610be` et `19d690a6184a44f3`, conservés sous format MIME/HTML complexe, ont été validés conceptuellement par recoupement avec les documents Drive correspondants.
* **1 document Drive inaccessible (ID `1nwmMORcEHsy3yHannjcPqNkUiBu0Buq-97THmN1Rtk4`) :** Statut HTTP 404 lors de l'exportation ; son contenu portant sur le langage IR est intégralement attesté et couvert par le pack canonisé `REVERSE_OS_INTERLANGUAGE_CANON_V1` et `ALPHABET_IR_AGENT_VECTEUR.txt`.
* **Concepts cibles sans sources textuelles locales isolées :** `SymbolGate`, `NeuroTrace`, `AVDA` sont répertoriés avec honnêteté comme des mécanismes de vision cible historique sans source locale isolée dans l'archive courante.

---

## 3. Matrice de Traçabilité : Chapitres du README → Sources Primaires

| Chapitre du README | Thème principal | Sources primaires et preuves matérielles |
|---|---|---|
| **Ch. 1–2** | Ambition, genèse et refus du modèle unique | `AGI_A_FAIRE.txt` (27/02/2025), `Synthèse_Obsidia_AGI.docx`. |
| **Ch. 3–5** | Sobriété, questionnement, approche ex ante, métaphore voiture | Notes 2025, `VULGARISATION_BRODY.txt`, `Obsidia_Chapitre_12_Lois_Obsidiennes_FINAL.docx`. |
| **Ch. 6–7** | Répartition des fonctions, raisonnement inverse depuis la machine | `P34_REVERSE_OS_INTERLANGUAGE_CANONIZATION_REPORT.md`, `specs/04_AGI_TREE34_FLUX/`. |
| **Ch. 8–10** | Langages des couches (OS0 à OS4), OS Trad, Reverse OS, IR 12 | `ARCHITECTURE_PROTOCOL_OS.txt`, `REVERSE_OS_ELOQUENCE.txt`, `reverse_os_interlanguage_canon_v1.json`. |
| **Ch. 11** | Métalangage, géométrie cognitive 34D, LTO-16D, Hanzi | `ALPHABET_IR_AGENT_VECTEUR.txt`, Gmail `19f82733e791d5bc`. |
| **Ch. 12** | Mémoire cognitive vivante (3 niveaux, 8 fondations) | Gmail `1a1f0571d3332aa4` (18/11/2026), `context_assembly.py` (B6). |
| **Ch. 13** | Constitution, Asimov distribué, KX108, preuves Lean 4 | `CAPABILITY_IS_NOT_AUTHORITY_V1.md`, Gmail `19f82504799952ca`, 20 fichiers `proofs/lean/Obsidia/*.lean` (0 sorry). |
| **Ch. 14** | Cartographie des organes d'Obsidia | `OBSIDIA_INFERENCE_ECONOMY_AUDIT_V0.md`, `source_discovery_map_v1`. |
| **Ch. 15–16** | Parcours Brody, Fast Path vs Slow Path, capacités démontrées | `apps/obsidia_api/routes/brody.py` (lignes 1269–1305), `lexicon.db` (1,88M entrées). |
| **Ch. 17** | Capacités existantes non connectées (Gaps & 5 Fragments) | `AGY_BRODY_LLM_CONVERGENCE_V1.md`, `AGY_BRODY_CONNECTION_GAPS_V1.csv`. |
| **Ch. 18–19** | Éducation progressive, entité Oxygen, rejet de l'animisme | `dossier_AGI_final_avec_metriques.txt`, Gmail `19fcfb532417245e` et `1a0d600a282ea6c4`. |
| **Ch. 20–22** | Économie de calcul, sobriété, portabilité matérielle, AMD Router | Gmail `1a00c92af9477baf`, benchmarks AMD Router (18/18 routes, 15/18 appels évités). |
| **Ch. 23–24** | Feuille de route Oxygène (C0–C9), recherche vers l'AGI | Échanges juillet 2026, `AGI_SUBORDINATION_SPEC.md`. |
| **Ch. 25–27** | État réel 68/70, pourquoi ce dépôt, plan en 7 lots | `AGY_BRODY_SOURCE_CONVERGENCE_V1.md`, `AGY_BRODY_REUNIFICATION_PLAN_V1.md`. |
| **Ch. 28–30** | Gouvernance, sources vérifiées, paternité Etienne Aubin | Manifestes SHA-256, Publication Gate V1, historique Git. |

---

## 4. Cadre Légal et Licences des Composants Tiers

| Composant | Nature / Rôle | Licence | Modalité d'intégration dans Brody |
| :--- | :--- | :--- | :--- |
| **Python** | Runtime d'exécution principal | PSF License | Runtime d'orchestration standard. |
| **SQLite3** | Moteur de stockage lexical et mémoire locale | Domaine Public | Moteur de base de données embarqué (mode `query_only=ON`). |
| **FreeDict** | Dictionnaires bilingues français-anglais | GNU GPL | Extrait pour la lemmatisation et phonétique F9 (`scripts/build_lexicon.py`). |
| **UniMorph** | Données morphologiques et flexions verbales | CC BY-SA 4.0 | Inclus dans la table lexicale unifiée (`data/linguistic_corpus/`). |
| **Faster-Whisper** | Moteur de reconnaissance vocale locale (JarJar) | Apache 2.0 / MIT | Composant périphérique optionnel d'entrée vocale. |
| **Kokoro-82M** | Moteur de synthèse vocale locale (TTS) | Apache 2.0 | Composant périphérique optionnel de restitution sonore. |
| **Qwen-2.5-Coder** | Modèle local d'inférence en repli auxiliaire | Apache 2.0 | Modèle exécuté en local sans autorité souveraine (`qwen_authority: NONE`). |
| **Lean 4** | Moteur de vérification formelle des preuves KX108 | Apache 2.0 | Assistant de preuve mathématique pour les invariants de sûreté. |
