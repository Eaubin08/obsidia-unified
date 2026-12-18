# SENS / tour 3 — français oral — 29 octobre 2026

Mode : APPLY — Layer : LANGUAGE / SENS / B6 / CALIBRATION (routage local CONNECTORS) — Risk : MEDIUM — NON_FREEZE.

## Verdict borné

`ORAL_GRAMMAR=PARTIAL`

`ORIGINAL_T3_ADMISSION=HOLD`

Le traitement des formes standard, du rôle impersonnel et de la négation de complétive a été corrigé. La calibration peut conserver séparément une candidate « faut pas que ça fasse robot », avec analyse hypothétique et provenance, sans réécrire l'original « faut pas que sa fasse robot ».

**Le tour 3 original ne devient pas admissible.** La graphie sa reste ambiguë, et la fonction de faire + complément nu ne dispose pas d'un contrat positif de sens. Aucun ton, style, humain ou souhait permanent n'est inventé. Les cinq tours restent HOLD ; aucun brouillon V1/V2 n'est fabriqué.

Nouvelle suite : **57 PASS / 2 FAIL**. Les deux FAIL supplémentaires concernent les idiomes faire confiance et faire sens, non résolus dans ce lot. Audit indépendant : mêmes résultats, plus session 66/1 et comparatif récent 32/1. Aucun GREEN global.

## État initial et cause racine

Producteur : `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`.

HEAD avant/après : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`, branche `feat/jarvis-advanced-obsidia-integration-v0`, WIP présent et relevé. Le commit seul ne décrit pas le code testé. Preuves : before.json, copies before/, FINAL_VERIFICATION.json et diff des deux sources.

### 1. Ellipse impersonnelle

NEED/falloir et faut sont déjà connus. Le mode modal + infinitif portait le rôle impersonnel ; le gouverneur autonome de que pouvait rester UNKNOWN ou THIRD_PARTY. Le raccord marque désormais subject_person=impersonal lorsque le sujet de NEED est absent ou il. Il n'insère ni mot il dans le raw ni identité de personne.

### 2. Négation orale et complétive

La négation orale était déjà reconnue : polarity=negative, ne_omitted=true, negation_confirmed=false. Aucune de ces valeurs n'est transformée silencieusement en négation écrite ou interdiction canonique.

La branche existante que sous NEED/WANT pouvait pourtant marquer sa proposition positive REQUESTED sans examiner la polarité négative du gouverneur. Le contraste « Il ne faut pas que le robot fasse une réponse » le reproduit réellement avant correction.

Le raccord conserve les polarités parent/enfant, mais place ce contenu sous EMBEDS / EMBEDDED / UNRESOLVED_GOVERNANCE avec negated_scope_open. Il ne transforme pas NOT NEED(P) en NEED(NOT P), ne double-annule pas deux négations et n'autorise aucune action. Les questions, conditions et propos rapportés sont testés sans production de prohibition affirmée.

### 3. Fasse et graphie sa

Fasse est déjà une forme SUBJ de faire dans le lexique existant. Le défaut n'est pas une absence de ce verbe. `_is_verb()` bloque une forme précédée de sa, déterminant possessif ; l'original conserve donc son contenu non analysé. Sa n'est pas déclaré démonstratif par commodité.

Une candidate est maintenant proposée seulement dans un emplacement que/qu' + sa + forme morphologiquement subjonctive attestée. Sa reste un possessif ou élément non résolu possible ; ça est une hypothèse distincte. Le cas sa réponse n'est pas normalisé globalement. Aucune intentionnalité de la graphie n'est supposée.

### 4. Cela et homographe verbal

La consultation du corpus pouvait aussi faire de cela un verbe CELER dans « que cela fasse robot ». Le garde reconnaît désormais le démonstratif en position de sujet devant son prédicat fini. Le véritable verbe de « Il cela un secret » reste reconnu. Aucun rejet global de l'entrée CELER.

### 5. Faire robot / faire naturel

Le lexique classe faire comme DO/generic_action. Le parser ne possède pas de réalisation positive démontrée de FAIRE-attribution/apparence. Robot ou naturel était donc laissé comme simple objet de DO, avec une fermeture trop forte.

Le raccord conserve le complément nu et tous ses spans, ajoute unresolved_faire_function_of et laisse l'épistémique UNRESOLVED_GOVERNANCE. Il ne choisit ni production ni apparence. Dans la calibration, les fonctions possibles sont des candidates non sélectionnées, pas des connaissances.

Les objets déterminés « un robot » et « une réponse », le sujet robot et le causatif « faire répondre le robot » sont testés séparément. La nouvelle garde ne doit pas effacer cette distinction.

Deux trous découverts par l'audit ont été reproduits puis corrigés : la capitale Robot/ROBOT et l'absence de corpus ne peuvent plus retirer le garde de fonction. Les symboles déjà structurés à un caractère et les quantifieurs existants ne sont pas réinterprétés comme apparence.

## Code réutilisé et raccords

Dans `app/semantic/lattice/french_grammar.py` : `_is_verb`, `_build_drafts`/construction des unités, `_polarity`, branche de complétive que, mécanisme existant de contenu non analysé et épistémique non résolue. Aucun moteur grammatical parallèle.

Dans `apps/obsidia_api/brody_user_expression_calibration.py` : `calibrate_user_expression` appelle `_oral_interpretation_candidates`. Les normalisations candidates et interpretations de fonction sont des données supplémentaires, sans changement de source ni sélection sémantique.

La candidate utilise parse_utterance et contextual_sens_entry existants, dans des champs explicitement hypothétiques. Le raw, source_analysis et lexical_snapshot du paquet restent ceux de l'original. Les inconnues originales ne sont pas remplacées par celles de la candidate. Les tests comparent directement lexical_snapshot à la calibration lexicale du raw et vérifient la non-utilisation du candidat par la session.

Aucun changement de contrat C273/C274/C275, KX108, B8 ou writer mémoire. Les modules de session, compositeur et True Voice n'ont pas été modifiés. Un paquet de calibration disponible signifie une représentation produite, pas un sens admis ou une demande autorisée.

## Représentations avant/après — neuf contrastes réellement exécutés

Les données proviennent de ORAL_BEFORE.json et ORAL_AFTER.json. Tokens, morphologie et drafts complets y sont conservés ; aucune représentation attendue n'est injectée.

### 1 — Il ne faut pas que cela fasse robot.

Avant :

```json
{
  "raw": "Il ne faut pas que cela fasse robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        6,
        10
      ],
      "subject": "il",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": true,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "CELER",
      "lemma": "celer",
      "span": [
        19,
        23
      ],
      "subject": null,
      "action_agent": "ADDRESSEE",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [],
      "embedded_under": "u1"
    },
    {
      "id": "u3",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        24,
        29
      ],
      "subject": "cela",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            30,
            35
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [
    {
      "kind": "WANTS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que"
    }
  ],
  "missing": [],
  "ambiguities": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Il ne faut pas que cela fasse robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        6,
        10
      ],
      "subject": "il",
      "action_agent": "IMPERSONAL",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": true,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        24,
        29
      ],
      "subject": "cela",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "EMBEDDED",
      "epistemic": "UNRESOLVED_GOVERNANCE",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            30,
            35
          ]
        }
      ],
      "embedded_under": "u1"
    }
  ],
  "relations": [
    {
      "kind": "EMBEDS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que_unresolved_governance"
    }
  ],
  "missing": [
    "unanalyzed_predicative_content:30-35:unresolved_faire_function_of=u2"
  ],
  "ambiguities": [
    "negated_scope_open:u2"
  ],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:30-35:unresolved_faire_function_of=u2",
    "ambiguity:negated_scope_open:u2"
  ]
}
```

### 2 — Faut pas que ça fasse robot.

Avant :

```json
{
  "raw": "Faut pas que ça fasse robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        0,
        4
      ],
      "subject": null,
      "action_agent": "UNKNOWN",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": false,
      "ne_omitted": true,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        16,
        21
      ],
      "subject": "ça",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            22,
            27
          ]
        }
      ],
      "embedded_under": "u1"
    }
  ],
  "relations": [
    {
      "kind": "WANTS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que"
    }
  ],
  "missing": [],
  "ambiguities": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Faut pas que ça fasse robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        0,
        4
      ],
      "subject": null,
      "action_agent": "IMPERSONAL",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": false,
      "ne_omitted": true,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        16,
        21
      ],
      "subject": "ça",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "EMBEDDED",
      "epistemic": "UNRESOLVED_GOVERNANCE",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            22,
            27
          ]
        }
      ],
      "embedded_under": "u1"
    }
  ],
  "relations": [
    {
      "kind": "EMBEDS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que_unresolved_governance"
    }
  ],
  "missing": [
    "unanalyzed_predicative_content:22-27:unresolved_faire_function_of=u2"
  ],
  "ambiguities": [
    "negated_scope_open:u2"
  ],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:22-27:unresolved_faire_function_of=u2",
    "ambiguity:negated_scope_open:u2"
  ]
}
```

### 3 — Faut pas que sa fasse robot.

Avant :

```json
{
  "raw": "Faut pas que sa fasse robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        0,
        4
      ],
      "subject": null,
      "action_agent": "UNKNOWN",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": false,
      "ne_omitted": true,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    }
  ],
  "relations": [],
  "missing": [
    "unanalyzed_predicative_content:9-27:unattached_relative_of=u1"
  ],
  "ambiguities": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:9-27:unattached_relative_of=u1"
  ]
}
```

Après :

```json
{
  "raw": "Faut pas que sa fasse robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        0,
        4
      ],
      "subject": null,
      "action_agent": "IMPERSONAL",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": false,
      "ne_omitted": true,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    }
  ],
  "relations": [],
  "missing": [
    "unanalyzed_predicative_content:9-27:unattached_relative_of=u1"
  ],
  "ambiguities": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:9-27:unattached_relative_of=u1"
  ]
}
```

### 4 — Je ne veux pas que ça fasse robot.

Avant :

```json
{
  "raw": "Je ne veux pas que ça fasse robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "WANT",
      "lemma": "vouloir",
      "span": [
        6,
        10
      ],
      "subject": "je",
      "action_agent": "SPEAKER",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": true,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        22,
        27
      ],
      "subject": "ça",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            28,
            33
          ]
        }
      ],
      "embedded_under": "u1"
    }
  ],
  "relations": [
    {
      "kind": "WANTS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que"
    }
  ],
  "missing": [],
  "ambiguities": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Je ne veux pas que ça fasse robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "WANT",
      "lemma": "vouloir",
      "span": [
        6,
        10
      ],
      "subject": "je",
      "action_agent": "SPEAKER",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": true,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        22,
        27
      ],
      "subject": "ça",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "EMBEDDED",
      "epistemic": "UNRESOLVED_GOVERNANCE",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            28,
            33
          ]
        }
      ],
      "embedded_under": "u1"
    }
  ],
  "relations": [
    {
      "kind": "EMBEDS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que_unresolved_governance"
    }
  ],
  "missing": [
    "unanalyzed_predicative_content:28-33:unresolved_faire_function_of=u2"
  ],
  "ambiguities": [
    "negated_scope_open:u2"
  ],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:28-33:unresolved_faire_function_of=u2",
    "ambiguity:negated_scope_open:u2"
  ]
}
```

### 5 — Il faut que ça fasse naturel.

Avant :

```json
{
  "raw": "Il faut que ça fasse naturel.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        3,
        7
      ],
      "subject": "il",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        15,
        20
      ],
      "subject": "ça",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [
        {
          "text": "naturel",
          "head": "naturel",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            21,
            28
          ]
        }
      ],
      "embedded_under": "u1"
    }
  ],
  "relations": [
    {
      "kind": "WANTS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que"
    }
  ],
  "missing": [],
  "ambiguities": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Il faut que ça fasse naturel.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        3,
        7
      ],
      "subject": "il",
      "action_agent": "IMPERSONAL",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        15,
        20
      ],
      "subject": "ça",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "REQUESTED",
      "epistemic": "UNRESOLVED_GOVERNANCE",
      "objects": [
        {
          "text": "naturel",
          "head": "naturel",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            21,
            28
          ]
        }
      ],
      "embedded_under": "u1"
    }
  ],
  "relations": [
    {
      "kind": "WANTS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que"
    }
  ],
  "missing": [
    "unanalyzed_predicative_content:21-28:unresolved_faire_function_of=u2"
  ],
  "ambiguities": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:21-28:unresolved_faire_function_of=u2"
  ]
}
```

### 6 — Ça fait robot.

Avant :

```json
{
  "raw": "Ça fait robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        3,
        7
      ],
      "subject": "ça",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            8,
            13
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "missing": [],
  "ambiguities": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Ça fait robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        3,
        7
      ],
      "subject": "ça",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "UNRESOLVED_GOVERNANCE",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            8,
            13
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "missing": [
    "unanalyzed_predicative_content:8-13:unresolved_faire_function_of=u1"
  ],
  "ambiguities": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:8-13:unresolved_faire_function_of=u1"
  ]
}
```

### 7 — Ça ne fait pas robot.

Avant :

```json
{
  "raw": "Ça ne fait pas robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        6,
        10
      ],
      "subject": "ça",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": true,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            15,
            20
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "missing": [],
  "ambiguities": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Ça ne fait pas robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        6,
        10
      ],
      "subject": "ça",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": true,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "UNRESOLVED_GOVERNANCE",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            15,
            20
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "missing": [
    "unanalyzed_predicative_content:15-20:unresolved_faire_function_of=u1"
  ],
  "ambiguities": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:15-20:unresolved_faire_function_of=u1"
  ]
}
```

### 8 — Il ne faut pas que la réponse fasse robot.

Avant :

```json
{
  "raw": "Il ne faut pas que la réponse fasse robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        6,
        10
      ],
      "subject": "il",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": true,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        30,
        35
      ],
      "subject": "réponse",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            36,
            41
          ]
        }
      ],
      "embedded_under": "u1"
    }
  ],
  "relations": [
    {
      "kind": "WANTS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que"
    }
  ],
  "missing": [],
  "ambiguities": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Il ne faut pas que la réponse fasse robot.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        6,
        10
      ],
      "subject": "il",
      "action_agent": "IMPERSONAL",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": true,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        30,
        35
      ],
      "subject": "réponse",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "EMBEDDED",
      "epistemic": "UNRESOLVED_GOVERNANCE",
      "objects": [
        {
          "text": "robot",
          "head": "robot",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            36,
            41
          ]
        }
      ],
      "embedded_under": "u1"
    }
  ],
  "relations": [
    {
      "kind": "EMBEDS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que_unresolved_governance"
    }
  ],
  "missing": [
    "unanalyzed_predicative_content:36-41:unresolved_faire_function_of=u2"
  ],
  "ambiguities": [
    "negated_scope_open:u2"
  ],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:36-41:unresolved_faire_function_of=u2",
    "ambiguity:negated_scope_open:u2"
  ]
}
```

### 9 — Il faut que le robot fasse une réponse.

Avant :

```json
{
  "raw": "Il faut que le robot fasse une réponse.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        3,
        7
      ],
      "subject": "il",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        21,
        26
      ],
      "subject": "robot",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [
        {
          "text": "une réponse",
          "head": "réponse",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            27,
            38
          ]
        }
      ],
      "embedded_under": "u1"
    }
  ],
  "relations": [
    {
      "kind": "WANTS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que"
    }
  ],
  "missing": [],
  "ambiguities": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Il faut que le robot fasse une réponse.",
  "units": [
    {
      "id": "u1",
      "predicate": "NEED",
      "lemma": "falloir",
      "span": [
        3,
        7
      ],
      "subject": "il",
      "action_agent": "IMPERSONAL",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        21,
        26
      ],
      "subject": "robot",
      "action_agent": "THIRD_PARTY",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "ne_omitted": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [
        {
          "text": "une réponse",
          "head": "réponse",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            27,
            38
          ]
        }
      ],
      "embedded_under": "u1"
    }
  ],
  "relations": [
    {
      "kind": "WANTS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "que"
    }
  ],
  "missing": [],
  "ambiguities": [],
  "closure": true,
  "closure_blockers": []
}
```

## Normalisations candidates et interprétations temporaires

```json
{
  "original_expression": "faut pas que sa fasse robot",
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
        "sha256": "82b789aca42e1a59057ee1baa134a2a9fdb14800790271d10cb40c0d27b0c882"
      }
    },
    {
      "kind": "ORTHOGRAPHIC_SUBJECT_CANDIDATE",
      "surface": "sa",
      "source_span": [
        13,
        15
      ],
      "proposed_form": "faut pas que ça fasse robot",
      "applied_to_source": false,
      "semantic_selection": false,
      "semantic_equivalence": "NOT_ESTABLISHED",
      "assumption": "DEMONSTRATIVE_SUBJECT_NOT_ESTABLISHED",
      "provenance": {
        "source": {
          "function": "_oral_interpretation_candidates",
          "path": "C:\\Users\\User\\Desktop\\obsidia-jarvis-advanced-integration-v0\\apps\\obsidia_api\\brody_user_expression_calibration.py",
          "sha256": "749513a16931ca1b27f8665591fc5e8e516af61ae1051d21ae79c763d1f5d68c"
        },
        "original_sha256": "1cd768b12785f50900d344409d4ce1e0d155890b4e91abcff03eec66170d9e49",
        "lexical_verb_surface": "fasse",
        "lexical_features": [
          "SUBJ"
        ]
      }
    }
  ],
  "contextual_interpretation_candidates": [
    {
      "kind": "ORTHOGRAPHIC_OR_POSSESSIVE_READING",
      "source_span": [
        13,
        15
      ],
      "possible_readings": [
        "ORIGINAL_POSSESSIVE_OR_UNRESOLVED",
        "DEMONSTRATIVE_SUBJECT_CANDIDATE"
      ],
      "semantic_selection": false,
      "verified_fact": false,
      "uncertainty": "USER_CLARIFICATION_REQUIRED",
      "source": "MORPHOSYNTACTIC_SLOT_NOT_USER_INTENT",
      "normalization_ref": 0
    }
  ],
  "interpretations": [],
  "lexical_preferences": [],
  "boundary": {
    "readonly": true,
    "decision_authority": "KX108_ONLY",
    "memory_write": false,
    "canonical_write": false,
    "memory_status": "MEMORY_WRITE_HOLD",
    "allowed_to_act": false,
    "allowed_to_decide": false,
    "verified_fact": false,
    "human_review_required": true,
    "publication_permitted": false
  }
}
```

La liste comporte la forme de comparaison du parser, non appliquée, et la candidate orthographique contextualisée, également non appliquée. Il n'y a pas de classement numérique de confiance inventé. Une analyse candidate ne constitue ni une résolution C273 ni une correction humaine.

Le champ candidate_frame porte explicitement le texte proposé ; candidate_sens_snapshot reste OPEN et conserve les limites de fonction/portée. L'analyse d'origine reste accessible séparément. Les copies altérées marquant semantic_selection=true sont refusées par redérivation du validateur existant.

Les perspectives, identités et rôles du scénario sont fictifs/déclarés. Aucun profil d'utilisateur réel, historique privé ou préférence durable n'est lu. Les candidats ne sont pas réutilisés automatiquement dans une autre session.

## Rejeu des cinq tours — sans changement d'attentes

Les fichiers tests/test_brody_session_calibration.py, tests/test_session_grammar_degree_object.py et tests/test_brody_user_expression_calibration.py sont exactement identiques aux empreintes initiales. Aucun changement d'assertion, xfail, skip ou seuil.

| Tour | Résultat réel |
|---|---|
| T1 | Objectif brut conservé ; aucune métrique imposée |
| T2 | Réparation précédente préservée : clients → comprennent → les réponses, degré séparé |
| T3 | Candidat ça transporté, mais raw sa et contenu non analysé conservés ; HOLD |
| T4 | Diagnostic inchangé des compléments SPEAK/TOPIC et de la reprise humaine ; pas de révision inventée |
| T5 | Gouvernance du complément AIDER et lecture de maintenant encore ouvertes ; pas de réponse autonome |

Le premier blocage de la source exacte demeure au T3 : `unanalyzed_predicative_content:9-27:unattached_relative_of=u1`. La correction standard et la candidate ne permettent pas de le supprimer légitimement. Le diagnostic T4 reste présent mais n'est pas présenté comme seul blocage désormais atteint.

La suite de session garde **66 PASS / 1 FAIL**, le même test d'acceptation complète. Le contrat de session ne prétend pas produire un état de compréhension complète sur ce dialogue. Le plan opérationnel reste HOLD.

État après T3 :

```json
{
  "status": "SESSION_CALIBRATION_PARTIAL",
  "multiturn_understanding": "HOLD",
  "pending_dependencies": [
    {
      "turn_ref": "t3",
      "kind": "SENS_CONTENT_INCOMPLETE",
      "items": [
        "unanalyzed_predicative_content:9-27:unattached_relative_of=u1",
        "missing:unanalyzed_predicative_content:9-27:unattached_relative_of=u1"
      ]
    }
  ],
  "interpretation_revisions": [],
  "selected_criterion": null,
  "operational_plan_status": "HOLD"
}
```

État après T4 :

```json
{
  "status": "SESSION_CALIBRATION_PARTIAL",
  "multiturn_understanding": "HOLD",
  "pending_dependencies": [
    {
      "turn_ref": "t3",
      "kind": "SENS_CONTENT_INCOMPLETE",
      "items": [
        "unanalyzed_predicative_content:9-27:unattached_relative_of=u1",
        "missing:unanalyzed_predicative_content:9-27:unattached_relative_of=u1"
      ]
    },
    {
      "turn_ref": "t4",
      "kind": "SENS_CONTENT_INCOMPLETE",
      "items": [
        "unanalyzed_predicative_content:18-24:unattached_nominal_of=u1",
        "unanalyzed_predicative_content:35-42:speak_complement_of=u2",
        "unresolved_complement_governance:u3",
        "missing:unanalyzed_predicative_content:18-24:unattached_nominal_of=u1",
        "missing:unanalyzed_predicative_content:35-42:speak_complement_of=u2",
        "ambiguity:unresolved_complement_governance:u3"
      ]
    }
  ],
  "interpretation_revisions": [],
  "selected_criterion": null,
  "operational_plan_status": "HOLD"
}
```

État après T5 :

```json
{
  "status": "SESSION_CALIBRATION_PARTIAL",
  "multiturn_understanding": "HOLD",
  "pending_dependencies": [
    {
      "turn_ref": "t3",
      "kind": "SENS_CONTENT_INCOMPLETE",
      "items": [
        "unanalyzed_predicative_content:9-27:unattached_relative_of=u1",
        "missing:unanalyzed_predicative_content:9-27:unattached_relative_of=u1"
      ]
    },
    {
      "turn_ref": "t4",
      "kind": "SENS_CONTENT_INCOMPLETE",
      "items": [
        "unanalyzed_predicative_content:18-24:unattached_nominal_of=u1",
        "unanalyzed_predicative_content:35-42:speak_complement_of=u2",
        "unresolved_complement_governance:u3",
        "missing:unanalyzed_predicative_content:18-24:unattached_nominal_of=u1",
        "missing:unanalyzed_predicative_content:35-42:speak_complement_of=u2",
        "ambiguity:unresolved_complement_governance:u3"
      ]
    },
    {
      "turn_ref": "t5",
      "kind": "SENS_CONTENT_INCOMPLETE",
      "items": [
        "unresolved_complement_governance:u3",
        "ambiguity:unresolved_complement_governance:u3"
      ]
    }
  ],
  "interpretation_revisions": [],
  "selected_criterion": null,
  "operational_plan_status": "HOLD"
}
```

## Réponses V1/V2

- V1 : `HOLD`, motifs `SESSION_CALIBRATION_PARTIAL`. **Aucune réponse produite pour les cinq tours.**

- V2 : `HOLD`, motifs `SESSION_CALIBRATION_PARTIAL`. **Aucune réponse produite pour les cinq tours.**

Les réponses de contrôle sur des contextes déjà admissibles restent des contrôles, pas des preuves d'admission du tour 3. Elles sont conservées dans les fichiers de replay ; aucun texte n'est réécrit manuellement.

## Comparatif du tour 2 et idiomes supplémentaires

L'ancien test RED de « mieux que les employés comprennent les réponses » reste FAIL et n'a pas été modifié : **32 PASS / 1 FAIL**, comme avant le lot. Le garde d'un démonstratif connu ne résout pas le nom/participe employés. La catégorie générale de collision lexicale est voisine, mais aucune équivalence de conditions grammaticales ni correction commune admissible n'est démontrée. Aucun élargissement de la désambiguïsation nominale dans ce lot.

Les tests supplémentaires « Paul fait confiance » et « Paul fait sens » restent FAIL. Leur parser rencontre des homographes supplémentaires sans fournir un simple objet nu de FAIRE ; le garde ciblé n'est donc pas suffisant pour ces idiomes. Ces deux défauts nouveaux dans la couverture de test sont exposés séparément. Ils ne doivent ni être assimilés à des idiomes compris ni être cachés dans les FAIL historiques.

## Tests RED, régressions et audit indépendant

La première exécution de la nouvelle suite donnait 20 PASS / 18 FAIL avant correction. Le noyau de 38 tests est passé après raccord. Les tests d'audit ont ensuite reproduit les différences de casse et la perte de garde sans corpus ; RED_review.log/XML en conservent les résultats. Les deux idiomes non résolus restent rouges après correction.

| Suite exécutée | PASS | FAIL | SKIP |
|---|---:|---:|---:|
| oral_grammar | 57 | 2 | 0 |
| oral_controls | 77 | 7 | 0 |
| grammar_repair | 32 | 1 | 0 |
| session_calibration | 66 | 1 | 0 |
| user_calibration | 64 | 0 | 0 |
| calibration_components | 13 | 0 | 0 |
| b11 | 28 | 0 | 0 |
| dependencies | 49 | 0 | 0 |
| planning | 49 | 0 | 0 |
| contextual | 55 | 0 | 0 |
| criteria | 44 | 0 | 0 |
| exploration | 62 | 0 | 0 |
| all_final | 499 | 54 | 0 |
| sens | 186 | 22 | 0 |
| wh | 80 | 20 | 0 |

Les suites se recouvrent : leurs nombres ne s'additionnent pas comme tests uniques.

Contrefactuel du même HEAD/WIP avant toute modification : comparatif récent 32/1 ; session 66/1 ; calibration précédente 64/0 ; SENS/B6 186/22 ; grammaire 80/20 ; élargie 499/54. Ces mêmes ensembles de FAIL sont conservés après, comparés par identifiant exact. Aucun nouvel échec dans ces suites de référence.

Les contrôles oraux/impersonnels/coordination supplémentaires ont été mesurés à 77 PASS / 7 FAIL avant puis après ; ces sept échecs ne sont pas imputés au patch. La nouvelle suite orale présente bien ses **deux FAIL propres**, pas un GREEN masqué.

### Audit indépendant

L'auditeur a utilisé une copie vérifiée du runner et exécuté : oral 57/2/0 ERROR, session 66/1/0 ERROR, comparatif récent 32/1/0 ERROR. Les empreintes des cinq sources/tests suivis sont identiques avant/après son exécution. Aucun défaut supplémentaire bloquant relevé hors limites exposées.

La revue confirme : original et candidats non sélectionnés conservés ; pas de promotion d'apparence, de ton ou de fait dans les cas positivement contrôlés ; garde de casse et corpus absent couverts. Ce verdict ne certifie pas les idiomes restants ni le runtime public.

Preuves indépendantes : independent_review/, logs/XML, gardes, statut d'exécution et empreintes avant/après.

### Conditions réelles d'exécution

Hors réseau ; bytecode/cache désactivés ; SQLite corpus readonly ; écritures confinées aux artefacts de test. Aucun POST, génération Qwen, redémarrage ou accès mémoire canonique.

La suite orale et les trois runs indépendants ne tentent aucun réseau, subprocess, écriture source ou lecture privée. Les suites historiques plus larges tentent certains accès, tous bloqués par le harness avant ouverture/connexion ; leurs nombres ne sont pas présentés comme zéro :

| Suite | Tentatives réseau bloquées | Tentatives privées bloquées |
|---|---:|---:|
| b11 | 2 | 4 |
| dependencies | 4 | 8 |
| all_final | 37 | 76 |

Les compteurs et sites d'appel complets sont dans les *_guard.json et FINAL_VERIFICATION.json. Une tentative bloquée n'est pas une requête cognitive réelle ni une lecture de contenu privé.

## Préservation / fichiers du lot

Seuls french_grammar.py et brody_user_expression_calibration.py changent parmi les sources initiales contrôlées. Les autres modules de la grammaire, B6/B7/B8/B11, corpus linguistiques, Shazam, True Voice, compositeur et Kernel sont inchangés. Le WIP précédent est conservé ; aucun reset, checkout, merge, commit ou push. Les diff ciblés documentent les seules zones modifiées.

Studio : **3 803 empreintes inchangées** ; copie Brody **1 537/1 537 conforme**, manifeste d'empreinte `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`. Aucun transfert, aucune configuration de service modifiée. L'état courant des serveurs n'a pas été contrôlé par HTTP pendant cette passe.

Fichiers modifiés ou créés :

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\french_grammar.py` — SHA-256 `82b789aca42e1a59057ee1baa134a2a9fdb14800790271d10cb40c0d27b0c882`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\apps\obsidia_api\brody_user_expression_calibration.py` — SHA-256 `749513a16931ca1b27f8665591fc5e8e516af61ae1051d21ae79c763d1f5d68c`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_session_oral_grammar.py` — SHA-256 `18b48ea28d8346d4c42e685ac2d999c7ff618d40c1949647a536c23c94f434cd`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\docs\BRODY_SESSION_ORAL_GRAMMAR_20261029.md` — présent rapport.

Dossier des preuves : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\session_oral_grammar_20261029`.

## FAIT / PROUVÉ / INCERTAIN / RESTANT

**FAIT** : correctifs du démonstratif contextualisé, de l'impersonnel NEED, de la portée négative de complétive et du garde de fonction FAIRE ; raccord de normalisations candidates au contrat existant ; tests et rejeu.

**PROUVÉ** : 57 tests oraux passent, sans sélection de ça, d'une préférence ou d'un fait ; hypothèses et source sont séparées ; capitalisation/corpus absent ne licencient pas une production ; références précédentes et Studio préservés.

**INCERTAIN / NON DÉMONTRÉ** : graphie voulue de sa, référent du démonstratif, sens d'apparence ou de production, lien à une préférence personnelle, portée modale définitivement résolue, idiomes confiance/sens, compréhension complète et runtime.

**RESTANT** : T3 reste HOLD ; T4/T5 et comparatif restent ouverts. Prochaine action unique proposée, non exécutée : examiner une interprétation conditionnelle de la construction FAIRE + complément nu dans les contrats SENS existants, avec un référent explicitement sourcé, sans la convertir en fait ni sélectionner automatiquement une normalisation.

`KX108_ONLY — MEMORY_WRITE_HOLD — ORAL_GRAMMAR_PARTIAL — ORIGINAL_T3_HOLD — NON_FREEZE`

STOP après ce rapport. Aucun transfert Studio, POST, redémarrage, commit, push, merge, reset ou publication.
