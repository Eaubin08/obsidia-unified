# Brody — Language Structural Foundation P3 — 2026-11-04

**Mode : APPLY / intégration locale / NON_FREEZE. Autorité : KX108_ONLY. Mémoire : MEMORY_WRITE_HOLD.**

## 1. État final

**P0_PRESERVED — P1_PRESERVED — P2_PRESERVED — P3_PARTIAL.**

P3 apporte une représentation descriptive effective des participants et des niveaux de parole, raccordée aux structures grammaticales P1 et au dialogue P2. Les suites comparables ne changent aucun résultat. La fermeture complète P3 reste refusée : les exemples contenant « Marie » montrent une attribution de sujet manquante dans la sortie native P1. P3 ne la répare pas en inventant une interprétation ni en créant un parseur parallèle.

Ce résultat ne vaut ni GREEN global, ni compréhension complète du français, ni validation factuelle, ni autorisation d’action, ni preuve de fonctionnement du service HTTP. Aucun P4–P7 engagé.

## 2. État initial et préservation

- Producteur : `C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0`.
- Branche : `feat/jarvis-advanced-obsidia-integration-v0` ; HEAD initial et final : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`.
- WIP préexistant conservé ; aucun checkout, reset, merge, commit, push ou freeze.
- Référence : `docs/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P1_P2_FULL_CLOSURE_20261030.md`, addendum final P1/P2 du 4 novembre.
- Les 1 413 empreintes initiales du périmètre contrôlé correspondent toutes au snapshot final de la passe précédente : `BASELINE_SOURCE_COMPARISON.json`. Le code exécuté est cet état WIP, pas le seul HEAD.
- Référence P1/P2 réexécutée avant correction : 210 PASS, soit 158 P1 et 52 P2. Les historiques 502/51, 250/20 et 186/22 ont ensuite été comparés aux mêmes identifiants de tests.
- Studio : 69 fichiers suivis inchangés ; manifeste inchangé et 1 537/1 537 fichiers déployés vérifiés. SHA-256 du manifeste : `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`.

Preuves : `before.json`, `after.json`, `baseline.xml`, `FINAL_VERIFICATION.json`, `BASELINE_SOURCE_COMPARISON.json` dans le dossier externe indiqué en section 9.

## 3. Composants réutilisés et modifications exactes

| Fichier | Changement |
|---|---|
| `app/semantic/lattice/communication.py` | Nouveau projecteur P3 descriptif consommant les tokens, groupes, unités et dépendances natifs P1 ; organisation des tours P3 à partir de P2. |
| `app/semantic/lattice/french_grammar.py` | Seul raccord ajouté à la fin de `parse_utterance()` : `structural_analysis.communication`. Aucun choix grammatical ou prédicat existant modifié. |
| `apps/obsidia_api/brody_user_expression_calibration.py` | Paramètre optionnel `communication_contexts`, transport vers `_organize_session_dialogue()`, ajout de `dialogue_structure.communication`. Les critères d’éligibilité des tours et les décisions de calibration sont conservés. |
| `tests/test_language_communication.py` | Nouveau fichier : 35 tests. Aucun test historique modifié. |
| `docs/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P3_20261104.md` | Présent rapport. |

Les deux différences de sources existantes sont conservées dans `french_grammar.py.diff` et `brody_user_expression_calibration.py.diff`. Les deux fichiers initiaux ont été sauvegardés intégralement dans `before/`. Tous les autres 1 411 fichiers initialement contrôlés conservent leurs empreintes. Les deux nouveaux fichiers de code/tests expliquent le passage à 1 415 fichiers contrôlés, sans compter ce rapport.

Réutilisation : `parse_utterance()`, `UtteranceFrame.structural_analysis`, groupes `SUBJECT` / `OBLIQUE_COMPLEMENT`, tokens/pronoms P1, `PredicateUnit.embedded_under`, prédicats natifs SAY/SPEAK/EXPLAIN/BELIEVE et RACONTER, tableaux de relations et overlays de références versionnés P2. Les guillemets absents des tokens P1 sont délimités dans le texte original ; ce balayage ne réanalyse ni acteurs ni prédicats.

## 4. Cause → modification → preuve → limite

| Cause | Modification | Preuve réellement exécutée | Limite |
|---|---|---|---|
| Sujet grammatical confondu potentiellement avec l’auteur réel du message | Neuf rôles distincts : emitter, sender, receiver, addressee, speaker, interlocutor, narrator, character, mentioned ; source explicite pour les valeurs déclarées | `test_actual_roles_are_distinct_and_never_inferred_from_subject` | Identités déclarées, non authentifiées ; rôles absents UNKNOWN ; aucun personnage inventé |
| Contenu rapporté sans niveau d’énonciation distinct | Contextes ACTUAL_MESSAGE, DESCRIBED_SPEECH_ACT, DESCRIBED_THOUGHT et QUOTED_CONTENT reliés aux unités P1 et aux spans source | Tests indirect, pensée, citations FR/EN, citations imbriquées ; exemples indépendants | Dépend de la qualité des relations/sujets natifs ; contenu décrit non vérifié, même si un acte est représenté |
| Déictiques susceptibles d’hériter du mauvais locuteur | Référence par niveau ; je/me et tu/te utilisent seulement le rôle déclaré de leur situation ; le discours indirect conserve la deixis de l’énoncé, la citation directe la déplace | `test_quote_first_person_never_binds_to_actual_emitter`, `test_indirect_first_person_stays_in_utterance_deixis` | Les références à des mentions citées restent candidates ; aucune identité déduite par simple proximité |
| Groupe pluriel non identifié | Nous/vous ne créent pas automatiquement un collectif à partir d’une personne | `test_plural_does_not_invent_group_from_one_speaker` | Membres du collectif inconnus sans contexte explicite |
| P2 filtre les tours non courants pour les préférences | P3 décrit aussi ces tours avec le même parseur P1, sans modifier leur `use_status` ni leur éligibilité P2 | `test_dialogue_changes_are_scoped_without_promoting_foreign_turn` | Décrire un autre participant ne lui transfère aucune autorité |
| Référence à un interlocuteur précédent | Candidats issus des participants déclarés des tours précédents, bornés à session/scope, avec source/tour/rôle | `test_prior_interlocutor_is_a_candidate_not_a_selected_identity` | Aucun choix automatique, ni franchissement d’une session ou portée |
| Correction de référent risquant de réécrire le passé | Transport des overlays P2, versions par préfixe, liens aux relations P2 | `test_p2_reference_corrections_are_carried_not_reinvented`, contrôle des préfixes | Les interprétations restent déclaratives, ni vérité ni résolution C273 |
| Sujet d’une pensée improprement étiqueté locuteur dans la première implémentation P3 | `perspective_holder` pour DESCRIBED_THOUGHT ; speaker reste inconnu | RED puis PASS de `test_thought_holder_is_not_automatically_a_speaker` | Penser ne prouve ni parler ni effectuer réellement l’acte décrit |
| Contexte contradictoire / absent / invalide | Conflit d’émetteurs conservé, rôles inconnus, validation bornée des champs et de leur provenance ; contexte optionnel nul traité comme absent | Tests contexte invalide, conflit, session fermée, contexte nul | Rejet par ValueError des contextes invalides ; pas d’API HTTP ajoutée |

Les paramètres contextuels admis sont les listes `*_ids` des neuf rôles, `source_ref`, `situation`, `time`, `perspective_id`. Ils ne peuvent contenir une décision d’autorité. Les rôles « concerné/mentionné » pointent des mentions de source, sans certifier qu’il s’agit d’une personne réelle.

## 5. Représentations effectivement produites

Les exemples ci-dessous sont extraits automatiquement de `FINAL_EXAMPLES_NORMALIZED.json`, sans réécriture. Le contexte synthétique `U`/`B` provient du contrôle indépendant ; il ne constitue pas un historique utilisateur ni une identité authentifiée. Les références locales restent associées au texte et à son empreinte.

### Paul explique à Luc que Julien est parti.

```json
{
  "raw": "Paul explique à Luc que Julien est parti.",
  "contexts": [
    {
      "id": "actual",
      "kind": "ACTUAL_MESSAGE",
      "parent_ref": null,
      "speaker": {
        "refs": [
          "U"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:independent"
      },
      "addressee": {
        "refs": [
          "B"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:independent"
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
          "mention:16:19"
        ],
        "status": "GRAMMATICAL_CANDIDATES",
        "source": "P1_SPEECH_DATIVE_CONSTRUCTION"
      }
    }
  ],
  "mentions": [
    {
      "id": "mention:0:4",
      "text": "Paul",
      "scope_ref": "actual",
      "group_ref": "g5"
    },
    {
      "id": "mention:24:30",
      "text": "Julien",
      "scope_ref": "act:u1",
      "group_ref": "g7"
    },
    {
      "id": "mention:16:19",
      "text": "Luc",
      "scope_ref": "actual",
      "group_ref": "g9"
    }
  ],
  "references": [],
  "uncertainties": [],
  "status": "STRUCTURAL_COMMUNICATION_ONLY"
}
```

### Paul dit : « Luc pense que Julien ment. »

```json
{
  "raw": "Paul dit : « Luc pense que Julien ment. »",
  "contexts": [
    {
      "id": "actual",
      "kind": "ACTUAL_MESSAGE",
      "parent_ref": null,
      "speaker": {
        "refs": [
          "U"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:independent"
      },
      "addressee": {
        "refs": [
          "B"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:independent"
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
      }
    },
    {
      "id": "act:u2",
      "kind": "DESCRIBED_THOUGHT",
      "parent_ref": "quote:11",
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
      "perspective_holder": {
        "refs": [
          "mention:13:16"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g8"
      }
    }
  ],
  "mentions": [
    {
      "id": "mention:0:4",
      "text": "Paul",
      "scope_ref": "actual",
      "group_ref": "g6"
    },
    {
      "id": "mention:13:16",
      "text": "Luc",
      "scope_ref": "quote:11",
      "group_ref": "g8"
    },
    {
      "id": "mention:27:33",
      "text": "Julien",
      "scope_ref": "act:u2",
      "group_ref": "g10"
    }
  ],
  "references": [],
  "uncertainties": [],
  "status": "STRUCTURAL_COMMUNICATION_ONLY"
}
```

### Paul dit : « Luc dit : “Je parle.” »

```json
{
  "raw": "Paul dit : « Luc dit : “Je parle.” »",
  "contexts": [
    {
      "id": "actual",
      "kind": "ACTUAL_MESSAGE",
      "parent_ref": null,
      "speaker": {
        "refs": [
          "U"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:independent"
      },
      "addressee": {
        "refs": [
          "B"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:independent"
      }
    },
    {
      "id": "quote:23",
      "kind": "QUOTED_CONTENT",
      "parent_ref": "quote:11",
      "speaker": {
        "refs": [
          "mention:13:16"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g8"
      },
      "addressee": {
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
      }
    },
    {
      "id": "act:u2",
      "kind": "DESCRIBED_SPEECH_ACT",
      "parent_ref": "quote:11",
      "speaker": {
        "refs": [
          "mention:13:16"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g8"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    },
    {
      "id": "act:u3",
      "kind": "DESCRIBED_SPEECH_ACT",
      "parent_ref": "quote:23",
      "speaker": {
        "refs": [
          "mention:24:26"
        ],
        "status": "DESCRIBED_ROLE",
        "source": "g10"
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    }
  ],
  "mentions": [
    {
      "id": "mention:0:4",
      "text": "Paul",
      "scope_ref": "actual",
      "group_ref": "g6"
    },
    {
      "id": "mention:13:16",
      "text": "Luc",
      "scope_ref": "quote:11",
      "group_ref": "g8"
    },
    {
      "id": "mention:24:26",
      "text": "Je",
      "scope_ref": "quote:23",
      "group_ref": "g10"
    }
  ],
  "references": [
    {
      "mention_ref": "mention:24:26",
      "scope_ref": "quote:23",
      "deictic_scope_ref": "quote:23",
      "candidate_refs": [
        "mention:13:16"
      ],
      "selected_ref": null,
      "status": "OPEN_CANDIDATES",
      "verified_fact": false,
      "semantic_resolution": false,
      "original_reference_unchanged": true
    }
  ],
  "uncertainties": [],
  "status": "PARTIAL"
}
```

### Marie explique à Paul que Julien est parti.

```json
{
  "raw": "Marie explique à Paul que Julien est parti.",
  "contexts": [
    {
      "id": "actual",
      "kind": "ACTUAL_MESSAGE",
      "parent_ref": null,
      "speaker": {
        "refs": [
          "U"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:independent"
      },
      "addressee": {
        "refs": [
          "B"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:independent"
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
          "mention:17:21"
        ],
        "status": "GRAMMATICAL_CANDIDATES",
        "source": "P1_SPEECH_DATIVE_CONSTRUCTION"
      }
    }
  ],
  "mentions": [
    {
      "id": "mention:26:32",
      "text": "Julien",
      "scope_ref": "act:u2",
      "group_ref": "g7"
    },
    {
      "id": "mention:17:21",
      "text": "Paul",
      "scope_ref": "actual",
      "group_ref": "g9"
    }
  ],
  "references": [],
  "uncertainties": [
    {
      "kind": "NATIVE_SUBJECT_UNESTABLISHED",
      "scope_ref": "act:u2",
      "predicate_ref": "u2"
    }
  ],
  "status": "PARTIAL"
}
```

### Paul m’a dit : “Marie pense que Julien ment.”

```json
{
  "raw": "Paul m’a dit : “Marie pense que Julien ment.”",
  "contexts": [
    {
      "id": "actual",
      "kind": "ACTUAL_MESSAGE",
      "parent_ref": null,
      "speaker": {
        "refs": [
          "U"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:independent"
      },
      "addressee": {
        "refs": [
          "B"
        ],
        "status": "CONTEXT_DECLARED",
        "source": "synthetic:independent"
      }
    },
    {
      "id": "quote:15",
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
        "refs": [
          "mention:5:7"
        ],
        "status": "GRAMMATICAL_CANDIDATES",
        "source": "P1_DATIVE_CLITIC_CANDIDATE"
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
        "refs": [
          "mention:5:7"
        ],
        "status": "GRAMMATICAL_CANDIDATES",
        "source": "P1_DATIVE_CLITIC_CANDIDATE"
      }
    },
    {
      "id": "act:u3",
      "kind": "DESCRIBED_THOUGHT",
      "parent_ref": "quote:15",
      "speaker": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      },
      "addressee": {
        "refs": [],
        "status": "UNKNOWN",
        "source": null
      }
    }
  ],
  "mentions": [
    {
      "id": "mention:0:4",
      "text": "Paul",
      "scope_ref": "actual",
      "group_ref": "g6"
    },
    {
      "id": "mention:32:38",
      "text": "Julien",
      "scope_ref": "act:u3",
      "group_ref": "g10"
    },
    {
      "id": "mention:5:7",
      "text": "m’",
      "scope_ref": "actual",
      "group_ref": null
    }
  ],
  "references": [
    {
      "mention_ref": "mention:5:7",
      "scope_ref": "actual",
      "deictic_scope_ref": "actual",
      "candidate_refs": [
        "U"
      ],
      "selected_ref": "U",
      "status": "CONTEXT_DECLARED_BINDING",
      "verified_fact": false,
      "semantic_resolution": false,
      "original_reference_unchanged": true
    }
  ],
  "uncertainties": [
    {
      "kind": "NATIVE_SUBJECT_UNESTABLISHED",
      "scope_ref": "act:u3",
      "predicate_ref": "u3"
    }
  ],
  "status": "PARTIAL"
}
```

## 6. Références conversationnelles et changements

P3 conserve les tours et leur rôle d’origine. Chaque tour contient sa communication, sa session et sa portée ; les versions conservent les états antérieurs. Les changements EMITTER_CHANGE, SPEAKER_CHANGE, RECEIVER_CHANGE, ADDRESSEE_CHANGE et PERSPECTIVE_CHANGE sont produits uniquement à partir de différences explicites dans le contexte fourni. Expéditeur, narrateur, personnage et interlocuteur restent distincts et peuvent aussi changer lorsqu’ils sont explicitement renseignés.

La correction P2 existante « Je parle du responsable, pas du directeur » est transportée dans `reference_interpretations` et dans la version du tour concerné. L’anaphore originale conserve son `selected_ref=None` ; l’overlay possède sa propre provenance et ne devient ni fait vérifié ni résolution sémantique. L’autre interlocuteur précédent reste candidat, avec ses sources, sans préférence inventée.

## 7. Tests, comparaisons et anomalies

| Vérification | Avant | Final | Comparaison |
|---|---|---|---|
| P1 | 158 PASS / 0 FAIL | 158 PASS / 0 FAIL | Identifiants et verdicts inchangés |
| P2 | 52 PASS / 0 FAIL | 52 PASS / 0 FAIL | Identifiants et verdicts inchangés |
| Nouveaux tests P3 | 32 FAIL RED | 35 PASS / 0 FAIL | Trois tests supplémentaires ont reproduit puis validé les ajustements de revue : 32 PASS / 3 FAIL avant ceux-ci |
| Contrôles séparés sur structures et exemples | — | 33 conformes / 0 échec | Sept anciennes analyses P1 identiques après retrait du seul champ additif ; spans, frontières, citations inédites |
| Complément grammatical | 250 PASS / 20 FAIL | 250 PASS / 20 FAIL | Aucun cas ajouté, manquant ou résultat changé |
| SENS/B6/B7 | 186 PASS / 22 FAIL | 186 PASS / 22 FAIL | Aucun cas ajouté, manquant ou résultat changé |
| Régression élargie | 502 PASS / 51 FAIL | 502 PASS / 51 FAIL | Même ensemble de 553 identifiants, même verdict pour chacun |

Ces suites se recouvrent : ne pas additionner les nombres en un total de tests uniques. Les 51/20/22 FAIL restent des FAIL. Leur classement antérieur n’est pas remplacé par une déclaration hors périmètre : les comparaisons exactes et les listes sont dans `FINAL_VERIFICATION.json`, le diagnostic des 51/20 dans le rapport P1/P2 et `p1_final_structural_closure_20261103/FAILURE_SCOPE_MATRIX.json`.

Anomalie d’exécution : le premier lancement élargi est resté sans résultat exploitable et son seul processus de tests PID 15836 a été arrêté après vérification de commande. La reprise diagnostique a enregistré une exception native Windows `access violation` dans la collecte pytest/pathlib. Ce n’est pas une preuve d’un échec fonctionnel P3 et sa cause système demeure UNKNOWN. Les mêmes 22 fichiers ont alors été exécutés en huit lots : chaque XML et chaque liste de cibles sont conservés. L’agrégation vérifie l’absence de doublon, cas omis, cas ajouté et changement de verdict. Aucun service Brody/Studio n’a été arrêté ou redémarré.

Le premier contrôle différentiel indépendant avait comparé des tuples Python avec les listes de leur sérialisation JSON : sept faux écarts de méthode. Les deux résultats sont conservés. Le contrôle corrigé compare les deux côtés dans une même représentation JSON ; les sept structures restent identiques. Aucun contrôle source n’a été relâché.

Confinement des tests : connexions réseau applicatives, subprocess et écritures hors artefacts interdits ; SQLite du corpus en lecture seule. Les tests étendus ont effectué 37 tentatives réseau et 76 tentatives d’accès aux ledgers/sessions protégés, toutes interceptées avant réalisation par les gardes. Zéro tentative d’écriture source et zéro subprocess dans les gardes terminées. Les self-pipes asyncio utilisent des paires locales standard préparées avant ces gardes, pas un service ni un POST HTTP. Les diagnostics natifs interrompus n’ont pas de bilan complet de garde et restent classés interrompus.

Contrôle de whitespace : `git diff --check` contre HEAD signale une ligne vide en fin de `french_grammar.py` déjà présente dans le WIP sauvegardé. Les deux différences avant/après de cette passe passent `git diff --no-index --check` ; le WIP initial n’a pas été nettoyé.

## 8. Limites et justification de P3_PARTIAL

1. Dans « Marie explique à Paul que Julien est parti », la sortie native choisit MARIER pour Marie et ne fournit aucun sujet à EXPLAIN. P3 conserve `NATIVE_SUBJECT_UNESTABLISHED`, le groupe Paul comme candidat destinataire et Julien dans le contenu natif ; il n’invente pas le rôle manquant de Marie.
2. Dans « Paul m’a dit : “Marie pense que Julien ment.” », Paul, la citation et le contenu de pensée sont distingués. Le détenteur de pensée Marie reste non établi pour la même raison en amont. La citation n’est jamais attribuée à U par défaut.
3. Les clitiques datifs et les groupes en à/au/aux sont conservés comme candidats de destinataire, sans éliminer artificiellement les lectures bénéficiaires ou autres ambiguïtés. Aucune identité générale n’est résolue pour lui/leur/il/elle.
4. Un narrateur est décrit lorsqu’un prédicat natif RACONTER porte un sujet ; les personnages et circonstances non établis restent UNKNOWN. Pas de moteur de narration ou d’interprétation littéraire.
5. La situation, le temps et le point de vue contextuels sont des déclarations sourcées, pas des observations vérifiées. Aucun profil durable ni autorité nouvelle.
6. Les vérifications sont locales et hors réseau. Aucune activation du service ni preuve de passage HTTP de ces nouveaux champs. La cognition, SENS/B6/B7/B11, C273/C274/C275, B8, KX108, Native Memory et Studio ne sont pas modifiés.

Le contrat P3 demandé exige une attribution correcte dans les niveaux de communication, pas seulement la présence de champs ou un nombre de PASS. Les rôles manquants dans les deux exemples obligatoires interdisent donc CLOSED_WITH_EVIDENCE. Les inventer dans P3 reproduirait une analyse grammaticale parallèle. Aucun élargissement P4–P7 n’a été réalisé.

## 9. Traçabilité et empreintes

Dossier externe de preuves : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\language_p3_20261104`.

| Source finale | SHA-256 |
|---|---|
| `app/semantic/lattice/french_grammar.py` | `cb2c88643fa054e88e71ab7074a479d6a9438698bee38a3d8105db5b8fbd2948` |
| `apps/obsidia_api/brody_user_expression_calibration.py` | `eeabdd90355769394038c54ebe016aa0d5d090d58c107ebdb5d6e31fbc618406` |
| `app/semantic/lattice/communication.py` | `04e4ebf0bd9398653f722329ce48babdd7f548ec08c7b9588c94a4b8f8075412` |
| `tests/test_language_communication.py` | `7f02b6114cee6902dc09380223d537d4ea41f545d195ee6542f4fac21888e5f0` |

Points d’entrée : `project_communication()` ligne 52, `organize_communication()` ligne 212, `validate_context()` ligne 30 dans `communication.py` ; `calibrate_session_expressions()` ligne 270 et `_organize_session_dialogue()` ligne 544 dans le module de calibration.

Artefacts clés : `red.xml`, `p3_first.xml`, `refinement_red.xml`, `p3_final.xml`, `baseline.xml`, `final.xml`, `grammar_scope.xml`, `sens.xml`, `batch_0.xml` à `batch_7.xml`, `INDEPENDENT_CHECKS_NORMALIZED.json`, `FINAL_EXAMPLES_NORMALIZED.json`, `FINAL_VERIFICATION.json`, sauvegardes et différences de sources. Les rapports historiques n’ont pas été modifiés.

## 10. État final et prochaine décision unique

- **P0_PRESERVED** : aucun changement des composants souverains ou des données canoniques ; aucun accès réseau applicatif réalisé par les tests gardés.
- **P1_PRESERVED** : 158 PASS, structures historiques conservées ; ajout descriptif P3 uniquement.
- **P2_PRESERVED** : 52 PASS ; références, versions et éligibilité préservées ; extension additive de sortie.
- **P3_PARTIAL** : intégration et mécanismes locaux démontrés ; attributions manquantes en amont empêchant la fermeture complète.

**FAIT** : raccord P3, tests RED puis correction, vérifications indépendantes et régressions hors réseau ; rapport et empreintes.

**PROUVÉ** : 35 PASS P3 ; P1/P2 210 PASS ; 33 contrôles séparés conformes ; mêmes verdicts 502/51, 250/20, 186/22 ; Studio et ses 1 537 fichiers inchangés.

**INCERTAIN** : identité des référents sans contexte suffisant, lecture nominale/verbe de Marie dans ces constructions, cause système de l’exception native pytest, passage du nouveau contrat dans un service exécuté.

**RESTANT — une seule prochaine décision** : cadrer une correction du mécanisme grammatical existant de désambiguïsation nom propre/verbe avant un prédicat fini, avec conservation des impératifs et des alternatives légitimes, puis rejouer les deux exemples P3. Pas de correction supplémentaire ni ouverture P4 automatique.

**STOP — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE — NO_PUBLICATION.**
