# Planification opérationnelle contextualisée Brody — 2026-10-27

APPLY ciblé, tests hors réseau. Producteur uniquement. NON_FREEZE.

## Résultat

**PARTIAL : raccord autonome borné démontré sur un contrôle de conformité de processus à source fermée ; le brief service client conserve HOLD.**

Le code réutilise les propositions natives et les sélecteurs existants, sans injecter le packet de cinq étapes des anciennes fixtures. Il assemble les actions, leurs références de but, les contraintes et une observation proposée lorsque SENS fournit déjà une liaison non ambiguë. Il ne décompose pas arbitrairement « améliorer le service client » en une liste de tâches absentes du contexte.

49 nouveaux tests PASS. Régression globale **531 PASS / 22 FAIL**, mêmes identifiants avant/après : **aucun nouvel échec et aucun résolu dans ce lot**. Les 22 comprennent **17 persistants + les 5 refus publics hérités de C273**, pas 22+5. Pas de GREEN global.

## Verdicts

| Champ | Verdict | Portée |
|---|---|---|
| AUTONOMOUS_OPERATIONAL_PLAN | PARTIAL | Assemblage autonome d'un plan exploratoire de conformité de processus, pas de décomposition générale |
| PLANNING_COMPONENT_REUSED | YES | `_semantic_operations`, sélecteurs V1/V2, IR SENS, B6 et qualificateurs existants |
| CONTEXTUAL_DEPENDENCIES | VERIFIED_FOR_CLOSED_CONTROL | Frame et semantic_closure fermés, but/acteur/contraintes liés à la source ; sinon HOLD |
| V1_V2_OPERATIONAL_OUTPUT | YES_CONTROL / HOLD_SERVICE_CLIENT | Textes du contrôle ci-dessous ; aucun nouveau brouillon opérationnel pour le service client |
| NEGATIVE_GATES_PASS | YES_TARGETED | 49 nouveaux PASS, refus de contexte incomplet/falsifié/ambigu ou non souverain |
| GOVERNANCE_PRESERVED | YES_IN_TESTED_SCOPE | Aucun acte/ordre exécutable, aucune observation ou réussite affirmée, MEMORY_WRITE_HOLD |
| REGRESSION_RESULTS | NON_GREEN_UNCHANGED | 531 PASS / 22 FAIL ; autres suites détaillées ci-dessous |
| CONCURRENT_WIP_STATUS | PRESERVED | Route/B11 inchangés depuis la capture de ce lot ; commit concurrent identifié |
| STUDIO_UNCHANGED | YES | 3 803 fichiers comparés sans différence ; 1 537 empreintes de déploiement conformes |

CODE / TEST / INTEGRATION Python hors réseau démontrés. RUNTIME HTTP non exécuté. Aucun transfert Studio.

## 1. État concurrent et référence

Le premier relevé observait `506f7d1909603c0ab02b7f467224136d1b647865`. Un chantier concurrent a ensuite produit le commit `78f7c7a0a79e9f9c0bbe5c9168adc40b6a32c4cd` (« connect server-side P1-DATA transport to Brody HTTP »). **La capture avant modification et tous les tests de ce lot utilisent ce second HEAD + le WIP présent.** Branche `feat/jarvis-advanced-obsidia-integration-v0` ; HEAD final `78f7c7a0a79e9f9c0bbe5c9168adc40b6a32c4cd`.

Le contenu B11 `external_data_assistance.py` correspond à l'empreinte du dernier relevé (`a396d59e7ce6152b9f5965c607058b340337f0b0e2caa8fb3e0b95bddd9b275d`). La route a évolué depuis ce relevé (`0dfae71c…` → `0e14ca2a…`). Les différences exactes contre le HEAD de capture sont conservées dans les `*.HEAD.diff` ; les hashes de comparaison figurent dans `concurrent_comparison.json`. Sans ancienne copie complète de la route, une comparaison de contenu exacte avec son ancien hash n'est pas prétendue.

Mécanismes concurrents lus : registre documentaire serveur borné, sélection par `external_data_source_id`, copie des entrées, référence par instance ASGI, reçus de source inconnue et rejet des pins documentaires forgés par le client. Le test de reçu concurrent exige désormais le rejet du payload client plutôt que son ignorance silencieuse. Aucune de ces modifications n'est écrasée ni corrigée ici.

Contrôles avant patch : B11 **28 PASS**, suite éditoriale élargie **531 PASS / 22 FAIL**, avec listes d'échecs conservées. Ces contrôles ne certifient pas le transport HTTP complet : aucun POST ni service lancé. Les premiers essais de commande précédant la fin de la capture n'avaient pas exécuté de tests ; seuls les logs/JUnit complets servent aux comptes.

## 2. Mécanismes réellement réutilisés

| Composant | Capacité retrouvée | Décision |
|---|---|---|
| `brody_desired_state_planner.plan_desired_state` | État Python actuel/désiré explicite → opérations | Incompatible avec l'inférence d'actions de service client |
| `brody_semantic_plan.build_brody_semantic_plan` | Plan engineering explicite / SEMANTIC_PLAN_JSON | Sans entrée : NEEDS_SEMANTIC_DECOMPOSITION, pas un générateur autonome |
| `obsidure_native_decomposer.compile_native_deltas_to_plan` | Deltas/critères déjà fournis → plan engineering | Non réutilisé pour éviter une fausse autonomie ou un plan exécutable |
| B9 CognitivePath | Identité et stockage d'un chemin déjà décrit | Pas un générateur d'étapes |
| SENS / projection éditoriale | Acteur, action, objet, but, contraintes, liens et références | Réutilisés ; pas de modification du parser ou des lexiques |
| B6 `sens_state_entries` / `contextual_sens_entry` | Frame immuable et interprétations OPEN | Réutilisés et recalculés ; pas de faux statut KNOWN |
| `_semantic_operations` | Opérateurs consultatifs issus des relations tâche/but | Réutilisés comme matière native, avec leurs limites génériques |
| Sélecteurs V1/V2 | Sélection et organisation du discours | Réutilisés ; ordre éditorial distinct d'une dépendance d'exécution |
| Qualificateur opérationnel explicite antérieur | Vérifie un packet EXPLICIT_OPERATIONAL_BRIEF | Inchangé, aucun faux packet créé par le nouveau raccord |

Le raccord ajouté est une fonction du port opérationnel existant, pas un nouveau système de recherche/planification parallèle.

## 3. Contrat et corrections

- `apps/obsidia_api/brody_operational_proposition_adapter.py:159` — `derive_contextual_operational_plan()`
- `apps/obsidia_api/brody_editorial_composition.py:202` — `compose_native_editorial()`
- `apps/obsidia_api/brody_editorial_composition.py:500` — `_semantic_operations()`
- `apps/obsidia_api/brody_editorial_composition.py:71` — `_select_and_plan()`
- `apps/obsidia_api/brody_editorial_composition.py:169` — `_v2_select_and_plan()`
- `apps/obsidia_api/brody_editorial_composition.py:434` — `validate_native_editorial_artifact()`
- `app/semantic/lattice/french_grammar.py:4529` — `_project_semantic_editorial_brief()`

`derive_contextual_operational_plan()` prend le brief réel et sa projection, avec son frame réel. Il les recalcule et compare leur correspondance. B6 est construit par les adaptateurs existants ; une entrée B6 externe de portée étrangère ou altérée est refusée. Il ne prend pas de liste d'étapes attendues.

La sélection native fournit les candidats. Chaque action conserve acteur/objet, références de but et unités source. Les contraintes viennent des relations négatives source et de la frontière de revue humaine ; aucun employé, client, outil nommé, gain, délai ou résultat d'entreprise n'est ajouté.

### Projection des relations source

Un défaut de projection a été reproduit : un frame fermé pouvait contenir `EMBEDS(task,purpose)` et `FORBIDS(task,constraint)`, mais la projection ne cherchait que des buts sous un parent commun et des FORBIDS provenant du WRITE. La correction réutilise les liens source exacts :

- `purpose_host` n'est renseigné qu'avec un `EMBEDS` réel, de la tâche au but portant le rôle PURPOSE.
- Les FORBIDS pertinents proviennent du WRITE ou de la tâche principale exacte, pas d'une autre tâche.
- Les anciens chemins compatibles sous un parent commun restent transportés ; cela ne suffit pas à admettre un plan si leur frame demeure ouvert.
- Le nouveau mode exige un but unique réellement consommé ; buts étrangers, imbriqués ou non départagés restent HOLD.
- Une anaphore `RESOLVED_INTRA` est réalisée depuis son antécédent unique identifié par unité et tête, au lieu de réémettre un clitique détaché. Aucun appariement par simple égalité de mot.

Cette correction touche la projection éditoriale dans le fichier grammatical existant, **pas la production des tokens, groupes, prédicats ou règles de fermeture**.

### Admission du plan

Le nouveau contrat `BRODY_CONTEXTUAL_OPERATIONAL_PLAN_V1` transporte intention, situation, actions, contraintes, critères proposés, contexte B6, alternatives, incertitudes et provenance. `presentation_order` est éditorial ; `execution_order=[]`, `execution_authorized=false`. Aucun PRECEDES causal/exécutable n'est créé.

Pour ce premier cas borné, un critère n'est proposé que si un but de classe SENS `inspection` a un objet unique, et qu'une contrainte négative possède un `RESOLVED_INTRA` vers cet objet exact. La méthode reste une revue humaine **proposée**, avec `operator_identity=None`, `observed_value=None` et `result_verified=false`.

Le critère est explicitement `CONSTRAINT_COMPLIANCE_ONLY`. Il ne mesure pas la correction du texte et ne démontre pas le succès du but : `goal_success_verified=false`, `goal_success_criterion_status=NOT_ESTABLISHED`.

Tous les blockers du frame et les raisons de `semantic_closure` empêchent l'admission. Les rôles obliques inconnus, les ambiguïtés, l'acteur de remplacement non fondé et les buts non départagés sont refusés. Les candidats réalisés sont qualifiés par le corpus et `qualify_unknowns` existants, avec contrôle explicite des drapeaux non souverains ; données absentes/malformées → HOLD. C273/C274, B8 et KX108 ne sont pas modifiés.

### Raccord au compositeur

Seul le chemin interne existant `require_operational=True` sans `operational_brief` tente cette construction autonome. Un packet explicite fourni continue de suivre le contrat antérieur. V1 par défaut et V2 opt-in restent les modes existants ; sans exigence opérationnelle, leur chemin est conservé.

L'artefact contient `contextual_operational_plan`, reconstitué par `validate_native_editorial_artifact`. Sa provenance, ses actions, son critère ou son ordre ne peuvent pas être remplacés par des données déclaratives en conservant l'admission. Les snapshots C273 et B6 originaux restent présents. Aucun champ d'API HTTP ni raccord Studio n'est ajouté.

## 4. Contrôle positif autonome — entrée réelle distincte

Brief exact :

> Rédige une publication LinkedIn : une entreprise utilise une ressource pour vérifier le texte sans le supprimer.

Le frame et `semantic_closure` sont fermés. Liens source : tâche `u2` → but `u3` par EMBEDS, tâche `u2` → contrainte `u4` par FORBIDS, `u4.le` → `u3.texte` par REFERS_TO / RESOLVED_INTRA. Aucun plan ni contexte positif préconstruit n'est fourni.

### Actions réellement assemblées

Ce tableau est un ensemble d'actions proposées, pas une séquence d'exécution :

| ID | Acteur source | Action | Objet | But | Unités source |
|---|---|---|---|---|---|
| bound | Une entreprise | utiliser | une ressource pour vérifier le texte | u3 | u2,u3 |
| choose | Une entreprise | examiner | le texte | u3 | u3 |
| evaluate | Une entreprise | comparer | les résultats de cet essai avec l’objectif retenu | u3 | u2,u3 |
| verify | Une entreprise | vérifier | les limites de cet essai | u3 | u2 |

Ordre de présentation produit par le sélecteur V1 :

- introduction : bound
- development : constraint_u4, choose, verify
- conclusion : evaluate

Contrainte : ne pas supprimer le texte désigné par l'anaphore source. Critère : proposer une revue du respect de cette contrainte sur l'objet `u3`, référence `u4`, liaison `SENS_RESOLVED_INTRA`. Aucune observation n'est réalisée. La disponibilité de la ressource et la qualité du texte ne sont pas établies.

### V1 — texte brut

Une entreprise utiliserait une ressource pour vérifier le texte.

Elle viserait à ne pas supprimer le texte, examinerait le texte et vérifierait les limites de cet essai.

Elle comparerait les résultats de cet essai avec l’objectif retenu.

### V2 — texte brut

Est-ce qu'une entreprise peut utiliser une ressource pour vérifier le texte ?

Une entreprise utiliserait une ressource pour vérifier le texte, viserait à ne pas supprimer le texte, examinerait le texte et vérifierait les limites de cet essai.

Avant de poursuivre, une entreprise comparerait les résultats de cet essai avec l’objectif retenu.

Les formulations restent génériques et répétitives : les opérateurs existaient déjà. Ce lot démontre un raccord et une admission bornée, pas une richesse informative nouvelle ni une décomposition métier détaillée. Une variante avec une machine explicitement nommée dans le brief passe également, sans scénario codé pour « service client ».

Les pipelines Python réels V1/V2 ont rendu `BRODY_NATIVE_EDITORIAL_V1/V2` sous `require_operational=True`, sans packet injecté ; C273 garde ses cibles, le mapping ne résout rien et `memory_write=false`. Ce ne sont pas des appels HTTP.

## 5. Brief service client — refus conservé

Le brief conservé n'a pas été réécrit :

> Rédige une publication LinkedIn expliquant Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ?

Le résultat reste HOLD pour **SOURCE_MEANING_UNRESOLVED, MISSING_OBSERVABLE_CRITERION**. Les unités consommées conservent notamment les blockers structurels de gouvernance de complément. Aucun critère observable suffisamment lié n'est disponible.

Propositions partielles conservées pour le diagnostic, **non admises opérationnellement** :

- `bound` : utiliser → l'IA pour améliorer son service client
- `choose` : examiner → son service client
- `evaluate` : comparer → les résultats de cet essai avec l’objectif retenu
- `verify` : vérifier → les limites de cet essai

Ces propositions ne constituent pas le plan attendu « demande répétitive / préparer brouillon / relire / conformité ». Ce contenu n'a pas été injecté. Aucun nouveau brouillon opérationnel V1/V2 n'est émis pour ce brief ; le parcours consultatif par défaut antérieur n'est pas assimilé à cette réussite opérationnelle manquante.

## 6. RED, revue indépendante et tests

La suite initiale RED a réellement produit **19 FAIL / 6 PASS**, avant raccord. Le premier candidat positif de formulation « expliquant comment… » est ensuite passé dans une implémentation intermédiaire, mais la revue indépendante a détecté des blockers structurels sur tâche/but : cette admission a été rejetée. Les artefacts correspondants sont conservés dans `REJECTED_INITIAL_REPLAY`, marqués `SUPERSEDED_INADMISSIBLE`, et ne servent pas de preuves positives.

La forme initiale ouverte est désormais un test de HOLD. Le contrôle fermé, distinct, ne certifie pas rétroactivement cette formulation ni le brief service client. Aucune exception aux blockers n'est ajoutée. Une mutation de test B6 a aussi été rendue effective : inversion du champ existant plutôt qu'affectation à une valeur devenue identique après changement de contrôle.

| Suite | Avant pertinent | Après | Comparaison |
|---|---|---|---|
| Planification nouvelle | RED 19 FAIL / 6 PASS | **49 PASS** | Tests enrichis de refus structurels et de portée |
| C273/dépendances | précédent 49 PASS | **49 PASS** | Aucun échec |
| Contextuelle | précédent 55 PASS | **55 PASS** | Aucun échec |
| B11 | **28 PASS** sur état actuel avant patch | **28 PASS** | Aucun échec |
| Grammaire, 270 | **225 PASS / 45 FAIL** sur source capturée avant patch, chargée en mémoire | **225 PASS / 45 FAIL** | Mêmes identifiants, 0 nouveau/résolu |
| Éditorial élargi, 553 | **531 PASS / 22 FAIL** avant patch sur état actuel | **531 PASS / 22 FAIL** | Mêmes identifiants, 0 nouveau/résolu |
| Opérationnels historiques | 43 PASS / 1 FAIL / 8 ERROR | **43 PASS / 1 FAIL / 8 ERROR** | Échecs/erreurs conservés |

Les suites se recouvrent : ne pas additionner les PASS. Les 22 FAIL globaux comprennent ces cinq refus publics hérités :

- `tests.integration_cognition.test_brody_public_editorial_responder::test_real_public_function_and_final_serialization[False]`
- `tests.integration_cognition.test_brody_public_editorial_responder::test_real_public_function_and_final_serialization[True]`
- `tests.integration_cognition.test_brody_public_editorial_responder::test_unverified_fact_context_is_not_injected_into_the_public_draft`
- `tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_default_and_explicit_v1_are_identical_native_artifacts[False]`
- `tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_default_and_explicit_v1_are_identical_native_artifacts[True]`

Ils ne sont pas attribués à la planification nouvelle ni présentés comme corrigés. Les 17 autres échecs persistent également. Les anomalies grammaticales et erreurs de fixtures opérationnelles restent ouvertes. **Pas de GREEN global.**

Les 49 tests nouveaux couvrent : construction sans plan fourni, ressources alternatives, but/acteur réels, criterion de processus, absence d'observation, héritage B6/perspectives, alternatives `avec`, référent ambigu ou distinct malgré même tête, source étrangère/falsifiée, buts multiples/imbriqués/étrangers, contraintes d'une autre tâche, acteur abstrait, source ouverte, corpus/qualification absents, flags d'autorité interdits, inconnues, actions incompatibles, HOLD/BLOCK, recomposition V1/V2 et pipeline complet.

## 7. Préservation et limites d'exécution

Fichiers réellement modifiés par ce lot :

- `apps/obsidia_api/brody_operational_proposition_adapter.py` : nouvelle fonction d'assemblage/admission dérivée dans le port existant.
- `apps/obsidia_api/brody_editorial_composition.py` : raccord interne, provenance, revalidation et réalisation des anaphores déjà résolues.
- `app/semantic/lattice/french_grammar.py` : projection éditoriale des liens directs déjà analysés.
- `tests/test_brody_contextual_operational_planning.py` : nouvelle suite.
- Ce rapport.

Empreintes finales :

- `apps/obsidia_api/brody_editorial_composition.py` : `57d6b820a7050f098aa64861cec88ae85c04e126322b8622eae5f27b841790a7`
- `apps/obsidia_api/brody_operational_proposition_adapter.py` : `abc816b58a357dcd115e4fcee705d57c1609880e3a3c9a27ccfbb7222c050245`
- `app/semantic/lattice/french_grammar.py` : `595c6c359bc58f1523394fefb17b3f06a5956641d00e04e2dff2c3a27c3f0fb7`
- `tests/test_brody_contextual_operational_planning.py` : `669b3dbdd88c986d7c9a6377d2390b0daa3721fb00cc5cfea0eb46518c677a08`

Les cartes B6, B7, B8, B11 et periphery/language sont inchangées. La route et le pipeline Brody concurrent ne sont pas modifiés. HEAD initial de capture et final identiques ; aucun commit de ce chantier, ni reset/merge/push. Les WIP initiaux restent conservés dans les périmètres empreintés.

Studio : **3 803 fichiers identiques**, aucun ajout/suppression/modification ; manifeste `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`, **1 537 fichiers conformes**, zéro différence. Aucun transfert ni changement de configuration.

Harnais offline : écritures de tests confinées aux artefacts, corpus SQLite en lecture seule, réseau/subprocess interdits. Les tentatives historiques Graphiti/ledger sont bloquées et comptées dans les `*_guard.json` ; les PASS ne constituent pas une certification runtime sans tentative d'effet de bord. Les tests de ce lot n'effectuent aucun POST HTTP, lancement de modèle, redémarrage ou publication. Aucun writer canonique n'est activé.

Rapports et traces : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\contextual_planning_20261027`. Voir `FINAL_VERIFICATION.json`, les XML/logs avant/après, `AUTONOMOUS_V1/V2.json`, `PIPELINE_AUTONOMOUS_V1/V2.json`, `SERVICE_PARTIAL_PLAN.json`, les probes SENS et les contre-épreuves conservées.

## 8. Limite restante et prochaine action unique

L'autonomie démontrée reste l'assemblage d'un contrôle de processus depuis un contexte fermé. La réussite du but n'est pas qualifiée et le texte reste générique. Aucun planificateur général de démarche métier n'est annoncé ; aucune nouvelle capacité rédactionnelle externe n'est utilisée.

Prochaine action unique : **qualifier les informations contextuelles indispensables au brief service client**, en conservant ses ambiguïtés structurelles et en identifiant un critère observable réellement fourni ou justifié par ses représentations. Ne pas réutiliser le plan de la fixture comme substitut à ces informations.

FAIT : raccord du port existant, correction de projection, tests RED puis validation hors réseau.

PROUVÉ : plan exploratoire autonome borné sur source fermée, provenance et refus préservés, 49 tests nouveaux PASS, aucun nouvel échec dans les suites comparées, Studio inchangé.

INCERTAIN : réussite du but, validité réelle de la ressource, critère métier de service client, aptitude runtime HTTP.

RESTANT : HOLD du service client, 22 FAIL globaux hérités et anomalies historiques. STOP.

KX108_ONLY — MEMORY_WRITE_HOLD — BRODY_NATIVE_AUTHOR — NON_FREEZE.
