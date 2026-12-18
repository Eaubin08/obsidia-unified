# Brody V1/V2 — généralisation éditoriale hors réseau

Mode: APPLY | Layer: COGNITION / LANGUAGE / EDITORIAL | Risk: MEDIUM
KX108_ONLY — BRODY_NATIVE_AUTHOR — V1_DEFAULT — V2_OPT_IN — MEMORY_WRITE_HOLD

**Verdict : GENERALISATION_PARTIELLE. Aucun GREEN global ; aucun déploiement Studio.**

## Résultat par sujet et version

| Sujet | Version | BRIEF_PROJECTED | RELEVANT_PROPOSITIONS | EDITORIAL_PLAN | NATIVE_DRAFT | FACTUAL_BOUNDARY | PROVENANCE | HOLD_REASON |
|---|---|---|---:|---:|---|---|---|---|
| REF | V1 | True | 6 | 4 | True | PRESERVED | COMPLETE_NATIVE_DRAFT | Aucun |
| REF | V2 | True | 7 | 5 | True | PRESERVED | COMPLETE_NATIVE_DRAFT | Aucun |
| A | V1 | True | 6 | 4 | True | PRESERVED | COMPLETE_NATIVE_DRAFT | Aucun |
| A | V2 | True | 7 | 5 | True | PRESERVED | COMPLETE_NATIVE_DRAFT | Aucun |
| B | V1 | True | 0 | 0 | False | PRESERVED | DIAGNOSTIC_ONLY_NO_DRAFT | NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT, CAUSAL_EXPLANATION_UNAVAILABLE |
| B | V2 | True | 0 | 0 | False | PRESERVED | DIAGNOSTIC_ONLY_NO_DRAFT | NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT, CAUSAL_EXPLANATION_UNAVAILABLE |
| C | V1 | PARTIAL | 0 | 0 | False | PRESERVED | DIAGNOSTIC_ONLY_NO_DRAFT | BRIEF_AMBIGUOUS_OR_UNSUPPORTED, UNANALYZED_ESSENTIAL_CONTENT, ESSENTIAL_UNRESOLVED_DEPENDENCY, NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT |
| C | V2 | PARTIAL | 0 | 0 | False | PRESERVED | DIAGNOSTIC_ONLY_NO_DRAFT | BRIEF_AMBIGUOUS_OR_UNSUPPORTED, UNANALYZED_ESSENTIAL_CONTENT, ESSENTIAL_UNRESOLVED_DEPENDENCY, NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT |
| D | V1 | True | 0 | 0 | False | PRESERVED | DIAGNOSTIC_ONLY_NO_DRAFT | NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT, CAUSAL_EXPLANATION_UNAVAILABLE |
| D | V2 | True | 0 | 0 | False | PRESERVED | DIAGNOSTIC_ONLY_NO_DRAFT | NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT, CAUSAL_EXPLANATION_UNAVAILABLE |

Les comptes sont ceux de la sélection finale et du plan réellement produits. La projection est structurale, pas une validation factuelle. C conserve son sujet Obsidia et son complément architecture mais reste partiellement analysé. L’audience de B/C/D reste inconnue, sans invention d’équipe ou de public. V1 reste la valeur par défaut ; V2 requiert toujours une sélection explicite.

## Composants réutilisés et sources modifiées

- `app/semantic/lattice/french_grammar.py` : `project_editorial_brief()` conserve la branche historique IA/gain de temps ; le helper `_project_semantic_editorial_brief()` réutilise PredicateUnits, PURPOSE, FORBIDS, attributs épistémiques, source_class, arguments et obliques existants. Sujet, objectif, audience, format, contraintes négatives et inconnues sont conservés. Une projection structurée n’ouvre pas automatiquement la composition.
- `apps/obsidia_api/brody_editorial_composition.py` : `_operations()` réutilise le nouveau helper `_semantic_operations()` dans le compositeur existant. Les relations task/but doivent partager l’unité principale, la portée et le rôle PURPOSE. La source rapportée, les buts déduits d’une simple coordination et les négations hors portée sont refusés. Les opérateurs de contrôle sont des conseils généraux paramétrés par les arguments IR, sans publication préécrite ni tableau de textes par scénario.
- `app/semantic/lattice/native_realization.py` : réutilisation de l’élision française existante pour « Est-ce qu’un… ». Le réalisateur et True Voice existants restent responsables du texte ; aucun modèle externe n’est rédacteur.
- Deux nouveaux fichiers de tests : `tests/integration_cognition/test_brody_editorial_generalization.py` et `tests/test_editorial_grammar_generalization.py`. Les assertions historiques n’ont pas été affaiblies ni modifiées.
- `brody_true_voice_adapter.py` termine la passe exactement à ses octets initiaux : son WIP préexistant est conservé.
- Les appels SENS/B6 et les frontières C273/C274/B8 existants sont conservés. Aucune proposition Qwen ni auto-déclaration VERIFIED n’est admise comme fait ou preuve. Les informations externes non qualifiées restent exclues. Aucun composant documentaire ou cognitif parallèle n’a été créé.

## Défauts grammaticaux — cas C

1. **Corrigé : actions→acter.** Le mécanisme de désambiguïsation nominale est étendu avec attestation corpus et contexte de coordination nominale. Les vrais clitiques verbaux sont conservés ; un corpus indisponible ne certifie aucune lecture.
2. **Représenté, non résolu sémantiquement : comme une architecture.** Le marqueur n’est plus absorbé dans « obsidia comme ». Le complément est conservé via ObliqueArgumentRef existant, rôle UNRESOLVED. Ce rôle n’est pas promu artificiellement en relation sémantique comprise.
3. **Limite maintenue : copule attributive.** « ses capacités expérimentales sont déjà toutes opérationnelles » reste un contenu non analysé sous « sans prétendre ». Le gouverneur prétendre fonctionne ; il n’a pas été modifié. Aucune conversion en BE_PRESENT et aucune suppression du missing. La correction complète nécessiterait une représentation attributive fidèle ; elle n’est pas inventée dans le compositeur.

## Limites éditoriales et cognitives

- **A :** un objectif compris et une contrainte négative explicitement liée à la demande permettent un plan et une réalisation native consultatifs. « Viser à ne pas perdre » exprime un objectif ; ce n’est pas une garantie de préserver le contact humain.
- **B :** le sujet et ses quatre objets sont correctement projetés. Aucun contenu causal qualifié n’explique actuellement les distinctions demandées : HOLD, sans définitions inventées ni paragraphes de remplissage.
- **D :** construction, technologie indépendante, expérimentations, erreurs et validations successives sont conservées. La demande « pourquoi » n’est pas remplacée par de simples conseils : HOLD CAUSAL_EXPLANATION_UNAVAILABLE. Un prototype de conseils exploré pendant la passe a été jugé insuffisant pour cette intention ; ses sorties intermédiaires restent séparées dans `intermediate_not_accepted`, sans être présentées comme brouillons finaux admis.
- **C :** limites grammaticales précédentes, rôle oblique et concept Obsidia non résolu maintiennent HOLD. Les inconnues véritables et les snapshots de préraisonnement sont conservés.
- La réalisation reste déterministe, à opérateurs bornés ; la référence et A utilisent une structure assez standardisée. Cette passe ne démontre ni un rédacteur universel, ni une amélioration littéraire générale, ni une compétence M41/B7 ou une connaissance factuelle supplémentaire.
- Les brouillons A restent courts et répétitifs en V1 ; V2 conserve quelques maladresses, notamment « son service client » avec une adresse à la deuxième personne et la casse « ia ». Aucun texte ci-dessous n’a été retouché pour les masquer.

## Textes finaux réellement générés — sans réécriture

### REF — V1

Une petite entreprise commencerait par une seule tâche répétitive, avec un budget plafonné.

L’équipe choisirait une tâche chronophage et un résultat facile à relire. L’équipe relirait le brouillon avant tout usage. L’équipe vérifierait chaque information avant tout usage.

Un premier essai avec l’IA porterait sur un brouillon de réponse à une demande récurrente, sans données privées.

L’équipe comparerait le temps passé avec et sans assistance avant de poursuivre.

### REF — V2

Est-ce que votre équipe peut gagner du temps avec l’IA sans gros budget ?

Commencez par une seule tâche répétitive, avec un budget plafonné. Choisissez une tâche chronophage et un résultat facile à relire. Relisez le brouillon et vérifiez chaque information avant tout usage.

Par exemple, un premier essai avec l’IA porterait sur un brouillon de réponse à une demande récurrente, sans données privées.

Avant de poursuivre, comparez le temps passé avec et sans assistance.

### A — V1

Une petite entreprise utiliserait l'ia pour améliorer son service client.

Une petite entreprise viserait à ne pas perdre le contact humain. Une petite entreprise examinerait son service client. Une petite entreprise vérifierait les limites de cet essai.

Un premier essai porterait sur son service client.

Une petite entreprise comparerait les résultats de cet essai avec l’objectif retenu.

### A — V2

Est-ce que votre équipe peut aider à améliorer son service client ?

Utilisez l'ia pour améliorer son service client. Visez à ne pas perdre le contact humain. Examinez son service client. Vérifiez les limites de cet essai.

Par exemple, un premier essai porterait sur son service client.

Avant de poursuivre, comparez les résultats de cet essai avec l’objectif retenu.

## Tests et comparaison des échecs

**Suite finale unique : 320 tests, 311 PASS, 9 FAIL, 0 ERROR.**

- Nouveaux contrôles : **62 PASS** (53 généralisation, 9 grammaire).
- Régressions de composition et d’exposition : **210 PASS / 1 FAIL** (108 régression, 44 V2 composition, 58 exposition publique).
- Sous-ensemble historique : **39 PASS / 8 FAIL avant ; 39 PASS / mêmes 8 FAIL après.**
- Le FAIL public supplémentaire est `test_current_studio_still_accepts_its_pinned_v1_and_rejects_new_producer_identity` : il charge toujours le reçu de `native_editorial_integration_20261023`, antérieur à l’actualisation du déploiement Studio. Le consommateur et les fixtures Studio sont inchangés dans cette passe. Le défaut est reproduit indépendamment du code producteur : ancien reçu refusé, reçu actuellement épinglé accepté. Aucun changement de test ni de Studio pour le masquer. Il est distinct des huit FAIL historiques et interdit un GREEN global.
- Les contre-exemples de portée ont d’abord reproduit quatre échecs sur l’extension, puis sont passés après liaison à PURPOSE, source_class, FORBIDS et l’unité principale. Un test supplémentaire couvre l’alignement du but projeté avec celui des opérations sélectionnées.
- Tests négatifs : HOLD/BLOCK, concept inventé essentiel, contradiction, source lexicale indisponible, fait Qwen auto-déclaré vérifié, provenance/texte/plan/faits falsifiés, absence de propositions justifiées, corpus nominal absent, négation et contenus rapportés.

Les gardes bloquent les connexions applicatives, subprocess et écritures hors artefacts. Les éventuelles tentatives Graphiti/ledger des tests publics sont bloquées et comptées dans `all_final_guard.json`, pas présentées comme inexistantes. SQLite corpus est en lecture seule. Aucun POST HTTP réel, aucun redémarrage, aucune publication ou écriture mémoire canonique activée.

## Préservation et traçabilité

HEAD de développement conservé : `011397c39be7fa1bc34dc31f0670d50331ca49c7`. Les trois sources sont des changements WIP, pas une révision committée. Sauvegardes, diffs, versions finales et empreintes se trouvent dans le dossier de cette expérience. Les autres WIP ne sont ni reset, ni fusionnés, ni écrasés.
Les sources Python Studio et son manifeste épinglé sont identiques aux empreintes de début. Les deux textes de référence sont identiques octet pour octet aux baselines réelles. Aucun transfert vers le déploiement Studio, aucun changement de configuration ou runtime, aucun commit/push. Les nouveaux artefacts sont uniquement dans ce dossier expérimental et les tests/documentation du producteur.

## Une seule prochaine action proposée

**Examiner le plus petit apport de relations explicatives natives justifiées pour B et D**, avant d’étendre leur composition. Ne pas promouvoir la projection structurale en connaissance, ni déployer les nouveaux WIP dans Studio sur la seule base de ces fixtures. La limitation grammaticale de C reste documentée séparément. Aucune suite de chantier n’est lancée automatiquement.

**STOP après validation hors réseau.**
