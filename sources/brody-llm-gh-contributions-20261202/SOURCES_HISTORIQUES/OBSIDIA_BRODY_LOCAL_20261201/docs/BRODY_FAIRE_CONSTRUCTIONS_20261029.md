# Constructions françaises avec FAIRE — 29 octobre 2026

Mode : APPLY — Layer : LANGUAGE / SENS / B6 (routage local CONNECTORS) — Risk : MEDIUM — NON_FREEZE.

## Résultat borné

**Les erreurs de prédication grammaticale sont corrigées ; les fonctions sémantiques insuffisamment déterminées restent inconnues.**

- Nouvelle suite : **51 PASS / 0 FAIL**.
- Tests oraux précédents : **59 PASS / 0 FAIL**, contre 57/2 avant, sans modifier leurs assertions.
- Les faux prédicats CONFIANCER, SENTIR et MARIER ne remplacent plus les noms/complements dans les contrastes concernés.
- Aucune relation TRUST, cohérence vérifiée, préférence ou production réellement observée n'est inventée.
- Le tour 3 original reste HOLD, comme la compréhension des cinq tours. Aucun texte V1/V2 n'est fabriqué.

`GRAMMATICAL_FAIRE_FRAMES=SUPPORTED_IN_TESTED_SCOPE`

`SEMANTIC_CONSTRUCTION_LICENSE=NOT_ESTABLISHED`

`MULTITURN_ACCEPTANCE=HOLD`

## État de référence et WIP

Producteur : `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`.

Branche : `feat/jarvis-advanced-obsidia-integration-v0`.

HEAD avant/après : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`. Le travail testé comporte du WIP, et ne doit pas être identifié au seul commit. L'état initial complet figure dans before.json ; les copies avant modification sont dans before/ ; l'état final et les empreintes dans FINAL_VERIFICATION.json.

Les règles locales AGENTS ont été lues. Les références .Codex/context et le skill local d'inspection cités par cet index sont absents ; aucune instruction manquante n'a été inventée. La mission utilisateur fournit l'autorisation APPLY et les tests hors réseau.

## Recherche des mécanismes existants

| Mécanisme examiné | Réutilisation réelle | Limite |
|---|---|---|
| `app/semantic/lattice/lexicon.py` | FAIRE→DO, conjugaisons dont fasse, morphologie | Pas de licence TRUST / MAKE_SENSE |
| `app/semantic/lattice/lexical_corpus.py` | Analyses nominales/verbales et leurs sources | Un nom attesté n'est pas une locution validée |
| `periphery/language/lexical_corpus.py` | `corpus_identity`, `get_senses_and_synonyms`, corpus épinglé readonly | Synonymes, définitions et gloses ne constituent pas une valence de construction |
| `_disambiguate_nominal_context` | Désambiguïsation grammaticale appuyée sur le corpus | Ne décide pas du sens ou d'un fait |
| `_np_from`, `_objects_for` | NP, déterminants, partitif, négation/adverbes et spans | Un NP déterminé ne prouve pas une production |
| `_oblique_members`, `_LICENSED_OBLIQUES` | Compléments prépositionnels et rôles existants | Le rôle de à Marie reste UNRESOLVED |
| `_polarity`, complétives, chaînes auxiliaires | Portée et acteurs grammaticaux | Aucune nouvelle autorisation KX108 |
| Calibration utilisateur et SENS/B6 | Transport du raw, candidats, inconnues et provenance | Pas de préférence durable ou de sélection automatique |

La consultation réelle du corpus renvoie zéro entrée pour les clés complètes faire confiance et faire sens (analyses et sens), mais des analyses nominales et verbales pour confiance et sens. Des définitions et groupes de synonymes existent pour les noms isolés. Cela ne prouve ni l'absence linguistique de ces expressions ni une licence de construction déjà opérationnelle dans la stack.

Corpus effectivement vérifié :

```json
{
  "status": "READY",
  "database_sha256": "a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd",
  "pin_sha256": "6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76",
  "verified_fact": false
}
```

- `faire confiance` : 0 analyses ; 0 entrées de sens. Sources :  .

- `faire sens` : 0 analyses ; 0 entrées de sens. Sources :  .

- `confiance` : 6 analyses ; 3 entrées de sens. Sources : freedict_fra_eng, morphalou_3_1, thes_fr, xmlittre_fr .

- `sens` : 6 analyses ; 3 entrées de sens. Sources : freedict_fra_eng, morphalou_3_1, thes_fr, unimorph_fra, xmlittre_fr .

Les données complètes sont dans LEXICAL_DISCOVERY.json. Aucun registre B8, attestation, dictionnaire ou moteur indépendant n'a été créé.

## Cause racine

### Faux prédicats dans le complément

Le tokenizer reçoit les homographes verbaux CONFIANCER pour confiance, SENTIR pour sens et MARIER pour Marie. Dans les constructions données, `_np_from()` s'arrêtait devant ces lectures verbales et `_build_drafts()` créait des prédicats supplémentaires. FAIRE se retrouvait sans objet. Le garde précédent, limité à un complément nominal existant, ne pouvait donc pas détecter la fonction non résolue.

La réparation utilise le mécanisme nominal existant. Elle exige une forme FAIRE réellement reconnue dans le slot verbal, un nom attesté qui n'est pas un infinitif causal, les modificateurs/négateurs permis et une frontière de NP/complément. Une attestation de corpus épinglé READY est requise. Elle ne dépend pas des mots confiance ou sens codés dans une table de sujets.

Les homographes verbaux restent visibles dans les preuves lexicales des candidats. La nominalisation concerne leur rôle syntaxique dans ce contexte, pas leur disparition du lexique. Le véritable « Je sens du bruit » ou « Paul marie Marie » reste verbal.

### Complément prépositionnel

Après une préposition écrite non verbale, une forme capitalisée non infinitive peut occuper un NP syntaxique déclaré. Marie n'est plus transformé en MARIER dans à Marie ; marier infinitif n'est pas soumis à cette règle. La graphie et les spans sont conservés. Aucune identité de personne n'est vérifiée ni rôle de confiance assigné : ObliqueArgumentRef.role reste UNRESOLVED.

### Compléments nus et séquences non licenciées

Le garde de fonction FAIRE couvre désormais le NP nu mult mot, par exemple sens commun, sans absorber un NP déterminé comme une réponse. Il conserve les objets et leurs spans et maintient la fonction ouverte.

Sans attestation nominale, une juxtaposition de FAIRE et d'un homographe fini dans la même clause ne devient pas automatiquement une deuxième instruction. Les analyses sont conservées avec une dépendance de fonction non résolue. Les infinitifs causatifs sont exclus de ce garde ; leur présence ne démontre pas pour autant que tous les rôles causatifs sont compris.

### Contraste HAVE négatif

Dans « Cette explication n'a pas de sens », le mécanisme HAVE était traité seulement comme auxiliaire et pouvait disparaître sans construction nominale. Un fallback dans cette branche existante conserve maintenant un NP déterminé ou partitif attesté. Il exige une attestation nominale épinglée ; de/d' est borné par le cadre négatif. Les NP nus, adjectifs/adverbes et mots inconnus ne suffisent pas à fermer ce fallback.

Les chaînes a fait, a répondu et a eu sont testées et conservent leur unité auxiliaire composée. Le résultat n'est pas un prédicat vérifié d'absence de sens ; c'est une analyse grammaticale HAVE négative avec objet de sens.

## Relations et constructions : ce qui est reconnu, ce qui ne l'est pas

| Exemple | Structure effectivement conservée | Fonction sémantique |
|---|---|---|
| Ça fait robot / naturel | FAIRE + complément nu | Attributif/support/objet non sélectionné |
| Ça fait du bruit | FAIRE + NP partitif | Aucune émission observée affirmée par le diagnostic |
| Le robot fait une réponse | Sujet robot + NP déterminé | Pas de preuve de production effective |
| Je fais confiance à Marie | FAIRE + NP confiance + oblique à Marie | Pas de licence TRUST ni identité vérifiée |
| Je ne fais pas confiance à Marie | Même structure, négation conservée | Ni confiance réelle ni refus d'autorité inventé |
| Cela / cette explication fait sens | FAIRE + NP sens | Cohérence non validée, fonction ouverte |
| Cette explication n'a pas de sens | HAVE négatif + NP de sens | Non équivalent à une preuve d'incohérence |
| Il faut que ça fasse naturel | Complétive et portée modale conservées | Pas de plan autorisé ou de préférence sélectionnée |
| Faut pas que sa fasse robot | Raw et candidate ça séparés | Original et fonction FAIRE encore indéterminés |

Les signatures comprennent sujet/référence, forme verbale, objets, détermination/partitif, obliques, réflexifs, négation, parent et provenance. Ce n'est pas un choix du sens par le seul mot suivant FAIRE. Un objet absent produit OBLIQUE_ONLY ou UNRESOLVED_SEQUENCE ; aucun NP implicite n'est fabriqué.

La calibration expose FAIRE_CONSTRUCTION_CANDIDATE, `SYNTACTIC_FRAME_IDENTIFIED_NOT_SEMANTICALLY_LICENSED`, `semantic_license=NOT_ESTABLISHED`, `semantic_selection=false`, `verified_fact=false` et `entity_identity_verified=false`. La provenance relie code, frame, raw, analyses lexicales et identité du corpus. Les compléments non analysés restent visibles.

Les types principaux UtteranceFrame et les contrats publics SENS/B6 n'ont pas reçu de nouveau carrier ou champ obligatoire. Le raccord ajoute des diagnostics structurés au champ de candidats déjà existant dans la calibration ; aucune autre boucle de compréhension, aucun writer ni moteur parallèle.

## Représentations avant/après réellement produites

Les frames complets, tokens et paquets de calibration figurent dans FAIRE_BEFORE.json et FAIRE_AFTER.json. Les extraits suivants sont issus de ces exécutions, sans injection de représentation attendue.

### 1 — Ça fait robot.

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
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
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
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:8-13:unresolved_faire_function_of=u1"
  ]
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
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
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
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:8-13:unresolved_faire_function_of=u1"
  ]
}
```

### 2 — Ça fait naturel.

Avant :

```json
{
  "raw": "Ça fait naturel.",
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
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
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
            8,
            15
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:8-15:unresolved_faire_function_of=u1"
  ]
}
```

Après :

```json
{
  "raw": "Ça fait naturel.",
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
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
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
            8,
            15
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:8-15:unresolved_faire_function_of=u1"
  ]
}
```

### 3 — Ça fait du bruit.

Avant :

```json
{
  "raw": "Ça fait du bruit.",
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
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [
        {
          "text": "du bruit",
          "head": "bruit",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            8,
            16
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [
    "corpus_nominal:bruit"
  ],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Ça fait du bruit.",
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
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [
        {
          "text": "du bruit",
          "head": "bruit",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            8,
            16
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [
    "corpus_nominal:bruit"
  ],
  "closure": true,
  "closure_blockers": []
}
```

### 4 — Le robot fait une réponse.

Avant :

```json
{
  "raw": "Le robot fait une réponse.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        9,
        13
      ],
      "subject": "robot",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [
        {
          "text": "une réponse",
          "head": "réponse",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            14,
            25
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Le robot fait une réponse.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        9,
        13
      ],
      "subject": "robot",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [
        {
          "text": "une réponse",
          "head": "réponse",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            14,
            25
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": true,
  "closure_blockers": []
}
```

### 5 — Je fais confiance à Marie.

Avant :

```json
{
  "raw": "Je fais confiance à Marie.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        3,
        7
      ],
      "subject": "je",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "CONFIANCER",
      "lemma": "confiancer",
      "span": [
        8,
        17
      ],
      "subject": null,
      "verb_form": "IMPERATIVE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u3",
      "predicate": "MARIER",
      "lemma": "marier",
      "span": [
        20,
        25
      ],
      "subject": null,
      "verb_form": "IMPERATIVE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Je fais confiance à Marie.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        3,
        7
      ],
      "subject": "je",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "UNRESOLVED_GOVERNANCE",
      "objects": [
        {
          "text": "confiance",
          "head": "confiance",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            8,
            17
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [
    {
      "id": "b1",
      "unit": "u1",
      "role": "UNRESOLVED",
      "marker": "à",
      "argument": {
        "text": "marie",
        "head": "marie",
        "kind": "NP",
        "reference": "LITERAL",
        "antecedent": null,
        "antecedent_unit": null,
        "span": [
          20,
          25
        ]
      },
      "span": [
        18,
        25
      ],
      "group": null
    }
  ],
  "orthography_flags": [
    "corpus_faire_nominal:confiance"
  ],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:8-17:unresolved_faire_function_of=u1",
    "oblique_role_unresolved:b1"
  ]
}
```

### 6 — Je ne fais pas confiance à Marie.

Avant :

```json
{
  "raw": "Je ne fais pas confiance à Marie.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        6,
        10
      ],
      "subject": "je",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": true,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "CONFIANCER",
      "lemma": "confiancer",
      "span": [
        15,
        24
      ],
      "subject": null,
      "verb_form": "IMPERATIVE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u3",
      "predicate": "MARIER",
      "lemma": "marier",
      "span": [
        27,
        32
      ],
      "subject": null,
      "verb_form": "IMPERATIVE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Je ne fais pas confiance à Marie.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        6,
        10
      ],
      "subject": "je",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": true,
      "pragmatic": "ASSERTED",
      "epistemic": "UNRESOLVED_GOVERNANCE",
      "objects": [
        {
          "text": "confiance",
          "head": "confiance",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            15,
            24
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [
    {
      "id": "b1",
      "unit": "u1",
      "role": "UNRESOLVED",
      "marker": "à",
      "argument": {
        "text": "marie",
        "head": "marie",
        "kind": "NP",
        "reference": "LITERAL",
        "antecedent": null,
        "antecedent_unit": null,
        "span": [
          27,
          32
        ]
      },
      "span": [
        25,
        32
      ],
      "group": null
    }
  ],
  "orthography_flags": [
    "corpus_faire_nominal:confiance"
  ],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:15-24:unresolved_faire_function_of=u1",
    "oblique_role_unresolved:b1"
  ]
}
```

### 7 — Cela fait sens.

Avant :

```json
{
  "raw": "Cela fait sens.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        5,
        9
      ],
      "subject": "cela",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "SENTIR",
      "lemma": "sentir",
      "span": [
        10,
        14
      ],
      "subject": null,
      "verb_form": "IMPERATIVE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Cela fait sens.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        5,
        9
      ],
      "subject": "cela",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "UNRESOLVED_GOVERNANCE",
      "objects": [
        {
          "text": "sens",
          "head": "sens",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            10,
            14
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [
    "corpus_faire_nominal:sens"
  ],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:10-14:unresolved_faire_function_of=u1"
  ]
}
```

### 8 — Cette explication fait sens.

Avant :

```json
{
  "raw": "Cette explication fait sens.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        18,
        22
      ],
      "subject": "explication",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    },
    {
      "id": "u2",
      "predicate": "SENTIR",
      "lemma": "sentir",
      "span": [
        23,
        27
      ],
      "subject": null,
      "verb_form": "IMPERATIVE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE",
      "objects": [],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": true,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Cette explication fait sens.",
  "units": [
    {
      "id": "u1",
      "predicate": "DO",
      "lemma": "faire",
      "span": [
        18,
        22
      ],
      "subject": "explication",
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "UNRESOLVED_GOVERNANCE",
      "objects": [
        {
          "text": "sens",
          "head": "sens",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            23,
            27
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [
    "corpus_faire_nominal:sens"
  ],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:23-27:unresolved_faire_function_of=u1"
  ]
}
```

### 9 — Cette explication n'a pas de sens.

Avant :

```json
{
  "raw": "Cette explication n'a pas de sens.",
  "units": [],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [
    "corpus_partitive_nominal:sens"
  ],
  "closure": false,
  "closure_blockers": []
}
```

Après :

```json
{
  "raw": "Cette explication n'a pas de sens.",
  "units": [
    {
      "id": "u1",
      "predicate": "HAVE",
      "lemma": "avoir",
      "span": [
        20,
        21
      ],
      "subject": "explication",
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": true,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [
        {
          "text": "de sens",
          "head": "sens",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            26,
            33
          ]
        }
      ],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [
    "corpus_partitive_nominal:sens"
  ],
  "closure": true,
  "closure_blockers": []
}
```

### 10 — Il faut que ça fasse naturel.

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
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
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
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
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
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:21-28:unresolved_faire_function_of=u2"
  ]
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
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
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
      "verb_form": "FINITE",
      "polarity": "positive",
      "negation_confirmed": false,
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
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:21-28:unresolved_faire_function_of=u2"
  ]
}
```

### 11 — Faut pas que sa fasse robot.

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
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [],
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
      "verb_form": "FINITE",
      "polarity": "negative",
      "negation_confirmed": false,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED",
      "objects": [],
      "embedded_under": null
    }
  ],
  "relations": [],
  "oblique_arguments": [],
  "orthography_flags": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:9-27:unattached_relative_of=u1"
  ]
}
```

## Exemple de signature candidate et provenance

```json
{
  "kind": "FAIRE_CONSTRUCTION_CANDIDATE",
  "shape": "BARE_NP_WITH_OBLIQUE",
  "recognition_status": "SYNTACTIC_FRAME_IDENTIFIED_NOT_SEMANTICALLY_LICENSED",
  "signature": {
    "unit_ref": "u1",
    "verb_surface": "fais",
    "verb_form": "FINITE",
    "subject": "je",
    "subject_ref": null,
    "object_refs": [
      {
        "text": "confiance",
        "head": "confiance",
        "kind": "NP",
        "reference": "LITERAL",
        "antecedent": null,
        "antecedent_unit": null,
        "span": [
          8,
          17
        ]
      }
    ],
    "oblique_refs": [
      {
        "id": "b1",
        "unit": "u1",
        "role": "UNRESOLVED",
        "marker": "à",
        "argument": {
          "text": "marie",
          "head": "marie",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            20,
            25
          ]
        },
        "span": [
          18,
          25
        ],
        "group": null
      }
    ],
    "reflexive_cues": [],
    "clause": 0,
    "polarity": "positive",
    "negator": null,
    "ne_omitted": false,
    "embedded_under": null,
    "parent_polarity": null
  },
  "possible_readings": [
    "SUPPORT_OR_PREDICATIVE_FUNCTION",
    "BARE_OBJECT_CONSTRUCTION"
  ],
  "semantic_license": "NOT_ESTABLISHED",
  "semantic_selection": false,
  "verified_fact": false,
  "entity_identity_verified": false,
  "unparsed_dependencies": [
    "unanalyzed_predicative_content:8-17:unresolved_faire_function_of=u1"
  ],
  "lexical_evidence": [
    {
      "surface_form": "confiance",
      "lemma": "confiance",
      "lang": "fr",
      "pos": "noun",
      "mood": "",
      "tense": "",
      "person": "",
      "number": "sg",
      "gender": "fem",
      "morpho_tag": "noun;;;;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "confiance",
      "lemma": "confiancer",
      "lang": "fr",
      "pos": "verb",
      "mood": "indicative",
      "tense": "present",
      "person": "1",
      "number": "sg",
      "gender": "",
      "morpho_tag": "verb;indicative;present;1;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "confiance",
      "lemma": "confiancer",
      "lang": "fr",
      "pos": "verb",
      "mood": "indicative",
      "tense": "present",
      "person": "3",
      "number": "sg",
      "gender": "",
      "morpho_tag": "verb;indicative;present;3;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "confiance",
      "lemma": "confiancer",
      "lang": "fr",
      "pos": "verb",
      "mood": "subjunctive",
      "tense": "present",
      "person": "1",
      "number": "sg",
      "gender": "",
      "morpho_tag": "verb;subjunctive;present;1;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "confiance",
      "lemma": "confiancer",
      "lang": "fr",
      "pos": "verb",
      "mood": "subjunctive",
      "tense": "present",
      "person": "3",
      "number": "sg",
      "gender": "",
      "morpho_tag": "verb;subjunctive;present;3;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "confiance",
      "lemma": "confiancer",
      "lang": "fr",
      "pos": "verb",
      "mood": "imperative",
      "tense": "present",
      "person": "2",
      "number": "sg",
      "gender": "",
      "morpho_tag": "verb;imperative;present;2;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "marie",
      "lemma": "marier",
      "lang": "fr",
      "pos": "verb",
      "mood": "indicative",
      "tense": "present",
      "person": "1",
      "number": "sg",
      "gender": "",
      "morpho_tag": "verb;indicative;present;1;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "marie",
      "lemma": "marier",
      "lang": "fr",
      "pos": "verb",
      "mood": "indicative",
      "tense": "present",
      "person": "3",
      "number": "sg",
      "gender": "",
      "morpho_tag": "verb;indicative;present;3;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "marie",
      "lemma": "marier",
      "lang": "fr",
      "pos": "verb",
      "mood": "subjunctive",
      "tense": "present",
      "person": "3",
      "number": "sg",
      "gender": "",
      "morpho_tag": "verb;subjunctive;present;3;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "marie",
      "lemma": "marier",
      "lang": "fr",
      "pos": "verb",
      "mood": "imperative",
      "tense": "present",
      "person": "2",
      "number": "sg",
      "gender": "",
      "morpho_tag": "verb;imperative;present;2;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "marie",
      "lemma": "marier",
      "lang": "fr",
      "pos": "verb",
      "mood": "subjunctive",
      "tense": "present",
      "person": "1",
      "number": "sg",
      "gender": "",
      "morpho_tag": "verb;subjunctive;present;1;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "marie",
      "lemma": "marie",
      "lang": "fr",
      "pos": "noun",
      "mood": "",
      "tense": "",
      "person": "",
      "number": "sg",
      "gender": "fem",
      "morpho_tag": "noun;;;;sg",
      "source_id": "morphalou_3_1"
    },
    {
      "surface_form": "marie",
      "lemma": "marier",
      "lang": "fr",
      "pos": "verb",
      "mood": "imperative",
      "tense": "",
      "person": "2",
      "number": "sg",
      "gender": "",
      "morpho_tag": "V;POS;IMP;2;SG",
      "source_id": "unimorph_fra"
    }
  ],
  "provenance": {
    "source": {
      "function": "_faire_construction_candidates",
      "path": "C:\\Users\\User\\Desktop\\obsidia-jarvis-advanced-integration-v0\\apps\\obsidia_api\\brody_user_expression_calibration.py",
      "sha256": "3d132fed92d0582533710e89b00688a18ff8f91cfc508ea03f5ee2bf75032413"
    },
    "original_sha256": "075df380f84d887b3674ac668050068fdad599baf8d0485cc1edbb0109eaa892",
    "frame_sha256": "a4b86e65e20bec280e4266a68981f4bcf7b2a8f0913c7214a72abad2e6ce4266",
    "corpus_identity": {
      "status": "READY",
      "database_sha256": "a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd",
      "pin_sha256": "6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76",
      "verified_fact": false
    },
    "evidence_scope": "MORPHOLOGY_AND_SYNTAX_NOT_MULTIWORD_SENSE_OR_VALENCY_PROOF"
  }
}
```

Aucune équivalence lexicographique ou factuelle n'est déduite des synonymes du nom isolé. La correction répare le nombre et les rôles des prédicats ; elle ne prétend pas résoudre la sémantique positive d'une locution dépourvue de contrat de sélection.

## Rejeu multitour et premier blocage restant

Les quatre fichiers de tests historiques — calibration utilisateur, session, grammaire du tour 2 et oral du tour 3 — sont byte-identiques à leur empreinte initiale. Le test final n'a pas été assoupli.

- T1 : objectif conservé, aucune métrique imposée.
- T2 : attachement COMPRENDRE → les réponses et degré mieux préservés.
- T3 : sa reste dans le raw. La candidate ça porte aussi ses signatures hypothétiques, mais aucune n'est sélectionnée ; le contenu original demeure non analysé.
- T4 : compléments SPEAK/TOPIC et reprise par une personne restent ouverts ; aucune correction sémantique automatique.
- T5 : gouvernance AIDER et lecture de maintenant restent ouvertes ; aucune réponse autonome inventée.

**Premier blocage : tour 3**, `unanalyzed_predicative_content:9-27:unattached_relative_of=u1`, plus la fonction de FAIRE non sélectionnée dans la lecture candidate. Réparer les noms de confiance/sens ne constitue pas une preuve permettant de choisir ça ou un sens d'apparence.

V1 : `HOLD`, motifs `SESSION_CALIBRATION_PARTIAL`. **Aucune réponse produite pour les cinq tours.**

V2 : `HOLD`, motifs `SESSION_CALIBRATION_PARTIAL`. **Aucune réponse produite pour les cinq tours.**

L'isolation des sessions et les frontières mémoire restent testées. Le plan opérationnel service client demeure HOLD. La disponibilité d'un diagnostic n'est ni une décision, ni une connaissance canonique, ni une publication.

## Tests RED, positifs et négatifs

La suite initiale a réellement donné 16 PASS / 17 FAIL avant patch. Les cas de revue ont ensuite reproduit le fallback HAVE trop large, le faux NP avec uniquement un oblique et l'absence de preuve du corpus dans les métadonnées (RED_review.log/XML). Ils ont été corrigés sans retirer d'assertion.

Les tests couvrent : onze contrastes demandés, objet/acteur/portée, PP et infinitif, homographes véritables, négation/adverbe, réflexif, coordination, corpus absent ou pin non vérifié, auxiliaires HAVE véritables, absence d'objet, source brute, normalisation non sélectionnée, absence de préférence et falsification de candidats.

L'erreur de type initiale set/dict de _CONNECTIVES et la sérialisation tuple des spans ont été corrigées en utilisant les types réels et le JSON canonique ; le validateur strict n'a pas été relâché. Les journaux intermédiaires sont conservés séparément des résultats finaux.

| Suite exécutée | PASS | FAIL | SKIP |
|---|---:|---:|---:|
| faire | 51 | 0 | 0 |
| oral_grammar | 59 | 0 | 0 |
| session_calibration | 66 | 1 | 0 |
| grammar_repair | 32 | 1 | 0 |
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
| wh | 81 | 19 | 0 |
| oral_controls | 77 | 7 | 0 |

Les suites se recouvrent : ne pas additionner ces nombres comme des tests uniques.

Comparaison au même HEAD/WIP initial :

- Oral : **57/2 → 59/0**, mêmes fichiers et assertions ; faire confiance et faire sens sont les deux FAIL résolus.
- Session : **66/1 → 66/1**, même échec d'acceptation complète.
- Comparatif précédent : **32/1 → 32/1**, même échec fini « les employés comprennent… », hors du slot FAIRE.
- Calibration précédente : **64/0 → 64/0**.
- Élargie : **499/54 → 499/54**, mêmes identifiants d'échecs.
- SENS/B6 : **186/22 → 186/22**, mêmes identifiants.
- Grammaire historique : **80/20 → 81/19**. Le test EXPLAIN dans « Paul explique à Marie que Jean a lancé le test » passe désormais ; l'attachement de Marie n'en fait plus un faux verbe.

**Aucun nouvel identifiant d'échec dans les suites de référence mesurées.** Les FAIL persistants restent séparés des résolutions. Les contrôles oraux supplémentaires, mesurés après uniquement dans ce lot, donnent 77/7 ; on ne les présente pas comme un nouveau contrefactuel exécuté avant ce patch.

### Audit indépendant

Copie vérifiée du runner, aucune modification source : FAIRE 51/0, oral 59/0, session 66/1, comparatif 32/1, tous 0 ERROR. Les sept empreintes sources/tests suivies sont stables avant/après et les quatre fichiers historiques protégés restent inchangés.

Le contrôle confirme le bornage HAVE, l'absence d'objet implicite, le maintien des alternatives et la résolution des deux anciens FAIL oraux. Il ne certifie ni le sens des locutions ni le runtime. Preuves distinctes dans independent_review/.

### Effets de bord et exécution

Hors réseau, sans modèle rédacteur. Bytecode/cache désactivés ; corpus SQLite readonly ; lectures privées et écritures sources bloquées dans les tests. Les quatre runs indépendants et la nouvelle suite ne tentent aucun réseau, subprocess, écriture source ou lecture privée.

Les suites historiques peuvent tenter des accès, bloqués avant ouverture/connexion :

| Suite | Tentatives réseau bloquées | Tentatives privées bloquées |
|---|---:|---:|
| b11 | 2 | 4 |
| dependencies | 4 | 8 |
| all_final | 37 | 76 |

Les fichiers *_guard.json conservent les compteurs et sites d'appel. Une tentative bloquée n'est pas une requête réelle ni une lecture de contenu privé. Aucun POST, redémarrage, génération éditoriale réelle ou writer de mémoire canonique.

## Fichiers et préservation

Dans les sources initiales, seuls french_grammar.py et brody_user_expression_calibration.py ont changé. Lexicon, primitives, B6/B7/B8/B11, corpus, Kernel, True Voice, compositeur et router n'ont pas été modifiés par ce lot. Aucun transfert ou copie globale ; le WIP antérieur est conservé et les diff exacts sont disponibles.

Studio : **3 803 empreintes relevées inchangées**. Déploiement : **1 537/1 537 conformes**. Manifeste : `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`. Aucun changement de configuration ou service. La santé actuelle des serveurs n'a pas été attestée par HTTP.

Fichiers modifiés ou créés :

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\french_grammar.py` — SHA-256 `b06f4b3d217201bf1a73368b5f3e5e8722300cb898597da1266e118ee2ac8176`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\apps\obsidia_api\brody_user_expression_calibration.py` — SHA-256 `3d132fed92d0582533710e89b00688a18ff8f91cfc508ea03f5ee2bf75032413`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_faire_constructions.py` — SHA-256 `a53d722a7289c0e73c4c3fa0816951ab89093ceb3c11bad9ff1afdd1bd744e6e`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\docs\BRODY_FAIRE_CONSTRUCTIONS_20261029.md` — présent rapport.

Preuves : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\faire_constructions_20261029` ; FINAL_VERIFICATION.json relie états Git, empreintes, XML, gardes et différences de résultats.

## Limites et arrêt

FAIT : attachement nominal contextuel des homographes, PP syntaxique conservé, contraste HAVE négatif, signatures structurées et inconnues de construction explicites.

PROUVÉ : 51 nouveaux tests et 59 tests oraux passent ; trois anciens FAIL sont résolus sans modifier leurs tests (deux oraux et un grammatical). Les autres échecs de référence persistent sans nouvelle régression mesurée.

INCERTAIN / NON DÉMONTRÉ : licence positive de locution support, fonction attributive ou productive choisie, identité de Marie, vérité d'une confiance/cohérence/production, interprétation du sa original, compréhension complète et runtime. Inversions et causatifs ne sont pas déclarés intégralement couverts par ce correctif.

RESTANT : tour 3 toujours HOLD, puis limites des tours 4/5 ; comparatif fini toujours ouvert. Aucune publication V1/V2 du dialogue complet.

Prochaine action unique proposée, non exécutée : établir un contrat SENS descriptif et contextualisé de fonction de construction, en séparant cette sélection sémantique de la vérification factuelle et sans appliquer automatiquement la candidate sa→ça.

`KX108_ONLY — MEMORY_WRITE_HOLD — STRUCTURAL_FAIRE_REPAIR — SEMANTIC_SELECTION_HOLD — NON_FREEZE`

STOP après validation et rapport. Aucun commit, push, merge, reset, transfert Studio, POST, redémarrage ou publication.
