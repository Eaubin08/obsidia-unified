# Calibration utilisateur et interprétation contextuelle — 28 octobre 2026

Mode : APPLY ; Layer : CONNECTORS ; Risk : MEDIUM ; statut NON_FREEZE.

## Résultat et portée

Un raccord Python explicite et hors réseau permet désormais de conserver l'expression d'origine, de transporter des déclarations structurées de contexte de session et d'ajouter des lectures consultatives à l'exploration native Brody V1/V2. Il ne constitue ni un profil utilisateur appris, ni une résolution sémantique automatique, ni un plan opérationnel autorisé.

KX108_ONLY ; MEMORY_WRITE_HOLD ; aucun POST, modèle réel, redémarrage, transfert Studio, publication ou opération Git de mutation.

Les exemples positifs de préférence/correction ci-dessous sont des fixtures synthétiques. Aucun historique personnel réel n'a été lu ni inventé. « qualité », « rapidité » et « présence humaine » ne sont pas attribuées à l'utilisateur réel comme préférences connues.

## Sources examinées et responsabilités effectives

Producteur de développement : `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`, branche `feat/jarvis-advanced-obsidia-integration-v0`, HEAD `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`, avec WIP préexistant. Le HEAD seul ne décrit donc pas le code testé. Les empreintes des fichiers de ce lot et le statut complet sont dans `FINAL_VERIFICATION.json`.

Référence fournie : `C:\Users\User\Desktop\OBSIDIA_WORK\obsidia-recovery-a-shazam34`, branche `recovery/a-shazam-34-trees-v0`, HEAD `21ab454a177278991903613e1471a7f9ba483403`, statut propre au contrôle final. Les sept fichiers comparés sont identiques au producteur. Détail : `EXTERNAL_SHAZAM_REFERENCE.json`. Aucun transfert.

| Composant réel | Responsabilité observée | Limite |
|---|---|---|
| `periphery/language/lexical_calibrator.py` : `_normalize`, `calibrate_lexical_knownness`, `calibrate_lexical_with_corpus` | Comparaison lexicale, formes originales et corpus épinglé | Attestation lexicale ne prouve ni sens ni fait |
| `app/semantic/lattice/french_grammar.py` : `parse_utterance` | Analyse du texte original et spans | Pas d'inférence de préférence personnelle |
| `app/semantic/lattice/review_join_v1.py` : `contextualize_review` | Contexte, participants, perspectives et alternatives déclarés | Contexte incomplet conservé comme tel |
| `app/harness/state_explicit/sens_adapter.py` : `contextual_sens_entry` | Transport SENS contextualisé | Une interprétation ouverte n'est pas une vérité |
| `periphery/cognitive_trees/shazam_cognitif.py`, `tree_signal_packet.py`, `memory_world_mapper.py` | Signaux typés et motifs contextuels ; aucune décision/exécution | Pas de reconnaissance personnelle ni d'apprentissage de langage utilisateur démontré |
| `apps/obsidia_api/brody_session_memory_adapter.py`, `brody_session_memory_runtime.py` | Relecture/organisation de traces de session et candidats pending review | Pas de preuve d'une préférence ; un indicateur de présence de hash n'est pas une vérification cryptographique du rôle humain |
| `periphery/brody_runtime/f36_user_scenario_controlled_response.py`, `f37_multi_domain_user_scenarios_readonly.py` | Enveloppes de scénarios readonly | Ne constituent pas une calibration personnelle |
| `apps/obsidia_api/brody_true_voice_adapter.py` | Réalisation native à partir du contenu sélectionné | Ne doit pas inventer une intention pour imiter un style |
| `periphery/language/pre_response_calibrator.py` : `calibrate_pre_response` | Contrôle C275 du texte final consultatif | Ses refus restent bloquants |

La branche linguistique `feat/claude-linguistic-repair-m42-v0` au SHA `d6a5cf0697f5dcd44019bd5aef41dc36b1d2ba57` et `main`/`exp/semantic-grammar-cognitive-lattice-v0` au SHA `553df13d7bc8746ba582649d08a07a7f1478d081` ont été comparées de manière ciblée. Le raccord courant conserve les formes originales et les protections des noms propres ; aucun remplacement de branche.

Les racines Jarvis candidates n'ont pas été trouvées pendant cette recherche ; cela signifie NOT_INSPECTED, pas absence globale de capacité. Aucun OS IR autonome n'a été localisé. Les projections Reverse OS consultées ne démontrent pas de contrat de corrections personnelles. Les préférences techniques de modèle du Router ne sont pas des préférences linguistiques de l'utilisateur.

## Contrat nouveau et réutilisation

Fichier nouveau : `apps/obsidia_api/brody_user_expression_calibration.py`.

Fonctions : `calibrate_user_expression()` et `validate_user_expression_calibration()`.

Entrée : texte original et identifiants optionnels d'émetteur, session et portée ; paquet `BRODY_SUPPLIED_EXPRESSION_CONTEXT_V1`, avec liste bornée de 32 événements et frontières readonly, memory_write=false, canonical_write=false, KX108_ONLY.

Chaque événement contient identité locale, émetteur/session/portée, rôle de source, référence, texte source, surface et valeur avec leurs spans exacts, type/facette, opération DECLARE ou CORRECT et références supersedes. Types bornés : FORM_EQUIVALENCE, MEANING_DECLARATION, LEXICAL_PREFERENCE. Les valeurs sont des déclarations fournies, pas des interprétations extraites automatiquement de prose arbitraire.

Sortie : `BRODY_USER_EXPRESSION_CALIBRATION_V1`, expression originale, candidats de normalisation non appliqués, analyses existantes, observations locales, interprétations distinctes, incertitudes, preuves conservées et provenance.

Les comparaisons de formes utilisent la normalisation lexicale existante. L'attribution d'un sens déclaré exige une mention exacte NFC dans la source : une égalité obtenue en supprimant les accents ne transfère pas automatiquement une interprétation. Les spans lexicaux ciblés et les spans structuraux restent distincts.

Les corrections doivent viser des événements antérieurs du même émetteur/session/portée/type. Les cycles, corrections étrangères, incohérences et annotations contradictoires d'une même source sont refusés. Une source rejouée sous d'autres identifiants ou références ne devient pas un nouvel échantillon. Une correction reclassifiant la même source ne fabrique pas un apprentissage.

La cohérence de plusieurs échantillons distincts fournis peut être comptée ; `profile_established=false`. Des copies exactes sont dédupliquées de manière conservatrice. Le contrat ne peut pas authentifier à lui seul l'auteur réel ni l'indépendance de deux tours fournis par un appelant : ce raccord n'est pas une frontière d'authentification.

Les labels sémantiques sont bornés et qualifiés lexicalement. Les phrases assertives, séparateurs de citation et contenus permettant d'insérer un brouillon préécrit sont refusés comme labels. Cette qualification ne constitue pas une validation factuelle.

Raccord : `compose_user_contextual_exploration()` ajouté au compositeur existant ; `realize_user_context_questions()` ajouté à True Voice. Le texte original passe inchangé au mécanisme d'exploration existant. Chaque phrase existante et son contenu sont préservés ; les lectures déclarées sont ajoutées comme lectures consultatives avec références. Le texte combiné repasse C275. Les fonctions de validation redérivent la sortie et comparent les empreintes canoniques, avec types JSON stricts.

Ce port Python est opt-in, hors réseau. Aucune route publique ou ingestion automatique des conversations n'a été ajoutée. Aucune lecture de sessions privées, aucun profil persistant, aucune écriture mémoire. Les préférences lexicales et le style restent NOT_APPLIED. Le rôle Shazam est explicitement NOT_INVOKED_WITHOUT_ACTIVATION_VECTOR ; il ne sélectionne pas de préférence.

## Rejeu service client : représentations réellement produites

Brief original : « Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ? »

Les quatre contextes ci-dessous sont contrôlés par les tests. Aucun snapshot positif ni plan attendu n'est injecté dans le parcours autonome. Les événements de déclaration sont des fixtures, clairement identifiées par `fixture:*`.

### Contexte absent

```json
{
  "original_expression": "Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ?",
  "speaker": {
    "emitter_id": "fixture-user-a",
    "identity_status": "DECLARED_NOT_AUTHENTICATED"
  },
  "normalization_candidates": [
    {
      "kind": "PARSER_COMPARISON_FORM",
      "proposed_form": "comment une petite entreprise peut utiliser l' ia pour améliorer son service client sans perdre le contact humain ?",
      "applied_to_source": false,
      "semantic_selection": false,
      "semantic_equivalence": "NOT_ESTABLISHED",
      "provenance": {
        "function": "parse_utterance",
        "path": "C:\\Users\\User\\Desktop\\obsidia-jarvis-advanced-integration-v0\\app\\semantic\\lattice\\french_grammar.py",
        "sha256": "09ca046a1116f37687b9569e5ba7c6e66d7cfd2c66b45862c65bdcfe860aa5d5"
      }
    }
  ],
  "interpretations": [
    {
      "term": "améliorer",
      "meaning": null,
      "status": "SOURCE_MEANING_OPEN",
      "target_refs": [
        {
          "unit_id": "u2",
          "span": [
            54,
            63
          ]
        }
      ],
      "evidence_refs": [],
      "selection_hint": null,
      "semantic_resolution": false,
      "verified_fact": false
    }
  ],
  "uncertainties": [
    "USER_PREFERENCE_UNKNOWN",
    "SUPPLIED_DECLARATIONS_NOT_FACTUAL_OR_SEMANTIC_PROOF"
  ],
  "style_adaptation": {
    "status": "NOT_APPLIED",
    "content_mutation_allowed": false
  },
  "operational_plan_status": "HOLD"
}
```

#### Texte V1 réellement produit

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Une vérification pourrait porter sur « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas perdre le contact humain ».

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

#### Texte V2 réellement produit

Est-ce qu'une vérification peut porter sur « améliorer son service client » ?

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas perdre le contact humain » ?

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### Contexte explicite simulé

```json
{
  "original_expression": "Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ?",
  "speaker": {
    "emitter_id": "fixture-user-a",
    "identity_status": "DECLARED_NOT_AUTHENTICATED"
  },
  "normalization_candidates": [
    {
      "kind": "PARSER_COMPARISON_FORM",
      "proposed_form": "comment une petite entreprise peut utiliser l' ia pour améliorer son service client sans perdre le contact humain ?",
      "applied_to_source": false,
      "semantic_selection": false,
      "semantic_equivalence": "NOT_ESTABLISHED",
      "provenance": {
        "function": "parse_utterance",
        "path": "C:\\Users\\User\\Desktop\\obsidia-jarvis-advanced-integration-v0\\app\\semantic\\lattice\\french_grammar.py",
        "sha256": "09ca046a1116f37687b9569e5ba7c6e66d7cfd2c66b45862c65bdcfe860aa5d5"
      }
    }
  ],
  "interpretations": [
    {
      "term": "améliorer",
      "meaning": "la qualité des réponses",
      "status": "DECLARED_MEANING_NOT_VERIFIED",
      "target_refs": [
        {
          "unit_id": "u2",
          "kind": "PREDICATE",
          "span": [
            54,
            63
          ],
          "structural_span": [
            54,
            63
          ],
          "role": "PURPOSE"
        }
      ],
      "evidence_refs": [
        "e1"
      ],
      "selection_hint": "USER_DECLARED_INTERPRETATION",
      "semantic_resolution": false,
      "verified_fact": false
    }
  ],
  "uncertainties": [
    "SUPPLIED_DECLARATIONS_NOT_FACTUAL_OR_SEMANTIC_PROOF"
  ],
  "style_adaptation": {
    "status": "NOT_APPLIED",
    "content_mutation_allowed": false
  },
  "operational_plan_status": "HOLD"
}
```

#### Texte V1 réellement produit

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Une vérification pourrait porter sur « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas perdre le contact humain ».

Cette piste reprendrait la contrainte explicite du brief.

Une lecture déclarée de « améliorer » pourrait porter sur « la qualité des réponses ».

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

#### Texte V2 réellement produit

Est-ce qu'une vérification peut porter sur « améliorer son service client » ?

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas perdre le contact humain » ?

Cette piste reprendrait la contrainte explicite du brief.

Est-ce qu'une lecture déclarée de « améliorer » peut porter sur « la qualité des réponses » ?

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### Correction explicite simulée

```json
{
  "original_expression": "Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ?",
  "speaker": {
    "emitter_id": "fixture-user-a",
    "identity_status": "DECLARED_NOT_AUTHENTICATED"
  },
  "normalization_candidates": [
    {
      "kind": "PARSER_COMPARISON_FORM",
      "proposed_form": "comment une petite entreprise peut utiliser l' ia pour améliorer son service client sans perdre le contact humain ?",
      "applied_to_source": false,
      "semantic_selection": false,
      "semantic_equivalence": "NOT_ESTABLISHED",
      "provenance": {
        "function": "parse_utterance",
        "path": "C:\\Users\\User\\Desktop\\obsidia-jarvis-advanced-integration-v0\\app\\semantic\\lattice\\french_grammar.py",
        "sha256": "09ca046a1116f37687b9569e5ba7c6e66d7cfd2c66b45862c65bdcfe860aa5d5"
      }
    }
  ],
  "interpretations": [
    {
      "term": "améliorer",
      "meaning": "la qualité des réponses",
      "status": "DECLARED_MEANING_NOT_VERIFIED",
      "target_refs": [
        {
          "unit_id": "u2",
          "kind": "PREDICATE",
          "span": [
            54,
            63
          ],
          "structural_span": [
            54,
            63
          ],
          "role": "PURPOSE"
        }
      ],
      "evidence_refs": [
        "e2"
      ],
      "selection_hint": "USER_DECLARED_CORRECTION",
      "semantic_resolution": false,
      "verified_fact": false
    }
  ],
  "uncertainties": [
    "SUPPLIED_DECLARATIONS_NOT_FACTUAL_OR_SEMANTIC_PROOF"
  ],
  "style_adaptation": {
    "status": "NOT_APPLIED",
    "content_mutation_allowed": false
  },
  "operational_plan_status": "HOLD"
}
```

#### Texte V1 réellement produit

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Une vérification pourrait porter sur « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas perdre le contact humain ».

Cette piste reprendrait la contrainte explicite du brief.

Une lecture déclarée de « améliorer » pourrait porter sur « la qualité des réponses ».

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

#### Texte V2 réellement produit

Est-ce qu'une vérification peut porter sur « améliorer son service client » ?

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas perdre le contact humain » ?

Cette piste reprendrait la contrainte explicite du brief.

Est-ce qu'une lecture déclarée de « améliorer » peut porter sur « la qualité des réponses » ?

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### Lectures multiples simulées

```json
{
  "original_expression": "Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ?",
  "speaker": {
    "emitter_id": "fixture-user-a",
    "identity_status": "DECLARED_NOT_AUTHENTICATED"
  },
  "normalization_candidates": [
    {
      "kind": "PARSER_COMPARISON_FORM",
      "proposed_form": "comment une petite entreprise peut utiliser l' ia pour améliorer son service client sans perdre le contact humain ?",
      "applied_to_source": false,
      "semantic_selection": false,
      "semantic_equivalence": "NOT_ESTABLISHED",
      "provenance": {
        "function": "parse_utterance",
        "path": "C:\\Users\\User\\Desktop\\obsidia-jarvis-advanced-integration-v0\\app\\semantic\\lattice\\french_grammar.py",
        "sha256": "09ca046a1116f37687b9569e5ba7c6e66d7cfd2c66b45862c65bdcfe860aa5d5"
      }
    }
  ],
  "interpretations": [
    {
      "term": "améliorer",
      "meaning": "la qualité des réponses",
      "status": "DECLARED_MEANING_NOT_VERIFIED",
      "target_refs": [
        {
          "unit_id": "u2",
          "kind": "PREDICATE",
          "span": [
            54,
            63
          ],
          "structural_span": [
            54,
            63
          ],
          "role": "PURPOSE"
        }
      ],
      "evidence_refs": [
        "e1"
      ],
      "selection_hint": "USER_DECLARED_INTERPRETATION",
      "semantic_resolution": false,
      "verified_fact": false
    },
    {
      "term": "améliorer",
      "meaning": "la présence humaine",
      "status": "DECLARED_MEANING_NOT_VERIFIED",
      "target_refs": [
        {
          "unit_id": "u2",
          "kind": "PREDICATE",
          "span": [
            54,
            63
          ],
          "structural_span": [
            54,
            63
          ],
          "role": "PURPOSE"
        }
      ],
      "evidence_refs": [
        "e2"
      ],
      "selection_hint": "USER_DECLARED_INTERPRETATION",
      "semantic_resolution": false,
      "verified_fact": false
    }
  ],
  "uncertainties": [
    "MULTIPLE_DECLARED_MEANINGS",
    "SUPPLIED_DECLARATIONS_NOT_FACTUAL_OR_SEMANTIC_PROOF"
  ],
  "style_adaptation": {
    "status": "NOT_APPLIED",
    "content_mutation_allowed": false
  },
  "operational_plan_status": "HOLD"
}
```

#### Texte V1 réellement produit

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Une vérification pourrait porter sur « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas perdre le contact humain ».

Cette piste reprendrait la contrainte explicite du brief.

Une lecture déclarée de « améliorer » pourrait porter sur « la qualité des réponses ».

Une lecture déclarée de « améliorer » pourrait porter sur « la présence humaine ».

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

#### Texte V2 réellement produit

Est-ce qu'une vérification peut porter sur « améliorer son service client » ?

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas perdre le contact humain » ?

Cette piste reprendrait la contrainte explicite du brief.

Est-ce qu'une lecture déclarée de « améliorer » peut porter sur « la qualité des réponses » ?

Est-ce qu'une lecture déclarée de « améliorer » peut porter sur « la présence humaine » ?

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

## Tests réellement exécutés

Les suites ci-dessous se recouvrent ; leurs nombres ne doivent pas être additionnés comme tests distincts. Journaux, XML et compteurs de garde sont conservés dans le dossier d'artefacts indiqué à la fin.

| Suite | PASS | FAIL | SKIP |
|---|---:|---:|---:|
| user_calibration | 64 | 0 | 0 |
| calibration_components | 13 | 0 | 0 |
| exploration | 62 | 0 | 0 |
| criteria | 44 | 0 | 0 |
| service_dependencies | 40 | 0 | 0 |
| planning | 49 | 0 | 0 |
| dependencies | 49 | 0 | 0 |
| contextual | 55 | 0 | 0 |
| b11 | 28 | 0 | 0 |
| wh | 80 | 20 | 0 |
| all_final | 499 | 54 | 0 |

Les 64 tests ciblés finaux passent après la dernière correction anti-rejeu. La suite élargie et grammaticale a été exécutée avant les derniers durcissements internes du nouveau module de calibration ; le compositeur, True Voice et les composants historiques n'ont pas changé après ces exécutions. Les derniers durcissements ont chacun été rejoués dans la suite ciblée. On ne présente pas ces suites historiques comme une réexécution finale de tous les nouveaux cas.

Comparaison des identifiants d'échecs avec BASELINE_all_final.xml et BASELINE_wh.xml : aucun nouveau et aucun retiré. Régression élargie : 499 PASS / 54 FAIL. Grammaire : 80 PASS / 20 FAIL. Aucun GREEN global. Les dix FAIL producteurs historiques plus anciens ne sont pas la référence complète actuelle ; les ensembles de 54 et 20 sont conservés et comparés explicitement.

RED puis correction : suite initiale de 47 échecs pour port absent ; ensuite cas adverses reproduits pour validation des types, attribution exacte, rejeu, labels et surfaces sémantiques. Les journaux RED séparés restent disponibles. Les négatifs couvrent les sources falsifiées/mal cadrées, rôles assistant, émetteurs étrangers, cycles, absence de corpus, ambiguïtés, préférences sans preuve, promotion mémoire, inconnu réel `zxqvortex`, C275 et HOLD/BLOCK. Une réduction d'inconnues n'est jamais interprétée comme une preuve factuelle.

Les compteurs des essais hors réseau sont dans les fichiers *_guard.json : aucune tentative réseau, subprocess, écriture source ou lecture de session privée dans la suite ciblée. Les deux connexions SQLite du test ciblé sont forcées en lecture seule pour le corpus lexical, pas un writer de mémoire canonique. Des paires IPC locales de framework sont préparées avant le garde pour les suites async ; elles ne constituent pas des appels aux services.

## Préservation et limites

Les 3 803 empreintes relevées dans Studio sont identiques au relevé initial. Les 1 537 fichiers du déploiement concordent avec le manifeste. Empreinte du manifeste : `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`.

Les fichiers existants des groupes grammaire, B6, B7, B8, B11, langage, arbres et Reverse OS sont inchangés par rapport au relevé de début. Dans apps, seuls les deux raccords identifiés ont changé ; le module de calibration est nouveau. Le WIP préalable de ces fichiers reste présent. Les ajouts ne remplacent pas les fonctions historiques. Les diffs avant/après sont conservés.

Le plan opérationnel reste HOLD dans les quatre rejeux. Les lectures déclarées permettent une exploration plus contextualisée, pas le choix automatique d'un critère observable. Aucune métrique, ressource, intention humaine ou observation réelle n'est inventée. Aucune proportion/probabilité numérique de compréhension n'est déduite sans calibration.

Les textes sont encore des explorations prudentes et répétitives, pas des publications abouties. Une déclaration de contexte n'implique ni résolution C273, ni fait vérifié, ni autorisation d'action. Un contexte utilisateur structuré réellement autorisé reste nécessaire pour une adaptation personnelle effective.

## Verdicts

| Champ | État établi |
|---|---|
| CALIBRATION_COMPONENTS_FOUND | YES : fonctions lexicales, SENS, calibration préraisonnement/préréponse et réalisation réutilisées |
| SHAZAM_ROLE_CONFIRMED | CONTEXT_SIGNAL_ONLY ; pas de profil linguistique démontré ; référence 21ab454a sans transfert |
| TRUE_VOICE_ROLE_CONFIRMED | Réalisation native des lectures déclarées ; aucun changement du contenu cognitif initial |
| USER_EXPRESSION_PRESERVED | YES ; texte original et spans conservés |
| CONTEXTUAL_INTERPRETATION | CONSULTATIVE_DECLARATIONS_ONLY ; aucune résolution sémantique/factuelle automatique |
| USER_PREFERENCE_EVIDENCE | SYNTHETIC_TEST_EVIDENCE_ONLY ; aucune préférence personnelle réelle acquise |
| AMBIGUITY_PRESERVED | YES ; plusieurs lectures actives et perspective inconnue conservées |
| AUTONOMOUS_PATH_RESULT | Exploration V1/V2 disponible hors réseau ; plan opérationnel HOLD |
| MEMORY_WRITE_HOLD_PRESERVED | YES ; aucun writer ni profil persistant |
| REGRESSION_RESULTS | 64/0 ciblés ; suites détaillées ci-dessus ; 54 et 20 FAIL de référence conservés |
| STUDIO_UNCHANGED | YES ; aucun transfert ni changement du déploiement |

## FAIT / PROUVÉ / INCERTAIN / RESTANT

- FAIT : port de contexte fourni, déduplication/corrections bornées, raccord opt-in au compositeur et à True Voice, tests hors réseau et vérification des empreintes.
- PROUVÉ : les exemples fournis modifient seulement les lectures consultatives tracées ; original, alternatives, inconnues et HOLD du plan restent conservés. La référence Shazam fournie ne nécessite aucun transfert.
- INCERTAIN : identité réelle de l'auteur d'un paquet fourni, indépendance réelle de tours, habitudes personnelles durables et équivalence sémantique des normalisations ne sont pas démontrées par ces fixtures.
- RESTANT : fournir au port des déclarations de contexte issues d'une source de session autorisée et authentifiée, avant tout raccord public. Aucune ingestion ou écriture mémoire automatique n'est autorisée par ce lot.

Prochaine action unique proposée : tester le port existant sur un extrait de contexte explicitement fourni par l'utilisateur, avec attribution vérifiable, sans persistance canonique. Aucune poursuite automatique.

## Fichiers du lot et preuves exactes

Fichiers de code/test modifiés ou créés :

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\apps\obsidia_api\brody_user_expression_calibration.py` — SHA-256 `eb8628dc0d870fb4e1d2d2f233d85842632cb04a4c21a186668c3f0a0cd49c0e`

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\apps\obsidia_api\brody_editorial_composition.py` — SHA-256 `db4587198e9548397f923d6acbfde07fc2b449c09ff632a0018795f442a9a921`

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\apps\obsidia_api\brody_true_voice_adapter.py` — SHA-256 `e5b8302ebab41881de82fae86c1efd092f6cb5db4d350d1952bd872c96fe2e0a`

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_brody_user_expression_calibration.py` — SHA-256 `ba8d14720d299927bf84ee6d1222b8fc6a7b13e06ee326e564b6f64a0971403f`

Rapport ajouté : `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\docs\BRODY_USER_EXPRESSION_CALIBRATION_20261028.md`.

Artefacts de validation : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\user_expression_calibration_20261028` ; références principales : `FINAL_VERIFICATION.json`, `before.json`, `EXTERNAL_SHAZAM_REFERENCE.json`, `REPLAY_*.json`, `user_calibration.xml`, XML des autres suites et `*_guard.json`.
