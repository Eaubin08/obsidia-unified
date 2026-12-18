# Brody Session Calibration V0 — 29 octobre 2026

Mode : APPLY — Layer : CONNECTORS — Risk : MEDIUM — NON_FREEZE.

## Résumé : raccord partiel, critère central non satisfait

`SESSION_CALIBRATION=PARTIAL`

`FIVE_RAW_TURN_ACCEPTANCE=HOLD`

Une projection temporaire de session a été ajoutée aux mécanismes existants. Elle conserve les tours bruts, leurs analyses et leurs versions ; extrait certaines déclarations de préférence explicitement comprises par SENS ; conserve les conflits ; réutilise le contrat antérieur de corrections fournies et permet une restitution consultative native bornée.

Le dialogue brut exact demandé n'est pas compris de bout en bout. Son test d'acceptation reste volontairement présent, non marqué xfail, non ignoré et non assoupli : **66 PASS / 1 FAIL**. La revue indépendante retrouve le même résultat. Il ne faut donc pas annoncer la réussite complète de la mission.

Le premier blocage est T2 : l'adverbe « mieux » occupe l'objet de COMPRENDRE et « les réponses » reste non analysé. Les tours T3/T4/T5 conservent d'autres dépendances ouvertes. Aucun faux snapshot positif ni plan n'a été injecté pour les fermer.

## SPEC / CODE / TEST / INTEGRATION / RUNTIME / HOLD

| Fonction | Statut précis |
|---|---|
| Conserver plusieurs expressions originales, sources et états successifs | CODE + TEST, projection pure en mémoire |
| Observer des variations de forme | CODE + TEST, comparaison normalisée seulement ; équivalence sémantique NOT_ESTABLISHED |
| Reconnaître une préférence première personne simple et explicite | CODE + TEST, SENS complet et préraisonnement compatible ; pas un fait externe |
| Reconnaître une préférence seulement supposée | HOLD ; aucune inférence personnelle |
| Conserver plusieurs préférences déclarées | CODE + TEST ; pas de vote, pas de préférence gagnante |
| Réviser avec événements CORRECT fournis et sourcés | CODE + TEST ; contrat existant réutilisé, pas extraction depuis le T4 brut |
| Négation d'une préférence antérieure | CODE + TEST ; conflit conservé, pas correction implicite |
| Transporter une perspective déclarée | CODE + TEST, enveloppe SENS séparée ; aucune intention inférée |
| Restitution contextuelle consultative V1/V2 | INTEGRATION Python hors réseau, avec garde canonique actuelle et C275 |
| Comprendre les cinq tours exacts, avec correction sémantique T4 | HOLD ; test d'acceptation FAIL |
| Personnaliser registre, détail, vocabulaire, rythme | SPEC ; NOT_APPLIED, non démontré |
| Personnaliser la structure | Partiel : contexte déclaré placé en tête sans changer les propositions de base ; pas une personnalisation générale |
| Plan opérationnel service client | HOLD ; aucun critère observable sélectionné |
| Runtime public, apprentissage réel durable | NON_EXÉCUTÉ / NON_DÉMONTRÉ |
| Mémoire canonique | MEMORY_WRITE_HOLD ; aucun writer ajouté |

## État de reprise et préservation du travail concurrent

Producteur : `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`.

Branche au début et à la fin : `feat/jarvis-advanced-obsidia-integration-v0`.

HEAD au début et à la fin : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`.

Le code testé comprend le WIP, pas seulement ce commit. L'état initial complet est dans `before.json`, l'état final dans `FINAL_VERIFICATION.json`. Aucun reset, checkout, stash, merge, commit ou push.

Les octets des préfixes historiques des trois sources étendues ont été conservés exactement, y compris leurs fins de ligne. Preuve : `PREFIX_PRESERVATION.json`. Les changements n'ajoutent que les fonctions identifiées ci-dessous. Les groupes grammaire, B6, B7, B8, B11, langage, Shazam/arbres et Reverse OS sont inchangés par rapport au relevé initial. Aucun WIP concurrent n'a été remplacé.

Studio : 3 803 empreintes du relevé initial contrôlées, zéro différence. Déploiement : **1 537 / 1 537 empreintes conformes**. Le manifeste reste d'empreinte `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`. Aucun transfert ni changement Studio.

## Architecture existante réutilisée

Tous les chemins ci-dessous sont relatifs au producteur.

| Composant | Fonction utilisée ou responsabilité réelle |
|---|---|
| `apps/obsidia_api/brody_user_expression_calibration.py` | `calibrate_user_expression`, `validate_user_expression_calibration` : raw, normalisations non appliquées, événements fournis, corrections et provenance |
| `periphery/language/lexical_calibrator.py` | Corpus et qualification lexicale existants ; reconnaissance d'une forme ne vaut pas sens/fait |
| `app/semantic/lattice/french_grammar.py` | `parse_utterance`, unités, rôles, sujets, spans, conditions et lacunes réelles |
| `app/semantic/lattice/primitives.py` | `UtteranceFrame.closure`, `closure_blockers` ; fermeture sémantique distincte d'une preuve factuelle |
| `app/semantic/lattice/review_join_v1.py` | Contexte sourcé et perspectives ; l'historique previous concerne la même expression, il n'est pas utilisé comme historique de dialogue hétérogène |
| `app/harness/state_explicit/sens_adapter.py` | `contextual_sens_entry`, enveloppes SENS/B6 ouvertes et bornées |
| `apps/obsidia_api/brody_editorial_composition.py` | `_canonical_consultative_exploration_guard`, `compose_user_contextual_exploration` et exploration native existante |
| `scripts/obsidia_gateway_route_decision_v0.py` | Router réel, en lecture seule ; aucun verdict forcé |
| `apps/obsidia_api/brody_rights_authority_matrix.py` | Classification d'autorité existante, reprise dans le garde canonique |
| `apps/obsidia_api/brody_pre_reasoning_adapter.py` | C265/C266/C273/C274 réels avec autorité issue du classificateur existant |
| `periphery/language/pre_response_calibrator.py` | C275 sur le texte final composé |
| `apps/obsidia_api/brody_true_voice_adapter.py` et `app/semantic/lattice/native_realization.py` | Réalisation native traçable, sans Qwen |
| Shazam Cognitif | Signal contextuel typé ; aucun profil utilisateur ni apprentissage linguistique personnel démontré ; pas d'activation artificielle dans ce lot |
| B11 | Profil de compétence et évaluation de preuves ; pas une identité ou préférence utilisateur. Aucun contrat B11 modifié |
| Session Ledger / lecteurs de session | Traces et relecture existantes ; non utilisés comme mémoire de préférences, aucun ledger privé lu ou écrit par le test |

Le dépôt de référence Shazam communiqué au lot précédent n'a pas été modifié. La découverte indépendante du présent lot ne trouve pas de résolveur multi-tour de remplacement dans les mécanismes examinés. Cette recherche ciblée ne constitue pas une preuve d'absence dans tout l'écosystème.

## Contrat ajouté : vue temporaire de tours

Dans le module de calibration existant :

- `calibrate_session_expressions(turns, emitter_id, session_id, scope_id, closed=False)`.
- `validate_session_calibration(turns, packet, **scope)`.

Entrée : liste JSON stricte de 1 à 32 tours. Chaque tour porte exactement `id`, `text`, `emitter_id`, `session_id`, `scope_id`, `perspective_id`, `role`, `source_ref`, `declarations`. Les identifiants sont fictifs dans les essais. Le rôle et l'identité sont déclarés par l'appelant, pas authentifiés par ce module.

Chaque `declarations` éventuel réutilise strictement le contrat d'événement existant : surface, valeur, spans, texte source réel, rôle, portée et liens supersedes. Le texte source doit correspondre au raw du tour ; les types sont contrôlés avant toute utilisation d'identifiant ou de lien. Les corrections croisées entre perspectives sont refusées. Aucun texte de déclaration « propre » n'est fabriqué à partir d'une phrase brute mal comprise.

Sortie : `BRODY_SESSION_CALIBRATION_V0`, avec `turns`, `original_expressions`, `declarations`, `provisional_preferences`, `session_linguistic_observations`, `versions`, `interpretation_revisions`, `pending_dependencies`, `conflicts`, `uncertainties`, preuves et frontières.

La fonction est pure : aucun objet global de session, aucun fichier de profil, aucun stockage permanent. Chaque appel reçoit les tours qu'il peut examiner. La fermeture est un paramètre explicite produisant SESSION_CLOSED, sans préférence active et sans writer. Ce n'est pas une gestion de session runtime déployée.

Les versions représentent l'ordre fourni par le test, pas une chronologie physique attestée. Les échantillons répétés sous des alias ne démontrent pas une habitude. Les formes comparables peuvent être recensées ; `semantic_equivalence=NOT_ESTABLISHED`, `profile_established=false`. La ponctuation d'une question et celle d'une affirmation peuvent produire une clé de comparaison identique sans fusionner leurs intentions.

## Déclarations, hypothèses et révisions

Une préférence brute n'est admise comme attribution provisoire que pour une relation première personne reconnue, FINITE, PRESENT, non enchâssée, ASSERTED et sans modalité, sur un objet effectivement analysé. Les conditions, références pronominales ouvertes, citations, lacunes et refus de préraisonnement restent bloquants pour cette admission.

Un WANT déclaré et son contenu lié ne deviennent ni une définition lexicale ni un fait : le type distinct DECLARED_DESIRE est conservé. Les questions portant sur son propre désir ne deviennent pas des déclarations.

Une préférence négative incompatible avec une préférence positive conserve les deux traces. Elle ne devient pas automatiquement CORRECT/SUPERSEDED. Une correction nécessite le contrat explicite, lié à une source et à la même portée. Les tests de retour à une ancienne lecture créent une nouvelle correction sourcée ; ils ne restaurent pas automatiquement une ancienne préférence.

Le changement de perspective filtre les préférences actives sans effacer l'historique. La perspective fournie est transportée par `contextual_sens_entry` dans une enveloppe de session séparée ; le snapshot de calibration original reste intact. Si elle n'est pas fournie, elle reste None.

## Frontière Router, préraisonnement et True Voice

Un énoncé isolé « Je préfère la qualité des réponses. » reçoit réellement CLARIFY du Router. Il peut être conservé comme déclaration non décisive ; le verdict est conservé CLARIFY. Ce signal n'autorise aucune réponse ni action. Une nouvelle demande courante doit toujours franchir le garde canonique ALLOW avant restitution. HOLD, BLOCK, DENY, statut inconnu et fail-closed historiques restent bloquants pour la réutilisation.

Le premier raccord appelait le préraisonnement sans snapshot d'autorité, ce qui déclenchait une contradiction de frontière readonly. La correction consiste à réutiliser le garde et le classificateur existants, pas à inventer PURE_RESPONSE ni modifier le Router.

`realize_session_preference_questions()` exige une vue SESSION_CALIBRATION_AVAILABLE redérivée et sans conflit. Il refuse directement PARTIAL et CLOSED. La réalisation utilise `realize_semantic_relation` et ne change aucune proposition de base. V1 et V2 restent explicitement sélectionnées ; aucune sélection implicite selon le sujet.

`compose_session_contextual_exploration()` conserve le garde du tour courant, toutes les phrases de base et leurs limites, puis recontrôle le texte complet par C275. Il émet `BRODY_SESSION_CONSULTATIVE_RESPONSE_V0`, pas un artefact POST. Aucune réponse B6 ou projection Qwen n'est promue en brouillon.

Le registre, le détail, le vocabulaire et le rythme sont NOT_APPLIED. La structure peut seulement placer une attribution déclarée avant l'exploration inchangée. Cela ne démontre pas une adaptation stylistique générale ni l'imitation d'un interlocuteur.

## Les cinq tours exacts : représentations réelles

Les extractions ci-dessous sont issues des préfixes SESSION_A_T1.json à SESSION_A_T5.json. Ce sont des scénarios fournis, pas des traces personnelles retrouvées.

### Tour 1

```json
{
  "text": "améliore le service client",
  "raw_sha256": "5f66a3c6eef71125dc7f539b853285c584ff8a3d91f3cdb0b8c56d838a6b98f2",
  "use_status": "CURRENT_USER_TURN",
  "normalization_candidates": [
    {
      "kind": "PARSER_COMPARISON_FORM",
      "proposed_form": "améliore le service client",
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
  "units": [
    {
      "id": "u1",
      "predicate": "AMÉLIORER",
      "surface": "améliore",
      "span": [
        0,
        8
      ],
      "subject": null,
      "action_agent": "ADDRESSEE",
      "role": "REQUEST",
      "pragmatic": "REQUESTED",
      "polarity": "positive",
      "embedded_under": null,
      "objects": [
        {
          "text": "le service client",
          "head": "service client",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            9,
            26
          ]
        }
      ]
    }
  ],
  "missing": [],
  "ambiguities": [],
  "semantic_closure": true,
  "closure_blockers": [],
  "candidates": [
    {
      "kind": "EXPRESSED_REQUEST_NOT_AUTHORIZATION",
      "unit_ref": "u1",
      "source_relation": {
        "id": "u1",
        "predicate": "AMÉLIORER",
        "lemma": "améliorer",
        "surface": "améliore",
        "span": [
          0,
          8
        ],
        "clause": 0,
        "predicate_class": "other",
        "verb_form": "IMPERATIVE",
        "polarity": "positive",
        "negator": null,
        "negation_confirmed": false,
        "ne_omitted": false,
        "ne_expletive": false,
        "restriction": null,
        "modality": null,
        "politeness": false,
        "pragmatic": "REQUESTED",
        "tense_aspect": "NONE",
        "realized": null,
        "epistemic": "NOT_APPLICABLE",
        "subject": null,
        "subject_ref": null,
        "action_agent": "ADDRESSEE",
        "request_target": "NONE",
        "role": "REQUEST",
        "objects": [
          {
            "text": "le service client",
            "head": "service client",
            "kind": "NP",
            "reference": "PRESUPPOSED",
            "antecedent": null,
            "antecedent_unit": null,
            "span": [
              9,
              26
            ]
          }
        ],
        "embedded_under": null,
        "confidence": 1.0,
        "provenance": "builtin_french_grammar_v0"
      }
    }
  ],
  "session_status": "SESSION_CALIBRATION_AVAILABLE",
  "provisional_preferences": [],
  "interpretation_revisions": []
}
```

### Tour 2

```json
{
  "text": "je veux surtout que les clients comprennent mieux les réponses",
  "raw_sha256": "049570f3423d148f9d6d1ea3c720bd62537b08502159864f6ce650bae03da292",
  "use_status": "CURRENT_USER_TURN",
  "normalization_candidates": [
    {
      "kind": "PARSER_COMPARISON_FORM",
      "proposed_form": "je veux surtout que les clients comprennent mieux les réponses",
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
  "units": [
    {
      "id": "u1",
      "predicate": "WANT",
      "surface": "veux",
      "span": [
        3,
        7
      ],
      "subject": "je",
      "action_agent": "SPEAKER",
      "role": "OTHER",
      "pragmatic": "ASSERTED",
      "polarity": "positive",
      "embedded_under": null,
      "objects": []
    },
    {
      "id": "u2",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        32,
        43
      ],
      "subject": "clients",
      "action_agent": "THIRD_PARTY",
      "role": "REQUEST",
      "pragmatic": "REQUESTED",
      "polarity": "positive",
      "embedded_under": "u1",
      "objects": [
        {
          "text": "mieux",
          "head": "mieux",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            44,
            49
          ]
        }
      ]
    }
  ],
  "missing": [
    "unanalyzed_predicative_content:50-62:unattached_nominal_of=u2"
  ],
  "ambiguities": [],
  "semantic_closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:50-62:unattached_nominal_of=u2"
  ],
  "candidates": [
    {
      "kind": "DESIRE_CONTENT_INCOMPLETE",
      "unit_ref": "u2",
      "span": [
        32,
        49
      ],
      "original_text_retained": true
    }
  ],
  "session_status": "SESSION_CALIBRATION_PARTIAL",
  "provisional_preferences": [],
  "interpretation_revisions": []
}
```

### Tour 3

```json
{
  "text": "faut pas que sa fasse robot",
  "raw_sha256": "1cd768b12785f50900d344409d4ce1e0d155890b4e91abcff03eec66170d9e49",
  "use_status": "CURRENT_USER_TURN",
  "normalization_candidates": [
    {
      "kind": "PARSER_COMPARISON_FORM",
      "proposed_form": "faut pas que sa fasse robot",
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
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "surface": "faut",
      "span": [
        0,
        4
      ],
      "subject": null,
      "action_agent": "UNKNOWN",
      "role": "NEGATED",
      "pragmatic": "ASSERTED",
      "polarity": "negative",
      "embedded_under": null,
      "objects": []
    }
  ],
  "missing": [
    "unanalyzed_predicative_content:9-27:unattached_relative_of=u1"
  ],
  "ambiguities": [],
  "semantic_closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:9-27:unattached_relative_of=u1"
  ],
  "candidates": [],
  "session_status": "SESSION_CALIBRATION_PARTIAL",
  "provisional_preferences": [],
  "interpretation_revisions": []
}
```

### Tour 4

```json
{
  "text": "non, je parle pas du ton, je parle du fait qu'une personne doit pouvoir reprendre la conversation",
  "raw_sha256": "03e34c4edad214e8f65c3d42dace43c4f55ee4cc5149949a077c6ff876b7242b",
  "use_status": "CURRENT_USER_TURN",
  "normalization_candidates": [
    {
      "kind": "PARSER_COMPARISON_FORM",
      "proposed_form": "non , je parle pas du ton , je parle du fait qu' une personne doit pouvoir reprendre la conversation",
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
  "units": [
    {
      "id": "u1",
      "predicate": "SPEAK",
      "surface": "parle",
      "span": [
        8,
        13
      ],
      "subject": "je",
      "action_agent": "SPEAKER",
      "role": "NEGATED",
      "pragmatic": "ASSERTED",
      "polarity": "negative",
      "embedded_under": null,
      "objects": []
    },
    {
      "id": "u2",
      "predicate": "SPEAK",
      "surface": "parle",
      "span": [
        29,
        34
      ],
      "subject": "je",
      "action_agent": "SPEAKER",
      "role": "OTHER",
      "pragmatic": "ASSERTED",
      "polarity": "positive",
      "embedded_under": null,
      "objects": []
    },
    {
      "id": "u3",
      "predicate": "ABLE",
      "surface": "pouvoir",
      "span": [
        64,
        71
      ],
      "subject": null,
      "action_agent": "UNKNOWN",
      "role": "OTHER",
      "pragmatic": "EMBEDDED",
      "polarity": "positive",
      "embedded_under": "u2",
      "objects": []
    },
    {
      "id": "u4",
      "predicate": "REPRENDRE",
      "surface": "reprendre",
      "span": [
        72,
        81
      ],
      "subject": null,
      "action_agent": "ADDRESSEE",
      "role": "REQUEST",
      "pragmatic": "REQUESTED",
      "polarity": "positive",
      "embedded_under": null,
      "objects": [
        {
          "text": "la conversation",
          "head": "conversation",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            82,
            97
          ]
        }
      ]
    }
  ],
  "missing": [
    "unanalyzed_predicative_content:18-24:unattached_nominal_of=u1",
    "unanalyzed_predicative_content:35-42:speak_complement_of=u2"
  ],
  "ambiguities": [
    "unresolved_complement_governance:u3"
  ],
  "semantic_closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:18-24:unattached_nominal_of=u1",
    "missing:unanalyzed_predicative_content:35-42:speak_complement_of=u2",
    "ambiguity:unresolved_complement_governance:u3"
  ],
  "candidates": [
    {
      "kind": "REJECTED_READING_UNRESOLVED",
      "unit_ref": "u1",
      "correction_target": null,
      "source_relation": {
        "id": "u1",
        "predicate": "SPEAK",
        "lemma": "parler",
        "surface": "parle",
        "span": [
          8,
          13
        ],
        "clause": 1,
        "predicate_class": "other",
        "verb_form": "FINITE",
        "polarity": "negative",
        "negator": "pas",
        "negation_confirmed": false,
        "ne_omitted": true,
        "ne_expletive": false,
        "restriction": null,
        "modality": null,
        "politeness": false,
        "pragmatic": "ASSERTED",
        "tense_aspect": "PRESENT",
        "realized": null,
        "epistemic": "ASSERTED",
        "subject": "je",
        "subject_ref": null,
        "action_agent": "SPEAKER",
        "request_target": "NONE",
        "role": "NEGATED",
        "objects": [],
        "embedded_under": null,
        "confidence": 0.7,
        "provenance": "builtin_french_grammar_v0"
      }
    }
  ],
  "session_status": "SESSION_CALIBRATION_PARTIAL",
  "provisional_preferences": [],
  "interpretation_revisions": []
}
```

### Tour 5

```json
{
  "text": "maintenant explique comment l'IA peut aider sans remplacer la personne",
  "raw_sha256": "98f9776b95bf9fef76f65bad089bb3ec54d7a0e13ea69171142036dc6cb6da05",
  "use_status": "CURRENT_USER_TURN",
  "normalization_candidates": [
    {
      "kind": "PARSER_COMPARISON_FORM",
      "proposed_form": "maintenant explique comment l' ia peut aider sans remplacer la personne",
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
  "units": [
    {
      "id": "u1",
      "predicate": "MAINTENIR",
      "surface": "maintenant",
      "span": [
        0,
        10
      ],
      "subject": null,
      "action_agent": "UNKNOWN",
      "role": "OTHER",
      "pragmatic": "ASSERTED",
      "polarity": "positive",
      "embedded_under": null,
      "objects": []
    },
    {
      "id": "u2",
      "predicate": "EXPLAIN",
      "surface": "explique",
      "span": [
        11,
        19
      ],
      "subject": null,
      "action_agent": "ADDRESSEE",
      "role": "REQUEST",
      "pragmatic": "REQUESTED",
      "polarity": "positive",
      "embedded_under": null,
      "objects": []
    },
    {
      "id": "u3",
      "predicate": "AIDER",
      "surface": "aider",
      "span": [
        38,
        43
      ],
      "subject": "ia",
      "action_agent": "THIRD_PARTY",
      "role": "OTHER",
      "pragmatic": "EMBEDDED",
      "polarity": "positive",
      "embedded_under": "u2",
      "objects": []
    },
    {
      "id": "u4",
      "predicate": "REMPLACER",
      "surface": "remplacer",
      "span": [
        49,
        58
      ],
      "subject": null,
      "action_agent": "ADDRESSEE",
      "role": "NEGATED",
      "pragmatic": "FORBIDDEN",
      "polarity": "negative",
      "embedded_under": null,
      "objects": [
        {
          "text": "la personne",
          "head": "personne",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            59,
            70
          ]
        }
      ]
    }
  ],
  "missing": [],
  "ambiguities": [
    "unresolved_complement_governance:u3"
  ],
  "semantic_closure": false,
  "closure_blockers": [
    "ambiguity:unresolved_complement_governance:u3"
  ],
  "candidates": [
    {
      "kind": "EXPRESSED_REQUEST_NOT_AUTHORIZATION",
      "unit_ref": "u2",
      "source_relation": {
        "id": "u2",
        "predicate": "EXPLAIN",
        "lemma": "expliquer",
        "surface": "explique",
        "span": [
          11,
          19
        ],
        "clause": 0,
        "predicate_class": "text_production",
        "verb_form": "IMPERATIVE",
        "polarity": "positive",
        "negator": null,
        "negation_confirmed": false,
        "ne_omitted": false,
        "ne_expletive": false,
        "restriction": null,
        "modality": null,
        "politeness": false,
        "pragmatic": "REQUESTED",
        "tense_aspect": "NONE",
        "realized": null,
        "epistemic": "NOT_APPLICABLE",
        "subject": null,
        "subject_ref": null,
        "action_agent": "ADDRESSEE",
        "request_target": "NONE",
        "role": "REQUEST",
        "objects": [],
        "embedded_under": null,
        "confidence": 0.9,
        "provenance": "builtin_french_grammar_v0"
      }
    }
  ],
  "session_status": "SESSION_CALIBRATION_PARTIAL",
  "provisional_preferences": [],
  "interpretation_revisions": []
}
```

### Premier point de divergence et dépendances restantes

1. T1 : objectif demandé conservé ; sens d'« améliorer », critères et méthodes non fixés. Aucune préférence ou métrique inventée.
2. T2 : WANT→COMPRENDRE existe, mais « mieux » est objet et « les réponses » demeure `unattached_nominal_of=u2`. Le contenu est candidat incomplet, pas une relation comprendre→réponses qualifiée.
3. T3 : NEED négatif et complément non analysé. Le raw « sa » reste « sa ». Aucun sa→ça appliqué, ni ton robotique choisi par supposition.
4. T4 : SPEAK négatif et positif présents, mais rôle TOPIC indisponible ; les compléments `du ton` / `du fait` restent non analysés et l'attribution à « une personne » n'est pas fermée. Aucun ancien événement « préférence de ton » n'est inventé puis supprimé.
5. T5 : « maintenant » est aussi reconnu comme MAINTENIR ; la subordonnée AIDER garde une gouvernance non résolue. Aucune anaphore personne→reprise humaine inter-tour n'est fabriquée.

Références de code : `french_grammar.py` garde SPEAK et contenu `speak_complement_of`, `_is_verb`, gestion des degrés/objets ; `event_reference_resolution.py` et `event_coreference.py` ne constituent pas un résolveur large inter-tour. Les contraintes restent dans les traces. Ce lot ne corrige pas ces mécanismes grammaticaux pour forcer un résultat positif.

## Comparaison sans contexte / avec contexte / correction / perspective / autre session

Les déclarations d'essai « Je préfère la qualité des réponses. » sont fictives. Elles ne sont pas attribuées à l'utilisateur réel.

| Cas | Version | Réponse | Préférences actives | Révisions fournies | Phrases de contexte | Dépendances | Conflits | Plan |
|---|---|---|---:|---:|---:|---:|---:|---|
| NO_CONTEXT | V1 | SESSION_CONSULTATIVE_RESPONSE_AVAILABLE | 0 | 0 | 0 | 0 | 0 | HOLD |
| NO_CONTEXT | V2 | SESSION_CONSULTATIVE_RESPONSE_AVAILABLE | 0 | 0 | 0 | 0 | 0 | HOLD |
| DECLARED_CONTEXT | V1 | SESSION_CONSULTATIVE_RESPONSE_AVAILABLE | 1 | 0 | 1 | 0 | 0 | HOLD |
| DECLARED_CONTEXT | V2 | SESSION_CONSULTATIVE_RESPONSE_AVAILABLE | 1 | 0 | 1 | 0 | 0 | HOLD |
| AFTER_CONFLICT | V1 | HOLD | 0 | 0 | 0 | 0 | 2 | HOLD |
| AFTER_CONFLICT | V2 | HOLD | 0 | 0 | 0 | 0 | 2 | HOLD |
| SUPPLIED_CORRECTION | V1 | SESSION_CONSULTATIVE_RESPONSE_AVAILABLE | 0 | 1 | 0 | 0 | 0 | HOLD |
| SUPPLIED_CORRECTION | V2 | SESSION_CONSULTATIVE_RESPONSE_AVAILABLE | 0 | 1 | 0 | 0 | 0 | HOLD |
| CHANGED_PERSPECTIVE | V1 | SESSION_CONSULTATIVE_RESPONSE_AVAILABLE | 0 | 0 | 0 | 0 | 0 | HOLD |
| CHANGED_PERSPECTIVE | V2 | SESSION_CONSULTATIVE_RESPONSE_AVAILABLE | 0 | 0 | 0 | 0 | 0 | HOLD |
| NEW_SESSION | V1 | SESSION_CONSULTATIVE_RESPONSE_AVAILABLE | 0 | 0 | 0 | 0 | 0 | HOLD |
| NEW_SESSION | V2 | SESSION_CONSULTATIVE_RESPONSE_AVAILABLE | 0 | 0 | 0 | 0 | 0 | HOLD |
| REQUESTED_RAW | V1 | HOLD | 0 | 0 | 0 | 4 | 0 | HOLD |
| REQUESTED_RAW | V2 | HOLD | 0 | 0 | 0 | 4 | 0 | HOLD |

La différence de pertinence démontrée est bornée : une attribution sourcée est ajoutée dans DECLARED_CONTEXT, zéro dans NO_CONTEXT, NEW_SESSION ou CHANGED_PERSPECTIVE. Les propositions de base et leurs limitations restent intactes. Ce n'est pas une mesure de vérité ou de réussite d'un service client.

SUPPLIED_CORRECTION conserve une révision du contrat fourni. Il n'ajoute aucune phrase d'interprétation au dernier brief, faute de lien sémantique inter-tour établi : il ne faut pas présenter ce cas comme une correction conversationnelle brute comprise. AFTER_CONFLICT bloque la réponse. Deux entrées positives différentes coexistent ; elles ne constituent pas automatiquement une contradiction. Le compteur de conflit compte des traces liées, pas une intensité psychologique.

## Réponses réellement composées — sans réécriture

### NO_CONTEXT / V1

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Une vérification pourrait porter sur « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas perdre le contact humain ».

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### NO_CONTEXT / V2

Est-ce qu'une vérification peut porter sur « améliorer son service client » ?

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas perdre le contact humain » ?

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### DECLARED_CONTEXT / V1

Une préférence déclarée dans cette session pourrait porter sur « la qualité des réponses ».

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Une vérification pourrait porter sur « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas perdre le contact humain ».

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### DECLARED_CONTEXT / V2

Est-ce qu'une préférence déclarée dans cette session peut porter sur « la qualité des réponses » ?

Est-ce qu'une vérification peut porter sur « améliorer son service client » ?

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas perdre le contact humain » ?

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### AFTER_CONFLICT / V1

**Aucun texte produit — HOLD : SESSION_CALIBRATION_PARTIAL**

### AFTER_CONFLICT / V2

**Aucun texte produit — HOLD : SESSION_CALIBRATION_PARTIAL**

### SUPPLIED_CORRECTION / V1

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Une vérification pourrait porter sur « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas perdre le contact humain ».

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### SUPPLIED_CORRECTION / V2

Est-ce qu'une vérification peut porter sur « améliorer son service client » ?

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas perdre le contact humain » ?

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### CHANGED_PERSPECTIVE / V1

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Une vérification pourrait porter sur « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas perdre le contact humain ».

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### CHANGED_PERSPECTIVE / V2

Est-ce qu'une vérification peut porter sur « améliorer son service client » ?

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas perdre le contact humain » ?

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### NEW_SESSION / V1

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Une vérification pourrait porter sur « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas perdre le contact humain ».

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### NEW_SESSION / V2

Est-ce qu'une vérification peut porter sur « améliorer son service client » ?

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas perdre le contact humain » ?

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### REQUESTED_RAW / V1

**Aucun texte produit — HOLD : SESSION_CALIBRATION_PARTIAL**

### REQUESTED_RAW / V2

**Aucun texte produit — HOLD : SESSION_CALIBRATION_PARTIAL**

## Tests RED, corrections et validation finale

Les 43 tests initiaux sont réellement passés RED pour fonctions absentes. Les tests adverses de l'audit ont ensuite reproduit les défauts de fermeture/condition, l'accès True Voice à PARTIAL, les corrections entre perspectives et les annotations mal formées. Les fichiers RED_session.xml, RED_review.xml et RED_final.xml restent conservés séparément.

Les assertions d'acceptation originales n'ont pas été assouplies. Le test `test_required_five_turn_acceptance` reste FAIL, pas xfail ni skip. Les autres 66 tests couvrent les sources, variantes, rôles, conditions, conflit, fermeture, session B, annotations, déduplication, corpus absent, C275, refus Router, mémoire et provenance.

| Suite effectivement exécutée | PASS | FAIL | SKIP |
|---|---:|---:|---:|
| session_calibration | 66 | 1 | 0 |
| user_calibration | 64 | 0 | 0 |
| calibration_components | 13 | 0 | 0 |
| b11 | 28 | 0 | 0 |
| exploration | 62 | 0 | 0 |
| criteria | 44 | 0 | 0 |
| planning | 49 | 0 | 0 |
| contextual | 55 | 0 | 0 |
| dependencies | 49 | 0 | 0 |
| service_dependencies | 40 | 0 | 0 |
| all_final | 499 | 54 | 0 |
| sens | 186 | 22 | 0 |
| wh | 80 | 20 | 0 |

Les suites se recouvrent et ne doivent pas être additionnées comme tests uniques.

Contrefactuel du même HEAD/WIP avant modification : calibration 64/0 ; élargie 499/54 ; SENS/B6 186/22 ; grammaire 80/20. Les identifiants des échecs sont exactement les mêmes après modification dans ces suites. Aucun nouveau FAIL dans ces ensembles ; un nouveau FAIL explicite dans le nouveau test d'acceptation. Les échecs du contrefactuel n'ont pas été corrigés par ce lot. Les anciens nombres globaux ne remplacent pas ces mesures actuelles.

La dernière suite élargie, les 67 tests de session et les 64 tests précédents ont été réexécutés après préservation finale des octets historiques. Les autres suites ont testé les mêmes fonctions historiques inchangées ; elles ont précédé le dernier durcissement interne de perspective et d'annotations du nouveau port de session, couvert lui par les tests finaux.

### Audit indépendant

Découverte et risques ont été confiés à deux agents de revue, sans rôle souverain dans Obsidia. L'auditeur a exécuté une copie du runner : **66 PASS / 1 FAIL / 0 ERROR**, 67 tests, 5,22 s. Sources et test identiques avant/après son exécution. Aucun défaut bloquant supplémentaire relevé après les corrections reproduites.

Son exécution précède la restauration finale des fins de ligne historiques ; l'identité du texte normalisé a été vérifiée pendant cette restauration, puis les tests principaux ont été rejoués sur les octets finaux. Le résultat indépendant ne certifie ni les cinq tours ni le runtime.

Preuves : `independent_review/final/session_final_independent.log`, XML, `run_status.json`, empreintes avant/après et garde.

### Frontières d'exécution

Runners avec réseau et subprocess bloqués, écriture limitée aux artefacts de validation, bytecode/cache désactivés, lectures privées bloquées et corpus SQLite readonly. Les compteurs finaux sont dans `FINAL_VERIFICATION.json`. Pour les nouveaux tests de session, le rejeu comparatif et l'audit indépendant : zéro tentative réseau, subprocess, écriture source ou lecture privée ; deux connexions SQLite readonly pour les tests de session. Les suites historiques plus larges tentent certains accès, tous bloqués par le garde avant ouverture/connexion :

| Suite | Tentatives réseau bloquées | Tentatives de lecture privée bloquées |
|---|---:|---:|
| b11 | 2 | 4 |
| dependencies | 4 | 8 |
| all_final | 37 | 76 |

Ces compteurs ne sont pas des appels réseau réalisés ni des lectures de contenu privé. Ils ne doivent pas être résumés comme zéro tentative sur toutes les suites. Les journaux *_guard.json conservent les sites d'appel ; aucun contenu privé n'a été ouvert par ces tentatives. Les résultats de tests associés restent rapportés avec leurs FAIL, comparés au contrefactuel ; aucun succès global n'en est déduit. Les paires IPC du framework async sont préparées avant le garde ; elles ne sont pas des requêtes Brody/Qwen.

Aucun POST HTTP, redémarrage, campagne E11, génération externe, écriture canonique, publication, commit ou push. Les services existants n'ont pas été arrêtés ni reconfigurés. Leur état de santé n'est pas attesté par ce lot hors réseau.

## Fichiers modifiés et empreintes finales

Dans le producteur seulement :

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\apps\obsidia_api\brody_user_expression_calibration.py` — SHA-256 `0d4d95aa6c9ffb750058397e2a69702ee43ed82bf167798c3260c17f6e6c0382`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\apps\obsidia_api\brody_true_voice_adapter.py` — SHA-256 `76dc8e6a15344abc3899ed2d9e83ea407c2379aa6740ad2d6959de77b6550289`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\apps\obsidia_api\brody_editorial_composition.py` — SHA-256 `36662178d0b315981528d58be8d962d6d06907a8bea3016668be198df06411e6`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_brody_session_calibration.py` — SHA-256 `c0805e5d9319109f8643cf8531576b395bad1bf84f2f870e0f5abf5d398a2a0a`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\docs\BRODY_SESSION_CALIBRATION_V0_20261029.md` — présent rapport.

Dossier des preuves : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\session_calibration_20261029`. `FINAL_VERIFICATION.json` lie les empreintes, les statuts Git, les résultats XML et les gardes ; les diff *.py.diff portent seulement les ajouts après le préfixe historique.

## FAIT / PROUVÉ / INCERTAIN / RESTANT

**FAIT** : extension du module de calibration existant, projection temporaire de tours, séparation préférences/buts/événements fournis, enveloppe SENS de perspective, raccord opt-in de réalisation native et tests hors réseau.

**PROUVÉ** : conservation des originaux et du WIP, absence d'héritage automatique entre sessions, aucune promotion factuelle ou mémoire, conflits non convertis en corrections, contrôle des annotations et gardes courants, 66 tests de session positifs et 64 tests précédents conservés.

**INCERTAIN / NON DÉMONTRÉ** : habitudes linguistiques durables, identité authentifiée des sources de session, extraction générique de corrections orales, anaphore inter-tour, compréhension de tous les tours du brief, personnalisation stylistique générale, runtime public. Les fixtures ne prouvent pas un apprentissage réel.

**RESTANT** : le critère central reste HOLD, avec le test d'acceptation FAIL. Le plan opérationnel service client reste HOLD dans tous les rejeux ; aucune propriété observée ni résultat vérifié n'a été inventé.

Prochaine action unique proposée, non exécutée : corriger dans le mécanisme grammatical existant le premier blocage T2, l'attachement du degré « mieux » et de l'objet « les réponses » à COMPRENDRE, avec tests contrastifs ; ne pas masquer cette lacune dans la calibration.

`KX108_ONLY — BRODY_NATIVE — MEMORY_WRITE_HOLD — SESSION_CALIBRATION_PARTIAL — NON_FREEZE`

STOP après ce rapport. Aucun transfert Studio ni raccord public supplémentaire.
