# Brody — Language Structural Foundation P0–P2

Date : 30 octobre 2026. Mode APPLY / BUILD_CONTROLLED / NON_FREEZE.
Layer : CONNECTORS, langage / SENS / calibration. Risque MEDIUM.
Autorité : KX108_ONLY. MEMORY_WRITE_HOLD.

## A. P0 — Préservation et périmètre

Producteur : `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`.
Branche inspectée : `feat/jarvis-advanced-obsidia-integration-v0`.
HEAD avant/après le lot : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`.
Le HEAD seul ne décrit pas le code : les changements locaux antérieurs sont conservés.

Réutilisation du parseur français natif, d'UtteranceFrame, des arguments et unités prédicatives, du corpus morphologique existant, des relations de propositions et du parcours Python de calibration de session. Pas de second parseur, de corpus dupliqué, de nouveau moteur cognitif ou de mémoire persistante.

Trois sources existantes modifiées :

- `app/semantic/lattice/primitives.py` : champ descriptif `UtteranceFrame.structural_analysis`.
- `app/semantic/lattice/french_grammar.py` : projection structurelle depuis l'analyse native et corrections grammaticales générales nécessaires.
- `apps/obsidia_api/brody_user_expression_calibration.py` : organisation du dialogue depuis les analyses réellement produites par la calibration.

Deux tests ajoutés : `tests/test_language_structural_foundation.py` et `tests/test_language_dialogue_foundation.py`. Le présent rapport complète le lot.

Préservation vérifiée en fin de validation : 1 175 fichiers de tests historiques inchangés ; 69 fichiers suivis Studio sans dérive ; 1 537 fichiers déployés conformes. SHA-256 du manifeste Studio : `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`.

KX108, C273/C274, B8 et les frontières d'admission ne sont pas modifiés. Aucun transfert Studio, HTTP, lancement de service, modèle, publication ou opération Git de mutation.

## B. P1 — Organisation grammaticale construite

`parse_utterance()` conserve ses unités natives puis expose `_structural_language_projection(...)` dans `structural_analysis`, schéma `BRODY_STRUCTURAL_LANGUAGE_V0`. Le champ est un dictionnaire descriptif ; il n'est pas profondément immuable.

La représentation contient :

- Expression originale et positions des tokens ; nature candidate, analyses morphologiques issues du corpus et fonction contextuelle séparées.
- Groupes d'énoncé, propositions, groupes nominaux/pronominaux, verbaux, prépositionnels, adjectivaux et adverbiaux lorsqu'ils sont étayés ; tête, parent, enfants, positions et références prédicatives.
- Dépendances sujet, objet, modificateur et compléments depuis les unités et arguments natifs.
- Relations d'accord déterminant/nom, sujet/verbe et nom/adjectif : compatibilité, incompatibilité ou information inconnue.
- Relations entre propositions, polarité, modalités et rattachements `embedded_under` disponibles.
- Alternatives, références, éléments non résolus et provenance épinglée du corpus.
- Définitions des règles employées, avec entrées, sorties, conditions et référence à l'implémentation. Ces règles ne créent ni autorité ni vérité sémantique.

Les mécanismes grammaticaux corrigés utilisent la construction et les données existantes : nominal après déterminant et adjectifs compatibles, maintien de la tête dans les compléments nominaux imbriqués, préfixes prépositionnels avec déterminants, négation de constituant et bornage des adjectifs par les limites de proposition. Les suites modal + infinitif et auxiliaire + participe sont protégées.

L'accord et la conjugaison constituent des indices de construction, jamais une preuve factuelle. Une nature possible n'impose pas automatiquement une fonction. La projection conserve UNKNOWN et les alternatives lorsque les éléments natifs sont insuffisants.

Exemple réellement produit, conservé dans `FINAL_EXAMPLES.json` :

> Le daxon transporte une nérule.

Unité native TRANSPORTER ; sujet `daxon` ; objet `une nérule`. L'organisation grammaticale n'établit pas le sens des deux noms inconnus.

Limites : grammaire française générale, inversions, copules, attributs et portées ne sont pas tous maîtrisés. « Elle doit être plus claire » conserve une analyse sémantique partielle. Avec un prédicat inconnu, une structure SVO complète n'est pas garantie. Le champ historique `PredicateUnit.subject` peut conserver un groupe entier alors que la projection nouvelle expose séparément sa tête.

## C. P2 — Organisation des phrases dans le dialogue

`calibrate_session_expressions()` appelle `_organize_session_dialogue()` sur les tours déjà analysés. Schéma : `BRODY_DIALOGUE_STRUCTURE_V0`. Il s'agit d'un raccord Python effectif, pas d'une nouvelle route HTTP ou d'une activation du runtime.

La représentation organise les tours dans leur ordre fourni, conserve les expressions et empreintes originales et ajoute : mentions grammaticales, candidats de référence, exclusions motivées, relations conversationnelles, versions par préfixe et provenance. L'émetteur, la session, la portée et la perspective disponibles bornent les rapprochements ; les rôles absents ne sont pas inventés.

Relations exposées selon les indices disponibles : continuation, question/réponse candidate, changement de perspective, changement de sujet candidat, reformulation candidate et contradiction candidate. Une contradiction candidate de signatures linguistiques n'est pas une contradiction factuelle démontrée ; ces signatures ne couvrent pas toute la temporalité ou les modalités.

Les références restent ouvertes : `selected_ref=None`, possibilité de référence externe conservée, aucune sélection par proximité seule. Les formulations explicites de clarification peuvent créer une relation bornée aux sources si le contraste nominal, l'antécédent et la référence visée sont suffisamment déterminés. Les citations, propos rapportés, conditions et constructions non admissibles ne deviennent pas une sélection de préférence.

Exemple final exécuté :

1. « Le client attend une réponse. »
2. « Elle doit être plus claire. »
3. « Je parle de la réponse, pas du client. »

La relation `CLARIFICATION / SOURCE_BOUND_CLARIFICATION` relie la précision du tour 3 à l'anaphore du tour 2 ; elle identifie la mention « une réponse » du tour 1 comme candidate désignée et exclut « Le client ». Elle conserve `semantic_resolution=false` et `original_reference_unchanged=true`. La référence originale n'est pas réécrite. Le résultat global demeure `SESSION_CALIBRATION_PARTIAL`, notamment en raison de l'analyse partielle du tour 2.

Des exemples contrastifs et inédits, dont technicienne/notice, ont été exécutés. Ils ne démontrent pas une coréférence française générale. Les contraintes d'accord des antécédents restent limitées ; la clarification reconnue est une construction bornée, non une compréhension universelle des corrections.

La validation de calibration recalcule le résultat et rejette les paquets altérés. Aucune préférence permanente, résolution C273, observation factuelle ou écriture mémoire n'est créée. P3 n'est pas implémenté : les identités minimales restent celles fournies par le contrat appelant.

## D. Vérifications et preuves

Les artefacts sont conservés dans :

`C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\language_structural_foundation_20261030`.

Sources de résultats : `FINAL_VERIFICATION.json`, journaux et XML `FINAL_P1`, `FINAL_P2`, `FINAL_REGRESSION`, `FINAL_SESSION`, `FINAL_SENS`, `FINAL_INDEPENDENT`, ainsi que `FINAL_EXAMPLES.json` et `INDEPENDENT_VALIDATION.json`. Les scripts `foundation_runner.py`, `offline_runner.py`, `independent_validation.py` et `verify_final.py` conservent les paramètres de lancement et les garde-fous. Les groupes sont exécutés hors réseau avec bytecode désactivé, plugins pytest automatiques désactivés, SQLite documentaire en lecture seule et stockage technique externe au producteur.

| Vérification exécutée | PASS | FAIL | Commentaire |
|---|---:|---:|---|
| Nouveaux tests P1 | 57 | 0 | FINAL_P1.log/xml |
| Nouveaux tests P2 | 33 | 0 | FINAL_P2.log/xml |
| Contrastes FAIRE | 51 | 0 | P1_MODAL_FINAL_faire.log |
| Grammaire orale | 59 | 0 | P1_MODAL_FINAL_oral_grammar.log |
| Comparatif grammatical | 33 | 0 | Référence historique 32/1 ; tests historiques inchangés |
| Calibration de session | 66 | 1 | Même test d'acceptation cinq tours en échec avant/après |
| SENS/B6 | 186 | 22 | Mêmes identifiants d'échec avant/après |
| Régression élargie finale | 499 | 54 | Aucune erreur de collecte ; aucun nouvel identifiant d'échec vs baseline exécutée |
| Contrôles indépendants | 45 | 1 | Exigence historique de sujet atomique conservée en FAIL |
| Oracle public, inclus dans la régression | 54 | 0 | Appels Python hors réseau, pas HTTP |

Ces nombres ne doivent pas être additionnés : plusieurs suites se recouvrent. Aucun GREEN global.

### Baseline et erreurs d'environnement

Le premier lancement de référence a obtenu 412 PASS / 56 FAIL / 85 ERROR : quatre fichiers de fixtures Oracle historiques manquaient dans le nouveau dossier technique. Ils ont été repris du dossier précédent avec les mêmes empreintes : `ACQUISITION_TEST_PIN.json`, `ACQUIRED_OBSERVATION.json`, `ACQUIRED_TRACE.json`, `capture.xml`.

La référence exécutable obtenue avant modification des sources était 497 PASS / 56 FAIL / 0 ERROR. Deux FAIL restants provenaient du fichier `V1_REAL_BASELINE.txt` absent ; ce fichier historique a ensuite été repris à empreinte identique (`5109fd0bf82608356ee9eb3ac0af625c4dff15e34686550d9509c4e5c05b9488`). Leur passage final ne constitue pas une amélioration cognitive. Les 54 échecs finaux restent séparés des nouveaux tests P1/P2.

### Régression introduite, détectée puis corrigée

Une première correction P1 avait introduit 27 nouveaux échecs Oracle : 472 PASS / 81 FAIL. Une règle d'adjectif postnominal absorbait le modal « peut », également attesté comme adjectif rare dans le corpus, au-delà de la frontière introduite par « comment ». Cela altérait le sujet et la projection du brief Oracle.

Deux tests RED de portée ont donné 55 PASS / 2 FAIL avant correction. Le bornage grammatical des propositions et la protection modal/infinitif et auxiliaire/participe ont rétabli 57 PASS P1 et la régression finale 499/54. Aucun validateur de provenance, refus ou règle d'autorité n'a été assoupli.

### Contrôle indépendant encore en échec

Le contrôle `modifiers:native_predicate_subject` reste en FAIL : il exige `subject="machine"` alors que l'unité native expose `subject="petite machine"`. La projection nouvelle expose bien un groupe sujet « La petite machine » avec tête « machine » et modificateur séparé. Le prédicat auparavant mal identifié a été corrigé, mais le contrat historique ne livre pas un sujet atomique. L'assertion indépendante n'a pas été changée pour obtenir PASS. Ce résultat borne la conformité des représentations ; il ne doit pas être effacé.

### Frontières de test

P1, P2, calibration, SENS et contrôle indépendant : zéro tentative réseau, sous-processus, écriture de source ou lecture de sessions privées dans leurs compteurs. Régression élargie : 37 tentatives réseau et 76 tentatives de lecture de sessions privées ont été bloquées ; zéro écriture de source et zéro sous-processus. Cela ne signifie pas absence de tentative : les accès ont été empêchés par les gardes avant connexion ou lecture du contenu.

### Empreintes finales des cinq fichiers du lot

| Fichier | SHA-256 |
|---|---|
| app/semantic/lattice/french_grammar.py | 33de34fbcb68bb698f597212e7ae7275db95235a86ac94792ff24eae876b58ac |
| app/semantic/lattice/primitives.py | 5bbd526199ec5a67aa68122497a64bd3979b5dd558b42ce5f86cbfe67822ad5c |
| apps/obsidia_api/brody_user_expression_calibration.py | 4c73f77fc6847ced6013b49ef777a93de078d0cacb1df4d94d86aeac9d4c7142 |
| tests/test_language_structural_foundation.py | 4f53a411208f5ff2bc39c4f0d5a091214f4c796b4c26e7c5d14c140cd1207701 |
| tests/test_language_dialogue_foundation.py | ad6af15ffc16760d0cf760b697e864f3f9f78a2e24604c9a317b7b2cab24eb1f |

Ces cinq empreintes ont été relues à la reprise de finalisation et correspondent toujours au relevé final. Les suites terminées n'ont pas été relancées inutilement.

## E. État final

`P0_PRESERVED` : périmètre et empreintes contrôlés, tests historiques préservés, Studio inchangé. Ce statut n'affirme pas que tous les tests historiques passent.

`P1_PARTIAL` : organisation grammaticale réellement construite et testée dans le parseur existant ; fonctions, groupes, dépendances, règles et inconnues exposés. Couverture générale des constructions françaises et compatibilité atomique de certains champs historiques non démontrées.

`P2_PARTIAL` : organisation des tours, candidats de référence, clarifications bornées et préservation des originaux raccordées à la calibration Python. Compréhension complète du dialogue de référence et calibration cinq tours non validées. Aucun runtime public activé.

`NO_GLOBAL_GREEN` — `STUDIO_UNCHANGED` — `KX108_ONLY` — `MEMORY_WRITE_HOLD` — `NON_FREEZE`.

FAIT : trois sources étendues, deux tests ajoutés, vérification hors réseau et rapport de clôture du lot.

PROUVÉ : 57 PASS P1, 33 PASS P2 ; structures et liens réellement issus des composants natifs ; conservation des traces et empreintes du périmètre contrôlé.

INCERTAIN / PARTIEL : grammaire et coréférence générales, copules et comparaison, interprétation complète du tour 2, sujet historique atomique ; aucune compréhension universelle ou autorisation cognitive nouvelle.

RESTANT : couverture linguistique et calibration encore partielles ; P3 nécessitera une modélisation des rôles communicatifs au-delà des identifiants fournis. Aucun travail P3–P7 n'est engagé.

STOP après ce rapport. Pas de transfert, nouvelle campagne ou correction hors périmètre.
