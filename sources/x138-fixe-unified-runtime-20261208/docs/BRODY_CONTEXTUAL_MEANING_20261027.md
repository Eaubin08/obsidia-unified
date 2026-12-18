# SENS / cognition / Brody — construction contextuelle du sens

Date : 2026-10-27. APPLY hors réseau, NON_FREEZE.
Branche : `feat/jarvis-advanced-obsidia-integration-v0`. HEAD initial/final : `506f7d1909603c0ab02b7f467224136d1b647865`.
**Le code évalué inclut le WIP existant et les modifications décrites ; HEAD seul ne l'identifie pas.**

## Résultat et portée

Raccord construit : `ReviewJoin / projections SENS → vue contextuelle distincte → entrée B6 OPEN → qualification opérationnelle explicite → compositeur natif V1/V2 → pipeline Python Brody`.

55 tests nouveaux passent. Le compositeur produit deux brouillons sous un **plan et des fonctions contextuelles explicitement fournis**. Ce résultat ne démontre ni la découverte autonome du plan ni une résolution factuelle. La réponse publique reste soumise au guard C273 préexistant : les deux tests de pipeline observent `PRE_REASONING_UNRESOLVED_SYMBOL` malgré un snapshot de composition admissible. Aucun POST ni activation runtime.

## Verdicts par niveau

| Verdict | État démontré | Niveau et limite |
|---|---|---|
| EXISTING_MECHANISMS_REUSED | YES | CODE/TEST : ReviewJoinV1, index événementiel, projections, semantic_closure, tokenizer/NP, StateEntry B6, qualificateur lexical, réalisation et compositeur existants |
| RELATIONAL_MEANING_SUPPORTED | PARTIAL | CODE/TEST : alternatives issues des obliques et spans retenus ; attribution fournie explicitement, pas d'inférence autonome de fonction |
| PERSPECTIVES_SUPPORTED | YES_EXPLICIT | TEST : émetteur/récepteur/narrateur distincts ou identiques, identité et intention inconnues préservées |
| TEMPORAL_CONTEXT_SUPPORTED | YES_EXPLICIT | TEST : quatre dates distinctes, contexte passé et réévaluation ; aucune chronologie physique/étymologie inventée |
| MULTIPLE_INTERPRETATIONS_PRESERVED | YES | TEST : alternatives et conflits restent présents après sélection locale |
| CONTEXTUAL_ATTRIBUTION | EXPLICIT_SCOPED_ONLY | INTEGRATION : empreinte frame + argument + relation + perspective + source déclarée ; pas d'authentification documentaire |
| LOCAL_COHERENCE_EVALUATED | PARTIAL | TEST : états grammaticaux/relationnels locaux, corroboration non établie, aucune hiérarchie universelle ni score de vérité |
| GOVERNANCE_BOUNDARIES_PRESERVED | YES_IN_TESTED_SCOPE | TEST : pas d'autorité périphérique, HOLD/BLOCK conservés, B7/B8/C273/C274 inchangés |
| OPERATIONAL_FIXTURE_RESULT | ADMITTED_WITH_EXPLICIT_CONTEXT | TEST/INTEGRATION : plan hypothétique fourni, cinq actions, aucune observation exécutée |
| NATIVE_V1_V2_OUTPUT | YES_COMPOSER_ONLY | TEST : textes ci-dessous ; frontière publique C273 toujours bloquante |
| NEGATIVE_GATES_PASS | YES_NEW_SUITE | TEST : preuves négatives des 55 cas ; pas un GREEN de toutes les suites |
| REGRESSION_RESULTS | NO_NEW_FAILURE_IN_COMPARED_SUITES | TEST : 529/24 et 186/22 identiques avant/après, B11 28/0 |
| CONCURRENT_WIP_PRESERVED | YES_WITHIN_CAPTURED_SCOPE | EMPREINTES : seulement quatre sources modifiées dans les cartes inspectées ; ajouts concurrents conservés |
| STUDIO_UNCHANGED | YES | EMPREINTES : 3 803 fichiers comparés, aucun ajouté/supprimé/modifié ; 1 537 fichiers déployés conformes |
| RUNTIME | NOT_EXECUTED | HOLD : aucun serveur redémarré ni endpoint appelé |

## Sources effectivement modifiées

1. `app/semantic/lattice/review_join_v1.py` : extension `contextualize_review`, `ContextualReview`, `contextual_digest`, `_contextual_relations`. Le ReviewJoinV1 antérieur reste intact et non résolvant.
2. `app/harness/state_explicit/sens_adapter.py` : `sens_state_entries` accepte un contexte facultatif ; `contextual_sens_entry` transporte une entrée séparée OPEN. Sans contexte, le chemin précédent reste inchangé.
3. `apps/obsidia_api/brody_operational_proposition_adapter.py` : `qualify_operational_brief` accepte le champ optionnel `interpretive_contexts`. Qualifie le sens local via B6, conserve les blockers originaux et réexécute le qualificateur lexical existant. Les têtes de deux caractères, dont IA, ne sont plus exclues de la pertinence structurelle. Cette pertinence n'est pas une validation factuelle.
4. `apps/obsidia_api/brody_real_response_pipeline.py` : paramètres internes facultatifs `operational_brief` et `require_operational`, validation du booléen puis transmission au compositeur et à son validateur. Aucune modification de la route HTTP, du guard C273 ou du bloc B11.
5. `tests/test_contextual_meaning_brody.py` : 55 tests nouveaux, dont intégration compositeur/pipeline.
6. Ce rapport. Aucun transfert Studio, aucune modification des corpus, de la grammaire canonique, de True Voice, de B7/B8/B11 ou du kernel.

## Contrat contextuel et frontières

`SENS_SITUATED_CONTEXT_V1` exige exactement : schema, frame_sha256, source_ref, perspective_id, participants (emitter/receiver/narrator), intention, situation, location, culture, times (expression/interpretation/observation/reevaluation), functional_relations, excluded_roles.

Une relation déclarée contient exactement `relation_ref`, `argument_sha256`, `function`, `source_ref`. Elle doit correspondre au frame réel, à son argument et à une fonction autorisée. Source et perspective sont nécessaires pour cette attribution. Il n'existe aucune règle universelle AVEC=INSTRUMENT. Les fonctions contradictoires ne votent pas un gagnant ; une exclusion conflictuelle garde la relation ouverte.

La vue `SENS_CONTEXTUAL_REVIEW_V1` conserve les événements et projections existants, les alternatives, les sélections locales, les blockers originaux, les raisons complètes de semantic_closure et les raisons non adressées. Elle ne retranche de sa vue locale que `oblique_role_unresolved:<id>` exactement lié au contexte. Les références événementielles ouvertes, contradictions et spans inconnus ne sont pas résolus par cette opération.

Limites : 16 fonctions/16 exclusions par contexte ; 60 000 octets de représentation ; au plus 8 snapshots antérieurs, avec rejet explicite plutôt que troncature ; bornes StateEntry B6 conservées. Historique JSON profondément immuable pour une instance. Les empreintes et le chaînage vérifient la cohérence de snapshots fournis, **pas leur authenticité** : un appelant peut reconstruire une chaîne en recalculant ses empreintes. Ce n'est ni une observation exécutée ni une attestation B8.

Les dates doivent être explicites et inclure leur fuseau. Une date d'observation déclarée ne fait pas passer `observation_performed` à vrai. Intention absente = inconnue ; aucune inférence sur l'intention de l'émetteur. Contexte culturel/spatial absent = inconnu.

B6 expose toujours `OPEN` et `EXPLORATORY_CONTEXT_NOT_WORLD_PROOF`. Une entrée contextuelle en erreur n'efface pas le frame original. Aucun enregistrement automatique dans un registre B7, aucune corroboration documentaire ou décision KX108.

## Représentations avant/après

Preuve complète : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\contextual_meaning_20261027\RELATIONAL_BEFORE_AFTER.json`.

| Expression | Avant | Avec contexte explicitement fourni | Ce qui reste non démontré |
|---|---|---|---|
| Préparer une réponse avec l'IA | b1 UNRESOLVED ; quatre lectures possibles | ASSISTANCE_RESOURCE → INSTRUMENT, alternatives gardées | Fonction découverte autonomement, fait ou efficacité de l'IA |
| … avec un collègue | mêmes alternatives | JOINT_PARTICIPATION → CO_PARTICIPANT | Participation réellement observée |
| … avec des informations vérifiées | mêmes alternatives | DOCUMENTARY_CONTENT → INFORMATION_SOURCE | Véracité/attestation des informations |
| … avec prudence | mêmes alternatives | MANNER_OF_EXECUTION → MANNER | Qualité effective de l'action |
| Rédiger une réponse en utilisant un outil | deux événements retenus ; parser classe utilisant FINITE avec entrée lexicale PP | lecture instrumentale possible et lecture concomitante, aucune sélection implicite | Rattachement canonique du gérondif ; le défaut grammatical reste ouvert |
| Préparer une réponse sans l'IA | span sans retenu, analyse canonique ouverte | hypothèse EXCLUDED_RESOURCE avec span source ; missing original gardé | Fermeture canonique du span |

Le marqueur participial provient du texte réel : « en lisant » reste « en lisant », jamais remplacé par « en utilisant ». Le rôle instrumental est une alternative, pas une causalité ni une occurrence affirmée.

## Rejeu opérationnel et brouillons réellement obtenus

Brief : « Rédige une publication LinkedIn expliquant Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ? »

Plan explicite réutilisé du lot précédent : choisir demande répétitive ; préparer brouillon ; relire ; vérifier conformité ; comparer au critère. Trois relations sont fournies dans la fixture : ressource d'assistance pour la préparation, référence de conformité pour observation/décision. Le contexte est construit sur les réalisations grammaticales réelles, sans changer le brief.

Sans ces contextes : `OPERATIONAL_MEANING_UNRESOLVED`, aucun brouillon opérationnel. Sans plan : `OPERATIONAL_CONTENT_UNAVAILABLE`. Avec les contextes : `HYPOTHETICAL_PLAN_ADMITTED`, `verified_fact=false`, `validated_causal_proof=false`, `observations_performed=false`, `MEMORY_WRITE_HOLD`.

Chaque proposition conserve les identifiants de step, empreintes de packet/step, prédicat réel, source grammaticale et, si applicable, révision contextuelle et blockers originaux. Le validateur natif recompose et compare cette filiation. Les phrases gardent les opérations natives du compositeur existant. Aucun contenu n'est ajouté par Qwen.

### V1 — sortie brute

Une petite entreprise utiliserait l'IA pour améliorer son service client.

Elle choisirait une demande client répétitive, préparerait un brouillon de réponse avec l'IA sans données privées, relirait le brouillon avant toute utilisation et vérifierait la conformité de la réponse à la demande.

Elle comparerait la conformité de la réponse à la demande avec le critère proposé pour poursuivre l’essai en cas de conformité ou le modifier dans le cas contraire.

### V2 — sortie brute

Est-ce qu'une petite entreprise peut utiliser l'IA pour améliorer son service client ?

Une petite entreprise choisirait une demande client répétitive, préparerait un brouillon de réponse avec l'IA sans données privées, relirait le brouillon avant toute utilisation et vérifierait la conformité de la réponse à la demande.

Avant de poursuivre, une petite entreprise comparerait la conformité de la réponse à la demande avec le critère proposé pour poursuivre l’essai en cas de conformité ou le modifier dans le cas contraire.

Ces textes restent conditionnels, limités et répétitifs ; ils ne démontrent aucune amélioration stylistique nouvelle. L'amélioration de ce lot est la possibilité de transporter une interprétation contextuelle bornée jusqu'aux propositions et à la composition, sans l'ériger en vérité.

## Tests exécutés et comparaison

Commande type : `python <artefacts>/offline_runner.py <groupe>`, Python Windows existant, pytest sous garde, aucun install. Journaux et JUnit conservés dans `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\contextual_meaning_20261027`.

| Groupe | Avant | Après | Lecture |
|---|---|---|---|
| Nouveaux contextuels | RED initial 27 FAIL | 55 PASS | Contrats étendus avec intégration et négatifs |
| SENS/B6/B7, 208 cas | 186 PASS / 22 FAIL | 186 PASS / 22 FAIL | Mêmes identifiants d'échecs |
| B11/préraisonnement, 28 cas | 28 PASS | 28 PASS | Garde documentaire et C273 préservées |
| Régression élargie, 553 cas | 529 PASS / 24 FAIL | 529 PASS / 24 FAIL | Mêmes identifiants d'échecs |
| Contrats opérationnels historiques, 52 cas | référence précédente 43 PASS / 1 FAIL / 8 ERROR | 43 PASS / 1 FAIL / 8 ERROR | Pas de nouvelle référence avant ce lot ; fixture sans contexte toujours bloquée |
| Contrats nominaux, 44 cas | référence précédente 43 PASS / 1 FAIL | 43 PASS / 1 FAIL | Gérondif canonique encore non résolu |

Les suites se recouvrent : ne pas additionner ces nombres en total unique. Les dix FAIL historiques producteurs ne constituent pas la référence complète du checkout actuel ; les 24 FAIL avant/après et les 22 FAIL SENS sont explicitement conservés. **Pas de GREEN global.**

Négatifs nouveaux : relation non liée au frame/argument ; source absente ; fonction inconnue/autorité ajoutée ; intention inventée ; date non explicite ; alternatives incompatibles ; exclusion conflictuelle ; frame contradictoire ou missing ; référence événementielle non résolue ; historique altéré ou hors borne ; contexte transformant « informations vérifiées » en fait ; portée/packet faux ; provenance ou qualification modifiée ; proposition Qwen ; connaissance véritablement inconnue ; HOLD/BLOCK ; plan absent ; requirement mal typé.

Le test de pipeline exige explicitement la conservation des cibles C273 et du refus `PRE_REASONING_UNRESOLVED_SYMBOL`, même quand le snapshot natif contient un brouillon admissible sous hypothèses. Aucune assertion inconnue n'a été autorisée pour obtenir un PASS.

## Conditions d'exécution et contrôle indépendant

Les 55 nouveaux tests : 0 tentative réseau, 0 tentative écriture source, 0 subprocess ; corpus SQLite en lecture seule. Les suites historiques tentent certains accès : B11 3 réseau/3 écritures ledger bloqués ; régression élargie 37 réseau/43 écritures source bloqués, 0 subprocess. Aucun de ces accès n'a été autorisé par la garde ; ces tests ne démontrent donc pas un runtime intégral dépourvu de tentatives d'effets.

Revue indépendante en lecture seule : comparaison des listes FAILED avant/après, XML et compteurs de garde ; revue des frontières contextuelles et du raccord pipeline. Le marqueur participial incorrect signalé en revue a été corrigé et couvert par un contre-exemple. L'inversion en mémoire des quatre ajouts au pipeline restitue son empreinte initiale `f68374f88a9270a5320a727dd174c22e0c5ebd1b7e0dd62e7805cc3118aa9200` : le WIP B11 antérieur est conservé.

## Préservation et empreintes

`final_verification.json` contient les hashes des cinq fichiers source/test et les deltas. Cartes B7, B8, B11, periphery/language inchangées ; french_grammar, native_realization et compositeur inchangés. Les modifications concurrentes initiales n'ont pas été remises à zéro. Deux nouveaux chemins concurrents apparaissent au status final (document de transport B11 et test HTTP B11) : ils n'ont pas été modifiés par ce lot.

Studio : 3 803 empreintes identiques ; manifeste `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc` ; checkpoint déployé `cbad01257c027e5861a1c0610d418dfd02fc8342` ; 1 537 fichiers vérifiés, zéro différence. Aucun runtime Studio/Brody modifié ou redémarré. Aucun commit/push/merge/reset/publication.

## Limites et prochaine action unique

HOLD maintenu pour la découverte autonome d'un contexte/plan, le rattachement grammatical canonique de certains participes et spans sans, les assertions inconnues et le responder public quand C273 l'exige. La vue contextuelle ne ferme pas une inconnue lexicale/conceptuelle ou factuelle. Le transport HTTP de ce contexte n'a pas été ajouté. L'authenticité des contextes/snapshots déclarés n'est pas démontrée.

Prochaine action unique : **diagnostiquer le raccord entre les cibles C273 encore ouvertes et les dépendances effectives des propositions opérationnelles**, en lecture seule, à partir des deux snapshots PIPELINE_V1.json et PIPELINE_V2.json conservés par le probe hors réseau ; ne pas supprimer le guard, ne pas relancer le runtime. Aucun autre chantier lancé.

FAIT : quatre sources raccordées, 55 tests ajoutés, brouillons contextuels V1/V2 produits hors réseau.

PROUVÉ : alternatives/provenance/bloqueurs conservés, refus négatifs testés, aucun nouveau FAIL dans les suites comparées, Studio et ses 1 537 fichiers déployés inchangés.

INCERTAIN : interprétation autonome, authenticité du contexte fourni, aptitude runtime/public à délivrer ces nouveaux brouillons.

RESTANT : frontière C273/public, anomalies historiques, gérondif canonique et génération autonome du plan.

STOP — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE.
