# Réparation grammaticale SENS — tour 2 — 29 octobre 2026

Mode : APPLY — Layer : LANGUAGE / SENS / B6 (routage local CONNECTORS) — Risk : MEDIUM — NON_FREEZE.

## Résultat borné

**Le premier blocage du tour 2 est réparé. La calibration complète reste HOLD.**

Pour « je veux surtout que les clients comprennent mieux les réponses », SENS retrouve maintenant le sujet clients, le prédicat COMPRENDRE, l'objet les réponses et le degré mieux séparé. WANT reste parent de la subordonnée. Le but déclaré est conservé comme DECLARED_DESIRE, non vérifié et sans résolution factuelle.

Les 27 tests du noyau contrastif passent. L'ensemble ciblé étendu comporte **32 PASS / 1 FAIL** : le comparatif supplémentaire « mieux que les employés comprennent les réponses » reste non compris et fail-closed. Le test d'acceptation des cinq tours conserve son échec : **66 PASS / 1 FAIL**. Aucun GREEN global ni preuve de compréhension complète.

## ROOT_CAUSE

Producteur : `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`.

HEAD vérifié avant et après : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`, branche `feat/jarvis-advanced-obsidia-integration-v0`, WIP présent. Le commit ne décrit pas à lui seul le code testé. Relevés : before.json et FINAL_VERIFICATION.json.

Dans `app/semantic/lattice/french_grammar.py`, `_objects_for()` examine les mots après le verbe. Les modificateurs connus sont sautés lors de la recherche de l'objet, puis conservés séparément. « mieux » était absent de `_MANNER_ADVERBS` et `_MANNER_MARKED`.

Il parvenait donc à `_np_from()`, qui le consommait comme nom sans déterminant. Le déterminant « les » interrompait ce NP ; « les réponses » restait `unattached_nominal_of=u2`. Le premier point de dégradation est cet appel de reconnaissance d'objet, pas la construction WANT→subordonnée, déjà correcte.

La consultation lexicale brute du corpus pour mieux renvoie des analyses nominale et verbale dans les données présentes. Le tokenizer laisse le mot hors des verbes au moyen de la classe fermée existante des non-verbes contextuels. Il ne disposait pas du classement utile au chemin objet/modificateur. Aucun corpus ni qualificateur lexical n'a été modifié pour forcer une vérité.

« rapidement » disposait déjà du classement de manière et de MannerRef(RATE,FAST). « surtout » était et reste un adverbe sauté par `_ADVERBS_SKIPPABLE` : sa présence originale est conservée, mais elle n'est pas convertie en métrique ni en priorité sémantique sélectionnée. « mieux » n'est jamais assimilé à RATE/FAST.

## ADVERBIAL_ATTACHMENT — correction minimale

Réutilisation du port MannerRef existant, sans nouveau moteur grammatical :

- mieux ajouté aux classes de modificateurs utilisées par la recherche d'objet, la frontière nominale et l'étendue des relatives ;
- cue et span conservés dans `MannerRef` ;
- type descriptif ajouté : `COMPARATIVE_DEGREE / BETTER_UNSPECIFIED_STANDARD` ;
- aucune dimension d'évaluation, valeur numérique, comparaison de données, norme ou amélioration mesurée n'est établie par ce type ;
- documentation du carrier existant complétée dans `primitives.py`, sans champ d'autorité nouveau.

L'absence d'un comparant explicite ne choisit aucune métrique implicite. La fermeture du frame indique ici une analyse de la demande, pas une amélioration réelle constatée. Les tests comparent occurrences, résumé gouvernable et actes à la phrase sans mieux : aucune autorisation ou action n'est ajoutée.

Les consommateurs recherchés ne contiennent pas d'allowlist de kind à modifier ; les snapshots conservent le carrier structuré. Les projections d'autorité et de monde ne deviennent pas des preuves par l'ajout du modificateur.

## VERBAL_OBJECT_ATTACHMENT / SUBORDINATE_CLAUSE

Le chemin existant saute le modificateur pour trouver le NP : les réponses ou leurs demandes. Le modificateur reste lié au prédicat local COMPRENDRE, jamais à WANT. L'emploi nominal déterminé « le mieux » reste un objet nominal et ne crée aucun MannerRef.

La segmentation de que sous WANT et le lien WANTS n'ont pas été remplacés. Le sujet clients, l'enchâssement sous WANT et le statut REQUESTED / NOT_APPLICABLE du contenu désiré sont préservés. Aucun souhait n'est promu en observation.

## Comparaison et ambiguïté conservées

Le contraste demandé « les réponses mieux que les employés » révélait un second défaut existant : employés était analysé comme un participe EMPLOYER asserté. Pour les autres comparants sans verbe, la fusion automatique des clauses sans verbe pouvait aussi rattacher silencieusement le comparant au parent.

Deux gardes ciblées dans les mécanismes existants :

1. Une clause comparative sans verbe n'est plus fusionnée comme simple matière nominale du parent.
2. Sans draft fini ou chaîne à tête finie, le segment comparatif est conservé entièrement comme `comparative_nominal_or_ellipsis`, ouvert. Aucun prédicat EMPLOYER n'est fabriqué pour « les employés ».

Ce garde ne choisit pas entre lecture nominale et ellipse ; il ne construit pas une théorie de la comparaison. Le comparatif à clause finie « mieux que Paul comprend… » et le composé « mieux que Paul a compris… » gardent leur chemin distinct.

**Limite exposée par un test supplémentaire** : « mieux que les employés comprennent les réponses ». Le parser construit encore EMPLOYER participe puis un draft comprennent marqué impératif faute d'analyse nominale du sujet. La garde conserve donc le comparatif ouvert. Le test qui attend deux propositions COMPRENDRE reste FAIL ; son assertion n'a pas été assouplie. Une réparation générale noms/participes n'a pas été ajoutée au lot tour 2.

Sous négation, `negated_scope_open` reste présent : « ne comprennent pas mieux » ne devient ni une occurrence négative certaine ni une prohibition. Les inconnues et ambiguïtés réellement bloquantes restent ouvertes.

## GRAMMATICAL_REPRESENTATION_BEFORE / AFTER

Les représentations ci-dessous viennent de parse_utterance réellement exécuté, et non de structures attendues injectées. Les analyses lexicales et tokens complets sont dans GRAMMAR_BEFORE.json et GRAMMAR_AFTER.json. Les fonctions de diagnostic n'ont effectué aucun appel réseau.

### Contraste 1 — Les clients comprennent les réponses.

Avant :

```json
{
  "raw": "Les clients comprennent les réponses.",
  "units": [
    {
      "id": "u1",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        12,
        23
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "les réponses",
          "head": "réponses",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            24,
            36
          ]
        }
      ],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    }
  ],
  "relations": [],
  "manner_modifiers": [],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

Après :

```json
{
  "raw": "Les clients comprennent les réponses.",
  "units": [
    {
      "id": "u1",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        12,
        23
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "les réponses",
          "head": "réponses",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            24,
            36
          ]
        }
      ],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    }
  ],
  "relations": [],
  "manner_modifiers": [],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

### Contraste 2 — Les clients comprennent mieux les réponses.

Avant :

```json
{
  "raw": "Les clients comprennent mieux les réponses.",
  "units": [
    {
      "id": "u1",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        12,
        23
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "mieux",
          "head": "mieux",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            24,
            29
          ]
        }
      ],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    }
  ],
  "relations": [],
  "manner_modifiers": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:30-42:unattached_nominal_of=u1"
  ],
  "missing": [
    "unanalyzed_predicative_content:30-42:unattached_nominal_of=u1"
  ]
}
```

Après :

```json
{
  "raw": "Les clients comprennent mieux les réponses.",
  "units": [
    {
      "id": "u1",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        12,
        23
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "les réponses",
          "head": "réponses",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            30,
            42
          ]
        }
      ],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    }
  ],
  "relations": [],
  "manner_modifiers": [
    {
      "id": "m1",
      "unit": "u1",
      "kind": "COMPARATIVE_DEGREE",
      "value": "BETTER_UNSPECIFIED_STANDARD",
      "cue": "mieux",
      "span": [
        24,
        29
      ]
    }
  ],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

### Contraste 3 — Les clients comprennent rapidement les réponses.

Avant :

```json
{
  "raw": "Les clients comprennent rapidement les réponses.",
  "units": [
    {
      "id": "u1",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        12,
        23
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "les réponses",
          "head": "réponses",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            35,
            47
          ]
        }
      ],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    }
  ],
  "relations": [],
  "manner_modifiers": [
    {
      "id": "m1",
      "unit": "u1",
      "kind": "RATE",
      "value": "FAST",
      "cue": "rapidement",
      "span": [
        24,
        34
      ]
    }
  ],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

Après :

```json
{
  "raw": "Les clients comprennent rapidement les réponses.",
  "units": [
    {
      "id": "u1",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        12,
        23
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "les réponses",
          "head": "réponses",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            35,
            47
          ]
        }
      ],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    }
  ],
  "relations": [],
  "manner_modifiers": [
    {
      "id": "m1",
      "unit": "u1",
      "kind": "RATE",
      "value": "FAST",
      "cue": "rapidement",
      "span": [
        24,
        34
      ]
    }
  ],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

### Contraste 4 — Je veux que les clients comprennent les réponses.

Avant :

```json
{
  "raw": "Je veux que les clients comprennent les réponses.",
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
      "subject_ref": null,
      "objects": [],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    },
    {
      "id": "u2",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        24,
        35
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "les réponses",
          "head": "réponses",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            36,
            48
          ]
        }
      ],
      "embedded_under": "u1",
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE"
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
  "manner_modifiers": [],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

Après :

```json
{
  "raw": "Je veux que les clients comprennent les réponses.",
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
      "subject_ref": null,
      "objects": [],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    },
    {
      "id": "u2",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        24,
        35
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "les réponses",
          "head": "réponses",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            36,
            48
          ]
        }
      ],
      "embedded_under": "u1",
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE"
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
  "manner_modifiers": [],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

### Contraste 5 — Je veux surtout que les clients comprennent mieux les réponses.

Avant :

```json
{
  "raw": "Je veux surtout que les clients comprennent mieux les réponses.",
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
      "subject_ref": null,
      "objects": [],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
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
      "subject_ref": null,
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
      ],
      "embedded_under": "u1",
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE"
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
  "manner_modifiers": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:50-62:unattached_nominal_of=u2"
  ],
  "missing": [
    "unanalyzed_predicative_content:50-62:unattached_nominal_of=u2"
  ]
}
```

Après :

```json
{
  "raw": "Je veux surtout que les clients comprennent mieux les réponses.",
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
      "subject_ref": null,
      "objects": [],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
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
      "subject_ref": null,
      "objects": [
        {
          "text": "les réponses",
          "head": "réponses",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            50,
            62
          ]
        }
      ],
      "embedded_under": "u1",
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE"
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
  "manner_modifiers": [
    {
      "id": "m1",
      "unit": "u2",
      "kind": "COMPARATIVE_DEGREE",
      "value": "BETTER_UNSPECIFIED_STANDARD",
      "cue": "mieux",
      "span": [
        44,
        49
      ]
    }
  ],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

### Contraste 6 — Je veux que les clients comprennent mieux.

Avant :

```json
{
  "raw": "Je veux que les clients comprennent mieux.",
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
      "subject_ref": null,
      "objects": [],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    },
    {
      "id": "u2",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        24,
        35
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "mieux",
          "head": "mieux",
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
      "embedded_under": "u1",
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE"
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
  "manner_modifiers": [],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

Après :

```json
{
  "raw": "Je veux que les clients comprennent mieux.",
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
      "subject_ref": null,
      "objects": [],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    },
    {
      "id": "u2",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        24,
        35
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [],
      "embedded_under": "u1",
      "pragmatic": "REQUESTED",
      "epistemic": "NOT_APPLICABLE"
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
  "manner_modifiers": [
    {
      "id": "m1",
      "unit": "u2",
      "kind": "COMPARATIVE_DEGREE",
      "value": "BETTER_UNSPECIFIED_STANDARD",
      "cue": "mieux",
      "span": [
        36,
        41
      ]
    }
  ],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

### Contraste 7 — Les clients comprennent mieux leurs demandes.

Avant :

```json
{
  "raw": "Les clients comprennent mieux leurs demandes.",
  "units": [
    {
      "id": "u1",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        12,
        23
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "mieux",
          "head": "mieux",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            24,
            29
          ]
        }
      ],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    }
  ],
  "relations": [],
  "manner_modifiers": [],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:30-44:unattached_nominal_of=u1"
  ],
  "missing": [
    "unanalyzed_predicative_content:30-44:unattached_nominal_of=u1"
  ]
}
```

Après :

```json
{
  "raw": "Les clients comprennent mieux leurs demandes.",
  "units": [
    {
      "id": "u1",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        12,
        23
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "leurs demandes",
          "head": "demandes",
          "kind": "NP",
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            30,
            44
          ]
        }
      ],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    }
  ],
  "relations": [],
  "manner_modifiers": [
    {
      "id": "m1",
      "unit": "u1",
      "kind": "COMPARATIVE_DEGREE",
      "value": "BETTER_UNSPECIFIED_STANDARD",
      "cue": "mieux",
      "span": [
        24,
        29
      ]
    }
  ],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

### Contraste 8 — Les clients comprennent les réponses mieux que les employés.

Avant :

```json
{
  "raw": "Les clients comprennent les réponses mieux que les employés.",
  "units": [
    {
      "id": "u1",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        12,
        23
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "les réponses mieux",
          "head": "réponses mieux",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            24,
            42
          ]
        }
      ],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    },
    {
      "id": "u2",
      "predicate": "EMPLOYER",
      "surface": "employés",
      "span": [
        51,
        59
      ],
      "subject": null,
      "subject_ref": null,
      "objects": [
        {
          "text": "les",
          "head": "les",
          "kind": "PRONOUN",
          "reference": "RESOLVED_INTRA",
          "antecedent": "réponses mieux",
          "antecedent_unit": "u1",
          "span": [
            47,
            50
          ]
        }
      ],
      "embedded_under": "u1",
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    }
  ],
  "relations": [
    {
      "kind": "EMBEDS",
      "source": "u1",
      "target": "u2",
      "confidence": 1.0,
      "evidence": "comparative"
    },
    {
      "kind": "REFERS_TO",
      "source": "u2",
      "target": "u1",
      "confidence": 0.8,
      "evidence": "les->réponses mieux"
    }
  ],
  "manner_modifiers": [],
  "closure": true,
  "closure_blockers": [],
  "missing": []
}
```

Après :

```json
{
  "raw": "Les clients comprennent les réponses mieux que les employés.",
  "units": [
    {
      "id": "u1",
      "predicate": "COMPRENDRE",
      "surface": "comprennent",
      "span": [
        12,
        23
      ],
      "subject": "clients",
      "subject_ref": null,
      "objects": [
        {
          "text": "les réponses",
          "head": "réponses",
          "kind": "NP",
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null,
          "span": [
            24,
            36
          ]
        }
      ],
      "embedded_under": null,
      "pragmatic": "ASSERTED",
      "epistemic": "ASSERTED"
    }
  ],
  "relations": [],
  "manner_modifiers": [
    {
      "id": "m1",
      "unit": "u1",
      "kind": "COMPARATIVE_DEGREE",
      "value": "BETTER_UNSPECIFIED_STANDARD",
      "cue": "mieux",
      "span": [
        37,
        42
      ]
    }
  ],
  "closure": false,
  "closure_blockers": [
    "missing:unanalyzed_predicative_content:43-59:comparative_nominal_or_ellipsis"
  ],
  "missing": [
    "unanalyzed_predicative_content:43-59:comparative_nominal_or_ellipsis"
  ]
}
```

## Rejeu intégral des cinq tours

Le contexte est fourni au parcours existant, sans plan ni snapshot positif. Les modules de calibration, compositeur, True Voice, B11 et B6 sont inchangés dans ce lot.

| Tour | Après correction | Limite restante |
|---|---|---|
| T1 — améliore le service client | Objectif original conservé | Méthode et critère non imposés |
| T2 — je veux surtout que… | Objet et degré séparés, frame fermé, DECLARED_DESIRE disponible | Aucun résultat mesuré ni préférence certaine |
| T3 — faut pas que sa fasse robot | Raw conservé | Complément oral non analysé, aucune interprétation « ton » inventée |
| T4 — non, je parle pas du ton… | Rejet brut et traces conservés | TOPIC de SPEAK et attribution fonctionnelle non fermés ; pas de révision sémantique automatique |
| T5 — maintenant explique comment… | Demande originale conservée | Gouvernance du complément AIDER et lecture de maintenant encore ouvertes |

Les dépendances en attente à la fin passent de quatre à trois. Le souhait de T2 reste sourcé, de statut provisoire : il ne devient pas une connaissance ni un critère sélectionné.

État réellement produit après T2 :

```json
{
  "status": "SESSION_CALIBRATION_AVAILABLE",
  "multiturn_understanding": "CONSULTATIVE_DECLARATIONS_ONLY",
  "declarations": [
    {
      "id": "t2:u2",
      "kind": "DECLARED_DESIRE",
      "value": "comprennent mieux les réponses",
      "span": [
        32,
        62
      ],
      "source_turn": "t2",
      "source_ref": "fixture:t2",
      "raw_sha256": "049570f3423d148f9d6d1ea3c720bd62537b08502159864f6ce650bae03da292",
      "unit_ref": "u2",
      "perspective_id": null,
      "polarity": "positive",
      "status": "PROVISIONAL_SESSION_DECLARATION",
      "verified_fact": false,
      "semantic_resolution": false,
      "basis": "EXPLICIT_FIRST_PERSON_SENS_RELATION",
      "source_relation": {
        "id": "u2",
        "predicate": "COMPRENDRE",
        "lemma": "comprendre",
        "surface": "comprennent",
        "span": [
          32,
          43
        ],
        "clause": 1,
        "predicate_class": "other",
        "verb_form": "FINITE",
        "polarity": "positive",
        "negator": null,
        "negation_confirmed": false,
        "ne_omitted": false,
        "ne_expletive": false,
        "restriction": null,
        "modality": null,
        "politeness": false,
        "pragmatic": "REQUESTED",
        "tense_aspect": "PRESENT",
        "realized": null,
        "epistemic": "NOT_APPLICABLE",
        "subject": "clients",
        "subject_ref": null,
        "action_agent": "THIRD_PARTY",
        "request_target": "NONE",
        "role": "REQUEST",
        "objects": [
          {
            "text": "les réponses",
            "head": "réponses",
            "kind": "NP",
            "reference": "PRESUPPOSED",
            "antecedent": null,
            "antecedent_unit": null,
            "span": [
              50,
              62
            ]
          }
        ],
        "embedded_under": "u1",
        "confidence": 1.0,
        "provenance": "builtin_french_grammar_v0"
      }
    }
  ],
  "pending_dependencies": [],
  "selected_criterion": null,
  "operational_plan_status": "HOLD",
  "decision_authority": "KX108_ONLY",
  "memory_status": "MEMORY_WRITE_HOLD"
}
```

## MULTITURN_ACCEPTANCE

Le test `test_required_five_turn_acceptance` est strictement identique avant/après (corps source comparé et hash conservé dans ACCEPTANCE_PRESERVATION.json). Il reste FAIL. Aucun xfail, skip ou seuil modifié.

Un test de caractérisation du lot précédent exigeait explicitement que T2 contienne encore une erreur `missing`. Après la correction, la suite NON MODIFIÉE a donc donné 65 PASS / 2 FAIL : cette assertion obsolète et l'acceptation complète. Ce relevé est conservé dans after_session_unmodified_tests.log/XML.

Cette seule caractérisation a été remplacée par des assertions positives précises : absence de missing au T2, objet exact les réponses, degré séparé du bon type et lié à la bonne unité. Les attentes de T3/T4, l'absence de fausse correction et l'acceptation complète sont inchangées. La suite donne alors 66 PASS / 1 FAIL.

Le contrat de session demeure lui-même borné aux déclarations consultatives ; il ne fournit pas un état de compréhension complète DEMONSTRATED. Résoudre tous les parseurs ne suffirait donc pas, à lui seul, à prouver toute la calibration. Aucun changement de ce contrat n'a été fait dans ce lot grammatical.

L'isolation de la session B et le changement de perspective continuent de passer : aucune préférence ou déclaration d'A n'est héritée automatiquement. Le plan opérationnel reste HOLD dans les rejeux.

## Réponses V1/V2 réellement obtenues

### Dialogue brut demandé

V1 : `HOLD`, motifs `SESSION_CALIBRATION_PARTIAL`. **Aucune réponse produite.**

V2 : `HOLD`, motifs `SESSION_CALIBRATION_PARTIAL`. **Aucune réponse produite.**

### Contrôle consultatif avec préférence explicitement déclarée

Ces deux textes de contrôle ne constituent pas une réussite du dialogue brut. Les données de préférence sont des fixtures, pas une préférence attribuée à l’utilisateur réel.

#### V1

Une préférence déclarée dans cette session pourrait porter sur « la qualité des réponses ».

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Une vérification pourrait porter sur « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas perdre le contact humain ».

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

#### V2

Est-ce qu'une préférence déclarée dans cette session peut porter sur « la qualité des réponses » ?

Est-ce qu'une vérification peut porter sur « améliorer son service client » ?

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas perdre le contact humain » ?

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

## NEGATIVE_GATES

- Pas de règle service client, pas d'exception portant sur la phrase exacte.
- Les mêmes attachements sont testés sur script, mécanisme et demande explicative.
- L'usage nominal le mieux reste distinct.
- Les comparatifs incomplets ne créent aucun événement EMPLOYER ni objet mieux.
- La négation conserve sa portée ouverte ; les questions et requêtes gardent leur force.
- Aucune promotion factuelle, mémoire, métrique ou autorisation n'est créée par MannerRef.
- C273/C274/C275, B8 et KX108 n'ont pas été modifiés ; leurs tests concernés ont été exécutés.
- Aucun Qwen rédacteur, aucun modèle externe, aucun POST, aucune publication.

Un test nouvellement ajouté supposait initialement que chaque verbe devait remplir evidence_needs. Le contrat actuel ne définit pas ce champ comme preuve générale de vérité. Ce test a été corrigé pour vérifier le champ réel `is_world_fact_established=false` de la réalisation native, sans toucher aux assertions grammaticales ou à l'acceptation. La sortie terminal intermédiaire a exposé cette mauvaise hypothèse ; grammar_final.log contient le dernier résultat, avec le défaut comparatif réel restant.

## REGRESSION_RESULTS

Le contrefactuel a été exécuté avant modification sur le même HEAD et le même WIP. Les noms d'échecs sont comparés exactement, pas uniquement les totaux. Les suites se recouvrent ; leurs nombres ne s'additionnent pas comme tests uniques.

| Suite | PASS | FAIL | SKIP |
|---|---:|---:|---:|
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
| manner_controls | 56 | 18 | 0 |

Comparaison avant/après :

- Calibration session : 66/1 → 66/1, même échec d'acceptation (avec caractérisation T2 actualisée comme expliqué).
- Calibration précédente : 64/0 → 64/0.
- Élargie : 499/54 → 499/54, aucun nouvel identifiant d'échec.
- SENS/B6 : 186/22 → 186/22, mêmes identifiants.
- Grammaire : 80/20 → 80/20, mêmes identifiants.
- Contrôles manière/relatives/gouvernance supplémentaires : 56/18 → 56/18, mêmes identifiants ; ces 18 FAIL ont été mesurés avant le patch, pas attribués à celui-ci.

Nouvelle suite dédiée : 27 tests de noyau tous PASS ; six tests supplémentaires dont un FAIL de comparateur fini, soit 32 PASS / 1 FAIL. Ce FAIL nouveau est une limite exposée, pas dissimulée dans les FAIL historiques.

La phase RED initiale donnait 7 PASS / 20 FAIL pour les 27 tests. Aucun test négatif n'a été supprimé pour rendre le cœur positif. Les essais intermédiaires ont aussi reproduit une mauvaise hypothèse de champ `_Draft.compound` : cette erreur de raccord a été corrigée en inspectant les vrais champs head_index/lex_index et la tête finie de chaîne. Aucun AttributeError ne reste dans les tests finaux.

### Audit indépendant

L'auditeur indépendant a exécuté son propre exemplaire du runner : grammaire 32 PASS / 1 FAIL / 0 ERROR ; session 66 PASS / 1 FAIL / 0 ERROR. Les quatre sources/tests ont les mêmes empreintes avant/après son exécution. Le corps de l'acceptation complète a aussi été comparé directement à la sauvegarde, pas seulement au fichier de déclaration de hash.

Revue : degré descriptif borné, source et spans conservés, comparaison nominale fail-closed, aucun changement d'autorité relevé. Le résultat ne certifie pas la comparaison générale ni la compréhension des cinq tours.

Preuves dans independent_review/ : logs, XML, gardes, run_status.json et empreintes avant/après.

### Conditions d'exécution

Python existant, pytest hors réseau, bytecode/cache désactivés ; corpus SQLite readonly ; lectures privées, réseau, subprocess et écritures sources bloqués par le harness. Les nouveaux tests et les deux exécutions indépendantes n'ont aucune tentative réseau, subprocess, écriture source ou lecture privée. Les suites historiques peuvent tenter des accès, bloqués avant ouverture/connexion ; leurs compteurs réels sont détaillés ci-dessous.

| Suite | Tentatives réseau bloquées | Tentatives de lecture privée bloquées |
|---|---:|---:|
| b11 | 2 | 4 |
| dependencies | 4 | 8 |
| all_final | 37 | 76 |

Aucune de ces tentatives bloquées ne constitue une requête Brody réalisée ou une lecture de contenu privé. Les compteurs complets et sites d'appel sont dans les *_guard.json. Les connexions SQLite observées sont readonly, pas des accès à un writer de Native Memory.

## WIP_PRESERVED / STUDIO_UNCHANGED

Relevé avant patch et contrôle final par SHA-256. Dans les sources existantes, seuls french_grammar.py et primitives.py changent. Les modules Brody, la calibration, True Voice, le routeur, B6/B7/B8/B11, les corpus, les arbres et Reverse OS sont inchangés. Les remplacements ont vérifié les cibles et préservé les autres octets des fichiers ; aucun remplacement global de worktree.

Le test de session n'a qu'une caractérisation actualisée, comme détaillé. Les autres tests historiques sont conservés. Aucune référence Git ni aucun commit ne change.

Studio : **3 803 empreintes inchangées**. Copie servie : **1 537/1 537 conformes** ; manifeste `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`. Aucun transfert, redémarrage ou test HTTP. L'état de santé des serveurs n'est pas attesté par cette passe hors réseau.

### Fichiers du lot

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\french_grammar.py` — SHA-256 `87f09066a6d79ea96fb93df2cc878f24dbb818966509f403b7319495e9ae6af5`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\primitives.py` — SHA-256 `4033d5c62313174c9a2b48e2e59637e19f13474821451bba38fcdb92bd3aa510`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_brody_session_calibration.py` — SHA-256 `a6792d33ae8be9cbf31bf17a299bfb4e3edc4e3fc444e3510370c4b2003141b3`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_session_grammar_degree_object.py` — SHA-256 `b440d062031f9e1aa6b7c458439c62a252c53e57314b1db4ffbf0404ab14f5fe`.

- `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\docs\BRODY_SESSION_GRAMMAR_REPAIR_20261029.md` — présent rapport.

Artefacts : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\session_grammar_repair_20261029`. Le fichier FINAL_VERIFICATION.json lie les contrôles Git, empreintes, échecs et gardes ; les diff *.py.diff explicitent la portée exacte.

## Verdicts et limites restantes

| Champ | État |
|---|---|
| ROOT_CAUSE | Mieux pris comme NP par _np_from avant les réponses |
| ADVERBIAL_ATTACHMENT | Degré relatif porté, axe et standard non précisés |
| VERBAL_OBJECT_ATTACHMENT | Les réponses / leurs demandes correctement attachés dans les contrastes |
| SUBORDINATE_CLAUSE | WANT→COMPRENDRE, sujet clients et statut du souhait conservés |
| MULTITURN_ACCEPTANCE | HOLD ; test complet inchangé et FAIL |
| NEGATIVE_GATES | Portées négatives, provenance et frontières conservées ; comparatif supplémentaire non résolu |
| REGRESSION_RESULTS | Aucun nouvel échec dans les suites de référence ; 1 FAIL dans nouvelle suite étendue |
| WIP_PRESERVED | YES, sauf changements ciblés explicités |
| STUDIO_UNCHANGED | YES |
| REMAINING_LIMITS | Tours 3/4/5, anaphore/révision sémantique et comparaison nominale/verbale plus générale |

FAIT : correction du premier attachement fautif, degré porté sans métrique, garde comparative sans fausse assertion, tests et rejeu complet.

PROUVÉ : T2 atteint une représentation SENS fermée et une déclaration de but provisoire, sans résultat inventé ; isolation des sessions toujours testée ; références historiques et déploiement préservés.

INCERTAIN / NON DÉMONTRÉ : compréhension des formulations orales restantes, correction explicite du T4 brut et réponse autonome du T5, causalité ou amélioration réelle d'un service client.

RESTANT : premier blocage du dialogue désormais au T3, `unanalyzed_predicative_content:9-27:unattached_relative_of=u1`. Prochaine action unique proposée, non exécutée : examiner ce complément oral de NEED dans la grammaire existante, sans convertir sa→ça ni robot→ton par supposition.

`KX108_ONLY — MEMORY_WRITE_HOLD — TARGET_T2_REPAIRED — MULTITURN_HOLD — NON_FREEZE`

STOP après ce rapport. Aucun transfert Studio, POST, redémarrage, commit, push, merge, reset ou publication.
