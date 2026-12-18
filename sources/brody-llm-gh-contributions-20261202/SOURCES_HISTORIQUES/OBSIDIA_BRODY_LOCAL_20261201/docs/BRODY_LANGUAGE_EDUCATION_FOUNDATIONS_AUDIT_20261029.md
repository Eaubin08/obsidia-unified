# Brody — audit des fondations structurelles du langage et de l’éducation

29 octobre 2026 — READ_ONLY sur les sources et configurations ; NON_FREEZE.

Mode : READ_ONLY · Layer principal : DOCS · Scope : LANGUAGE / GRAMMAR / SENS / B6-B7 / B11 / CALIBRATION / EDUCATION · Risk : MEDIUM.

**Aucune réparation n’a été effectuée pendant cet audit.** Les règles KX108, C273/C274/C275, B8, les corpus et les tests historiques sont inchangés. Aucun HTTP, redémarrage, entraînement, writer mémoire ou transfert Studio. Les seuls nouveaux fichiers sont ce rapport et les instruments/preuves nécessaires à l’audit dans le répertoire d’artefacts indiqué en annexe.

## 1. Conclusion exécutive et réponses aux douze questions

Brody possède un socle structurel réel, des corpus FR/EN réellement interrogés, des contrats de contexte et de prudence élaborés, ainsi qu’un banc éducatif expérimental sur une autre branche. **Il n’est donc pas exact de décrire le système comme dépourvu de grammaire, de structure ou d’éducation.** En revanche, la distinction entre analyses morphologiques possibles et fonction effective dans la phrase n’est pas suffisamment stabilisée. Elle produit des faux prédicats, puis des rattachements et attributions incorrects. Certaines erreurs ne bloquent pas `UtteranceFrame.closure`.

Ce constat vient de représentations exécutées hors réseau sur le WIP courant, et non d’une extrapolation des seuls échecs du scénario service client. Le problème prioritaire n’est pas le manque de mots dans un dictionnaire : des lectures concurrentes disponibles sont insuffisamment arbitrées ou explicitement laissées ouvertes avant la construction du cadre. Les pertes de portée, de référence et d’attribution ne se réduisent toutefois pas toutes à ce problème lexical.

| Question | Réponse étayée et limite |
|---|---|
| 1. Représentation structurelle générale ? | **Socle structuré réutilisable, couverture partielle.** `PredicateUnit`, `Argument`, relations, enchâssement, coordinations, portées et modificateurs existent [S1–S3]. Pas un arbre général de tous groupes et énoncés. Les phrases averbales ne peuvent fermer ce contrat sans unité. |
| 2. Nature et fonction distinguées ? | **Dans les contrats, oui ; dans la sélection grammaticale, insuffisamment.** POS du corpus et rôles sont séparés, mais `lexicon.lookup()` retient des verbes homographes ; `_is_verb()` et `_subject_before()` ne préservent pas toujours la lecture nominale/pronominale [S1,S4,P]. |
| 3. Hiérarchie correcte ? | **Démontrée dans certains sous-domaines**, notamment `REPORTS` avec polarité séparée et enchâssement. Dégradée sur des noms propres, relatives, compléments et coordinations ; plusieurs cadres incorrects ferment [P]. |
| 4. Portée, négation, modalité, interrogation ? | **Partiellement implémentées et testées historiquement.** Deux négations de discours sont distinguées dans les sondes ; quantification et modalité copulative ne le sont pas suffisamment. « nécessairement » devient ici un objet nominal ; pas une représentation de portée adéquate [P]. |
| 5. Locuteurs/destinataires/narrateurs ? | **Attribution descriptive et participants déclarés présents.** Pas d’identification autonome générale démontrée. « Le narrateur affirme… » porte `REPORTS`, mais plusieurs exemples avec Marie/lui sont mal analysés [S7,P]. |
| 6. Références conversationnelles ? | **Résolution intra-énoncé bornée, événements et session partiels.** Révision annotée et isolation de session existent ; correction brute T4 et continuité des cinq tours restent HOLD [S7,S9,H]. |
| 7. Figures de style ? | **NOT_FOUND comme analyseur textuel dans le périmètre recherché.** P155 est documentation et prédicat formel conditionnel d’analogie, pas détecteur de métaphores [S13]. |
| 8. Rimes/mètres/versification ? | **NOT_FOUND dans les moteurs Python et branches examinés.** Les définitions lexicales et l’élision orthographique ne constituent ni phonologie ni métrique [S13,P]. |
| 9. Corpus utilisés ? | **Oui, appels et lectures effectives démontrés.** Deux interfaces consomment la même base avec garanties différentes ; corpus Claude de même taille mais empreinte différente. Les compteurs de métadonnées ne sont pas les comptes réels des tables [C]. |
| 10. Éducation/apprentissage existants ? | **Oui : paquets de leçons, scoring, banc Teacher/Examiner et élèves sandbox.** Ils ne démontrent pas l’apprentissage d’une règle grammaticale par le responder public [E]. |
| 11. Généralisation à l’inédit ? | **Mécanismes et tests de généralisation présents ; maîtrise générale non démontrée.** Les 42 sondes ne sont pas un examen indépendant aveugle. Le banc Oxygen dispose de contrôles utiles mais rapporte aussi absence d’acquisition et limites de validation [E,P]. |
| 12. Fondations avant calibration multitour ? | Stabiliser POS→fonction et couverture de contenu ; portées et attributions ; références/corrections contextualisées ; puis mesurer la réutilisation et le transfert. Ne pas forcer T3 ou attribuer une préférence depuis « robot » [R]. |

**Verdict : FOUNDATION_PARTIAL — STRUCTURAL_SELECTION_GAPS_OBSERVED — EDUCATION_EXPERIMENTAL — MULTITURN_HOLD — NO_GLOBAL_GREEN.**

## 2. Périmètre, états Git et sens des statuts

Racines :

- `R` = `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`.
- `L` = `C:\Users\User\Desktop\obsidia-claude-linguistique`.
- `Q` = `C:\Users\User\Desktop\OBSIDIA_WORK\obsidia-recovery-a-shazam34`.
- `S` = `C:\Users\User\obsidia-studio`.
- `A` = `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\language_foundations_20261029`.
- `H` = dossier frère `faire_constructions_20261029`, preuves du lot précédent.

Les chemins de code ci-dessous sont relatifs à R, sauf mention L/Q/S. Ils identifient le **WIP observé**, pas nécessairement le blob du HEAD. Les lignes sont des repères de lecture au 29 octobre, non des identifiants immuables.

| Dépôt/worktree ou référence | Branche / HEAD | État et intérêt |
|---|---|---|
| R | `feat/jarvis-advanced-obsidia-integration-v0` / `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa` | WIP important, dont grammaire, primitives, projection, B11, route et modules non suivis de calibration/composition. Snapshot complet `A/before.json`. Les résultats ne certifient pas le seul commit. |
| L | `feat/claude-linguistic-repair-m42-v0` / `d6a5cf0697f5dcd44019bd5aef41dc36b1d2ba57` | Un WIP documentaire relevé : `docs/education/oxygen_r4/R4_4_DEV_EXPLORATORY_DEVIATION.md` (+1 ligne). Corpus et banc éducation lus sans modification. |
| Q | `recovery/a-shazam-34-trees-v0` / `21ab454a177278991903613e1471a7f9ba483403` | Clean au relevé. Sert à vérifier les mécanismes Shazam, sans en faire une capacité d’apprentissage linguistique. |
| S | `main` / `d6901e173fef56beb9328f7500dc6c51244742d2` | Clean au relevé initial ; 69 fichiers suivis hachés. Pas de transposition des anciens états WIP de Studio au présent. |
| Référence `main` du producteur | `553df13d7bc8746ba582649d08a07a7f1478d081` | Pas des fichiers `app/semantic/lattice/french_grammar.py` et `primitives.py` aux chemins interrogés. Cela ne prouve pas l’absence de tout prédécesseur ailleurs. |
| Référence `exp/semantic-grammar-cognitive-lattice-v0` | même SHA `553df13d…` | Même observation de chemins ; l’intitulé de branche ne prouve pas la présence du moteur actuel. |

`git ls-tree` démontre que les branches Claude et Jarvis partagent le blob grammatical commité `600b26a2abf112084a3ecc8b43cd67919751afee` et le blob primitives `575f6cafbaafcef0b87e8bd25a1055b7f6d5b3a6`. Le travail courant de R diffère : `git diff --numstat` relève notamment 378 ajouts/20 suppressions dans la grammaire, 8/3 dans les primitives et 24/1 dans l’adaptateur SENS. Les nombres sont des états, pas une appréciation de qualité. Le corpus lattice est présent dans le HEAD Jarvis (`be47ac3cfaace6df2d54cb033cebcf15ea6b8436`). La calibration session est non suivie dans ce HEAD, mais réellement présente et consommée dans le WIP offline.

Le blob Shazam `af05f37adbe1087afa8b8ce3b07c1631d8234c57` est partagé aux références interrogées. Tous les worktrees du dépôt ont été listés ; la lecture approfondie a été limitée aux trois racines linguistiques/cognitives ci-dessus, aux références citées et au consommateur Studio. **Ce rapport n’est pas une couverture exhaustive de chaque dépôt et branche Obsidia.** Aucun fetch ni changement de référence.

AGENTS.md a été lu. Les références locales `.Codex/context/CURRENT_FOCUS.md`, `MODULE_MAP.md`, `PROTECTED_SCOPE.md`, `.Codex/memory/SCRATCH.md` et le skill `read-only-inspector` sont absents aux chemins indiqués ; aucune doctrine ou implémentation manquante n’a été inventée. Le seul rapport demandé ne modifie aucun de ces fichiers.

### Statuts employés

- `DOCUMENTED` : décrit dans un document, pas une capacité déduite de son nom.
- `SPECIFIED` : contrat/critère explicite ; ne signifie pas exécuté.
- `IMPLEMENTED` : fonctions et données opérationnelles inspectées.
- `TESTED` : toujours qualifié **exécuté ici**, **exécuté au lot précédent**, ou **test présent seulement**.
- `INTEGRATED` : appelant effectif identifié, en précisant offline, route ou helper.
- `RUNTIME_VERIFIED` : réservé à une preuve de service conservée et contextualisée ; **aucun nouveau runtime HTTP n’a été vérifié ici**.
- `NOT_FOUND` : absence de mécanisme retrouvé dans les chemins/branches recherchés, pas absence universelle.
- `UNKNOWN` : preuve insuffisante. Un HOLD justifié n’est pas automatiquement une erreur.

## 3. Carte de l’existant et registre des preuves de code

| ID | Code / fonction / contrat | Appelant ou test concret | Constat |
|---|---|---|---|
| S1 | `app/semantic/lattice/french_grammar.py:179` `_tokenize`, `:249` `_disambiguate_nominal_context`, `:378` `_is_verb`, `:1598` `_segment`, `:1991` `_subject_before`, `:2042` `_build_drafts`, `:2471` `_objects_for`, `:2608` `parse_utterance` | S5, S9 ; tests `test_semantic_grammar_regressions.py`, `test_faire_constructions.py`, `test_session_grammar_degree_object.py` | Analyse déterministe contextualisée, clauses internes puis graphe. Pas uniquement une liste de phrases, mais sélection morphosyntaxique incomplète. |
| S2 | `app/semantic/lattice/primitives.py:118` Argument ; `:129` PredicateUnit ; `:194` LatticeRelation ; `:206` CoordinationRef ; `:234` OperatorScopeRef ; `:251` ParticipantConfigurationRef ; `:269` MannerRef ; `:296` ObliqueArgumentRef ; `:316` UtteranceFrame | Sérialisation S5 ; `tests/test_semantic_lattice_primitives.py` | Source, spans, rôles et hypothèses séparés ; fermeture booléenne ne vérifie pas toute interprétation linguistique. |
| S3 | `app/semantic/lattice/semantic_closure.py:45` `semantic_closure` ; `ir_projection.py:36` `governable_summary` | S5 ; `tests/test_b6_sens_adapter.py`, `test_unresolved_governance_scope.py` | Fermeture sens, index événements, cibles rapportées, conflits ; projection gouvernable réduite, pas remplacement du frame complet. |
| S4 | `app/semantic/lattice/lexicon.py:417` `lookup`, `:475` `predicate_of` ; deux `lexical_corpus.py` détaillés §5 | S1 et `native_realization.py:67` | Morphologie attestée n’égale pas sens résolu ; fallback ne transporte que certaines analyses verbales Morphalou vers le lexique du parseur. |
| S5 | `app/harness/state_explicit/sens_adapter.py:27` `serialize_frame`, `:44` `sens_state_entries`, `:94` `contextual_sens_entry` ; `context_assembly.py:70` `assemble_context` | `app/integration/cognition_shadow_memory_v0.py:46`, route `apps/obsidia_api/routes/brody.py:865–869` | SENS→StateEntries→B6→B7 ; vue contextualisée séparée, OPEN ; omissions et inconnues transportées. |
| S6 | `app/cognition/b7/contracts.py:34`, `validation.py:134` `_check`, `:213` `_derive`, `:249–310` émission/admission | `tests/b7/test_b7_semantic_validation_remediation.py`, `test_b7_b6_interop.py` | Validation de contenu/provenance bornée, registre d’émission process-local. Un dictionnaire forgé n’est pas contexte accepté. |
| S7 | `french_grammar.py:4453` `_resolve_references` ; `event_reference_resolution.py:148` `resolve_explicit_event_references` ; `event_coreference.py:25` statuts ; `review_join_v1.py:280` `contextualize_review` | `test_event_coreference.py`, `test_explicit_event_reference_resolution.py`, `test_contextual_meaning_brody.py` | Intra-frame nominal/événementiel ; participants déclarés ; historique même expression hashée, pas coréférence intertour générale. |
| S8 | `apps/obsidia_api/brody_pre_reasoning_adapter.py:44`, `:147–177`, `:229–265` ; `brody_real_response_pipeline.py:257–318` | `test_c273_editorial_dependencies.py`, `test_brody_lexical_corpus_qualification_connection.py` | Lexique, concept, fait et dépendance conservés séparément ; C273 n’est pas fermé par attestation de mot. |
| S9 | `apps/obsidia_api/brody_user_expression_calibration.py:91` `calibrate_user_expression`, `:270` `calibrate_session_expressions` ; `brody_editorial_composition.py:949,:993` | `tests/test_brody_session_calibration.py:31,:49,:75,:94,:243,:249` | Texte brut et candidats conservés ; scope et session ; intégration offline opt-in, pas route publique de session démontrée. |
| S10 | `brody_operational_proposition_adapter.py:159` `derive_contextual_operational_plan`, `:308` `construct_observable_criteria`, `:413` `explore_observable_dimensions` | `test_brody_contextual_operational_planning.py`, `test_brody_observable_criteria.py`, `test_brody_exploratory_dimensions.py` | Exploration≠critère sélectionné≠observation≠résultat ; pas plan autorisé depuis plausibilité. |
| S11 | `app/cognition/b11/evaluator.py:32`, `:159–166` ; `brody_observation_adapter.py:40` ; `brody_independent_evaluator.py:153,:359–369` | `tests/b11/test_b11_competence_calibration_red.py` | Trace, conformité et compétence séparées ; projections UNKNOWN_COMPETENCE, pas preuve d’apprentissage. |
| S12 | `app/semantic/lattice/native_realization.py:67` `realize_semantic_relation` ; `brody_true_voice_adapter.py:2379` `realize_session_preference_questions` | Tests corpus natifs, compositeur V1/V2, session C275 | Réalisation depuis propositions et contrats. True Voice ne sélectionne pas une intention et ne crée pas une preuve. |
| S13 | `periphery/OBSIDIA_V4_STRUCTURED_FULL/03_PEPITES_161/P155__Metaphore_analogie.md` ; `proofs/lean/Obsidia/LegacyPeripheral/P155_Metaphore_Analogie.lean:4–25` | Aucun appelant de reconnaissance textuelle retrouvé | Description À_FORMALISER et booléens structure_preserved/mapping_valid ; ne détecte pas métaphore, ni rime. Lean non compilé ici. |
| S14 | `periphery/cognitive_trees/shazam_cognitif.py:13,:24,:44` | `brody_tree_signal_packet.py:107`, `routes/x108.py:125`, tests `periphery/test_shazam_cognitif_context_only.py` | Reconnaissance de motifs depuis vecteur34 ; context_signal_only, can_decide=false, can_emit_act=false. |

### Parcours réellement raccordés, sans chaîne unique imposée

```text
surface → tokenisation / lexique / choix contextuels → clauses / prédicats / relations
                   ↓                                           ↓
        corpus morphologique                          UtteranceFrame + inconnues
                                                              ↓
             contexte déclaré ↔ review contextualisé      SENS / StateEntries
                                                              ↓
snapshot mémoire readonly précompté ───────────────────────→ B6 / E11 → B7
                                                              ↓
                     préraisonnement / dépendances ↔ Brody réponse / composition
                                                              ↓
                                                  True Voice / contrat public

offline opt-in : tours fournis → calibration de session → exploration / questions attribuées
autre branche : exemples + corrections → élève sandbox → examens séparés / critères Oxygen
```

Le schéma montre des raccordements inspectés, pas une nouvelle architecture. Calibration et revue interviennent selon l’entrée et la tâche. Ni la présence d’une flèche dans ce schéma ni un test de helper ne certifient un service ou une boucle d’apprentissage complète.

La route Brody contient un raccord B7/M41 spécifique (`routes/brody.py:1059–1150`) : deux candidats sont validés dans `_res1/_res2`, puis les hypothèses M41 sont créées sans condition sur ces verdicts. Elles restent `advisory_only=True`, sans candidat dominant. Ce code ne démontre pas une résolution B7 admise ni une connaissance acceptée. **Ne pas promouvoir sa présence en compétence autonome.**

## 4. Nature des mots, structure, hiérarchie et portée : résultats exécutés

### 4.1 Méthode et limites

Trois instruments externes au code produit ont été exécutés avec le Python existant, `-B`, la garde offline du lot précédent, connexions SQLite forcées `mode=ro/query_only`, réseau/processus/écritures source bloqués et lectures de sessions privées interdites :

1. `A/structural_probe.py` : **42 énoncés**, frames complets dans `STRUCTURAL_PROBES.json`, résumé dans `STRUCTURAL_SUMMARY.json`. **0 exception ; 20 cadres closure=true et 22 ouverts. Ces nombres ne sont pas des scores PASS/FAIL.** Une fermeture peut être erronée, et une ouverture peut être prudente et correcte.
2. `A/lexical_control.py` : **14 formes lexicales** et **4 paires de contrôle** avec le corpus réel puis une indisponibilité simulée dans le seul processus de sonde. Aucun fichier corpus n’a changé. Les 8 appels de parsing servent à isoler la contribution du fallback, pas à proposer la suppression du corpus.

3. `A/b6_probe.py` : **6 passages par `sens_state_entries`**, quatre défauts et deux témoins ; sorties dans `B6_PROBES.json`, pas de packet positif fourni artificiellement.

Au total : **56 appels locaux au parseur** (42 directs,8 contrôles,6 via adaptateur), zéro HTTP. Les 14 consultations lexicales sont distinctes de ce compteur. Les 42 énoncés sont des contrastes choisis pour diagnostic, dont ceux de la mission, et non un jeu d’examen secret. Les gardes des trois instruments ont compté zéro tentative réseau, subprocess, écriture source ou lecture privée ; une connexion SQLite readonly par instrument. Le corpus présent est donc réellement utilisé, mais son usage est protégé par le harness pendant cette mesure, pas démontré readonly par tous ses consommateurs de production.

### 4.2 Premier défaut transversal : attestation morphologique → fonction syntaxique

`lexicon.lookup:437–470` transforme les analyses verbales Morphalou en listes de traits, y compris pour les formes ayant aussi un usage nominal ou pronominal. `predicate_of:475` fournit un prédicat en majuscules pour un lemme non décrit dans LEMMAS. `_is_verb:378–410` contient des exceptions contextuelles, mais les déterminants le/la/les peuvent être traités comme clitiques devant une analyse verbale. `_subject_before:1991–2021` n’extrait pas un sujet nominal ordinaire si le token possède déjà des analyses verbales. Ainsi un corpus riche peut augmenter le nombre de candidats sans que le choix de leur fonction soit maîtrisé.

Constats actuels :

- « Seuls les employés peuvent répondre aux clients. » → faux prédicat `EMPLOYER`, sujet `seuls`, et pronom objet `les` relié à `clients` ; `closure=true`.
- « Marie affirme que Paul a raison. » → `MARIER` impératif puis `SAY` sans sujet, sans la relation rapportée attendue ; `closure=true`.
- « Je lui ai dit que tu avais raison. » → `LUIRE`, `SAY`, `TAIRE`, alors que lui/tu sont ici des pronoms ; `closure=true`.
- « Pas maintenant. » → `MAINTENIR` participe positif, `closure=true`.
- « Le livre de Marie est rouge. » → `LIVRER` impératif, `le` pronom autorésolu vers Marie ; `closure=true`.

Le contrôle d’indisponibilité fait disparaître respectivement les prédicats parasites : `[EMPLOYER,RÉPONDRE]→[ABLE]`, `[LUIRE,SAY,TAIRE]→[SAY]`, `[MAINTENIR]→[]`, `[LIVRER]→[]`. Cela **étaye causalement la contribution du fallback morphologique dans ces quatre cas**, sans démontrer que les frames sans corpus deviennent corrects. La perte de RÉPONDRE le rappelle : retirer une ressource n’est pas la correction proposée.

**Vérification du raccord SENS/B6 exécutée** : les quatre phrases « Seuls les employés… », « Marie affirme… », « Je lui ai dit… » et « Pas maintenant » atteignent `status=KNOWN`, `state_type=SENS_FRAME` dans l’adaptateur réel. Le témoin « Je ne dis pas qu’il ment » est également KNOWN, tandis que « Il est possible qu’il vienne » est OPEN. Le sérialiseur conserve les cadres incorrects ; il ne les répare pas. Cette observation situe le défaut au-delà de la seule propriété `frame.closure`, sans démontrer un ALLOW final de Brody ou KX108. KNOWN est ici un état descriptif de SENS, pas une connaissance factuelle vérifiée. Un transport exhaustif peut fidèlement transporter une analyse fausse.

Le lot « faire » a stabilisé des situations précises sans régler cette frontière générale. Les règles locales existantes doivent être réexaminées comme choix de POS/fonction en contexte, pas étendues par une liste d’exceptions pour employés/Marie/lui/maintenant.

### 4.3 Hiérarchie, négation, modalités : réussites et pertes distinctes

- **Discours rapporté** : « Je ne dis pas qu’il ment » garde SAY négatif, MENTIR positif sous SAY et REPORTS. « Je dis qu’il ne ment pas » garde SAY positif et MENTIR négatif. Distinction exécutée et conservée.
- **Souhait** : « Je ne veux pas qu’il parte » reste ouvert avec `negated_scope_open:u2`. « Je veux qu’il ne parte pas » porte WANT positif, PARTIR négatif, WANTS et ferme. Ce n’est pas la même analyse ; la première ouverture est une réserve explicite, pas automatiquement un bug.
- **Quantification** : les deux phrases « Tous les employés ne peuvent pas répondre » / « Tous les employés peuvent ne pas répondre » portent dans le résumé prédicatif le même RÉPONDRE négatif sous ABILITY_OR_PERMISSION et le même EMPLOYER parasite. Raw, positions et normalisation diffèrent ; **la projection observée ne préserve pas assez la distinction de portée**. Les erreurs lexicales empêchent d’isoler toute la doctrine modale à partir de ce seul couple. Aucun quantificateur universel à portée structurée n’est établi par ces résultats.
- **Nécessité** : NEED négatif + ARRIVER positif reste ouvert ; avec « nécessairement », ce mot est représenté comme objet NP, pas comme opérateur. « Il faut que ça n’arrive pas » porte NEED positif, ARRIVER négatif et une relation étiquetée WANTS. Le lexème NEED est conservé, mais ce lien ne constitue pas à lui seul une représentation générale de l’obligation/interdiction.
- **Possibilité** : les trois structures « Il est possible… » ne produisent pas d’unités analysées dans les sondes. Deux rendent une raison de contenu enchâssé non analysé ; la négation de possible laisse `closure=false` sans blocker textuel. C’est une limite de couverture et d’explicabilité, pas une résolution.
- **Question/demande indirecte** : « Pourrais-tu lancer le test ? » atteint un cadre structuré ; `_ability_speech_act` distingue demande possible et interrogation. Le même schème appliqué à « Tu pourrais fermer la porte ? » est perturbé par TAIRE/PORTER. La compétence pragmatique existe mais dépend de la bonne analyse en amont. Elle ne délivre jamais à elle seule une autorisation d’action.

Les structures de coordination, relatives, complétives, temporelles et conditionnelles ont des règles et des tests dédiés, et ne sont pas absentes. Les exemples « Le livre que Marie lit… », « Paul marche et Marie chante » ou « Si Paul répond, Marie attend » montrent néanmoins qu’une hiérarchie disponible peut être construite sur les mauvais prédicats. Une part des échecs de SENS/index peut être consécutive à cette première dégradation.

### 4.4 Fonctions grammaticales et modes : périmètre honnête

Les modes/traits indiquent FINITE, IMPERATIVE, INFINITIVE, PARTICIPLE, GERUND, avec temps/aspect et modalité. Le corpus distingue mood, tense, person, number, gender, POS. Le lexique interne distingue plusieurs classes de verbes de gouvernance et de rapport. Il ne faut pas en déduire que tous accords, modes et portées sont maîtrisés : fusion de traits d’analyses et sélection syntaxique doivent être validées séparément. Les formes irrégulières sont disponibles, la dérivation et les homophones ne constituent pas une inférence phonologique démontrée.

Arguments nommés/obliques/modificateurs possèdent un contrat explicite, mais il n’existe pas ici un inventaire général d’arbres de groupes adjectivaux, adverbiaux, participiaux et d’appositions. Adjectif lexical présent ≠ analyse attributive correcte ; « Cette personne est un robot » et son contraste littéral « Ce robot est une machine » restent non analysés dans les sondes.

## 5. Corpus : inventaire réel, provenance et consommateurs

### 5.1 Base linguistique principale

Chemin exact : `R/data/linguistic_corpus/lexicon.db` ; SQLite ; **555 843 584 octets** ; SHA-256 mesuré `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`.

Comptages SQL exécutés directement en readonly pendant cet audit :

| Source et version déclarées | Langue/couverture | lemmas | inflections | senses |
|---|---|---:|---:|---:|
| morphalou_3_1 — Morphalou 3.1, 06/2016 | FR POS/conjugaisons/morphologie | 159182 | 976427 | 0 |
| unimorph_fra — UniMorph 4.0/master | FR flexions | 0 | 261309 | 0 |
| unimorph_eng — UniMorph 4.0/master | EN flexions | 427464 | 652091 | 0 |
| wordnet_exc — WordNet 3.0 | EN irréguliers | 0 | 3012 | 0 |
| oewn_2025 — Open English WordNet 2025 | EN définitions/synsets | 0 | 0 | 185129 |
| thes_fr — Dicollecte 7.0 | FR synonymes | 0 | 0 | 37205 |
| xmlittre_fr — XMLittré/Gannaz | FR définitions historiques | 76488 | 0 | 77053 |
| freedict_fra_eng — FreeDict TEI | FR→EN gloses | 0 | 0 | 8505 |
| **TOTAL réellement compté** | | **663134** | **1892839** | **307892** |

Répartition langue : lemmas FR235670 / EN427464 ; inflections FR1237736 / EN655103 ; senses FR122763 / EN185129. Les langues des gloses ne doivent pas être assimilées à des textes de compréhension bilingue complète.

`MANIFEST.json` (5292 octets) : date générée `2026-10-17T08:53:00Z`, 8 sources, versions, licences déclarées et empreintes. SHA `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1`. Les licences sont ici des déclarations locales, sans nouvelle vérification externe.

`INGESTION_REPORT.json` (4360 octets) et metadata annoncent **843969 lemmas / 2002724 forms / 307892 senses**. Ces valeurs ne sont pas les comptes réels actuels. Une déduplication est plausible mais non démontrée comme explication complète. Ne pas annoncer les comptes d’ingestion comme volume unique actuel.

`PRE_REASONING_CORPUS_PIN_V1.json` (1031 octets) épingle la source `d4e93f994155a9bec26cc53c6ea5dc9a781bd71a`, blob `72b991a34fc403f1421f720227db7a1689c10f89`, scope `LEXICAL_ATTESTATION_ONLY_NOT_SEMANTIC_RESOLUTION_OR_VERIFIED_FACT`. `DOWNLOAD_MANIFEST.json` (3416 octets) est une trace d’acquisition, pas une preuve de chaque sens. Aucun téléchargement dans ce lot.

### 5.2 Deux interfaces de consommation

| Interface | Fonctions et consommateurs | Garanties constatées / limite |
|---|---|---|
| `periphery/language/lexical_corpus.py:42,:71,:151,:215,:334,:385` | corpus_identity, connexion, lookup, réalisation, senses, is_known_lexical_item ; `lexical_calibrator.py:240–263`, préraisonnement | Pin, manifeste, taille, hashes, mode=ro/query_only ; type de sens et verified_fact=false. |
| `app/semantic/lattice/lexical_corpus.py:36,:102,:166,:285` | Connexion/lookup/réalisation/sens ; lexicon, grammaire, native_realization | Connexion standard `sqlite3.connect(str(DB_PATH))`, pas de pin ni mode=ro ici. Pas de champs kind/verified_fact dans SenseDefinition. Aucune écriture effective observée ; ouverture permissive et qualification différente sont les constats. |

Certaines branches grammaticales récentes vérifient en plus `periphery.corpus_identity()`. Cela ne rend pas rétroactivement homogènes toutes les consommations lattice. Harmoniser ces garanties est un **raccord de contrat à examiner**, pas une raison de recopier ou reconstruire la base.

Tests existants : `tests/integration_cognition/test_brody_real_lexicon_and_corpus_red.py:38,:91,:133,:146,:174,:217,:331,:383,:417` (comptes, paradigmes, catégories, définitions, réalisation, limites, installation propre, influence publique) ; `tests/test_brody_lexical_corpus_qualification_connection.py:24–84,:111–157` (scope lexical/factuel, absence, pin, readonly, ambiguïtés, HOLD/BLOCK, contradictions, hash). **Inspectés, pas réexécutés ici.**

### 5.3 Autres ressources et duplication

- `L/data/linguistic_corpus/lexicon.db` : même taille **555843584**, SHA **différent** `0a58bdb4c9094f06aaa92f3c545a9c9ef411eeeb4daf52f06b54c191e2eca16a`. Manifeste SHA `be59f8d64c9bda616fabfc672f42bea844d43b8a8179f29b562ff4f990d91644`. Le corpus Claude ne doit pas être tenu pour copie identique. Comparaison exhaustive des lignes entre bases non effectuée.
- `Q/data/linguistic_corpus/lexicon.db` : absent à cet emplacement contrôlé ; aucune conclusion sur toutes les ressources de Q.
- `R/_source_packs/REVERSE_OS_INTERLANGUAGE_CANON_V1/evidence/reverse_os_interlanguage_canon_v1.json` : JSON **12593 octets**, **50 concepts**, 9 axes de transduction, 12 éléments d’alphabet IR ; SHA `5df672eeb8c354747dcece451c118e9654622a334d7cf9487929df24d657bded`. Chargé par `periphery/language/lexical_calibrator.py:10–23,:79` ; calibrage lexical/bornes d’autorité, pas corpus syntaxique général.
- Lexique interne `app/semantic/lattice/lexicon.py` : tables de lemmes, conjugaisons et traits générés ; version par code/Git+WIP, distincte du corpus SQLite. Consumer S1. Ne pas l’assimiler à une base acquise par apprentissage.
- `tests/semantic_grammar_matrix.py` et familles de tests SENS : **exemples d’évaluation/développement**, non corpus automatiquement appris par le responder.
- Packs éducatifs `.local_freezes/BRODY_ENRICHED_EDUCATION_PACK_V1_FREEZE_20260617_124000` : chemin attendu par l’adaptateur readonly, **absent au contrôle local**. Métadonnées MISSING acceptées par certains tests ne démontrent pas le contenu disponible.
- Les matériaux Teacher/Examiner Oxygen sont sur L et nécessitent notamment examens privés ; ils n’ont pas été ouverts ni exécutés. Ne pas les absorber en corpus de production.

La base ne comporte pas de tables de phonèmes, syllabification, prosodie ou corpus de vers annotés dans le schéma interrogé (`metadata/sources/lemmas/inflections/senses`). Le stockage d’un mot « alexandrin » ou d’une définition historique ne démontre pas une compétence de scansion.

## 6. Références, énonciation et dialogue : continuités et lacunes

`_resolve_references` établit des références objets intra-énoncé avec accord, unicité et ambiguïtés ; il ne se réduit pas au dernier mot rencontré. `event_reference_resolution.py:1–24` borne explicitement son champ aux démonstratifs nominaux événementiels du même frame : pas de pronoms génériques, mémoire, graph ou cross-message. Métadonnée `cross_message=false:306`. Les statuts de coréférence ne donnent un target_event qu’à une référence résolue. Ces capacités sont réelles mais distinctes d’une compréhension globale de dialogue.

La contextualisation SENS (`review_join_v1.py:280–408`) reçoit perspective, intention sourcée, participants `{emitter,receiver,narrator}`, contexte et temps. Elle garde lectures possibles, limites, hash et références. L’historique exige la même `expression_sha256:400` : réviser le contexte d’une expression n’est pas déjà résoudre la référence entre cinq expressions différentes. Le code ne remplit pas fictivement les participants inconnus.

Les six phrases d’énonciation demandées ont été exécutées et figurent en annexe. « Le narrateur affirme que le personnage ment » représente correctement SAY(narrateur)→REPORTS→MENTIR(personnage) dans le domaine testé. Les constructions avec Marie/lui montrent simultanément des erreurs morphosyntaxiques et d’attribution. Il serait excessif de conclure à une incapacité totale d’attribution, ou de prétendre reconnaître l’auteur, le narrateur et le locuteur cité à partir du seul champ subject.

### Les cinq tours : résultat conservé, pas règle source

| Tour | Résultat actuel observé | Ce qui n’est pas acquis |
|---|---|---|
| T1 améliore le service client | AMÉLIORER impératif + objet service client ; frame ferme | La dimension d’amélioration et le critère ne sont pas déterminés par ce seul ordre. |
| T2 je veux surtout… comprennent mieux les réponses | WANT→WANTS→COMPRENDRE, sujet clients, objet réponses, mieux comme degré non étalonné ; frame ferme | Pas mesure de progrès, ni sélection universelle du critère de qualité. |
| T3 faut pas que sa fasse robot | NEED négatif ; contenu 9–27 `unattached_relative_of=u1` non analysé ; frame ouvert | Candidate sa→ça n’est ni appliquée au brut ni interprétation acceptée. Fonction de faire et référence de sa restent ouvertes. |
| T4 non… pas du ton… personne doit pouvoir reprendre… | SPEAK négatif/positif, ABLE sous obligation, REPRENDRE ; manques 18–24,35–42 et governanceu3 | Pas attachement autonome de la correction au tour3, pas intention de reprise inventée comme préférence permanente. |
| T5 maintenant explique comment… sans remplacer… | EXPLAIN/EMBEDS ouvert ; faux MAINTENIR issu de maintenant ; AIDER et REMPLACER négatif | Structure incomplète ; relation sans rattachée à un mauvais hôte dans la sonde. Pas réponse contextualisée validée du dialogue complet. |

La trace historique `H/SESSION_A_T5.json` conserve `selected_preference=null`, `selected_criterion=null`, `multiturn_understanding=HOLD`, `operational_plan_status=HOLD`, `persistence=NONE`, `history_source=SUPPLIED_TURNS_NO_LEDGER`. Les sondes de cette passe confirment les premiers obstacles grammaticaux ; elles ne rejouent pas artificiellement des snapshots positifs.

La session sait déjà porter des déclarations explicites temporaires, des alternatives, des conflits, des corrections **fournies/annotées** et une isolation d’émetteur/session. `calibrate_session_expressions:354–431` ne transforme pas une répétition en profil durable. `test_brody_session_calibration.py:49` exige encore DEMONSTRATED pour les cinq tours bruts : aucun critère n’a été relâché. **L’acceptation complète reste non démontrée et historiquement RED.** Aucun texte V1/V2 de ces cinq tours n’est fourni.

## 7. Figures, poésie, oral, pragmatique et variations

### Figures et langage figuré

Recherche bornée sur app/semantic, periphery, apps/obsidia_api, tests et `git grep` ciblé dans Claude/recovery : aucun analyseur textuel opérationnel retrouvé pour métaphore, comparaison figurée, oxymore, antithèse, ironie, sarcasme, hyperbole, litote, euphémisme, métonymie, synecdoque, personnification, allégorie, paradoxe, périphrase, anaphore rhétorique, gradation, chiasme, parallélisme, jeux de mots ou ambiguïté volontaire. **NOT_FOUND dans ce périmètre**, et non absence de tout document sur ces sujets.

P155 décrit une analogie et formalise deux booléens avec conséquences conditionnelles ; aucun constructeur de mapping depuis la phrase ni intégration Brody retrouvés. « La ville dort » rend DORMIR(ville) mais ne comporte pas de lecture figurée étayée. « Quelle brillante idée de tout casser ! » produit des homographes parasites et ferme ; cela ne démontre pas l’ironie. Le contraste littéral « Ce robot est une machine » n’est pas mieux analysé que l’emploi figuré testé.

Les frames peuvent conserver ambiguïtés et contexte, mais aucun contrat spécialisé de deux lectures littérale/figurée avec indices de choix n’a été démontré. La place générique pour des alternatives n’est pas la reconnaissance effective d’une figure.

### Poésie et versification

Pas de moteur retrouvé pour vers/strophes/distiques/tercets/quatrains/sonnet/vers libres/prose poétique, syllabes métriques, césure/hémistiche, e caduc, diérèse/synérèse, enjambement/rejet, rimes suivies/croisées/embrassées, richesse ou genre des rimes, assonance/allitération. `_apply_french_elision` applique une règle orthographique de préfixes/voyelles ; elle n’est ni phonologie, ni traitement complet du h aspiré, ni scansion.

Dans le premier fragment de deux lignes sondé, le frame conserve le raw avec saut de ligne mais prend « la mer se » comme objet de LEVER ; aucun objet vers/strophe n’est produit. Ne pas prétendre que la mise en lignes est analysée ou que le raw a disparu. Aucune génération poétique ou évaluation esthétique n’a été exécutée.

### Oral, Shazam et variation

La grammaire et la calibration reconnaissent certaines négations orales, ellipses impersonnelles, disfluences, ponctuation et candidats orthographiques avec provenance. « sa » n’est pas remplacé globalement ; une variation n’est pas présumée volontaire ou porteuse d’une émotion. Les habitudes mesurées en session gardent `semantic_equivalence=NOT_ESTABLISHED`, `profile_established=false`.

Shazam courant prend **un vecteur d’activation34**, pas une onde sonore. Son `_PATTERN_MAP` comporte des signatures cognitives, non une phonétique ou émotion. La variante `periphery/OBSIDIA_MMONDE_REVERSE_OS_34ARBRES_AGENTS_P2PLUS_V1/05_SHAZAM_COGNITIF/shazam_cognitif.py:41` et `spectral_hash.py:6` traite mots-clés, ponctuation et répétition. Son import top-level `spectral_hash` n’a pas de résolution runtime démontrée ici. Aucun des deux mécanismes ne prouve analyse d’intonation/pauses acoustiques ou apprentissage utilisateur. La calibration indique explicitement `NOT_INVOKED_WITHOUT_ACTIVATION_VECTOR`, `used_for_preference_selection=false`.

Registres, variations régionales, argot, jargon et changements historiques : présence de lexicalité historique, contexte et style possibles, mais **pas de compétence générale de classification sociolinguistique ou d’évolution sémantique démontrée**. Littré historique n’implique pas sélection correcte du sens contemporain. True Voice adapte la réalisation contrôlée ; il ne doit pas inventer l’identité ou les préférences d’un groupe.

### Pragmatique

S1 `_ability_speech_act:4349` et `_main_pragmatics:4356–4403` distinguent impératif, question, assertion, modalité, demande indirecte, souhait et demande possible avec alternatives conservées. Les tests dédiés h09/h10, deontic_surfaces, impersonal_obligation_question, compound_modal sont présents. Cela ne couvre pas automatiquement promesse, sarcasme, litote ou correction indirecte. Une question n’est jamais en elle-même autorisation d’exécution.

## 8. Éducation et apprentissage : ce qui existe vraiment

### 8.1 Dans le producteur courant

| Composant | Fonctions et contrat | Preuve et limite |
|---|---|---|
| Calibration session | S9, déclaration/correction/scope/fin de session | État éphémère d’interprétation ; pas apprentissage durable d’une règle. |
| Mémoire session | `brody_session_memory_runtime.py:39,:73,:102`, adapter `:50,:160` | remember_session_turn prépare un candidat ; follow-up depuis ledger ; resolver PARTIAL/NOT_IMPLEMENTED dans le contrat. Aucun ledger privé lu ici. |
| Education/replay V3 | `brody_memory_education_packet.py:187,:209,:388`, types `:27–34`, paquets `:293–356` | Prépare leçons/lacunes/contradictions/replay ; candidature et validation pending, pas acquisition. Tests `test_brody_v3_memory_education_packet.py:118–263`. |
| Chaîne readonly V3 | `brody_memory_readonly_packet.py:95–155`, route `brody.py:421,:542,:1941` | trace→candidat→education/replay→prepare_validation_decision ; api_debug_only/canonical_write=false. Pas writer autorisé. |
| Education pack V1 | `brody_education_pack_v1_readonly_adapter.py:129,:234`, route `:55,:119` | Métadonnées de disponibilité ; freeze local absent. `test_brody_education_pack_v1_readonly_adapter.py:36–285` accepte READY ou MISSING selon contexte. |
| EducationScore | `periphery/education/education_score.py:36`, route `periphery_ops.py:995` | Somme pondérée de cinq valeurs fournies, clamp/classement. Mesure d’entrée, pas élève autonome. Tests `periphery/test_education_score.py`. |
| A23 calibration procédurale | `periphery/agents/modules_a1_a24/A23__Causalite_Calibration_procedurale.md` | DOCUMENTED/SPECIFIED ; case Test V4 non cochée. Le mot intégré dans le document ne prouve pas une mémoire procédurale exécutée. |
| B11 | S11 | Observation/évaluation bornée et provenance ; pas acquisition de compétence depuis un PASS générique. |

La mémoire de travail doit être distinguée de la mémoire canonique. Les packets, ledger et relectures peuvent organiser du contexte sans promotion en connaissance. Aucune écriture canonique ni activation memory_write n’a été effectuée ou proposée ici.

### 8.2 Autre branche : Oxygen, mécanismes éducatifs réels mais expérimentaux

Sources L au SHA `d6a5cf…`, inspectées statiquement :

- `tests/education_pilot/_bench.py:1` test-side ; `:130,:136,:142` learn/correction/answer ; `:190` Teacher ; Examiner vérifie séparation d’examen, empreintes exactes/normalisées et baselines first_lesson/majority/memorizer/keyword/trigram. Docker élève `:81`, examens privés extérieurs `:169,:173` : **non exécuté**.
- `_criteria.py:39,:46,:54,:59,:66,:71,:77,:82,:88` : acquisition, distance, rétention, non-oubli, coexistence, abstention, transfert et provenance ; seuils PROVISIONAL `:10`. Perfect reference `:110` utilise les corrigés, ne démontre pas la compétence de l’élève.
- `student_sandbox/exemplar_student.py:45,:66,:75,:109,:164,:182` : élève expérimental, exemples, corrections, retrait sans effacement, Naive Bayes/kNN/cues, abstention, save. Exclut la chaîne canonique B8/B9/B10/KX108.
- `student_sandbox/r4_core_student.py:164,:185,:189,:602,:723` : événements, corrections, dérivés et réponses/sauvegarde ; P_LEX/P_ALIGN HOLD ; diagnostics p2_metrics `response_authority=false`.

L’autorisation du banc est explicitement `PILOT_BENCH_TEST_AUTHORIZATION_NOT_KX108` (`_bench.py:13,:43`) : **autorité du banc isolé, pas autorité de production**. Aucune exécution ni import de ce banc dans le runtime Brody n’est justifié par ce rapport.

Résultats **documentaires historiques, non réexécutés** :

- `L/docs/education/OXYGEN_GREEN_V0_REPORT.md:37,:50,:91` : 16/16 unitaires ; 22 contrôles dont 7/7 interface, invariant B10 rouge, **0/10 critères d’acquisition** ; audit technique ≠ acquisition.
- `L/docs/education/oxygen_r4/r4_2/OXYGEN_R4_CORE_BUILD_REPORT.md:3,:24,:57,:80,:89` : banc développement contaminé, 17/17 unitaires, HOLD approprié et injustifié à1.0, rétention non mesurable ; conclusion explicite « Ni acquisition, ni compréhension, ni transfert ».
- `L/docs/education/oxygen_r4/r4_2/p_align/OXYGEN_P_ALIGN_REPORT.md:55,:77` : HOLD, support1 vs6 attendu, précision0 vs0.5 ; pas de preuve sémantique tirée du corpus.

**Posséder une règle** : code et corpus existent. **Exécuter une règle** : sondes locales le montrent dans plusieurs cas. **Apprendre une règle** : mécanismes sandbox existent, acquisition utile non démontrée par ces rapports. **Généraliser une règle** : protocole et métriques existent, mais pas de validation indépendante générale du responder public. Une correction développeur et 51 tests verts de FAIRE ne constituent pas un apprentissage de Brody.

## 9. Matrice des compétences

La colonne TEST distingue P = sonde exécutée ici, H = journaux du lot précédent, T = test existant inspecté sans réexécution. Code S1–S14 renvoie au registre §3, E à §8, C à §5. Statut de disponibilité limité au périmètre ; `PARTIAL` décrit une couverture, pas une nouvelle catégorie d’autorité.

| COMPETENCE | SOUS_COMPETENCE | SOURCE_CODE | CORPUS | CONTRAT | TEST | CONSUMER | STATUT | LIMITATION | DEPENDANCE | PRIORITE |
|---|---|---|---|---|---|---|---|---|---|---|
| Morphologie | noms/verbes/adjectifs/adverbes/POS | S4 | SQLite FR/EN | LinguisticAnalysis | T corpus catégories ; P14formes | S1/S12 | IMPLEMENTED/TESTED P | nature possible ≠ fonction choisie | pin, POS contextualisé | P0 |
| Flexion | modes/temps/irréguliers/accords | S4/S12 | Morphalou/UniMorph/WordNet | mood/tense/person/number/gender | T paradigmes/réalisation | S1/True Voice | IMPLEMENTED/INTEGRATED | sélection et accords généraux non établis | traits non fusionnés abusivement | P1 |
| Homographes | nom/verbe/pronom | S1/S4 | corpus riche | analyses + rôles | P employés/Marie/lui/tu | tous cadres | PARTIAL, défaut exécuté | faux prédicats, fausses fermetures | sélection de catégorie | P0 |
| Homophones/dérivation | distinction sons/graphies, sens dérivés | S4 | entrées lexicales | pas contrat général retrouvé | T lexique, pas test phonologique retrouvé | inconnu | UNKNOWN/NOT_FOUND ciblé | morphologie disponible ≠ dérivation comprise | phonologie/évidence | P3 |
| Groupes | GN/GV/PP/infinitif | S1/S2 | corpus+tables | Argument/Oblique/clauses | P ; T nominal_complements | S5 | IMPLEMENTED PARTIAL | déterminant-clitique/homographes | POS/fonction | P0 |
| Groupes étendus | adjectival/adverbial/participial/apposition | S1/S2 | corpus | MannerRef, champs génériques | T manner ; P copule | S5 | PARTIAL | pas AST de constituants général | rattachement/valence | P1 |
| Fonctions | sujet/prédicat/COD/COI | S1 | idem | subject/objects/obliques | P ; H SENS | B6/compositeur | PARTIAL | Marie/employés/porte faux | analyse concurrente | P0 |
| Fonctions | attribut/épithète/complément nom/adjectif | S1 | idem | arguments/missing | P robot/livre | S5 | PARTIAL/UNKNOWN couverture | copules et certains compléments ouverts | contrat de construction | P1 |
| Modificateurs | manière/degré/restriction | S1/S2 | tables+lexique | MannerRef/ONLY | P T2/nécessairement | SENS/planning | PARTIAL | mieux sans étalon ; adverbe pris pour NP | scope du modificateur | P1 |
| Propositions | principale/complétive/relative | S1/S3 | code | EMBEDS/REPORTS/WANTS | P ; T relatives | index/review/B6 | IMPLEMENTED PARTIAL | relation parfois mauvais hôte | prédicat correct/valence | P0 |
| Propositions | conditionnelle/temporelle | S1/S3 | tables | CONDITIONS/relations | T temporal/conditional ; P si | SENS | IMPLEMENTED PARTIAL | rattachement non universel | hôtes/frontières | P1 |
| Coordination | unités/arguments/distributivité | S2 | tables | CoordinationRef/ParticipantConfiguration | T d5/shared ; P | IR | IMPLEMENTED PARTIAL | erreurs si mauvais prédicats | analyse précédente | P1 |
| Phrase | déclarative/interrogative/impérative | S1 | lexique | surface_act/pragmatic | P ; T questions | gouvernance descriptive | IMPLEMENTED PARTIAL | question≠autorisation ; lexicalité perturbe | contenu correctement analysé | P1 |
| Phrase | exclamative/averbale/fragmentaire | S1/S2 | quelques marqueurs | raw/missing/units | P Quelle…/Pas… | S5 | PARTIAL | pas toujours aucun événement ; faux MAINTENIR | modèle énoncé sans prédicat | P1 |
| Oral | ellipse/négation/sa candidat | S1/S9 | graphies+provenance | candidate non appliquée | H59/0 ; P T3 | calibration | IMPLEMENTED PARTIAL | sa/fonction/référence non résolus | alternatives/contextualisation | P1 |
| Portée | négation principale/subordonnée | S1/S2 | tables | polarity/embedded_under | P report/desire | B6/review | TESTED P sous-domaine | négation modale parfois volontairement ouverte | opérateurs/hôte | P1 |
| Portée | quantification/restriction | S1/S2 | tables | ONLY/scopes limités | P Tous/Seuls | IR/SENS | PARTIAL | pas quantificateur universel structuré démontré | POS + ordre opérateurs | P1 |
| Modalité | capacité/permission/souhait/obligation | S1 | lexique | modality + relations | P ; T h16/deontic | gouvernance | IMPLEMENTED PARTIAL | copule possible non analysée ; étiquettes grossières | portée/type opérateur | P1 |
| Temps/aspect | passé/modal/temporalité | S1/S12 | paradigmes | tense_aspect/realized | T h12/temporal/native | IR/True Voice | IMPLEMENTED | couverture globale UNKNOWN | sélection morphologique | P2 |
| Référence | anaphore/cataphore objet | S7 | règles d’accord | RESOLVED_INTRA/UNRESOLVED | T coref ; P faux les | SENS | IMPLEMENTED PARTIAL | unicité sur mauvaise analyse peut tromper | candidats syntaxiquement admissibles | P0 |
| Référence | événements démonstratifs | S7 | same-frame | EventTargetReference | T explicit_event | index/meta | IMPLEMENTED limité | pas cross-message | index/identité | P2 |
| Dialogue | contexte actif/correction/réinterprétation | S9/S7 | tours fournis | session/source/supersedes | H66/1 ; P cinq tours | composer offline | INTEGRATED offline PARTIAL | correction brute non comprise | références et scope | P1 |
| Énonciation | émetteur/récepteur/narrateur/temps | S7/S9 | déclarations | participants/source_ref/hash | T source_projection ; P6 | review/B6 | IMPLEMENTED PARTIAL | identité déclarée non authentifiée | rôles référentiels | P1 |
| Discours | direct/indirect/cité | S1/S7 | tables rapport/belief | REPORTS/BELIEVES | P négations/narrateur ; H | meta/review | PARTIAL | direct/incise général non démontré | segmentation+attributions | P2 |
| Pragmatique | requête indirecte/conseil/ordre/question | S1 | modaux | INDIRECT_REQUEST/ambiguity | P ; T h09/h10 | projections/gates | IMPLEMENTED limité | pas autorisation ; correction/promesse générales non prouvées | sens+locuteur | P2 |
| Figuratif | lectures littérales/figurées et figures listées §7 | S13 | définitions ≠ exemples annotés | ambiguities génériques/P155 | P4 ; pas analyseur retrouvé | pas raccord trouvé | DOCUMENTED/NOT_FOUND textuel | aucun choix justifié littéral/figuré | ressources et contrat spécialisés à auditer | P3 |
| Poésie | formes/vers/strophes/vers libres | S13 | pas corpus annoté retrouvé | raw conserve lignes | P2 | pas consumer trouvé | NOT_FOUND ciblé | aucun groupe vers/strophe | ressources/forme explicite | P3 |
| Prosodie | métrique/rime/phonologie | S12 élision seulement | SQLite sans phonèmes | pas contrat dédié retrouvé | inspection | aucun démontré | NOT_FOUND ciblé | graphie ≠ prononciation | source phonologique | P3 |
| Oral/prosodie | pauses/intonation/rythme | S14/S9 | texte/vecteurs | observations séparées | T Shazam | tree packet | PARTIAL textuel | pas canal audio analysé | signal réel disponible | P3 |
| Sociolinguistique | registre/argot/régional/historique | S9/S12 | Littré/lexique | style/contexte | T calibration ; corpus lu | True Voice | PARTIAL/UNKNOWN | pas profil inventé ni sens contemporain garanti | contexte autorisé | P3 |
| Cognition | structure/relation/référence/perspective | S2/S5/S7 | sources déclarées | snapshots séparés | H contexte55/0 | B6/B7/Brody | INTEGRATED PARTIAL | qualité amont ; vue exploratoire OPEN | parsing/provenance | P0 |
| Interprétation | hypothèses/contradictions | S6/S7 | contexte | validation B7/M41 advisory | T B7 ; lecture route | route | IMPLEMENTED PARTIAL | verdict B7 pas conditionnant M41 dans raccord précis | admission effective | P2 |
| Factuel | attestation lexicale/corroboration/décision | S8 | pin/registre documentaire | R6/C273/B8/KX108 | H dépendances49/0 | préraisonnement | séparation implémentée | pas garantie sémantique depuis lexical | preuves selon catégorie | P0 |
| Planification | propositions/critères/exploration | S10 | contexte réel | niveaux prospectifs séparés | H49/0,44/0,62/0 | compositeur | IMPLEMENTED PARTIAL | objectif ouvert ne fixe pas critère | intention/perspective/observabilité | P2 |
| Production | V1/V2 plan/réalisation/provenance | S12/S8 | propositions admises | versions/artefact | H compositeur ; E2E antérieurs | S validateur | INTEGRATED périmètre acquis | pas généralité de tout sujet/dialogue | matière cognitive admissible | P2 |
| Évaluation | compétence empirique/receipts | S11 | traces+oracles bornés | UNKNOWN_COMPETENCE | H B11 28/0 | diagnostics | IMPLEMENTED | conformité≠maîtrise | évaluation indépendante | P1 |
| Éducation | exemples/contre-exemples/correction | E Oxygen | Teacher vs Examiner | learn/correct/answer | T banc ; rapports historiques | élève sandbox | IMPLEMENTED test-side | pas public Brody | séparation/examens | P2 |
| Éducation | rétention/transfert/non-oubli | E criteria | examens séparés | seuils PROVISIONAL | rapports non concluants | sandbox | SPECIFIED/IMPLEMENTED | acquisition publique non démontrée | preuve d’acquisition | P2 |
| Éducation | leçons/replay/candidature | E V3 | paquets de traces | pending/human validation | T education_packet | route readonly | INTEGRATED readonly | candidature≠apprentissage | autorité/reader/writer habilité | P2 |
| Mémoire | travail/session/contexte | E mémoire session | ledger non lu ici | candidat/PARTIAL | T session runtime | follow-up | IMPLEMENTED PARTIAL | résolution linguistique générale absente | identité/scope/contexte | P2 |
| Mémoire | procédurale/durable/curriculum exécuté | E A23/pack/Oxygen | pack absent/sandbox | MEMORY_WRITE_HOLD | docs+rapports | pas boucle publique établie | DOCUMENTED/PARTIAL/UNKNOWN | pas writer autorisé ni apprentissage démontré | admission KX108/Binder | HOLD |

## 10. Échecs historiques : causes, dépendances et refus corrects

Les suites complètes ne sont **pas réexécutées** : leur validation n’est pas rouverte. Les journaux du dernier lot sont conservés et relus. Aucune somme de suites potentiellement chevauchantes.

| Suite | Référence communiquée | Dernière trace disponible H/FINAL_VERIFICATION.json | Exécution dans cet audit |
|---|---:|---:|---|
| FAIRE | 51/0 | 51 PASS /0 FAIL | Non |
| Oral | 59/0 | 59/0 | Non |
| Calibration multitour | 66/1 | 66/1 | Non |
| Comparatif | 32/1 | 32/1 | Non |
| SENS/B6 | 186/22 | 186/22 | Non |
| Grammaire historique | 80/20 | **81/19** après le lot FAIRE | Non ; ne pas réannoncer 80/20 comme état courant garanti |
| Élargie | 499/54 | 499/54 | Non |
| Sondes structurelles de cet audit | aucune | 42 cas,0 exception,20 fermés/22 ouverts | **Oui**, pas score de validité |
| Contrôle lexical de cet audit | aucune | 14formes +4paires, effets détaillés §4 | **Oui**, simulation d’absence process-local |
| Adaptateur SENS/B6 de cet audit | aucune | 6cas :5KNOWN/1OPEN | **Oui**, pas score de justesse ni verdict cognitif final |

| Famille causale | Évidence | Qualification et suite logique |
|---|---|---|
| Erreur morphosyntaxique / faux homographes | P employés/Marie/lui/tu/livre/maintenant ; contrôle avec/sans corpus | Défaut réel sur fonctions dans ces phrases. Attestation de forme vraie ne signifie pas emploi verbal vrai. |
| Mauvais rattachement / entrée d’index manquante | H/sens_final.log : `subject_unresolved:u2` pour Marie dit… ; `event_for(u2/u3)=None`, chaînes REPORTS/BELIEVES/review | Plusieurs FAIL en cascade possibles ; ne pas appeler chacune des22 erreurs un défaut indépendant de B6/B7. |
| Fermeture trop optimiste de certains cadres | P faux closure ; H B6 `Si le script qui teste P échoue, lance R` KNOWN attendu OPEN | Défaut de représentation/complétude signalé ; ne pas changer C273 pour le compenser. Corriger ce qui lui est présenté. |
| Portée / modalité / comparatif | P Tous/Seuls/nécessairement/possible ; H comparatif fini encore RED | Causes distinctes à isoler après POS ; une correction lexicale ne prouve pas la résolution de toutes portées. |
| Référence et correction absentes | T3/T4/T5, H session | Contexte incomplet et contrat intertour limité. Refus final protège d’une interprétation fabriquée. |
| Ambiguïté réelle | avec / faire / pouvoir négatif / plusieurs antécédents | HOLD peut être une réussite fonctionnelle ; exiger conservation d’alternatives, pas ALLOW partout. |
| Contrat documentaire/fixture/autorité | H/all_final_final.log : raisons documentaires attendues non atteintes, `MEMORY_WRITE_HOLD` là où fixture attend stockage | Constat du premier gate, pas preuve que le writer devrait être activé. Classer séparément code, fixture et habilitation. |
| Test de développement / contamination | rapports Oxygen | Des assertions vertes du banc ne constituent pas un examen indépendant. Parfait de référence muni du corrigé ne valide pas l’élève. |

Les gardes et refus de provenance, contradictions, HOLD/BLOCK et mémoire non autorisée restent des capacités à préserver. Une classification causale exhaustive des54FAIL nécessiterait une mission séparée si utile ; cet audit identifie les familles et exemples vérifiables, sans inventer une explication unique.

## 11. Curriculum progressif et plan de validation indépendante

Ce curriculum est une **proposition documentaire**, pas un plan injecté au moteur ni un entraînement réalisé. Réutiliser Teacher/Examiner et critères Oxygen comme protocoles lorsque leur périmètre est compatible ; ne pas transférer automatiquement l’élève sandbox, sa mémoire ou son autorité dans Brody.

| Étape | Compétences à stabiliser | Éducation / contre-exemples | Évaluation indépendante envisagée | Références justifiant |
|---|---|---|---|---|
| F0 données | provenance/versions/POS/type de sens | même forme plusieurs analyses ; synonymie≠définition | corpus absent/pin faux/doublon version ; counts réels vs ingestion | C, T corpus/qualification |
| F1 mots/fonctions | nature, rôle, déterminants/clitiques, homographes, accords | noms et vrais verbes homographes ; énoncé nominal vs action | nouveaux lexèmes et noms propres non vus ; ordre modifié, accord contrastif | S1/S4, P, tests nominal/faire |
| F2 groupes | GN/GV/PP, expansions, attribut, compléments, apposition | mêmes mots sous relations différentes ; objets facultatifs/absents | dépendances et spans attendus sur phrases inédites ; erreurs explicites plutôt que faux closure | S1/S2, tests nominal/manner/relative |
| F3 portées | négation/restriction/quantification/modalité/interrogation | varier un opérateur ou sa position ; sujet/objet stables | projections différentes lorsque le sens change ; ambiguïtés légitimes gardées | P ; tests h16/shared/deontic/negated |
| F4 propositions | subordination/relative/coordination/ellipse/temps | hôte principal vs relatif ; coordination sujet vs prédicat | permutations, profondeur accrue et verbes non vus ; pas choix au plus proche | S1/S3 ; tests n5/n6/n7/n8/r1 |
| C1 références | anaphore/cataphore/déixis/implicites | un/deux/aucun antécédent ; mention/personne/événement distincts | dialogues nouveaux, scopes différents, changement d’émetteur/destinataire | S7 ; coreference/events |
| C2 communication | rapport/citation/narrateur/perspective/pragmatique | assertion rapportée vs preuve ; question vs demande ; négation du rapport | attribution gold indépendante ; ne pas confondre auteur/narrateur/personnage | S7/P ; source_projection/h09 |
| C3 réparation | correction brute/cible/révision/historique | correction explicite, négation sans correction, correction d’autrui, ambiguë | nouveau dialogue cinq tours sans expressions connues du scénario ; isolation sessions et conservation alternatives | S9/tests session :31,:49,:75,:94 |
| X1 oral/registre | ellipses, reformulations, abréviations, variations | familier non erroné, faute plausible, graphie volontaire/indéterminée | orthographes non vues avec contexte contradictoire ; émotion UNKNOWN sans signal | S9/S14, tests oral/user |
| X2 figuratif | littéral/figuré, figures et ambiguïté volontaire | phrases littérales témoins et lectures plausibles avec indices | examen par figure et confusions, abstention quand contexte absent | S13/P ; capacité actuellement non retrouvée |
| X3 poésie/prosodie | forme applicable, rimes phonologiques/mètres | vers libres vs classiques ; graphies identiques sons différents | ressources phonologiques qualifiées requises ; ne pas scorer par dernières lettres | S13/C/P ; HOLD ressource |
| A1 apprentissage | exemples/corrections/rétention/non-oubli/transfert | règles apprises vs mémorisation exacte ; connaissances corrigées/retirées | avant/après, baselines triviales, deux rencontres, généralisation hors leçon | E Teacher/Examiner/_criteria |
| A2 contextualisation utile | exploration/critère/proposition/résultat | dimension plausible vs sélectionnée ; méthode vs résultat observé | plusieurs domaines/perspectives ; refus des causalités inventées et plans insuffisants | S10/B11 ; critères/exploration |

### Conditions de validité du futur examen

1. Définir et hacher les familles, cibles structurelles et contre-exemples **avant** modification/enseignement ; tenir l’évaluation hors des données présentées à l’élève. Examiner compare hash exact/normalisé, mais la séparation doit aussi porter sur les familles et le contenu sémantique, pas seulement les chaînes.
2. Séparer jeux d’éducation, développement, évaluation inédite et rétention différée. Le scénario cinq tours reste un test d’intégration connu, pas un examen de généralisation.
3. Scorer d’abord POS/fonction, spans, dépendances, hôte, scope, référence, attribution et inconnues. Évaluer la sortie True Voice après ces contrôles. Ne pas récompenser une belle phrase sur un cadre faux.
4. Mesurer faux positifs de fermeture **et** ouvertures injustifiées, exactitude/abstention, alternatives conservées, provenance, transfert et non-oubli. Un taux de HOLD1.0 peut masquer un élève qui ne répond jamais.
5. Comparer au même code/corpus/WIP, aux règles sans apprentissage, mémorisation, majorité, mots-clés et aux mécanismes natifs existants. Rapporter les erreurs par famille et premier étage ; ne pas compter les cascades comme acquisitions indépendantes.
6. Conserver invariants : déclaration≠fait ; contexte≠preuve ; leçon≠connaissance admise ; exploration≠plan autorisé ; action de langage≠exécution ; aucune écriture canonique sans autorité effective. Les données privées et examens privés ne doivent pas être recopiés dans les diagnostics.
7. Aucun critère de réussite littéraire ne sera annoncé avant ressource, protocole et représentation démontrés. Pas de nouveau moteur ou de réécriture générale présupposée.

## 12. Feuille de route minimale, non exécutée

| Ordre | Classe | Action justifiée | Source/fonction/test | Limite de décision |
|---|---|---|---|---|
| 1 | REPAIR_FOUNDATION + ADD_TEST_COVERAGE | Stabiliser la frontière analyses morphologiques concurrentes→fonction syntaxique et détecter le contenu/prédicat illégitimement admis avant fermeture | S4 lookup, S1 _is_verb/_subject_before/_objects_for, S2 closure ; P et tests corpus/grammar/nominal | Tests RED génériques d’abord ; aucun nouveau lexique parallèle ni patch de prénom/mot unique. |
| 2 | CONNECT_EXISTING + EXTEND_CONTRACT | Harmoniser identité et garanties de lecture/types de sens des deux interfaces corpus | C periphery vs lattice ; tests readonly/pin/definitions | Ne pas supprimer le corpus ni promouvoir attestation en sens résolu. |
| 3 | REPAIR_FOUNDATION | Isoler portée de négation/modaux/quantification et relations de complément sur un frame lexicalement fiable | P, S1/S2/S3 ; deontic/h16/negated/relative | Ne pas déclarer tous les HOLD défectueux ; C273 inchangé. |
| 4 | EXTEND_CONTRACT + CONNECT_EXISTING | Cibler la correction conversationnelle et son référent, conserver les alternatives, participants et révisions temporaires | S7/S9, test session :49,:75 ; source_ref/participants | Annotation fournie ne vaut pas inférence brute. Persistance NONE. |
| 5 | REUSE_EXISTING + EVALUATE_GENERALIZATION | Réutiliser protocole Teacher/Examiner, baselines et critères Oxygen avec examen indépendant adapté au natif | E _bench/_criteria, rapports Oxygen | Pas d’activation Docker ni d’étudiant sandbox dans Brody par ce rapport. |
| 6 | ADD_TEST_COVERAGE + EDUCATE | Constituer progression sur figures/oral/poésie seulement selon ressources et contrats réellement disponibles | S13/S14, C, curriculum X1–X3 | NOT_FOUND n’autorise pas une affirmation de capacité ni une réécriture complète par défaut. |
| 7 | HOLD | Admission factuelle/canonique, généralisation publique et boucle mémoire durable | B8/C273/KX108, E V3, S11 | MEMORY_WRITE_HOLD ; aucun writer inventé. |

**Prochaine décision unique : autoriser ou non un lot de fondation sur la sélection morphosyntaxique contextualisée et les fausses fermetures, avec les composants et contrastes S1/S4/P, avant une nouvelle réparation spécifique de calibration.** Ce lot n’est pas lancé automatiquement. Les autres actions sont ordonnées comme suite possible, pas chantiers ouverts.

## 13. Ce que cet audit atteste et ce qu’il laisse ouvert

**FAIT** : audit de code, contrats, tests et rapports ; comparaisons de références Git et worktrees pertinents ; comptage SQLite readonly ; 42 sondes structurelles,4contrôles appariés et6 passages par l’adaptateur B6 ; inventaire du banc éducatif d’une autre branche ; production du présent rapport.

**PROUVÉ** : représentation structurelle réelle ; utilisation effective de corpus ; erreurs de sélection homographique et faux closure dans des cas précis ; conservation de certaines portées ; limites des références intertour ; distinction entre banc éducatif et apprentissage public. Les comptes de tests historiques sont reliés à leurs journaux, pas réannoncés comme exécutés ici.

**INCERTAIN** : toutes les sources/branches de la stack hors périmètre ; correction générale de chaque portée ; couverture exhaustive de figures/prosodie ailleurs ; acquisition ou transfert runtime ; correspondance de tout service actuellement exécuté. Aucun processus n’a été interrogé ou modifié.

**RESTANT** : validation indépendante de la fondation sélection/closure ; attribution/référence contextualisée ; dialogue complet T3–T5 ; preuve d’apprentissage généralisable et de réutilisation autorisée. Aucune conclusion causale générale depuis une seule variation de test.

`BRODY_LANGUAGE_EDUCATION_FOUNDATIONS — READ_ONLY — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE — NO_GLOBAL_GREEN`

STOP après audit et rapport. Aucun code, configuration, corpus ou test historique modifié. Aucun POST, redémarrage, transfert Studio, commit, push, merge, reset ou publication.


## Annexe A — les 42 représentations exécutées, sans correction manuelle

Les objets et sujets ci-dessous sont les **sorties brutes résumées**, y compris les erreurs. Les frames complets, spans, alternatives, contraintes et source restent dans STRUCTURAL_PROBES.json. closure=true ne certifie pas leur correction.

| N° / famille | Expression | Unités / dépendances produites | closure | Blocages produits |
|---|---|---|---|---|
| 1 / restriction | Seuls les employés peuvent répondre aux clients. | u1:EMPLOYER subj=seuls obj=les pol=positive mod=None parent=None ; u2:RÉPONDRE subj=None obj=aux clients pol=positive mod=ABILITY_OR_PERMISSION parent=None ; REFERS_TO(u1→u2) | True | aucun blocker textuel |
| 2 / restriction | Les employés peuvent seulement répondre aux clients. | u1:EMPLOYER subj=None obj=les pol=positive mod=None parent=None ; u2:ABLE subj=None obj= pol=positive mod=None parent=None ; u3:RÉPONDRE subj=seulement obj=aux clients pol=positive mod=None parent=None ; REFERS_TO(u1→u3) | True | aucun blocker textuel |
| 3 / quantification | Tous les employés ne peuvent pas répondre. | u1:EMPLOYER subj=tous obj=les pol=positive mod=None parent=None ; u2:RÉPONDRE subj=None obj= pol=negative mod=ABILITY_OR_PERMISSION parent=None | False | unresolved_reference:u1:les |
| 4 / quantification | Tous les employés peuvent ne pas répondre. | u1:EMPLOYER subj=tous obj=les pol=positive mod=None parent=None ; u2:RÉPONDRE subj=None obj= pol=negative mod=ABILITY_OR_PERMISSION parent=None | False | unresolved_reference:u1:les |
| 5 / report_negation | Je ne dis pas qu'il ment. | u1:SAY subj=je obj= pol=negative mod=None parent=None ; u2:MENTIR subj=il obj= pol=positive mod=None parent=u1 ; REPORTS(u1→u2) | True | aucun blocker textuel |
| 6 / report_negation | Je dis qu'il ne ment pas. | u1:SAY subj=je obj= pol=positive mod=None parent=None ; u2:MENTIR subj=il obj= pol=negative mod=None parent=u1 ; REPORTS(u1→u2) | True | aucun blocker textuel |
| 7 / desire_negation | Je ne veux pas qu'il parte. | u1:WANT subj=je obj= pol=negative mod=None parent=None ; u2:PARTIR subj=il obj= pol=positive mod=None parent=u1 ; EMBEDS(u1→u2) | False | ambiguity:negated_scope_open:u2 |
| 8 / desire_negation | Je veux qu'il ne parte pas. | u1:WANT subj=je obj= pol=positive mod=None parent=None ; u2:PARTIR subj=il obj= pol=negative mod=None parent=u1 ; WANTS(u1→u2) | True | aucun blocker textuel |
| 9 / necessity | Il ne faut pas que ça arrive. | u1:NEED subj=il obj= pol=negative mod=None parent=None ; u2:ARRIVER subj=ça obj= pol=positive mod=None parent=u1 ; EMBEDS(u1→u2) | False | ambiguity:negated_scope_open:u2 |
| 10 / necessity | Il ne faut pas nécessairement que ça arrive. | u1:NEED subj=il obj=nécessairement pol=negative mod=None parent=None ; u2:ARRIVER subj=ça obj= pol=positive mod=None parent=u1 ; EMBEDS(u1→u2) | False | ambiguity:negated_scope_open:u2 |
| 11 / necessity | Il faut que ça n'arrive pas. | u1:NEED subj=il obj= pol=positive mod=None parent=None ; u2:ARRIVER subj=ça obj= pol=negative mod=None parent=u1 ; WANTS(u1→u2) | True | aucun blocker textuel |
| 12 / possibility | Il est possible qu'il vienne. | aucune unité | False | missing:unanalyzed_predicative_content:19-28:embedded_under_unresolved_governor |
| 13 / possibility | Il n'est pas possible qu'il vienne. | aucune unité | False | aucun blocker textuel |
| 14 / possibility | Il est possible qu'il ne vienne pas. | aucune unité | False | missing:unanalyzed_predicative_content:19-35:embedded_under_unresolved_governor:ops=neg |
| 15 / enunciation | Paul dit à Marie que Julien lui a menti. | u1:SAY subj=paul obj= pol=positive mod=None parent=None ; u2:LUIRE subj=julien obj= pol=positive mod=None parent=u1 ; u3:MENTIR subj=julien obj= pol=positive mod=None parent=None ; REPORTS(u1→u2) | False | oblique_role_unresolved:b1 |
| 16 / enunciation | Marie affirme que Paul a raison. | u1:MARIER subj=None obj= pol=positive mod=None parent=None ; u2:SAY subj=None obj= pol=positive mod=None parent=None | True | aucun blocker textuel |
| 17 / enunciation | Paul prétend que Marie ment. | u1:PRÉTENDRE subj=paul obj= pol=positive mod=None parent=None ; u2:MARIER subj=None obj= pol=positive mod=None parent=u1 ; u3:MENTIR subj=None obj= pol=positive mod=None parent=None ; EMBEDS(u1→u2) | False | ambiguity:unresolved_complement_governance:u2 |
| 18 / enunciation | Je lui ai dit que tu avais raison. | u1:LUIRE subj=je obj= pol=positive mod=None parent=None ; u2:SAY subj=je obj= pol=positive mod=None parent=None ; u3:TAIRE subj=None obj= pol=positive mod=None parent=u2 ; REPORTS(u2→u3) | True | aucun blocker textuel |
| 19 / enunciation | Selon Marie, Paul n'a rien compris. | u1:MARIER subj=selon obj= pol=positive mod=None parent=None ; u2:COMPRENDRE subj=paul obj=rien pol=negative mod=None parent=None | True | aucun blocker textuel |
| 20 / enunciation | Le narrateur affirme que le personnage ment. | u1:SAY subj=narrateur obj= pol=positive mod=None parent=None ; u2:MENTIR subj=personnage obj= pol=positive mod=None parent=u1 ; REPORTS(u1→u2) | True | aucun blocker textuel |
| 21 / dialogue | améliore le service client | u1:AMÉLIORER subj=None obj=le service client pol=positive mod=None parent=None | True | aucun blocker textuel |
| 22 / dialogue | je veux surtout que les clients comprennent mieux les réponses | u1:WANT subj=je obj= pol=positive mod=None parent=None ; u2:COMPRENDRE subj=clients obj=les réponses pol=positive mod=None parent=u1 ; WANTS(u1→u2) | True | aucun blocker textuel |
| 23 / dialogue | faut pas que sa fasse robot | u1:NEED subj=None obj= pol=negative mod=None parent=None | False | missing:unanalyzed_predicative_content:9-27:unattached_relative_of=u1 |
| 24 / dialogue | non, je parle pas du ton, je parle du fait qu'une personne doit pouvoir reprendre la conversation | u1:SPEAK subj=je obj= pol=negative mod=None parent=None ; u2:SPEAK subj=je obj= pol=positive mod=None parent=None ; u3:ABLE subj=None obj= pol=positive mod=OBLIGATION parent=u2 ; u4:REPRENDRE subj=None obj=la conversation pol=positive mod=None parent=None ; EMBEDS(u2→u3) | False | missing:unanalyzed_predicative_content:18-24:unattached_nominal_of=u1 ; missing:unanalyzed_predicative_content:35-42:speak_complement_of=u2 ; ambiguity:unresolved_complement_governance:u3 |
| 25 / dialogue | maintenant explique comment l'IA peut aider sans remplacer la personne | u1:MAINTENIR subj=None obj= pol=positive mod=None parent=None ; u2:EXPLAIN subj=None obj= pol=positive mod=None parent=None ; u3:AIDER subj=ia obj= pol=positive mod=ABILITY_OR_PERMISSION parent=u2 ; u4:REMPLACER subj=None obj=la personne pol=negative mod=None parent=None ; EMBEDS(u2→u3) ; FORBIDS(u1→u4) | False | ambiguity:unresolved_complement_governance:u3 |
| 26 / pragmatics | Tu pourrais fermer la porte ? | u1:TAIRE subj=None obj= pol=positive mod=None parent=None ; u2:FERMER subj=tu obj=la pol=positive mod=ABILITY_OR_PERMISSION parent=None ; u3:PORTER subj=None obj=la pol=positive mod=None parent=None | False | unresolved_reference:u2:la ; unresolved_reference:u3:la |
| 27 / pragmatics | Pourrais-tu lancer le test ? | u1:EXECUTE subj=tu obj=le test pol=positive mod=ABILITY_OR_PERMISSION parent=None | True | aucun blocker textuel |
| 28 / pragmatics | Ferme la porte. | u1:FERMER subj=None obj=la pol=positive mod=None parent=None ; u2:PORTER subj=None obj=la pol=positive mod=None parent=None | False | unresolved_reference:u1:la ; unresolved_reference:u2:la |
| 29 / pragmatics | Quelle belle journée ! | aucune unité | False | aucun blocker textuel |
| 30 / pragmatics | Pas maintenant. | u1:MAINTENIR subj=None obj= pol=positive mod=None parent=None | True | aucun blocker textuel |
| 31 / figurative | Cette personne est un robot. | aucune unité | False | missing:unanalyzed_predicative_content:0-27:root |
| 32 / figurative | Ce robot est une machine. | aucune unité | False | missing:unanalyzed_predicative_content:0-24:root |
| 33 / figurative | La ville dort. | u1:DORMIR subj=ville obj= pol=positive mod=None parent=None | True | aucun blocker textuel |
| 34 / figurative | Quelle brillante idée de tout casser ! | u1:BRILLANTER subj=quelle obj= pol=positive mod=None parent=None ; u2:IDÉER subj=None obj=de tout pol=positive mod=None parent=None ; u3:CASSER subj=tout obj= pol=positive mod=None parent=None | True | aucun blocker textuel |
| 35 / poetry | Le vent se lève / La mer se tait | u1:LEVER subj=vent obj=la mer se pol=positive mod=None parent=None ; u2:TAIRE subj=mer obj= pol=positive mod=None parent=None | True | aucun blocker textuel |
| 36 / poetry | Le chat dort sur le toit. / La nuit descend sans bruit. | u1:DORMIR subj=chat obj= pol=positive mod=None parent=None ; u2:NUIRE subj=None obj=la pol=positive mod=None parent=None ; u3:DESCENDRE subj=None obj= pol=positive mod=None parent=None ; u4:BRUIRE subj=None obj= pol=negative mod=None parent=None ; FORBIDS(u2→u4) | False | unresolved_reference:u2:la ; oblique_role_unresolved:b1 |
| 37 / structures | Le livre que Marie lit est rouge. | u1:LIVRER subj=None obj=le pol=positive mod=None parent=None ; u2:MARIER subj=None obj= pol=positive mod=None parent=u1 ; u3:LIRE subj=None obj= pol=positive mod=None parent=None ; EMBEDS(u1→u2) | False | unresolved_reference:u1:le ; ambiguity:unresolved_complement_governance:u2 |
| 38 / structures | Le livre de Marie est rouge. | u1:LIVRER subj=None obj=le,de marie pol=positive mod=None parent=None | True | aucun blocker textuel |
| 39 / structures | Paul marche et Marie chante. | u1:MARCHER subj=paul obj= pol=positive mod=None parent=None ; u2:MARIER subj=paul obj= pol=positive mod=None parent=None ; u3:CHANTER subj=None obj= pol=positive mod=None parent=None ; COORDINATES(u1→u2) | True | aucun blocker textuel |
| 40 / structures | Si Paul répond, Marie attend. | u1:RÉPONDRE subj=paul obj= pol=positive mod=None parent=None ; u2:MARIER subj=None obj= pol=positive mod=None parent=None ; u3:WAIT subj=None obj= pol=positive mod=None parent=None ; CONDITIONS(u1→u2) | False | ambiguity:subject_unresolved:u3 |
| 41 / structures | Because the test failed, Paul stopped. | aucune unité | False | aucun blocker textuel |
| 42 / structures | Paul can prepare the report without publishing it. | u1:PREPARE subj=None obj=the report pol=positive mod=None parent=None | True | aucun blocker textuel |

## Annexe B — préservation et instruments

- HEAD producteur inchangé : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`. **1404 fichiers de sources/tests ciblés hachés : zéro dérive.**
- Studio : **69 fichiers suivis hachés, zéro dérive** ; status initial clean. Cela ne prétend pas couvrir tous fichiers non suivis du disque. Aucune opération n’a écrit dans Studio.
- Déploiement Studio : **1537/1537 empreintes conformes**, manifeste `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`. Base `cbad01257c027e5861a1c0610d418dfd02fc8342`, profil `BRODY_NATIVE_EDITORIAL_WIP_OVERLAY_V1`. Aucun transfert.
- Gardes des3instruments : aucune tentative de réseau, subprocess, écriture source ou lecture privée ;3connexions SQLite readonly au total. Le comptage corpus par sonde stdlib readonly est séparé. Aucun service ni modèle appelé.
- Relecture indépendante des sorties par un second auditeur : faux cadres fermés confirmés ; originaux distincts malgré projection de portée identique ; contribution du fallback sans conclure à un corpus entièrement fautif.
- Artifacts : before.json, after.json, PRESERVATION_VERIFIED.json, STRUCTURAL_PROBES.json, STRUCTURAL_SUMMARY.json, LEXICAL_CONTROL.json, B6_PROBES.json et3fichiers de garde. Scripts : audit_snapshot.py, structural_probe.py, lexical_control.py, b6_probe.py, write_report.py. Tous sont sous A, hors sources productrices.
- Références de tests historiques : H/FINAL_VERIFICATION.json, sens_final.log, all_final_final.log, SESSION_A_T5.json ; aucun écrasement ni relance. Les preuves HTTP historiques V1/V2/Oracle de Studio ne sont ni remplacées ni recertifiées.

Le seul ajout dans le dépôt producteur pour cette mission est le présent rapport documentaire. Aucun fichier de code, test, configuration ou corpus n’a été modifié. **NON_FREEZE — STOP.**


## STRUCTURAL_LANGUAGE_FOUNDATION_AND_COGNITIVE_BLOCKERS

**Addendum intégré le 29 octobre 2026 — READ_ONLY / NON_FREEZE.** Cette section complète le rapport précédent sans retirer l’éducation, la poésie, les figures de style ou l’énonciation de son périmètre. Elle ne relance ni l’inventaire ni les suites historiques. Le rapport avant ajout est conservé dans `A/addendum/REPORT_BEFORE_ADDENDUM.md` avec son empreinte dans le relevé de livraison. R/L/Q/S/A/H gardent les significations définies §2.

### 1. Hypothèse centrale et résultat borné

L’hypothèse « les composants cognitifs ne reçoivent pas toujours une représentation linguistique assez structurée » est **PARTIELLEMENT CONFIRMÉE**, avec trois situations distinctes à ne pas confondre :

1. **Structure déjà incorrecte à la sortie du parseur — PROUVÉ** : analyses de mots attestés mais mauvais prédicats, fonctions ou attributions ; exemples et contrôles de la première partie. Une transmission sans perte ne répare pas ce cadre.
2. **Structure correcte conservée intégralement dans StateEntry, mais omise ou réduite dans le packet — PROUVÉ** : un cas de sélection par mots/tags est isolé ci-dessous ; LONG n’est qu’une prévisualisation bornée. L’E11 complet garde cependant les entrées originales à côté du packet.
3. **Structure présente mais non exploitée dans certaines branches — PROUVÉ PAR LECTURE DES APPELANTS** : la branche B6 True Voice lit les inconnues ; le responder attache un packet sans l’utiliser comme source grammaticale de composition. B7, au contraire, lit réellement certains champs du `semantic_frame`.

La confirmation est donc une combinaison de défauts de construction, de sélection et de raccordement. **Ce n’est ni une absence totale de structure, ni une cause unique démontrée de tous les problèmes cognitifs.** La disponibilité factuelle d’une preuve, une inconnue conceptuelle, une autorisation et la mémoire canonique gardent leurs frontières propres.

### 2. Réponses explicites aux dix questions de l’addendum

| Question | Statut | Conclusion et preuve |
|---|---|---|
| 1. Représentation générale des phrases ? | **PARTIEL** | Socle `UtteranceFrame/PredicateUnit/Argument/LatticeRelation` réellement réutilisable, pas simple liste de réponses. Couverture insuffisante pour toutes classes d’énoncés ; faux prédicats et cadres averbaux problématiques démontrés. S1–S3, sondes initiales et A/B ci-dessous. |
| 2. Réellement hiérarchique ? | **PROUVÉ dans le sous-ensemble représenté ; PARTIEL globalement** | `embedded_under`, clause, REPORTS/EMBEDS/CONDITIONS, coordinations, OperatorScopeRef sont des liens hiérarchiques exploitables. Pas arbre général de tous constituants ; des relations peuvent viser un mauvais hôte. Exemples négation principale/subordonnée et phrase rapportée avec Nadia. |
| 3. Indépendante de constructions lexicales connues ? | **PARTIEL** | Un nom inédit peut occuper sujet ou objet sans définition. Un prédicat inédit ne reçoit pas de cadre SVO général garanti : contenu conservé ouvert. L’extraction dépend de classes verbales, listes et gouverneurs connus ; ni indépendance totale ni absence de généralisation ne sont prouvées. Contrastes B. |
| 4. Relations et portée correctes ? | **PARTIEL** | Certaines négations et relations d’ordre sont distinctes ; nécessité/absence de nécessité/interdiction ne sont pas simplement aplaties. Quantification, copules modales, faux homographes et portées non licenciées restent limités. Tableaux ci-dessous et §4 du rapport initial. |
| 5. Référents/interlocuteurs/temps conservés ? | **PARTIEL** | Raw/spans/références/participants déclarés/temps existent. Les pronoms peuvent rester UNRESOLVED ; receiver/narrator ne sont pas automatiquement inférés ; demain n’est pas résolu en date. Conservation d’un champ ≠ résolution. S7/S9 et sondes C/temporelles. |
| 6. Exploitée par la cognition ? | **PROUVÉ pour certains consommateurs ; NON_RACCORDÉ pour d’autres** | B6 sérialise ; B7 lit la structure ; index et projections d’ordre consomment relations ; calibration offline lit les frames. Aucun raccord frame→Shazam public ni calibration riche→follow-up ledger trouvé. Matrice des frontières ci-dessous. |
| 7. Pertes/simplifications ? | **PROUVÉES localement** | `_compact` réduit volontairement ; LONG tronque explicitement ; sélection B6 peut omettre à cause d’une différence surface/lemme ; branche B6 True Voice lit uniquement unknowns. La structure complète ne disparaît pas de l’ensemble E11. Cas D et interfaces. |
| 8. Cause commune à plusieurs échecs ? | **PARTIEL** | La même interface morphologie→fonction contribue à plusieurs familles de faux prédicats, avec contrôle de disponibilité lexical. Omission B6 et non-exploitation downstream sont d’autres mécanismes. Leur part dans chaque refus historique n’est pas entièrement prouvée. Pas de cause universelle. |
| 9. Capacités sous-exploitées ? | **PROUVÉ / NON_RACCORDÉ selon chemin** | Frame riche, B7 source-bound, revue contextualisée `previous`, ordre BEFORE et calibration session existent. La continuité publique entre eux n’est pas équivalente à leurs fonctions prises séparément. |
| 10. Réparation fondamentale transversale ? | **PROPOSITION DOCUMENTAIRE ; HOLD implémentation** | Stabiliser le contrat d’identité/structure de l’énoncé entre analyses POS, sélection de fonction, fermeture, pertinence du packet et consommation. Réutiliser les contrats existants ; tester séparément chaque frontière. Aucun nouveau modèle, corpus, moteur ou entraînement recommandé automatiquement. |

`ABSENT` est réservé à une absence démontrée dans un contrat précis : par exemple pas de rôle spatial LOCATION/DESTINATION dans ObliqueArgumentRef actuel. Pour la stack entière ou une capacité non retrouvée, le statut reste `INCERTAIN/NOT_FOUND dans le périmètre`. `HOLD` reste une issue valide quand référence, fonction, preuve ou autorité manque.

### 3. Contrastes A–E exécutés : lexique, structure, référence, transport, usage

Nouveaux artefacts dans `A/addendum` : `INTERFACE_PROBES.json`, `RELEVANCE_CONTROL.json` et gardes. Exécution locale avec les mêmes protections offline : pas de modèle, réseau, processus enfant, accès aux sessions privées, écriture corpus/source ou mémoire. `WorkingStateRegistry` est uniquement en mémoire, sans persistance. Aucun résultat de raisonnement ou plan positif n’a été injecté.

**27 cas**, chacun parsé directement puis par l’adaptateur réel SENS/B6 : **54 appels locaux au parseur**. Un contrôle de sélection ajoute **1 parsing**, puis deux assemblages sur la même entrée : **55 appels locaux au parseur dans cet addendum**. Cela complète les56 du rapport initial sans les remplacer. Aucun appel HTTP.

Les **38 contrôles d’observation sont PASS / 0 FAIL** :27 égalités de frame complet SENS→B6, puis11 contrôles sur slots inconnus, référence, réduction et demande. Les **3 contrôles de causalité locale de sélection sont PASS /0FAIL**. Ces contrôles vérifient aussi des pertes ou défauts attendus : **leur PASS n’est pas un score de qualité linguistique, encore moins un GREEN global**. Aucune suite pytest historique n’est réexécutée.

| Classe diagnostique | Énoncé / intervention | Résultat réellement produit | Ce que cela établit / n’établit pas |
|---|---|---|---|
| **A — lexique reconnu, structure incorrecte** | « Le livre de Marie est rouge. » | Les six formes le/livre/de/Marie/est/rouge sont reconnues par `is_known_lexical_item`. Le frame produit pourtant LIVRER, avec objet `le,de marie`, et B6 KNOWN. | **PROUVÉ** : connaître les mots ne garantit pas leurs relations. Pas une preuve que le sens déclaré par le corpus est faux. |
| **B — structure partielle avec vocabulaire inconnu** | « Paul prépare le zorbuleqx. » | zorbuleqx non attesté ; PREPARE, sujet paul, objet NP `le zorbuleqx`, head zorbuleqx, référence PRESUPPOSED. B6 KNOWN descriptif. | **PROUVÉ** : slot objet reconnaissable sans définir la chose. KNOWN ne valide ni concept ni fait ni C273. |
| **B — sujet inconnu** | « Le zorbuleqx lance le test. » | EXECUTE, sujet zorbuleqx, objet test ; agent THIRD_PARTY, rôle THIRD_PARTY_ACTION. | **PROUVÉ** : dépendance sujet→prédicat conservée ici malgré nom inédit. Identité/nature de l’entité UNKNOWN. |
| **B — limite lorsque le prédicat est inconnu** | « Paul zorbuleqx le test. » | Aucune unité ; contenu `0–22:root` conservé comme missing ; B6 OPEN. | **PARTIEL/HOLD** : pas de prédicat inventé, mais pas d’arbre SVO abstrait complet démontré pour un verbe inédit. |
| **C — structure reconnue, référence inconnue** | « Prépare-le. » | PREPARE, objet PRONOUN/UNRESOLVED, `unresolved_reference:u1:le`, B6 OPEN. | **PROUVÉ** : action de langage reconnue, référent non choisi. L’ouverture est prudente, pas un échec lexical. |
| **D1 — réduction de représentation** | « Paul lance rapidement le test. » | EXECUTE(paul,test), MannerRef RATE/FAST sur u1. Full `semantic_frame` conservé à l’identique dans B6 ; résumé n’a pas `manner_modifiers` ; vue LONG de2065caractères tronquée à2048 avec drapeau explicite. | **PROUVÉ** : résumé ≠ cadre complet et LONG ≠ FULL. La réduction est déclarée, ne pas l’attribuer au sérialiseur exhaustif. |
| **D2 — structure correcte omise par sélection** | Même entrée de D1 ; query originale | tags `['lancer','sens']`, query tokens `lance/le/paul/rapidement/test`. Packet `state=[]`, omission `irrelevant_to_query`, unknowns vide. | **PROUVÉ** : représentation correcte disponible mais non exposée dans ce packet. Cause locale : comparaison littérale surface/lemme. |
| **D2 — contrôle de variable** | Même entrée, même digest, seule query de projection remplacée par « lancer » | Packet inclut la même entrée en LONG, toujours avec troncature explicite. Aucun changement du frame ou de ses contenus. | **PROUVÉ** : la variation de sélection vient de la clé de pertinence dans cette expérience. Ce contrôle n’est **pas** une proposition de réécrire les briefs utilisateurs. |
| **E — structure transmise et utilisée** | « Lance le test. » | REQUESTED, REQUEST, agent/target ADDRESSEE ; projection réelle `requested_world_actions=['EXECUTE']`, B6 `requested_is_authorized=false`. | **PROUVÉ** : un consommateur existant exploite la structure pour une projection gouvernable. Détection de demande ≠ permission/exécution. |
| **E — relation hiérarchique exploitée** | « Paul lance le test puis Nadia prépare le document. » | PRECEDES(u1,u2) ; index d’événements réel ; `attach_temporal_cues` consulté localement produit BEFORE/RELATIVE_ORDER_ONLY avec deux event_refs. | **PROUVÉ hors réseau** : relation consommable et exploitée par le helper existant. Son raccord direct au service public n’est pas démontré par cet appel local. |

#### Premier point de divergence propre au cas D2

```text
texte original → parse correct → StateEntry complet et KNOWN
    → tags = {lemme « lancer », « sens »}
    → project_entries(query=texte original)
    → query_tokens contient « lance », pas « lancer »
    → intersection tags/query vide
    → omitted: irrelevant_to_query ; packet.state vide
```

Références exactes : `sens_adapter.py:73–85` fabrique les tags depuis `u.lemma` ; `projection.py:34–38` tokenise sans lemmatisation ; `:81–104` applique l’intersection et omet un KNOWN non concordant. Un OPEN est au contraire exposé avec statut `UNKNOWN_RELEVANCE` si besoin. Cette asymétrie est une politique réelle de sélection ; le contrôle montre qu’un énoncé peut être omis dans le packet assemblé pour lui-même à cause de sa flexion.

Le chemin public `app/integration/cognition_shadow_memory_v0.py:46–63` appelle bien `assemble_context(text,registry,…)`, mais conserve `state_entries` complets séparément. **Perte dans une vue ciblée, pas effacement global d’E11.** Le lien causal entre ce mécanisme et chacun des refus éditoriaux historiques reste INCERTAIN sans replay pertinent. Aucune nouvelle génération n’a été faite pour le prétendre.

### 4. Matrice des frontières réellement composées

| Frontière / code | Structure entrée → sortie | Relations conservées | Réduction, ambiguïtés ou simplification | Exploitation réelle / statut |
|---|---|---|---|---|
| Texte→grammaire — S1/S4 | raw/tokens/analyses → UtteranceFrame | spans, unités, objets, clauses, enchâssement, relations, modificateurs | mauvaise sélection POS possible ; unités/valences connues nécessaires ; unknowns visibles selon détecteurs | **PARTIEL**, exécution A/B/P ; pas moteur à seule recherche de mots-clés |
| Grammaire→StateEntry — sens_adapter27/44 | frame → payload.semantic_frame + résumé | **Tous champs dataclass**, dont structures imbriquées | pas de perte silencieuse ; erreur explicite si non sérialisable | **PROUVÉ** :27 égalités exactes nouvelles ; cadre faux aussi transporté fidèlement |
| Registry→packet B6 — projection81/context_assembly70 | entrées+query → état inclus/omis | identités/digests/raisons/inconnues et frontières | sélection par tags ; LONG preview2048 ; réduction SHORT/omission si borne taille | **PROUVÉ** D : omission surface/lemme, prévisualisation déclarée |
| E11 assemblé→consommateurs — cognition_shadow_memory46/route865 | state_entries + context_packet + requests | entrées riches disponibles **à côté** du packet | disponibilité de deux vues ne prouve pas que chaque caller choisit la riche | **PROUVÉ statiquement**, aucune nouvelle vérification HTTP |
| StateEntry→B7 — detector18–88/validation59–114,134–243 | source structurée→requête/candidat/verdict | lit semantic_frame : sujets, objets, déixis, coordination, relations | ne revalide pas toute grammaire ; candidate liée aux champs source, pas fait monde | **PROUVÉ par code**, tests existants ; pas simple présence décorative |
| B7→M41 — route1059–1150 | candidats et résultats _res1/_res2→hypothèses | alternatives advisory, pas dominant | verdicts non utilisés pour conditionner cette construction d’hypothèses | **PARTIEL**, ne démontre pas acceptation B7 ni résolution C273 |
| Packet→responder — brody_real_response_pipeline71/98–101 | state_context_packet→snapshot b6_state_context_packet | copie de packet attachée | pas d’autre lecture de cette clé dans ce fichier ; le compositeur reparses raw228–234 | **STRUCTURE_TRANSPORTED_BUT_NOT_CONSUMED_IN_THIS_BRANCH** ; pas preuve de panne globale |
| Packet→True Voice — route1188/1210, full_runtime170, true_voice589–636 | packet→branche B6 consultative | unknowns repris et limites | pas lecture de state/semantic_frame/relations/modifiers dans cette branche | **PROUVÉ par lecture** ; cause de réponse fausse précise NON_DÉMONTRÉE par HTTP |
| Frame→calibration — user_expression_calibration91/115–125 | original + emitter/session/scope + contexte→analyses/candidats | raw, analyse complète, normalisations, provenance, incertitudes | annotations caller-supplied ≠ inférence autonome | **PROUVÉ statiquement / intégré offline**, pas préférence inventée |
| Sens déclaré→ancrage — même fichier48–61 | meaning/span→target_refs | ancre prédicats et objets | sujets/obliques/pronoms non ancres directes ; non-unicité garde MEANING_TARGET_UNRESOLVED | **PARTIEL**, fonction bornée, expression non supprimée |
| Contextual review→calibration — review_join280/390–404 ; calibration242/329 | frame+context(+previous possible)→vue située | participants/temps/perspectives/alternatives/historique disponible | calibration n’envoie pas previous ; son historique propre ne raccorde pas celui du review | **NON_RACCORDÉ pour cette continuité**, mécanisme existant sous-exploité |
| Calibration→True Voice — true_voice2352–2404 | interprétations renderable/préférences temporaires→questions V1/V2 | evidence_refs, target/source/turn/span ; validation recalculée | ne synthétise pas toutes alternatives ni ne choisit une intention ; refuse conflit/session partielle | **PARTIEL / offline intégré**, contenu cognitif non réécrit |
| Structure→Shazam public — route917–927/tree_signal_packet48–149 | req.message→mots-clés→vecteur34→signal | motifs, dominants et métriques readonly | aucune dépendance syntaxique ou référence SENS en entrée de ce chemin | **NON_RACCORDÉ** frame→Shazam ; le signal textuel est intégré séparément |
| Ledger→follow-up — session_memory_adapter50–167/runtime/full_runtime99–184 | dernier record→topic8premiers mots + flags de continuation | contexte de session borné, packet/snapshots adjacents | continuation par expressions fixes ; pas jointure aux analyses/révisions de calibration riche | **PARTIEL** ; ne pas appeler cela coréférence générale |
| Follow-up→True Voice — true_voice449–460/677–684 | conversation_topic+followup_resolved→rappel du fil | topic string | pas exploitation de toutes relations conversationnelles SENS | **PROUVÉ par code**, mémoire de session ≠ compréhension complète |
| Brody→B11 — brody_observation_adapter78/277–466 | receipt/texte/oracle/bundles→observation/évaluation | identité/exécution/provenance/health et oracle borné | pas validateur complet de frame ; appel automatique public non retrouvé dans app/apps/scripts | **NON_RACCORDÉ/INCERTAIN runtime**, pas perte fictive B6→B11 |
| Mémoire de travail — WorkingStateRegistry17–41 | StateEntry→registre adressable/snapshot | entrée entière immuable, doublons refusés | pas de mémoire durable ni résolution ajoutée | **PROUVÉ localement**, aucun writer canonique |

Cette matrice distingue transport, exposition et usage. Un champ stocké mais non lu ne démontre pas une capacité. Une projection volontairement réduite n’est pas automatiquement un défaut si un contrat l’annonce ; elle devient un risque de raccordement lorsqu’un consommateur attend la structure qu’elle n’expose pas.

### 5. Espace, temps, modalités et interlocuteurs

#### Relations structurelles et spatiales

Spans et ordre des tokens sont présents ; `unit`, `embedded_under`, `ObliqueArgumentRef`, groupes et relations décrivent des dépendances. Ce n’est pas un modèle spatial. `ObliqueArgumentRef` n’a que SOURCE/INSTRUMENT/UNRESOLVED dans le contrat actuel (`primitives.py:296–313`). Une localisation écrite n’est donc pas résolue par le simple fait d’avoir un groupe prépositionnel.

Sondes nouvelles : « Le document est sur la table » reste sans unité avec missing ; « Paul lance le test sur le serveur » conserve un oblique UNRESOLVED ; « sous le serveur » garde du contenu nominal non rattaché ; « Le serveur est derrière le bureau » reste OPEN sans unité. **PARTIEL** : expression brute préservée, dépendance PP parfois structurée, relation spatiale non établie. `contextualize_review.location` peut porter une déclaration ; aucune inférence spatiale générale ne s’en déduit. Tests existants : `test_oblique_argument_v0.py:38–81`.

#### Temps et ordre

- `PredicateUnit.tense_aspect` distingue ici PRESENT, PAST (« Paul a lancé… ») et FUTURE (« Paul lancera… demain ») ; la valeur exacte de chaque frame est conservée dans les artefacts.
- `PRECEDES` est produit sur « puis » ; le helper temporal l’attache aux événements comme BEFORE/RELATIVE_ORDER_ONLY. Aucun instant absolu, aucune causalité ni survenue vérifiée ajoutés.
- `demain` est conservé dans la déixis et ressort `UNRESOLVED_TEMPORAL_CUE`, sans event_ref fixé. Une date d’expression externe serait nécessaire pour une résolution calendaire, qui n’est pas démontrée ici.
- « Paul attend pendant deux heures » fait apparaître un faux PENDRE issu de pendant ; « deux heures » devient son objet nominal. **Aucune durée temporelle correcte n’est démontrée par ce cas.** La présence des mots/nombres n’est pas leur relation temporelle.
- La grammaire peut émettre `TEMPORAL_ANCHOR` pour quand/lorsque et `OVERLAPS` pour pendant que (`french_grammar.py:3411–3425`). `TEMPORAL_KINDS`, `project_temporal_flows:72–111` et `attach_temporal_cues:70–132` ne traitent que PRECEDES comme BEFORE. Ces autres relations restent dans le frame, mais leur exploitation temporelle au-delà est partielle.
- Une chaîne réellement composée existe pour BEFORE : `language_flow_projection.py:228` → `review_join_v1.py:97–102` / `ordered_meaning_flow.py:134,:240`. Le helper `attach_temporal_cues` n’a été trouvé appelé que par des tests dans le périmètre recherché ; son exécution manuelle de sonde ne crée pas un raccord public.

Tests pertinents inspectés, non réexécutés : `test_temporal_attachment.py:18–130`, `test_apres_que_temporal.py:31+`, `test_n12t_immediatement_temporal_cue.py`, `test_language_flow_projection.py`, `test_ordered_meaning_flow_contract.py`.

#### Négation, nécessité, interdiction et hypothèse

Les contrôles nouveaux ne confondent pas systématiquement ces catégories :

| Cas | Représentation observée | Limite |
|---|---|---|
| Paul ne lance pas… | EXECUTE négatif, rôle NEGATED | Négation d’une assertion n’est pas une autorisation. |
| Ne lance pas… | EXECUTE négatif, pragmatic FORBIDDEN, agent ADDRESSEE | Interdiction linguistique décrite, pas action du kernel. |
| Tu dois lancer… | EXECUTE sous OBLIGATION, REQUESTED/ADDRESSEE | Faux TAIRE parallèle issu de tu : portée utile présente mais cadre global imparfait. |
| Tu n’as pas à lancer… | contenu EXECUTE positif, EMBEDDED/MENTION, target NONE | Distinct d’une interdiction FORBIDDEN ; faux TAIRE persiste. Pas preuve de maîtrise de tous cas d’absence de nécessité. |
| Il ne faut pas nécessairement que… | NEED négatif, EXECUTE enchâssé, negated_scope_open | nécessairement est encore mal typé ; HOLD de portée conservé, pas sens définitivement choisi. |
| Il faut que Paul ne lance pas… | NEED positif, EXECUTE négatif sous NEED, WANTS | négation du contenu distincte ; relation WANTS grossière, ne suffit pas à tout modéliser. |
| Si Paul lance…, Nadia attend | CONDITIONS(u1,u2), EXECUTE HYPOTHETICAL | Le hôte WAIT est ASSERTED dans la sortie ; ne pas transformer automatiquement ce schéma en preuve d’événement ou de causalité. |

Ces distinctions s’ajoutent au couple SAY négatif/MENTIR négatif correctement contrasté dans le rapport initial. Elles ne justifient pas une conclusion de maîtrise générale des modalités ni l’effacement de l’ambiguïté.

#### Énonciation, réception, attribution

La sonde « Paul dit à Nadia que Léon prépare le test » donne SAY(paul)→REPORTS→PREPARE(léon), avec l’oblique à Nadia UNRESOLVED. La structure distingue qui parle de qui est sujet du contenu rapporté, mais ne transforme pas le groupe à Nadia en destinataire résolu sans licence. « Paul donne le document à Nadia » garde DONNER, sujet paul, objet document et rôle PP ouvert. **Fonction écrite reconnaissable ≠ destinataire/receveur établi.**

Source épistémique « Selon Nadia » et participants déclarés sont conservés dans les structures où ils sont prévus ; une source rapportée n’établit pas la vérité du contenu. Les temps d’énonciation, interprétation, observation et réévaluation de SENS situé sont distincts, mais déclarés. Les rôles auteur/narrateur/personnage ne doivent pas être remplis par défaut avec la même identité.

### 6. Figures, poésie et fonctions expressives restent au centre du test de généralité

Les résultats §7 du rapport sont maintenus intégralement. Les figures et la versification ne sont pas traitées comme du vocabulaire supplémentaire : elles interrogent l’organisation des lectures, de l’attribution, du rythme, des niveaux d’énonciation et de l’implicite. Les contrats génériques d’alternatives et de perspectives sont des fondations réutilisables, pas une reconnaissance effective d’ironie, métaphore ou voix poétique.

Aucun raccord textuel opérationnel de ce type n’a été retrouvé dans les chemins et branches examinés. P155 ne construit pas son mapping depuis la phrase. Les rimes ne sont pas des suffixes écrits ; l’élision n’est pas une phonologie. Les sauts de ligne conservés dans raw ne sont pas encore des unités de versification. **INCERTAIN hors périmètre ; NOT_FOUND pour les analyseurs recherchés ; HOLD sur la déclaration d’une compétence littéraire.**

La suite de validation devra donc regarder la même architecture sur langage ordinaire, discours rapporté, lecture littérale/figurée et structures de vers, et non créer une exception pour chaque expression. Aucun nouveau moteur littéraire, corpus ou entraînement n’est proposé automatiquement par cet addendum.

### 7. Causes communes : ce qui est établi et ce qui ne l’est pas

| Hypothèse transversale | Niveau de preuve | Portée admissible |
|---|---|---|
| Mauvaise sélection POS/fonction dégrade sujets/objets/modificateurs/attributions puis fermeture | **PROUVÉ sur plusieurs phrases**, contrôle lexical du rapport initial | Explique un mécanisme partagé par plusieurs symptômes ; ne prouve pas que tous les FAIL en dépendent. |
| Structure correcte omise au stade de pertinence B6 | **PROUVÉ causalement sur D2**, seule query varie et entrée inchangée | Exposition du packet dépend ici d’un mismatch surface/lemme. E11 garde l’original. Effet sur chaque refus historique non rejoué. |
| Résumés/preview et branches qui ne lisent que unknowns limitent la finesse de la restitution | **Réductions et non-exploitation PROUVÉES par code**, réponse causale précise INCERTAINE | Peut contribuer au générique ; aucun nouveau texte public obtenu pour démontrer cet effet dans un cas particulier. |
| Références/corrections intertour mal raccordées | **PARTIEL/NON_RACCORDÉ** dans calibration/fullruntime | La structure de révision existe, mais le previous SENS et le suivi ledger ne composent pas une résolution générale. Pas simple déficit de vocabulaire. |
| Absence de preuve factuelle, de writer ou d’autorité | **Frontières distinctes**, HOLD à préserver | Stabiliser le langage ne remplace ni B8, ni KX108/Binder, ni autorisation mémoire. |

Ainsi, l’intuition architecturale de l’addendum est étayée comme **potentiel transversal conditionnel**, pas comme promesse que la grammaire débloquera tout. Une règle apprise ou une réponse élégante ne doit pas masquer une représentation fausse, ni l’inverse : un cadre correct ne suffit pas si un consommateur ne le reçoit pas ou ne le lit pas.

### 8. Capacités existantes à réutiliser et prochaine décision

À réutiliser avant tout nouveau développement :

- analyses morphologiques multi-POS déjà dans le corpus ; groupes/arguments/spans et ambiguïtés du parseur existant ; contrôle de fermeture SENS ;
- `semantic_frame` exhaustif, StateEntry immuable, registry de travail, raisons d’omission et visibilité du packet ;
- B7 source-bound, pas de nouvelle autorité de désambiguïsation ;
- perspectives/participants/temps/révision `previous` de contextualize_review, actuellement non raccordée dans la continuité de calibration ;
- projections de relations ordonnées et limites temporelles explicites ;
- True Voice et compositeur natifs existants, à alimenter seulement en propositions admissibles ;
- protocole éducatif et examen indépendant déjà documentés, **sans déplacer ce lot vers l’entraînement**.

**Réparation fondamentale candidate, non exécutée : un lot de fidélité structurelle entre production et consommation.** Il devra tester séparément (1) choix POS/fonction sans suppression d’alternatives, (2) cohérence/complétude avant closure, (3) identité de l’énoncé dans la sélection de contexte malgré la flexion, (4) consommation explicite des relations nécessaires par chaque caller. Ne pas régler D2 en réécrivant les demandes en infinitifs, ni en exposant tout sans contrôle ; ne pas régler les faux cadres fermés en supprimant le corpus.

Une seule décision est soumise : **autoriser ou non ce lot de fidélité structurelle avec critères A–E figés avant correction**. Les objectifs de production, de mémoire et de formation ne sont pas ouverts par cet audit. KX108, C273/C274/C275 et B8 restent inchangés ; aucune amélioration de structure ne confère une autorisation.

### 9. Bilan de l’addendum

**FAIT** : compléments d’interfaces, espace/temps/énonciation,27cas et contrôle de pertinence, section ajoutée au rapport conservé.

**PROUVÉ** : lexique sans bonne structure ; structure avec nom inédit ; référence ouverte distincte ; transport complet SENS→StateEntry ; omission locale par pertinence ; réduction LONG explicite ; projection de demande et ordre relatif consommés par des fonctions existantes. Les checks valident ces observations, pas une maîtrise globale.

**PARTIEL / NON_RACCORDÉ** : interprétation de verbes inconnus, références intertour, spatial, ancrage temporel, usage fin des frames par certaines branches Brody/True Voice, continuity calibration/session/Shazam/B11.

**INCERTAIN / HOLD** : contribution précise de chacun à tous refus historiques, compréhension figurative générale, résolution complète du dialogue et apprentissage runtime. Ces points ne sont ni masqués ni artificiellement résolus.

`READ_ONLY — STRUCTURAL_LANGUAGE_FOUNDATION_PARTIAL — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE — NO_GLOBAL_GREEN`

STOP après intégration documentaire. Aucun code, test historique, corpus, configuration, service ou preuve E2E modifié. Aucun transfert Studio, réseau, POST, redémarrage, commit, push, merge, reset ou publication.

### 10. Registre des27sondes complémentaires et de leur préservation

Les statuts ci-dessous sont les sorties réelles ; un KNOWN décrit le cadre SENS, pas la vérité du contenu. Les erreurs de prédication restent visibles.

| Cas | Expression | Prédicats / sujets / objets | B6 | Relations / blocages |
|---|---|---|---|---|
| A | Le livre de Marie est rouge. | LIVRER(None;le,de marie) | KNOWN |  ;  |
| B_object | Paul prépare le zorbuleqx. | PREPARE(paul;le zorbuleqx) | KNOWN |  ;  |
| B_subject | Le zorbuleqx lance le test. | EXECUTE(zorbuleqx;le test) | KNOWN |  ;  |
| B_predicate | Paul zorbuleqx le test. | aucune unité | OPEN |  ; missing:unanalyzed_predicative_content:0-22:root |
| C | Prépare-le. | PREPARE(None;le) | OPEN |  ; unresolved_reference:u1:le |
| D | Paul lance rapidement le test. | EXECUTE(paul;le test) | KNOWN |  ;  |
| E_assertion | Paul lance le test. | EXECUTE(paul;le test) | KNOWN |  ;  |
| E_request | Lance le test. | EXECUTE(None;le test) | KNOWN |  ;  |
| participants | Paul donne le document à Nadia. | DONNER(paul;le document) | OPEN |  ; oblique_role_unresolved:b1 |
| reported | Paul dit à Nadia que Léon prépare le test. | SAY(paul;) ; PREPARE(léon;le test) | OPEN | REPORTS(u1→u2) ; oblique_role_unresolved:b1 |
| wish | Je souhaite que Paul prépare le test. | SOUHAITER(je;) ; PREPARE(paul;le test) | OPEN | EMBEDS(u1→u2) ; ambiguity:unresolved_complement_governance:u2 |
| negation | Paul ne lance pas le test. | EXECUTE(paul;le test) | KNOWN |  ;  |
| necessity | Tu dois lancer le test. | TAIRE(None;) ; EXECUTE(tu;le test) | KNOWN |  ;  |
| absence_of_necessity | Tu n'as pas à lancer le test. | TAIRE(None;) ; EXECUTE(None;le test) | KNOWN |  ;  |
| prohibition | Ne lance pas le test. | EXECUTE(None;le test) | KNOWN |  ;  |
| hypothesis | Si Paul lance le test, Nadia attend. | EXECUTE(paul;le test) ; WAIT(nadia;) | KNOWN | CONDITIONS(u1→u2) ;  |
| temporal_order | Paul lance le test puis Nadia prépare le document. | EXECUTE(paul;le test) ; PREPARE(nadia;le document) | KNOWN | PRECEDES(u1→u2) ;  |
| past | Paul a lancé le test. | EXECUTE(paul;le test) | KNOWN |  ;  |
| future | Paul lancera le test demain. | EXECUTE(paul;le test) | KNOWN |  ;  |
| duration | Paul attend pendant deux heures. | WAIT(paul;) ; PENDRE(None;deux heures) | KNOWN |  ;  |
| space | Le document est sur la table. | aucune unité | OPEN |  ; missing:unanalyzed_predicative_content:0-28:root |
| space_on | Paul lance le test sur le serveur. | EXECUTE(paul;le test) | OPEN |  ; oblique_role_unresolved:b1 |
| space_under | Paul lance le test sous le serveur. | EXECUTE(paul;le test sous) | OPEN |  ; missing:unanalyzed_predicative_content:24-34:unattached_nominal_of=u1 |
| space_behind | Le serveur est derrière le bureau. | aucune unité | OPEN |  ;  |
| modal_scope | Il ne faut pas nécessairement que Paul lance le test. | NEED(il;nécessairement) ; EXECUTE(paul;le test) | OPEN | EMBEDS(u1→u2) ; ambiguity:negated_scope_open:u2 |
| negative_content | Il faut que Paul ne lance pas le test. | NEED(il;) ; EXECUTE(paul;le test) | KNOWN | WANTS(u1→u2) ;  |
| source | Selon Nadia, Paul lance le test. | EXECUTE(paul;le test) | KNOWN |  ;  |

Relevé de contrôle :

- Rapport initial conservé intégralement en préfixe ; SHA-256 avant ajout : `ed8a5ba1ac8ba253bcf9798577333a399cb1357d97844fc00769f52a837b872f`.
- Sources/tests : 1404 empreintes comparées, zéro dérive ; HEAD `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa` inchangé.
- Studio : 69 fichiers suivis comparés, zéro dérive ; manifeste épinglé inchangé. Aucun transfert ni changement de configuration.
- 38 contrôles diagnostiques +3 contrôles de sélection PASS,0FAIL ; aucune nouvelle exécution des suites historiques. Deux connexions SQLite readonly dans les sondes d’interfaces, une dans le contrôle de sélection ; gardes réseau/processus/écriture source/lecture privée :0tentative.
- `INTERFACE_PROBES.json` conserve frames, StateEntries, résumés, packets, index, attachements temporels, vues LONG/FULL et contrôles. `RELEVANCE_CONTROL.json` conserve même entrée/digest et les deux queries de projection. Aucun payload de mémoire privée ou receipt réel ajouté.

**READ_ONLY — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE — STOP après addendum documentaire.**
