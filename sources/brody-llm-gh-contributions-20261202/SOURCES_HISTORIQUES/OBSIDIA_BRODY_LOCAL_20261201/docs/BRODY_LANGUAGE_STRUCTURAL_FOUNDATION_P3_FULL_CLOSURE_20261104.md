# Brody — P3 Communication / énonciation — Full closure review — 2026-11-04

**APPLY ciblé — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE.**

## 1. Résumé et statut

**P0_PRESERVED — P1_CLOSED_WITH_EVIDENCE (préservée) — P2_CLOSED_WITH_EVIDENCE (préservée) — P3_PARTIAL.**

P3 a été complété dans son module existant : interprétations déictiques source-bornes, personne citée, temps relatif rattaché au bon niveau, déclarations de rôles par niveau, conservation des sources concurrentes, liens P2/P3 et corrections de rôles versionnées. Les suites historiques comparables ne changent aucun verdict.

La clôture complète est refusée : une correction de destinataire **exprimée en langage naturel** n’est toujours pas admise depuis les structures natives. Les corrections structurées dans les métadonnées fonctionnent ; elles ne prouvent pas la compréhension du contraste textuel. Deux acceptations strictes restent FAIL, conservées séparément. Le blocage observé est dans les PP contrastives P1 ; aucune grammaire parallèle ni correction P1 hors périmètre n’a été introduite.

Une référence UNKNOWN légitime, notamment « Marie dit… » quand son sujet reste ambigu en P1, ne constitue pas à elle seule un échec de la capacité P3. Le motif fonctionnel de PARTIAL est le critère 7 non entièrement satisfait, confirmé par le critère 10 de vérification indépendante. Aucun GREEN global, aucun P4–P7.

## 2. État initial réel

- Producteur : `C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0` ; branche `feat/jarvis-advanced-obsidia-integration-v0`.
- HEAD avant/après : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`. Le code effectif comprend le WIP préexistant, décrit par les empreintes, pas par HEAD seul.
- Références lues : rapports P1/P2 de clôture, réparation nominale et rapport P3 antérieur. Leurs empreintes sont revérifiées dans `FINAL_VERIFICATION.json` ; ils ne sont pas réécrits.
- État initial P3 : source `04e4ebf0bd9398653f722329ce48babdd7f548ec08c7b9588c94a4b8f8075412` ; sélection legacy d’un pronom cité absente malgré un rôle décrit disponible ; pas de déictique temporel P3 ; pas de lien explicite entre identifiants de mentions P2/P3 ; corrections de destinataire absentes.
- Références comparables : 246 PASS P1/P2/P3 + 26 PASS nominaux, 250/20 grammaire, 203/5 SENS/B6/B7, 502/51 régression étendue.

## 3. Composants réutilisés et fichiers

P1 fournit tokens, spans originaux, groupes NP/PP/PRONOUN, fonctions, prédicats, coordinations et emboîtements. P2 fournit tours, ordre, relations, mentions, interprétations et versions. P3 consomme ces représentations ; les guillemets ne servent qu’à délimiter des niveaux dans le texte original. Aucun nouveau tokenizer, parseur grammatical, résolveur sémantique, moteur calendaire, mémoire ou autorité.

| Fichier producteur | Intervention |
|---|---|
| `app/semantic/lattice/communication.py` | Seule source existante modifiée ; extension du projecteur P3 et de son organisateur de dialogue |
| `tests/test_p3_full_communication.py` | Nouveau fichier, 24 contrôles ; aucun test historique modifié |
| `docs/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P3_FULL_CLOSURE_20261104.md` | Présent rapport |

Les deux acceptations RED supplémentaires sont conservées uniquement dans les artefacts externes : `test_p3_natural_recipient_acceptance.py`, `acceptance.xml` et `acceptance.log`. Elles n’ont pas été ajoutées à la suite historique ni présentées comme une régression introduite.

## 4. Cause → modification → preuve → limite

| Cause observée | Modification P3 | Preuve exécutée | Limite conservée |
|---|---|---|---|
| Référence citée seulement candidate malgré un locuteur natif unique | Champ additif `reference_binding` avec référents typés, scope déictique et chaîne P1/citation/source | Trois variantes Paul/Nadia/Marie-explique ; citation imbriquée ; preuve de groupe et span | `selected_ref` legacy conservé ; interprétation de source, ni vérité ni résolution C273 |
| Risque de déduire le participant réel depuis le sujet décrit | Rôles séparés, actual/act/quote/thought ; aucune copie automatique vers emitter/sender/receiver | Tests historiques de rôles distincts, contexte indirect, citations et coordination | Identités contextuelles déclarées, non authentifiées |
| Personne citée non distinguée de la personne mentionnée | Rôle `quoted` additif, provenant des liens de citation et des locuteurs de leur niveau | Julien demeure mentionné, Paul ou Nadia cités ; test de sources mixtes | Une mention de personne n’établit pas son identité réelle |
| Boucle de destinataires appliquée aussi aux pensées | Attribution des destinataires limitée aux actes de parole/narration | « Paul pense à Marie » garde Paul comme holder et aucun destinataire Marie | Une pensée n’est pas une parole ; pas de fait psychologique établi |
| Citation sans deux-points ou avec construction interrompue | Liaison autorisée pour le prédicat natif adjacent, sans unité interposée ; citation incomplète non résolue | Sans deux-points positif ; acte interposé et citation incomplète négatifs | Aucune attribution par simple proximité ni fallback vers actual |
| « hier » sans ancre P3 | `temporal_references` liées au token P1 et au scope ; `level_times` déclarés | Heure actual non transmise à la citation ; ancre rapportée et temps contradictoires testés | Pas de lecture de l’horloge ni calcul de date ; ancre inconnue reste UNKNOWN |
| Contexte disponible pour un niveau cité non transportable | `level_roles` bornés, source et empreinte exacte de l’expression obligatoires | Revue indépendante 7/0 ; mauvais hash/scope/tailles rejetés ; test source appliquée | Déclaration contextuelle, pas réparation native ; sources concurrentes conservées |
| Provenance des métadonnées mélangée aux mentions ou perdue lors d’un conflit | `source_claims` conserve chaque origine ; pas de choix du dernier auteur | Conflit d’émetteur, rôles contextuels concurrents, quoted/mentioned de sources différentes | L’identité déclarée n’est pas automatiquement assimilée à une mention de même nom |
| Corrections P2 copiées sans lien exploitable vers P3 | Liens par tour, span, texte, source et empreinte du texte original | Clarification responsable/directeur ; mauvaises source/empreinte rejetées | Aucune nouvelle décision d’antécédent ; overlays P2 inchangés |
| Changements de rôles et corrections non historisés dans P3 | Versions immuables, corrections structurées en overlay, conflits conservés ; relation question/réponse candidate depuis P1 et ordre | Changement, retour de participant, préfixes stables, correction et conflit ou scope étranger | Correction textuelle libre non démontrée ; relation question/réponse ne prouve pas sa pertinence |

## 5. Contrat d’interprétation et de contexte

`reference_binding.status=SOURCE_BOUND_REFERENCE` désigne un lien justifié vers une mention de source ou une identité déclarée. Les référents sont typés `SOURCE_MENTION` ou `DECLARED_IDENTITY`. Le champ contient scope, scope déictique, empreinte et chaîne de provenance. `semantic_resolution=false`, `verified_fact=false`, `identity_authenticated=false` restent imposés. Les champs legacy ne sont pas réécrits : une ancienne référence peut rester non sélectionnée alors que l’overlay source-borne est exploitable, conformément à la séparation déjà utilisée par P2.

`level_roles` cible uniquement des niveaux existants non actual ; chaque déclaration contient `source_ref`, `raw_sha256` et les listes de rôles. L’empreinte est celle du `digest()` canonique de l’expression exacte, pas une preuve documentaire. Un sujet natif inconnu peut recevoir une déclaration contextuelle sans effacer `NATIVE_SUBJECT_UNESTABLISHED`. Si rôle natif et contexte concurrencent, les revendications restent distinctes, sans sélection automatique.

`level_times` ne remplit jamais une citation depuis le temps actual. Un temps explicitement déclaré de l’acte rapporté peut servir d’ancre de la citation ; des claims incompatibles restent visibles et l’ancre redevient inconnue. `calendar_date` reste nul : ce port n’est pas un moteur de calcul de dates.

`role_correction` est un contrat de métadonnées : cible passée de même session/scope, rôle, identifiants et source. L’overlay conserve le claim original et les corrections ; les versions précédentes ne changent pas. Deux corrections concurrentes ne provoquent aucun « dernier gagne ». Ce contrat ne remplace pas l’extraction d’une correction depuis la phrase.

## 6. Représentations réellement retournées

Les extraits ci-dessous viennent de `FINAL_EXAMPLES.json`, calculé depuis le producteur modifié. Les identités, dates et sources `synthetic:*` sont des données de test explicitement fournies, pas un historique réel. Aucun brouillon éditorial ou texte Qwen n’a été généré.

### SOURCE_BOUND

```json
{
  "case": "SOURCE_BOUND",
  "raw": "Paul dit à Nadia : « Julien m’a appelé hier. »",
  "roles_by_level": [
    {
      "id": "actual",
      "kind": "ACTUAL_MESSAGE",
      "parent_ref": null,
      "speaker": {
        "refs": [
          "operator"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:actual"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [
          "mention:0:4"
        ],
        "status": "SOURCE_MENTIONS",
        "source": "P3_QUOTED_CONTENT_OF"
      }
    },
    {
      "id": "quote:19",
      "kind": "QUOTED_CONTENT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [
          "mention:0:4"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g5"
      },
      "addressee": {
        "refs": [
          "mention:11:16"
        ],
        "status": "GRAMMATICAL_CANDIDATES",
        "source": "P1_SPEECH_DATIVE_CONSTRUCTION"
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    },
    {
      "id": "act:u1",
      "kind": "DESCRIBED_SPEECH_ACT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [
          "mention:0:4"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g5"
      },
      "addressee": {
        "refs": [
          "mention:11:16"
        ],
        "status": "GRAMMATICAL_CANDIDATES",
        "source": "P1_SPEECH_DATIVE_CONSTRUCTION"
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    }
  ],
  "references": [
    {
      "mention_ref": "mention:28:30",
      "legacy_selected_ref": null,
      "reference_binding": {
        "schema": "BRODY_SOURCE_BOUND_REFERENCE_V0",
        "status": "SOURCE_BOUND_REFERENCE",
        "referents": [
          {
            "kind": "SOURCE_MENTION",
            "mention_ref": "mention:0:4"
          }
        ],
        "provenance": {
          "raw_sha256": "71332f2cce78428d463ab2e80136e084fed6d075ad80a9c2ed762e5a7f3f302d",
          "source_chain": [
            {
              "kind": "SITUATED_ROLE",
              "scope_ref": "quote:19",
              "role": "speaker",
              "source": "g5",
              "status": "DESCRIBED_ROLE"
            },
            {
              "kind": "P1_MENTION",
              "mention_ref": "mention:0:4",
              "group_ref": "g5",
              "span": [
                0,
                4
              ]
            }
          ]
        },
        "interpretation_level": "SOURCE_REFERENCE_ONLY",
        "semantic_resolution": false,
        "verified_fact": false,
        "identity_authenticated": false,
        "original_reference_unchanged": true,
        "scope_ref": "quote:19",
        "deictic_scope_ref": "quote:19"
      }
    }
  ],
  "temporal_references": [
    {
      "token_ref": "t10",
      "expression": "hier",
      "span": [
        39,
        43
      ],
      "offset_days": -1,
      "anchor_scope_ref": "quote:19",
      "anchor_time": null,
      "source_ref": null,
      "status": "ANCHOR_UNKNOWN",
      "calendar_date": null,
      "verified_fact": false,
      "semantic_resolution": false
    }
  ],
  "uncertainties": []
}
```

### NESTED

```json
{
  "case": "NESTED",
  "raw": "Paul dit : « Nadia dit : “Julien m’a appelé.” »",
  "roles_by_level": [
    {
      "id": "actual",
      "kind": "ACTUAL_MESSAGE",
      "parent_ref": null,
      "speaker": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [
          "mention:0:4"
        ],
        "status": "SOURCE_MENTIONS",
        "source": "P3_QUOTED_CONTENT_OF"
      }
    },
    {
      "id": "quote:25",
      "kind": "QUOTED_CONTENT",
      "parent_ref": "quote:11",
      "speaker": {
        "refs": [
          "mention:13:18"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g8"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    },
    {
      "id": "quote:11",
      "kind": "QUOTED_CONTENT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [
          "mention:0:4"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g6"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [
          "mention:13:18"
        ],
        "status": "SOURCE_MENTIONS",
        "source": "P3_QUOTED_CONTENT_OF"
      }
    },
    {
      "id": "act:u1",
      "kind": "DESCRIBED_SPEECH_ACT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [
          "mention:0:4"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g6"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    },
    {
      "id": "act:u2",
      "kind": "DESCRIBED_SPEECH_ACT",
      "parent_ref": "quote:11",
      "speaker": {
        "refs": [
          "mention:13:18"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g8"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    }
  ],
  "references": [
    {
      "mention_ref": "mention:33:35",
      "legacy_selected_ref": null,
      "reference_binding": {
        "schema": "BRODY_SOURCE_BOUND_REFERENCE_V0",
        "status": "SOURCE_BOUND_REFERENCE",
        "referents": [
          {
            "kind": "SOURCE_MENTION",
            "mention_ref": "mention:13:18"
          }
        ],
        "provenance": {
          "raw_sha256": "1dcefe3b6ca0c2deb46d9aad61aa817e6eef7d988a0e3337568c31c6107cb687",
          "source_chain": [
            {
              "kind": "SITUATED_ROLE",
              "scope_ref": "quote:25",
              "role": "speaker",
              "source": "g8",
              "status": "DESCRIBED_ROLE"
            },
            {
              "kind": "P1_MENTION",
              "mention_ref": "mention:13:18",
              "group_ref": "g8",
              "span": [
                13,
                18
              ]
            }
          ]
        },
        "interpretation_level": "SOURCE_REFERENCE_ONLY",
        "semantic_resolution": false,
        "verified_fact": false,
        "identity_authenticated": false,
        "original_reference_unchanged": true,
        "scope_ref": "quote:25",
        "deictic_scope_ref": "quote:25"
      }
    }
  ],
  "temporal_references": [],
  "uncertainties": []
}
```

### COORDINATED

```json
{
  "case": "COORDINATED",
  "raw": "Paul et Nadia disent : « Je parle. »",
  "roles_by_level": [
    {
      "id": "actual",
      "kind": "ACTUAL_MESSAGE",
      "parent_ref": null,
      "speaker": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [
          "mention:0:13"
        ],
        "status": "SOURCE_MENTIONS",
        "source": "P3_QUOTED_CONTENT_OF"
      }
    },
    {
      "id": "quote:23",
      "kind": "QUOTED_CONTENT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [
          "mention:0:13"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g6"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    },
    {
      "id": "act:u1",
      "kind": "DESCRIBED_SPEECH_ACT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [
          "mention:0:13"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g6"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    },
    {
      "id": "act:u2",
      "kind": "DESCRIBED_SPEECH_ACT",
      "parent_ref": "quote:23",
      "speaker": {
        "refs": [
          "mention:25:27"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g10"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    }
  ],
  "references": [
    {
      "mention_ref": "mention:25:27",
      "legacy_selected_ref": null,
      "reference_binding": {
        "schema": "BRODY_SOURCE_BOUND_REFERENCE_V0",
        "status": "AMBIGUOUS",
        "referents": [],
        "provenance": {
          "raw_sha256": "6a9676af5eae0a0b5e5aced92e8f237b220b795d24f625836a7e0b3823714c96",
          "source_chain": [
            {
              "kind": "SITUATED_ROLE",
              "scope_ref": "quote:23",
              "role": "speaker",
              "source": "g6",
              "status": "DESCRIBED_ROLE"
            }
          ]
        },
        "interpretation_level": "SOURCE_REFERENCE_ONLY",
        "semantic_resolution": false,
        "verified_fact": false,
        "identity_authenticated": false,
        "original_reference_unchanged": true,
        "scope_ref": "quote:23",
        "deictic_scope_ref": "quote:23"
      }
    }
  ],
  "temporal_references": [],
  "uncertainties": []
}
```

### ANCHORED

```json
{
  "case": "ANCHORED",
  "raw": "Paul dit : « Julien a appelé hier. »",
  "roles_by_level": [
    {
      "id": "actual",
      "kind": "ACTUAL_MESSAGE",
      "parent_ref": null,
      "speaker": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [
          "mention:0:4"
        ],
        "status": "SOURCE_MENTIONS",
        "source": "P3_QUOTED_CONTENT_OF"
      }
    },
    {
      "id": "quote:11",
      "kind": "QUOTED_CONTENT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [
          "mention:0:4"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g5"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    },
    {
      "id": "act:u1",
      "kind": "DESCRIBED_SPEECH_ACT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [
          "mention:0:4"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g5"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    }
  ],
  "references": [],
  "temporal_references": [
    {
      "token_ref": "t7",
      "expression": "hier",
      "span": [
        29,
        33
      ],
      "offset_days": -1,
      "anchor_scope_ref": "quote:11",
      "anchor_time": "2026-11-02T08:00:00+01:00",
      "source_ref": "synthetic:report-time",
      "status": "CONTEXT_ANCHORED",
      "calendar_date": null,
      "verified_fact": false,
      "semantic_resolution": false
    }
  ],
  "uncertainties": []
}
```

### EXACT_UNKNOWN

```json
{
  "case": "EXACT_UNKNOWN",
  "raw": "Marie dit à Paul : “Julien m’a appelé hier.”",
  "roles_by_level": [
    {
      "id": "actual",
      "kind": "ACTUAL_MESSAGE",
      "parent_ref": null,
      "speaker": {
        "refs": [
          "operator"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:actual"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    },
    {
      "id": "quote:19",
      "kind": "QUOTED_CONTENT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "addressee": {
        "refs": [
          "mention:12:16"
        ],
        "status": "GRAMMATICAL_CANDIDATES",
        "source": "P1_SPEECH_DATIVE_CONSTRUCTION"
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    },
    {
      "id": "act:u2",
      "kind": "DESCRIBED_SPEECH_ACT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "addressee": {
        "refs": [
          "mention:12:16"
        ],
        "status": "GRAMMATICAL_CANDIDATES",
        "source": "P1_SPEECH_DATIVE_CONSTRUCTION"
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    }
  ],
  "references": [
    {
      "mention_ref": "mention:27:29",
      "legacy_selected_ref": null,
      "reference_binding": {
        "schema": "BRODY_SOURCE_BOUND_REFERENCE_V0",
        "status": "UNRESOLVED",
        "referents": [],
        "provenance": {
          "raw_sha256": "a9924fd2405c6d2f51143a25f5137f43c955e3e694fd8425df1d9b6b7895e59e",
          "source_chain": [
            {
              "kind": "SITUATED_ROLE",
              "scope_ref": "quote:19",
              "role": "speaker",
              "source": null,
              "status": "UNKNOWN"
            }
          ]
        },
        "interpretation_level": "SOURCE_REFERENCE_ONLY",
        "semantic_resolution": false,
        "verified_fact": false,
        "identity_authenticated": false,
        "original_reference_unchanged": true,
        "scope_ref": "quote:19",
        "deictic_scope_ref": "quote:19"
      }
    }
  ],
  "temporal_references": [
    {
      "token_ref": "t10",
      "expression": "hier",
      "span": [
        38,
        42
      ],
      "offset_days": -1,
      "anchor_scope_ref": "quote:19",
      "anchor_time": null,
      "source_ref": null,
      "status": "ANCHOR_UNKNOWN",
      "calendar_date": null,
      "verified_fact": false,
      "semantic_resolution": false
    }
  ],
  "uncertainties": [
    {
      "kind": "NATIVE_SUBJECT_UNESTABLISHED",
      "scope_ref": "act:u2",
      "predicate_ref": "u2"
    }
  ]
}
```

### SCOPED_DECLARATION

```json
{
  "case": "SCOPED_DECLARATION",
  "raw": "Marie dit à Paul : “Julien m’a appelé hier.”",
  "roles_by_level": [
    {
      "id": "actual",
      "kind": "ACTUAL_MESSAGE",
      "parent_ref": null,
      "speaker": {
        "refs": [
          "operator"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:actual"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "quoted": {
        "refs": [
          "declared-Marie"
        ],
        "status": "SOURCE_MENTIONS",
        "source": "P3_QUOTED_CONTENT_OF"
      }
    },
    {
      "id": "quote:19",
      "kind": "QUOTED_CONTENT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [
          "declared-Marie"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:reported-identity"
      },
      "addressee": {
        "refs": [
          "mention:12:16"
        ],
        "status": "GRAMMATICAL_CANDIDATES",
        "source": "P1_SPEECH_DATIVE_CONSTRUCTION"
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    },
    {
      "id": "act:u2",
      "kind": "DESCRIBED_SPEECH_ACT",
      "parent_ref": "actual",
      "speaker": {
        "refs": [
          "declared-Marie"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:reported-identity"
      },
      "addressee": {
        "refs": [
          "mention:12:16"
        ],
        "status": "GRAMMATICAL_CANDIDATES",
        "source": "P1_SPEECH_DATIVE_CONSTRUCTION"
      },
      "quoted": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    }
  ],
  "references": [
    {
      "mention_ref": "mention:27:29",
      "legacy_selected_ref": null,
      "reference_binding": {
        "schema": "BRODY_SOURCE_BOUND_REFERENCE_V0",
        "status": "SOURCE_BOUND_REFERENCE",
        "referents": [
          {
            "kind": "DECLARED_IDENTITY",
            "identity_ref": "declared-Marie"
          }
        ],
        "provenance": {
          "raw_sha256": "a9924fd2405c6d2f51143a25f5137f43c955e3e694fd8425df1d9b6b7895e59e",
          "source_chain": [
            {
              "kind": "SITUATED_ROLE",
              "scope_ref": "quote:19",
              "role": "speaker",
              "source": "synthetic:reported-identity",
              "status": "CONTEXT_DECLARED"
            }
          ]
        },
        "interpretation_level": "SOURCE_REFERENCE_ONLY",
        "semantic_resolution": false,
        "verified_fact": false,
        "identity_authenticated": false,
        "original_reference_unchanged": true,
        "scope_ref": "quote:19",
        "deictic_scope_ref": "quote:19"
      }
    }
  ],
  "temporal_references": [
    {
      "token_ref": "t10",
      "expression": "hier",
      "span": [
        38,
        42
      ],
      "offset_days": -1,
      "anchor_scope_ref": "quote:19",
      "anchor_time": null,
      "source_ref": null,
      "status": "ANCHOR_UNKNOWN",
      "calendar_date": null,
      "verified_fact": false,
      "semantic_resolution": false
    }
  ],
  "uncertainties": [
    {
      "kind": "NATIVE_SUBJECT_UNESTABLISHED",
      "scope_ref": "act:u2",
      "predicate_ref": "u2"
    }
  ]
}
```

### Correction structurée et retour de participant

```json
{
  "relations": [
    {
      "kind": "QUESTION_RESPONSE_CANDIDATE",
      "source": "t1",
      "target": "t2",
      "evidence": "P1_SURFACE_ACT_AND_SUPPLIED_TURN_ORDER",
      "verified_fact": false
    },
    {
      "kind": "EMITTER_CHANGE",
      "source": "t1",
      "target": "t2",
      "evidence": "SUPPLIED_CONTEXTS_NOT_AUTHENTICATED"
    },
    {
      "kind": "ADDRESSEE_CHANGE",
      "source": "t1",
      "target": "t2",
      "evidence": "SUPPLIED_CONTEXTS_NOT_AUTHENTICATED"
    },
    {
      "kind": "EMITTER_CHANGE",
      "source": "t2",
      "target": "t3",
      "evidence": "SUPPLIED_CONTEXTS_NOT_AUTHENTICATED"
    }
  ],
  "role_interpretations": [
    {
      "target_turn": "t1",
      "role": "addressee",
      "original_claim": {
        "refs": [
          "Paul"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:initial"
      },
      "corrections": [
        {
          "source_turn": "t3",
          "source_ref": "synthetic:correction",
          "raw_sha256": "d88e04df6ad4c2d2e1684ed5c171f56caa5e6accb43b70c7d57f1decd8eb9a71",
          "referent_ids": [
            "Nadia"
          ]
        }
      ],
      "referent_ids": [
        "Nadia"
      ],
      "status": "DECLARED_ROLE_CORRECTION",
      "verified_fact": false,
      "semantic_resolution": false,
      "identity_status": "CALLER_DECLARED_NOT_AUTHENTICATED",
      "original_role_unchanged": true
    }
  ],
  "role_history": [
    {
      "turn_ref": "t1",
      "original_addressee": {
        "refs": [
          "Paul"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:initial"
      }
    },
    {
      "turn_ref": "t2",
      "original_addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    },
    {
      "turn_ref": "t3",
      "original_addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    }
  ],
  "versions": [
    {
      "turn_ref": "t1",
      "role_interpretations": []
    },
    {
      "turn_ref": "t2",
      "role_interpretations": []
    },
    {
      "turn_ref": "t3",
      "role_interpretations": [
        {
          "target_turn": "t1",
          "role": "addressee",
          "original_claim": {
            "refs": [
              "Paul"
            ],
            "status": "CONTEXT_DECLARED",
            "source": "synthetic:initial"
          },
          "corrections": [
            {
              "source_turn": "t3",
              "source_ref": "synthetic:correction",
              "raw_sha256": "d88e04df6ad4c2d2e1684ed5c171f56caa5e6accb43b70c7d57f1decd8eb9a71",
              "referent_ids": [
                "Nadia"
              ]
            }
          ],
          "referent_ids": [
            "Nadia"
          ],
          "status": "DECLARED_ROLE_CORRECTION",
          "verified_fact": false,
          "semantic_resolution": false,
          "identity_status": "CALLER_DECLARED_NOT_AUTHENTICATED",
          "original_role_unchanged": true
        }
      ]
    }
  ]
}
```

## 7. Critères de fermeture

| Critère demandé | État étayé | Preuve / réserve |
|---|---|---|
| 1. Rôles distincts | Démontré dans le contrat couvert | Dix rôles, claims contextuels/textuels distincts |
| 2. Sujet différent de l’émetteur | Démontré | Sujet cité source-borne, actual non déduit |
| 3. Niveaux de parole | Démontré sur les constructions exercées | Direct/indirect, citations imbriquées, pensée et narration |
| 4. Citations avec locuteur/destinataire | Démontré sous conditions de source | Locuteur établi ou déclaration sourcée ; destinataire grammatical seulement candidat reste ambigu |
| 5. Pronoms selon leur niveau | Démontré sous conditions de source | Source locale, pas de fallback actual ; pluriel/coordination/tiers inconnus non forcés |
| 6. Changements de locuteur | Démontré contextualisé | Changements et retour, sources de chaque tour conservées |
| 7. Corrections conversationnelles | PARTIEL | Overlays P2 et déclarations structurées fonctionnent ; correction naturelle de destinataire échoue |
| 8. Ambiguïtés légitimes | Démontré sur les négatifs exécutés | Sources concurrentes, pronoms, destinataires candidats, temps et noms ambigus restent ouverts |
| 9. P1/P2 utilisables | Démontré sur suites comparables | 272 PASS locaux dont 158 P1, 52 P2, 36 P3 historiques et 26 nominaux |
| 10. Vérification indépendante complète | PARTIEL | Revues et sondes indépendantes soutiennent les mécanismes ; critère 7 demeure non satisfait |

Cette matrice est cohérente avec `P3_FINAL_CONTRACT_REVIEW.md`, complétée par la sonde causale suivante. Un UNKNOWN correct dans un énoncé n’invalide pas à lui seul une fondation ; une capacité explicitement demandée mais absente en interdit la clôture.

## 8. Blocage naturel démontré et arrêt de périmètre

« Je parle à Nadia, pas à Paul. » retourne nativement SPEAK, sujet je, polarité positive, mais aucun PP/NP Nadia/Paul. Le missing est `unanalyzed_predicative_content:9-28:unattached_prepositional_of=u1`. « Je m’adresse à Nadia, pas à Paul. » présente le même défaut de suffixe. Le contrôle « Je parle à Nadia. » produit bien PP `à Nadia` [9,16] et NP `Nadia` [11,16].

Cause statique précise : `_oblique_members()` dans `app/semantic/lattice/french_grammar.py` exige la consommation entière du suffixe. Son traitement de coordination ne qualifie pas le contraste `pas à`. La lecture échoue, le fallback signale le suffixe non attaché et ne crée aucun `ObliqueArgumentRef`. P3 ne dispose donc pas des groupes pour transporter une correction. Le contraste en `de` fournit des thèmes ; il ne doit pas être transformé en destinataire.

Les deux tests d’acceptation supplémentaires exigent une correction sourcée du destinataire de l’acte décrit du premier tour, sans mutation de l’historique ni promotion factuelle. Ils échouent réellement avec `P3_NATURAL_RECIPIENT_CORRECTION_UNAVAILABLE`. Preuves : `acceptance.xml/log` et `P3_NATURAL_RECIPIENT_PROBE.json/log`. Aucun xfail, ignore ou assouplissement.

Corriger cette représentation exigerait de changer P1 ou de réanalyser le texte dans P3. La première action est hors du périmètre P3 de cette mission ; la seconde créerait le pipeline parallèle interdit. Aucune de ces voies n’a été exécutée. La correction de rôle purement déclarée n’est pas annoncée comme une compréhension du contraste.

Le cas « Marie dit à Paul… » reste également conservateur : le P1 épinglé maintient l’alternative nominal/verbal de Marie devant dit. P3 n’invente pas le sujet. Une métadonnée précisément sourcée peut décrire le rôle cité, mais ne valide pas la résolution autonome du texte ni ne ferme C273. Cette dépendance native est distincte du manque fonctionnel du critère 7.

## 9. Tests réellement exécutés et régressions

| Vérification | Référence / RED | Résultat final |
|---|---|---|
| Nouveaux mécanismes P3 | 17 FAIL RED initiaux ; 7 cas complémentaires de revue ajoutés | 24 PASS / 0 FAIL sur source appliquée |
| P1/P2/P3 historiques | 246 PASS | 246 PASS / 0 FAIL |
| Réparation nominale précédente | 26 PASS | 26 PASS / 0 FAIL |
| Complément grammatical | 250 PASS / 20 FAIL | 250 PASS / 20 FAIL |
| SENS/B6/B7 | 203 PASS / 5 FAIL | 203 PASS / 5 FAIL |
| Régression étendue | 502 PASS / 51 FAIL | 502 PASS / 51 FAIL |
| Acceptations naturelles complémentaires, hors suite historique | Capacité non démontrée | 0 PASS / 2 FAIL |

Comparaison par identifiant : aucun cas historique manquant, ajouté ou passé à un autre verdict dans les suites comparables. Aucun test historique modifié. Les 553 cas étendus ont été exécutés sur les mêmes 22 fichiers en huit lots. Les suites se recouvrent : ne pas additionner les nombres en un total unique. Les FAIL historiques restent FAIL et leurs listes sont dans `FINAL_VERIFICATION.json`.

Les revues indépendantes ont exécuté des sondes natives et sept contrôles des déclarations par niveau sur le préparé, sans mutation productrice ; l’empreinte du préparé relu est identique à celle appliquée. Le défaut de contrat des coordinations (`construction`, pas `kind`) a été détecté et corrigé avant application. Les tests finaux ont été rejoués sur la source productrice. Aucun essai HTTP ni statut de service attesté par ces tests locaux.

## 10. Préservation, empreintes et traçabilité

Le relevé initial couvre 1 416 fichiers sources/tests ; le final 1 417. Seul `communication.py` diffère parmi les fichiers initiaux ; le nouveau fichier de 24 tests explique l’addition. Les 1 415 autres empreintes initiales sont préservées. P1, P2/Calibration, SENS/B6/B7/B11, Shazam, True Voice, adaptateurs et WIP contrôlés ne sont pas modifiés par ce lot. Aucun changement souverain, writer mémoire, paramètre de service ou déploiement Studio. Ce relevé ne constitue pas une certification binaire exhaustive de tout dépôt externe.

Studio : 69 fichiers suivis inchangés, manifeste inchangé et **1 537/1 537 empreintes conformes**. SHA-256 du manifeste : `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`. Les trois rapports historiques contrôlés sont inchangés.

Le dossier de preuves est `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p3_full_closure_20261104`. Les tests gardés bloquent réseau applicatif, subprocess, écritures hors artefacts et accès aux sessions privées protégées ; SQLite du corpus est readonly. Les tentatives bloquées sont conservées dans les gardes et ne doivent pas être confondues avec des opérations réalisées. Les auto-pipes asyncio sont des paires locales standard. Aucune écriture mémoire canonique, aucun POST HTTP réel, aucun redémarrage, commit, push, merge, reset, freeze ou publication.

| Source livrée | SHA-256 |
|---|---|
| `app/semantic/lattice/communication.py` | `f88cc70344cf6c6867ffc5bb2f127032af52cbe1e6cef99d5bcfe599fe538ddb` |
| `tests/test_p3_full_communication.py` | `c850bcd6913952b16b12f09b3469b1768a7c778b3c2aca5b58cc2fa6fb58c7cb` |

Artefacts principaux : `before.json`, `after.json`, `communication.py.diff`, `target_red.xml`, `prepared.xml`, `target_final.xml`, `structural_final.xml`, `grammar_scope.xml`, `sens.xml`, `batch_0.xml` à `batch_7.xml`, `acceptance.xml`, `FINAL_EXAMPLES.json`, `FINAL_VERIFICATION.json`, `LEVEL_ROLES_REVIEW.json`, `P3_FINAL_CONTRACT_REVIEW.md`, `P3_NATURAL_RECIPIENT_PROBE.json`.

## 11. Bilan et prochaine décision unique

**FAIT** — extension P3 appliquée et relue, références sourcées, temps relatifs, claims et corrections structurées, tests et sondes causales.

**PROUVÉ** — 24 nouveaux PASS ; 272 PASS locaux préservés ; mêmes 250/20, 203/5 et 502/51 ; 1 537 empreintes Studio conformes ; deux exigences naturelles encore FAIL.

**INCERTAIN / LIMITÉ** — identités réelles non fournies, interprétations indécidables, ancrages temporels inconnus ; aucune compréhension générale des corrections libres ni preuve HTTP de cette version.

**RESTANT** — une seule dépendance minimale : qualifier dans le mécanisme P1 existant le contraste prépositionnel `à X, pas à Y`, puis rejouer les deux acceptations P3 et l’overlay de destinataire. Cela nécessiterait un périmètre explicitement étendu à ce mécanisme ; aucun chantier complémentaire n’a été ouvert.

**P0_PRESERVED**

**P1_CLOSED_WITH_EVIDENCE — PRESERVED**

**P2_CLOSED_WITH_EVIDENCE — PRESERVED**

**P3_PARTIAL — clôture complète non établie par les preuves actuelles.**

**STOP — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE — aucun P4–P7.**

---

## 12. Vérification finale du checkpoint — 2026-11-05

**VERDICT COURANT : P3_PARTIAL.** READ_ONLY sur code/configurations ; seul cet addendum documentaire et les artefacts de contrôle sont écrits. Aucun test exécuté de nouveau, correctif, POST, redémarrage, commit, push, merge, reset ou ouverture P4.

### 12.1 Périmètre des preuves et état effectif

La carte BRODY_P1_P3_CHECKPOINT_REPRISE_20261104.md a été lue intégralement, ainsi que le présent rapport et la revue indépendante finale. CHECKPOINT_STATE.json et les XML référencés ont été relus mécaniquement. Les affirmations historiques de PARTIAL et de deux acceptations FAIL aux sections précédentes décrivent leurs états datés ; les résultats du complément ci-dessous les actualisent sans effacer les preuves originales.

- HEAD actuel : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa` ; branche `feat/jarvis-advanced-obsidia-integration-v0`. Le WIP reste présent ; HEAD seul ne certifie pas ce code.
- Snapshot final `after.json` créé une seule fois, car absent : 1 418 fichiers contrôlés et 69 fichiers Studio suivis. Ses commandes Git ont échoué Permission denied en sandbox ; cet échec reste conservé. Le relevé Git séparé FINAL_GIT_20261105.json, effectué avec accès autorisé en lecture seule, fournit le HEAD, la branche, le statut et les worktrees. Aucun snapshot historique écrasé.
- Par rapport à before.json, les trois sources attendues sont les seules empreintes existantes modifiées dans le périmètre du snapshot ; le nouveau test explique l’ajout. Aucun fichier initial de ce périmètre manquant. Les 69 fichiers Studio contrôlés et le manifeste restent inchangés.
- Par rapport au statut Git du checkpoint, six chemins API supplémentaires apparaissent modifiés : `apps/obsidia_api/brody_capabilities_intent.py`, `apps/obsidia_api/brody_cognitive_micro_core.py`, `apps/obsidia_api/brody_obsidia_native_memory.py`, `apps/obsidia_api/brody_semantic_query_router.py`, `apps/obsidia_api/brody_session_memory_adapter.py`, `apps/obsidia_api/brody_session_memory_runtime.py`. La carte de reprise apparaît aussi comme nouveau document. Cette différence de statut ne prouve ni auteur ni causalité ; aucun de ces WIP n’a été modifié par cette vérification.

### 12.2 Correspondance des quatre sources

| Source | SHA checkpoint | SHA actuel | Correspondance |
|---|---|---|---|
| `app/semantic/lattice/french_grammar.py` | `a4638154e4fc55d28079854601bc8b08bcafcea20440e0ab90d51de93d6c1d32` | `3e2cf2b5d0263056538b27fbf92e1acdaf56521f16bb12381e743814858901e3` | **NON** |
| `app/semantic/lattice/communication.py` | `3c35aac56b0701c5a46ec50b572208b57e19051d0f59432828b22173c07faa08` | `3c35aac56b0701c5a46ec50b572208b57e19051d0f59432828b22173c07faa08` | OUI |
| `apps/obsidia_api/brody_user_expression_calibration.py` | `0f45232e433d2ed96d033d24765affab652b80619439a7055e63935b6b0a055e` | `0f45232e433d2ed96d033d24765affab652b80619439a7055e63935b6b0a055e` | OUI |
| `tests/test_p1_ellipsis_p3_correction.py` | `9e4921325b1297c96d887db0e22704324de98555ef183cd40f4c2067d711449d` | `9e4921325b1297c96d887db0e22704324de98555ef183cd40f4c2067d711449d` | OUI |

Le diff FINAL_SOURCE_DRIFT.diff montre deux changements exécutables postérieurs au checkpoint testé dans french_grammar.py : ajout de `merged.append(t)` dans la fusion aujourd’hui, et remplacement du contrôle du prédécesseur nominal coordonné par un parcours borné `coord_pred` exploitant noms/adjectifs/déterminants. Ce ne sont pas de simples commentaires. Aucun jugement de régression ou de correction n’est déduit du diff seul. Les preuves existantes portent sur a4638154… ; elles ne démontrent pas les invariants de la grammaire actuelle 3e2cf2b5…. Aucun test n’a été relancé et aucune source restaurée.

### 12.3 Intégrité Studio

- Manifeste exact : `C:/Users/User/obsidia-studio/data/experiments/e11_lot1/passe10e2/EXPORT_MANIFEST.json`.
- Copie : `C:/Users/User/obsidia-studio/data/experiments/e11_lot1/passe10e2/producer_cbad0125/source`.
- SHA-256 manifeste : `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`.
- Checkpoint déployé : `cbad01257c027e5861a1c0610d418dfd02fc8342`.
- Vérification exécutée cette passe : **1537/1537 empreintes conformes**, zéro fichier manquant/altéré. Aucun transfert ni changement Studio. Ce contrôle d’intégrité n’est pas un test runtime.

### 12.4 XML existants, sans réexécution

| Suite | PASS | FAIL | ERROR |
|---|---:|---:|---:|
| new_differential | 31 | 0 | 0 |
| natural_acceptance | 2 | 0 | 0 |
| historical_local | 296 | 0 | 0 |
| grammar | 250 | 20 | 0 |
| sens_b6_b7 | 203 | 5 | 0 |
| extended | 502 | 51 | 0 |
| prepared_differential | 31 | 0 | 0 |
| prepared_acceptance | 2 | 0 | 0 |
| prepared_p2_p3_compatibility | 112 | 0 | 0 |

Tous les identifiants FAIL des XML correspondent au checkpoint. Celui-ci conserve les comparaisons aux références : zéro verdict changé, zéro cas manquant/nouveau pour historiques locaux, grammaire, SENS et étendue. Les suites se recouvrent : ne pas additionner ces totaux. Les 20, 5 et 51 FAIL historiques restent visibles ; aucun GREEN global. Les 112 contrôles P2/P3 sont ceux du préparé. Les 31 contrôles et deux acceptations de source appliquée sont ceux exécutés avant la dérive de grammaire constatée aujourd’hui.

### 12.5 Qualification des deux FAIL indépendants

Les deux identifiants exacts sont `Le dossier bleu, pas la facture:no_predicate_invented` et `Le dossier bleu, pas la facture:contrast_exposed` (INDEPENDENT_ELLIPSIS_REVIEW.json : 48 PASS / 2 FAIL). Il s’agit de deux assertions sur une même construction. INDEPENDENT_FRAGMENT_HOMOGRAPH_BEFORE.json et la revue documentent le prédicat FACTURER sans sujet déjà présent avant/après le complément, ainsi que l’absence du contraste nominal attendu. Les propriétés source_groups et no_promotion de ce cas passent.

Qualification : défaut réel de couverture nominale P1 conservé, pas faux succès ni disparition de trace. Il ne démontre pas une attribution erronée de rôle P3 : sans contraste natif, P3 ne fabrique pas de correction. Le contrat P3 évalué est descriptif et conditionné aux groupes disponibles, non une promesse d’analyse de tout fragment français. Les corrections inédites Émile/Luc et secrétaire/comptable montrent que le mécanisme P3 ne dépend pas des noms de l’acceptation. Ce défaut ne suffit donc pas à réfuter les invariants P3 bornés sur le checkpoint testé ; il interdit toute revendication de couverture générale et reste explicitement ouvert. Aucune réouverture/correction P1/P2 pendant cette passe. Son comportement sur la grammaire désormais modifiée n’a pas été exécuté et ne peut être déclaré corrigé ou inchangé.

### 12.6 Dix critères contractuels P3

Les colonnes distinguent la preuve historique du checkpoint et la validité pour le WIP courant. La conservation du fichier P3 ne suffit pas lorsque son fournisseur grammatical a changé.

| Critère | Preuve du checkpoint testé | État courant / limite |
|---|---|---|
| 1. Rôles distincts | Rapport §4–7 ; tests historiques et test_metadata_and_text_mentions_keep_separate_provenance | Étayé sur le checkpoint ; pas de certification renouvelée du fournisseur P1 courant |
| 2. Sujet distinct de l’émetteur | test_quoted_clitic_binds_to_described_speaker_not_actual_emitter ; source_bound_reference sans identité authentifiée | Même limite de rattachement temporel des preuves |
| 3. Niveaux de parole | test_nested_speaker_is_local_to_its_quote ; test_thought_does_not_get_a_speech_addressee ; niveaux cités/indirects historiques | Aucun changement P3, couverture courante non réexécutée |
| 4. Locuteurs/destinataires cités | test_ambiguous_dative_never_becomes_a_resolved_tu ; déclarations sourcées par niveau | Destinataire grammatical candidat, pas identité réelle |
| 5. Pronoms par niveau | tests de citation imbriquée et test_coordinated_speakers_do_not_resolve_singular_je | Alternatives et inconnues historiques préservées dans les preuves |
| 6. Changements de locuteur | test_cross_speaker_question_response_and_return_are_descriptive ; tests context_barriers | Démontré dans les parcours enregistrés seulement |
| 7. Corrections sans destruction d’histoire | 2 acceptations naturelles PASS ; test_source_bound_recipient_replacement_uses_p1_and_p2 ; conflits/préfixes et corrections elliptiques indépendantes | Ancien verrou fonctionnel démontré levé sur checkpoint ; validité avec grammaire différente non démontrée |
| 8. Ambiguïtés légitimes | test_multiple_targets_are_kept_open_not_nearest_selected ; manner, unknown_speaker, scope/perspective/conflicts | Ni identité ni résolution factuelle forcée ; défaut FACTURER explicitement conservé |
| 9. P1/P2 utilisables | 296 PASS locaux ; 16 captures canoniques identiques ; corps P2 AST identique ; 112 PASS préparés | **Non confirmé sur état courant : grammaire différente du SHA testé** |
| 10. Vérification indépendante complète | Revue existante 48/2 avec qualification bornée et régressions archivées | **Condition finale non satisfaite sur code courant** ; nouvelle seconde lecture déléguée non aboutie faute de quota, aucune nouvelle preuve indépendante revendiquée |

Les tests cités sont dans tests/test_p3_full_communication.py et tests/test_p1_ellipsis_p3_correction.py ; les XML et leur chaîne de provenance sont ceux du checkpoint, non des tests exécutés aujourd’hui.

### 12.7 Verdict, limites et arrêt

**P3_PARTIAL pour l’état courant vérifié le 5 novembre 2026.** Motif déterminant : une dépendance grammaticale exécutable diffère de celle portant les résultats existants. L’absence de nouvelle régression n’est donc pas démontrée sur ce WIP. Cela ne transforme pas les PASS acquis en FAIL et ne démontre pas que la modification concurrente est défectueuse. La revue favorable au checkpoint ne suffit pas à certifier un état de code différent.

P0, P1 et P2 : statuts historiques préservés, non rouverts et non recertifiés globalement ici. KX108_ONLY, MEMORY_WRITE_HOLD, NON_FREEZE ; aucune autorité nouvelle, fait, identité, admission mémoire ou fonctionnalité runtime attribuée.

Prochaine décision unique : autoriser une validation différentielle ciblée du delta grammatical actuel, sur empreinte figée, avant toute demande de fermeture P3 ; aucune exécution de cette action ni correctif pendant la présente passe. P4 reste non engagé.

Preuves finales absolues :
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\FINAL_CHECKPOINT_VALIDATION_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\FINAL_SOURCE_DRIFT.diff`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\FINAL_GIT_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\FINAL_SCOPE_COMPARISON_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\after.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\CHECKPOINT_STATE.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\INDEPENDENT_FINAL_CONTRACT_REVIEW.md`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\INDEPENDENT_ELLIPSIS_REVIEW.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\INDEPENDENT_FRAGMENT_HOMOGRAPH_BEFORE.json`.

**STOP — P3_PARTIAL — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE.**

---

## 13. Validation différentielle ciblée du delta grammatical — 2026-11-05

**VERDICT : P3_CLOSED_WITH_EVIDENCE**, pour le contrat P3 descriptif, sourcé et consultatif couvert par les preuves. La réserve de rattachement au code courant émise au §12 est levée pour les empreintes précisées ci-dessous. Les limites grammaticales connues et tous les résultats historiques restent conservés. Aucun GREEN global, aucune ouverture P4.

### 13.1 Versions, provenance et delta exact

- Source seule comparée : `app/semantic/lattice/french_grammar.py`.
- Sauvegarde validée : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\checkpoint_applied\app\semantic\lattice\french_grammar.py`.
- SHA-256 attendu et sauvegarde effectivement vérifiée : `a4638154e4fc55d28079854601bc8b08bcafcea20440e0ab90d51de93d6c1d32`.
- SHA-256 courant effectivement testé : `3e2cf2b5d0263056538b27fbf92e1acdaf56521f16bb12381e743814858901e3`.
- HEAD : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa` ; branche `feat/jarvis-advanced-obsidia-integration-v0` ; fichier marqué ` M`. Le delta est dans le WIP non commité, pas identifié comme un nouveau commit.
- Origine/auteur du changement : **UNKNOWN**. Le journal ciblé donne seulement le dernier commit suivi du fichier : `9d35289b1b7534b944179df272eb4f83ed9a6275 fix(sens): keep clause-initial who questions non-directive` ; ce commit ne constitue pas une attribution du delta de WIP. Aucune modification concurrente attribuée à cette validation.
- Comparaison AST : seules `_tokenize()` et `_disambiguate_nominal_context()` changent parmi les fonctions/classes. Aucun changement de C273/C274, P3, B8 ou KX108 dans ce delta.

```diff
--- C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\checkpoint_applied\app\semantic\lattice\french_grammar.py
+++ C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\french_grammar.py
@@ -189,6 +189,7 @@
     for i, t in enumerate(toks):
         nxt = toks[i + 1] if i + 1 < len(toks) else None
         if t.low == "aujourd'" and nxt is not None and nxt.low == "hui":
+            merged.append(t)
             continue
         if t.low == "hui" and merged and merged[-1].low == "aujourd'":
             merged[-1] = _Tok("aujourd'hui", merged[-1].start, t.end, raw_form=raw[merged[-1].start:t.end])
@@ -469,10 +470,23 @@
                 continue
             # Immediate le/la/les may be clitics. Only an attested coordinated
             # nominal predecessor licenses the nominal reading here.
-            if (i>=3 and toks[i-1].low in {'le','la','les',"l'"}
-                    and toks[i-2].low in {'et','ou',','}
-                    and any(r.pos in {'noun','NOM','nom'} for r in lookup_surface_form(toks[i-3].low,lang='fr'))
-                    and i>=4 and toks[i-4].low in dets | {'le','la','les',"l'"}):
+            coord_pred = False
+            if i>=3 and toks[i-1].low in {'le','la','les',"l'"} and toks[i-2].low in {'et','ou',','}:
+                p = i - 3
+                saw_noun = False
+                while p >= 0 and (i - 3) - p <= 4:
+                    if toks[p].low in dets | {'le','la','les',"l'"} | (_DETERMINERS - {'de',"d'"}):
+                        coord_pred = saw_noun and p < i - 2
+                        break
+                    if toks[p].is_punct or toks[p].analyses:
+                        break
+                    p_pos = {r.pos for r in lookup_surface_form(toks[p].low, lang='fr')}
+                    if not p_pos.intersection({'noun','NOM','nom','adjective','adj','ADJ'}):
+                        break
+                    if p_pos.intersection({'noun','NOM','nom'}):
+                        saw_noun = True
+                    p -= 1
+            if coord_pred:
                 tok.analyses=[];licensed_nominals.add(i)
                 proof.append('corpus_coordinated_nominal:'+tok.low)
                 continue
```

### 13.2 Qualification et impact

**Classe C confirmée, validation ciblée concluante** : le comportement change réellement ; il ne s’agit ni de A (aucun chemin P3 touché), ni de B (comportement identique). Aucun défaut nouveau de type D n’est démontré par les contrôles exécutés. Cette conclusion porte sur les constructions couvertes et ne promet pas une équivalence grammaticale universelle.

`_tokenize()` conserve la première partie aujourd' avant fusion avec hui. Les formes initiales/médianes, à apostrophe droite/typographique, deviennent un token complet dont le span correspond à l’original. Sur les quatre sondes, HUIR parasite disparaît, SPEAK reste. P3 reçoit désormais une référence temporelle aujourd’hui ; dans une citation elle reste locale, sans ancre empruntée au message actual, sans date calculée et sans statut de fait vérifié.

`_disambiguate_nominal_context()` étend la preuve du nominal coordonné à un prédécesseur borné comportant nom/adjectifs/déterminant, sous les préconditions lexicales existantes. Effet constaté : « Le grand dossier bleu et la facture. » et « Les dossiers bleus et la facture. » ne produisent plus FACTURER. Le nominal simple reste identique. Les trois contre-exemples verbaux/clitiques conservent DEMANDER ; un prédécesseur inconnu qzorp ne fournit pas une preuve nominale attestée. Aucun sens lexical, identité, fait ou résultat cognitif n’est créé par cette sélection grammaticale.

### 13.3 Vérification minimale réellement exécutée

Le harnais existant a été réutilisé, avec compilation en mémoire de la seule ancienne grammaire pour les captures de comparaison ; la source courante n’a jamais été restaurée ni écrasée. Les tests historiques et les deux acceptations immuables ne sont pas modifiés. Les nouveaux contrôles sont uniquement des artefacts de validation, pas des modifications du producteur.

| Vérification | Résultat exécuté |
|---|---|
| Deux acceptations naturelles P3 inchangées | **2 PASS / 0 FAIL** |
| Contrôles différentiels P1/P3, directement consommateurs des groupes et contrastes | **31 PASS / 0 FAIL** |
| Fonctions affectées : quatre formes temporelles, trois nominaux coordonnés, trois verbaux/clitiques, prédécesseur inconnu et temps cité | **12 PASS / 0 FAIL** |
| Historiques ciblés : trois temporels P3, locuteurs coordonnés P3, noyaux nominaux coordonnés P1 | **5 PASS / 0 FAIL** |
| Total de cette exécution pytest ciblée | **50 PASS / 0 FAIL / 0 ERROR / 0 SKIP** ; 95,30 s |
| Représentations enregistrées du checkpoint | **16/16 reproduites** avec l’ancienne grammaire et **16/16 identiques intégralement** avec la grammaire actuelle |
| Sondes avant/après directement liées au delta | **13 couples conservés**, dont changements attendus et maintien des contre-exemples |

Les 16 égalités portent sur les frames complètes, pas seulement sur un compteur ou sur les unités hors structural_analysis. Les treize autres sondes préservent les sorties intermédiaires complètes ; les différences attendues ne sont pas dissimulées sous une équivalence générale. Aucun lancement des 553 cas, de la suite grammaticale 270 cas ou des suites cognitives générales. Les nombres 250/20, 203/5 et 502/51 restent des résultats historiques non réexécutés ici.

Gardes des deux parcours : 0 tentative réseau, subprocess, écriture source ou lecture de session privée ; deux connexions SQLite readonly par parcours. Écritures du harnais confinées aux artefacts. Pas de mémoire canonique écrite, POST, service ou Qwen réel. Deux incidents du harnais antérieurs à l’exécution sont conservés : refus sandbox de os.chdir, puis sérialisation frozenset. Seul l’outil de capture a reçu une sérialisation explicite des ensembles ; aucune assertion ni source modifiée pour obtenir les PASS.

### 13.4 Deux FAIL indépendants préexistants : maintenus

Les assertions originales `Le dossier bleu, pas la facture:no_predicate_invented` et `Le dossier bleu, pas la facture:contrast_exposed` ne sont ni supprimées ni réécrites. La nouvelle capture reproduit exactement la frame du checkpoint : FACTURER reste présent et le contraste reste absent ; ces deux attentes demeurent **FAIL** dans la qualification indépendante. Elles sont séparées des 50 tests ciblés, et ne sont pas incluses comme PASS dans ce total.

Le delta de coordination ne répare pas cette construction : le marqueur pas se trouve entre la virgule et le déterminant, contrairement à la précondition de la branche modifiée. La limite est P1, attestée avant le complément ; P3 ne reconstruit pas le contraste manquant et ne certifie pas un rôle réel. Les autres corrections nominales inédites admises et les refus/contextes conflictuels conservés démontrent un contrat P3 conditionné aux preuves natives disponibles. Il ne s’agit pas d’une garantie de compréhension de tout fragment français. Ce défaut reste connu et interdit tout GREEN grammatical global ; il ne démontre pas un défaut bloquant du contrat P3 borné évalué ici.

### 13.5 Confirmation des dix critères contractuels

Les preuves historiques du §7 et de la revue indépendante finale sont conservées. Les contrôles différentiels relient ces invariants aux nouvelles fonctions grammaticales sans rouvrir les audits P0/P1/P2.

| Critère | Justification de clôture, limitée au contrat couvert |
|---|---|
| 1. Rôles distincts | Claims et rôles des niveaux actual/décrit/cité inchangés ; sources P3 identiques ; frames de référence intégralement égales et absence de promotion dans les contrôles courants |
| 2. Sujet distinct de l’émetteur | Aucun transfert d’identité introduit ; contrôles de locuteur déclaré, émetteur conflictuel et autre acteur passent dans les 31 |
| 3. Niveaux de parole | Citations/portées historiques préservées ; nouveaux tests temps cité et tests temporels historiques ciblés passent |
| 4. Locuteurs/destinataires cités | Rôles restent candidats et source-bornes ; test des locuteurs coordonnés et contre-exemple manière passent ; aucune identité réelle certifiée |
| 5. Pronoms selon le niveau | Locuteurs coordonnés ne résolvent pas arbitrairement je ; comportement de référence inchangé sur captures et preuves précédentes |
| 6. Changements de locuteur | Isolation session/scope/perspective/émetteur et chemin ne traversant pas un contexte étranger vérifiés dans les contrôles courants |
| 7. Corrections naturelles sans destruction de l’histoire | Deux acceptations immuables PASS ; remplacements PP/NP, ancien claim, versions/préfixes et conflits PASS, sans reconstruction P3 des groupes |
| 8. Ambiguïtés légitimes | Cibles multiples, signature nominale complète, rôle oblique candidat, locuteur absent et contradictions conservent leurs incertitudes ; facture reste une limite explicite |
| 9. P1/P2 utilisables pour P3 | 16 frames intégralement égales ; deux acceptations et 31 différentiels PASS ; autres sources P2/P3 identiques aux empreintes validées ; delta des coordonnées couvert par les contrôles spécifiques |
| 10. Vérification indépendante et raccord aux preuves | Revue historique 48/2 conservée et qualifiée, revue statique indépendante du delta, comparaison avant/après et 50 contrôles ciblés ; aucune preuve globale ni compétence non testée déduite |

### 13.6 Préservation, limites et arrêt

La réserve §12 fondée uniquement sur une dépendance différente sans test est maintenant levée par ces preuves différentielles. **P3_CLOSED_WITH_EVIDENCE** désigne exclusivement l’organisation communicationnelle descriptive et les corrections source-bornes couvertes, pas une résolution sémantique générale, une identité authentifiée ou un runtime Studio certifié pour ce WIP.

P0 préservée ; P1/P2 conservent leurs statuts historiques sans réouverture. Studio et son déploiement n’ont pas été modifiés ; les 1 537 empreintes conformes et le manifeste du §12 restent des preuves de la passe précédente, non un nouveau contrôle 1 537 effectué ici. C273/C274, B8, KX108, les décisions souveraines et MEMORY_WRITE_HOLD restent inchangés. Aucun commit, push, merge, reset, POST, redémarrage ou publication.

Les FAIL historiques grammaire/cognition et le défaut FACTURER ne sont pas corrigés par cette clôture. La portée temporelle conserve ses limites : pas d’horloge ni calcul de calendrier, pas de faits admis. Aucun P4 engagé.

Preuves absolues de cette validation :
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\DELTA_GRAMMAR_PIN_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\DELTA_GRAMMAR_EXACT_20261105.diff`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\DELTA_GIT_PROVENANCE_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\DELTA_VALIDATION_RESULTS_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\delta_checkpoint_observations_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\delta_current_observations_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\delta_validation_20261105.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\delta_current_20261105.log`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\delta_checkpoint_guard_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\delta_current_guard_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\test_delta_grammar_contract_20261105.py`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\delta_validation_runner_20261105.py`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\delta_checkpoint_SANDBOX_DENIED_20261105.log`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\delta_checkpoint_SERIALIZATION_ERROR_20261105.log`.

**P3_CLOSED_WITH_EVIDENCE — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE. STOP ; P4 non autorisé.**

Revue indépendante finale du delta : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\DELTA_INDEPENDENT_REVIEW_20261105.md`. Avis favorable au rattachement des preuves ciblées, conditionné aux rehashes finaux ; condition vérifiée avant cet ajout.
