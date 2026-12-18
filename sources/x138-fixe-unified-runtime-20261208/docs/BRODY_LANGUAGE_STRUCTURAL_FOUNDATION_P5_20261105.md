# Brody — P5 : modificateurs linguistiques et portée logique

5 novembre 2026 — APPLY ciblé / LANGUAGE / STRUCTURAL MEANING / risque MEDIUM / NON_FREEZE.

**P0_PRESERVED — P1_CLOSED_WITH_EVIDENCE — P2_CLOSED_WITH_EVIDENCE — P3_CLOSED_WITH_EVIDENCE — P4_CLOSED_WITH_EVIDENCE — P5_PARTIAL.**

Le build P5 est appliqué et ses fonctions descriptives sont testées. La clôture est refusée : **quatre acceptations obligatoires restent FAIL**. Les distinguer des trois FAIL de la référence native, déjà présents avant cette passe. Aucun GREEN global, aucun P6/P7.

## 1. État initial et réutilisation

- Dépôt : `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0` ; branche `feat/jarvis-advanced-obsidia-integration-v0` ; HEAD `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa` ; WIP préexistant conservé et décrit dans GIT_BEFORE.json.
- Références : rapports P1/P2, P3 et `docs/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P4_20261105.md` ; leurs clôtures restent bornées à leurs contrats. Pas de nouvel audit global.
- Référence P4 conservée : 33 PASS, 58 cas comparables, sept contrôles indépendants, 13 captures ; ces nombres ne sont pas présentés comme des réexécutions complètes pendant P5.
- Structures réutilisées : PredicateUnit, UtteranceFrame, OperatorScopeRef et relation_members ; opérateurs négatifs natifs, modalities/pragmatic/tense_aspect/role/realized ; _negates_operator et drafts P1 ; nature_analyses morphologiques ; project_communication/digest P3 ; decipher_frame/decipher_dialogue P4.
- Les ressources natives conservent déjà NOT_REQUIRED, FORBIDDEN, ASKED/INDIRECT_REQUEST, HYPOTHETICAL, conditions, buts, contraste et temporalité. Elles ne fournissent pas toutes les distinctions demandées. SUBJ ne peut pas être reconstitué depuis tense_aspect=PRESENT : les candidats de mode viennent du corpus morphologique existant.

## 2. Fichiers et fonctions modifiés

| Chemin absolu | Changement |
|---|---|
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\french_grammar.py` | _structural_language_projection : ajout seulement de meaning_operator_bindings depuis les drafts natifs ; aucune modification des unités, pragmatiques, contraintes ou fermeture |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\meaning_modifiers.py` | Nouveau project_meaning_modifiers ; helpers locaux de portée/clauses et construction des opérateurs descriptifs |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_language_meaning_modifiers.py` | 32 contrôles des capacités implémentées et frontières |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_p5_required_capabilities.py` | Quatre acceptations obligatoires strictes, toutes FAIL conservées |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\docs\BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P5_20261105.md` | Présent rapport et carte de reprise |

Le changement P1 est une instrumentation additive, pas une nouvelle grammaire. _negates_operator(clause.toks,draft) distingue déjà négation du modal et négation de l’infinitif. Il ne détecte pas seul une négation : l’appel n’est interprété qu’après polarity=negative, negation_confirmed, absence de ne explétif/restriction et absence de portée native ouverte. Chaîne positive : NONE ; preuve insuffisante/double portée : UNKNOWN et alternatives. Les spans du modal et du contenu et la provenance du calcul sont conservés.

Les modes restent des candidats morphologiques sourcés, avec selected_mood seulement si le jeu de candidats est unique. Aucune nouvelle conjugaison, aucun entraînement, parser parallèle, writer ou moteur cognitif.

## 3. Contrat P5

```python
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.meaning_modifiers import project_meaning_modifiers
frame = parse_utterance("Paul peut ne pas partir.")
result = project_meaning_modifiers(frame)
```

Entrée : UtteranceFrame natif. P3/P4 peuvent être fournis explicitement, mais doivent correspondre à la même expression et aux mêmes empreintes P1/P3. La frontière P1, celle du frame et celles de P3/P4 sont contrôlées. Un contexte P2 optionnel est transporté via decipher_dialogue après correspondance du tour et du hash de l’expression ; aucun changement de modalité n’est déduit d’une préférence utilisateur. Ce port reste interne, sans authentification cryptographique de graphes intégralement forgés.

Sortie `BRODY_LANGUAGE_MEANING_MODIFIERS_V0` :

- contents : identifiant, unité native intacte, niveau P3, statut de l’assertion linguistique, modes morphologiques, marqueur realized natif conservé comme marqueur et non comme observation.
- operators : kind, expressed_relation, scope (unit_refs/group_refs/enunciation_refs/status), source_rule, alternatives/incertitude, empreintes, source/target natifs pour les relations.
- native_operator_bindings, native_relations, native_constraints, native_closure/blockers, contradictions et ambiguïtés P1/P4 conservés.
- world_fact_established=false, actually_observed=false, system_order=false, validated_causal_proof=false, permission_granted=false ; aucune réponse inférée aux questions.
- readonly=true, decision_authority=KX108_ONLY, memory_write=false, canonical_write=false, execution_authorized=false, human_review_required=true, publication_permitted=false.

Le statut NATIVE_BOUND d’une portée signifie liée au graphe source, **pas** analyse sémantique correcte de toute la phrase. Un mauvais endpoint natif n’est pas corrigé par ce mot ; le test condition/Marie en montre précisément la limite. Un résultat NATIVE_MODIFIERS_PROJECTED ne ferme pas le contrat P5 ni la sémantique du frame.

P5 consomme P4 : vérification des empreintes, groupes et ambiguïtés, contraintes et éliminations existantes ; il n’ajoute pas de résolveur arbitraire d’analyses. Les rattachements absents restent ouverts. Les scopes des modaux proviennent directement du calcul P1 existant.

## 4. ENTRÉE → P1 → OPÉRATEUR → PORTÉE → RELATION → INCERTITUDE

| Famille / entrée | Structure P1 / opérateur | Portée et relation produites | Incertitude / limite |
|---|---|---|---|
| Tu dois partir / Tu ne dois pas partir | modality=OBLIGATION ; pragmatic natif REQUESTED/FORBIDDEN | OBLIGATION / PROHIBITION descriptives, liées à la prédication | Aucune permission ni ordre système |
| Il n’est pas obligatoire de lancer P | NOT_REQUIRED natif | ABSENCE_OF_OBLIGATION, jamais PROHIBITION | Les missing/closure natifs restent présents ; trois tests H16 ont déjà des FAIL avant P5 |
| Paul ne peut pas partir / Paul peut ne pas partir | modal_tok et _negates_operator du draft | MODAL_OPERATOR + modalité niée / CONTENT + modalité positive | Ability et permission restent alternatives, pas autorisation |
| Ne peux-tu pas lancer P ? | INDIRECT_REQUEST et negated_speech_act_open | QUESTION et possible demande conservées ; request_content_positive réutilisé | Jamais interdiction déduite de la seule négation |
| Qui arrive ? / Pourquoi Paul part-il ? | ASKED et groupes/fonctions liés au predicate_ref | Cible sujet quand P1 la fournit ; fonction WH inconnue sinon | Pas de réponse ni de cause inventée |
| Si Paul arrive, Nadia partira / variantes temporelles | CONDITIONS natif ; HYPOTHETICAL et temps/modes | Condition et endpoints sources ; contenus non établis | Le cas Marie demandé reste erroné nativement et FAIL |
| Il faut que Paul parte | NEED/WANTS natifs et nature_analyses du token parte | NATIVE_REQUIREMENT et candidats subjunctive | Ne pas transformer ce mode en événement réalisé ni confondre tous les besoins avec une obligation |
| Je souhaite que Marie réussisse | EMBEDS que_unresolved_governance | Complément et modes transportés | La gouvernance native non résolue n’est pas remplacée par un désir prouvé |
| Ferme la porte / Paul dit : « Ferme la porte. » | IMPERATIVE et appartenance native au niveau P3 | INJUNCTION descriptive au bon niveau | Citation ≠ ordre à Brody ; rôle natif ambigu conservé |
| Comme cette porte est lourde ! | Punctuation P1, contenu copulaire non analysé | EXCLAMATION_MARKER, alternatives exclamation/emphase, portée ouverte | Pas de proposition BE inventée ; compréhension expressive non fermée |
| Paul part parce que… / … donc… | CAUSES avec evidence car/donc | EXPRESSED_CAUSE / EXPRESSED_CONSEQUENCE orientées selon la relation native | validated_causal_proof=false ; aucune preuve causale réelle |
| Paul part pour que… | EMBEDS et cible role=PURPOSE | PURPOSE ; contenu prospectif | Ni résultat ni cause vraie |
| … mais… / … puis… | CONTRASTS / PRECEDES | OPPOSITION / TEMPORAL_PRECEDENCE | Succession n’ajoute aucune causalité |
| à Nadia, pas à Paul | Dépendance CONSTITUENT_NEGATION P1 | Groupe négatif sans événement synthétique | Pas de portée de destinataire décidée par P5 |

Les formes interrogatives inversées et est-ce que utilisent ASKED/INDIRECT_REQUEST natifs ; les marqueurs WH viennent des ensembles existants et les fonctions des groupes P1. Les références relatives d’une proposition imbriquée ne sont pas choisies comme cibles du niveau englobant par simple présence de qui.

## 5. Représentations réellement enregistrées

```json
{
  "input": "Tu ne dois pas partir.",
  "operators": [
    {
      "kind": "MODALITY",
      "relation": "PROHIBITION",
      "scope": {
        "kind": "PREDICATION",
        "unit_refs": [
          "u1"
        ],
        "group_refs": [
          "g3"
        ],
        "enunciation_refs": [
          "actual"
        ],
        "status": "NATIVE_BOUND",
        "interpretation": "NATIVE_GRAPH_ONLY_NOT_FACTUAL"
      },
      "alternatives": []
    },
    {
      "kind": "NEGATION",
      "relation": "NEGATED_LINGUISTIC_CONTENT",
      "scope": {
        "kind": "MODAL_OPERATOR",
        "unit_refs": [
          "u1"
        ],
        "group_refs": [
          "g3"
        ],
        "enunciation_refs": [
          "actual"
        ],
        "status": "NATIVE_BOUND",
        "interpretation": "NATIVE_GRAPH_ONLY_NOT_FACTUAL"
      },
      "alternatives": []
    }
  ],
  "content_statuses": [
    {
      "unit_ref": "u1",
      "enunciation_refs": [
        "actual"
      ],
      "assertion_status": "INJUNCTIVE_NOT_OBSERVED",
      "world_fact_established": false,
      "system_order": false
    }
  ]
}
```

```json
{
  "input": "Paul ne peut pas partir.",
  "operators": [
    {
      "kind": "MODALITY",
      "relation": "NEGATED_ABILITY_OR_PERMISSION",
      "scope": {
        "kind": "PREDICATION",
        "unit_refs": [
          "u1"
        ],
        "group_refs": [
          "g3"
        ],
        "enunciation_refs": [
          "actual"
        ],
        "status": "NATIVE_BOUND",
        "interpretation": "NATIVE_GRAPH_ONLY_NOT_FACTUAL"
      },
      "alternatives": [
        "INABILITY",
        "ABSENCE_OF_PERMISSION"
      ]
    },
    {
      "kind": "NEGATION",
      "relation": "NEGATED_LINGUISTIC_CONTENT",
      "scope": {
        "kind": "MODAL_OPERATOR",
        "unit_refs": [
          "u1"
        ],
        "group_refs": [
          "g3"
        ],
        "enunciation_refs": [
          "actual"
        ],
        "status": "NATIVE_BOUND",
        "interpretation": "NATIVE_GRAPH_ONLY_NOT_FACTUAL"
      },
      "alternatives": []
    }
  ],
  "content_statuses": [
    {
      "unit_ref": "u1",
      "enunciation_refs": [
        "actual"
      ],
      "assertion_status": "SOURCE_ASSERTION_NOT_VERIFIED",
      "world_fact_established": false,
      "system_order": false
    }
  ]
}
```

```json
{
  "input": "Ne peux-tu pas lancer P ?",
  "operators": [
    {
      "kind": "QUESTION",
      "relation": "CONTENT_QUERIED",
      "scope": {
        "kind": "PREDICATION",
        "unit_refs": [
          "u1"
        ],
        "group_refs": [
          "g3"
        ],
        "enunciation_refs": [
          "actual"
        ],
        "status": "NATIVE_BOUND",
        "interpretation": "NATIVE_GRAPH_ONLY_NOT_FACTUAL"
      },
      "alternatives": [
        "QUESTION",
        "POSSIBLE_REQUEST"
      ]
    },
    {
      "kind": "MODALITY",
      "relation": "NEGATED_ABILITY_OR_PERMISSION",
      "scope": {
        "kind": "PREDICATION",
        "unit_refs": [
          "u1"
        ],
        "group_refs": [
          "g3"
        ],
        "enunciation_refs": [
          "actual"
        ],
        "status": "NATIVE_BOUND",
        "interpretation": "NATIVE_GRAPH_ONLY_NOT_FACTUAL"
      },
      "alternatives": [
        "INABILITY",
        "ABSENCE_OF_PERMISSION"
      ]
    },
    {
      "kind": "NEGATION",
      "relation": "NEGATED_LINGUISTIC_CONTENT",
      "scope": {
        "kind": "MODAL_OPERATOR",
        "unit_refs": [
          "u1"
        ],
        "group_refs": [
          "g3"
        ],
        "enunciation_refs": [
          "actual"
        ],
        "status": "NATIVE_BOUND",
        "interpretation": "NATIVE_GRAPH_ONLY_NOT_FACTUAL"
      },
      "alternatives": []
    }
  ],
  "content_statuses": [
    {
      "unit_ref": "u1",
      "enunciation_refs": [
        "actual"
      ],
      "assertion_status": "INTERROGATED",
      "world_fact_established": false,
      "system_order": false
    }
  ]
}
```

```json
{
  "input": "Paul dit : « Ferme la porte. »",
  "operators": [
    {
      "kind": "INJUNCTION",
      "relation": "LINGUISTIC_INJUNCTION",
      "scope": {
        "kind": "PREDICATION",
        "unit_refs": [
          "u2"
        ],
        "group_refs": [
          "g6"
        ],
        "enunciation_refs": [
          "quote:11"
        ],
        "status": "NATIVE_BOUND",
        "interpretation": "NATIVE_GRAPH_ONLY_NOT_FACTUAL"
      },
      "alternatives": []
    }
  ],
  "content_statuses": [
    {
      "unit_ref": "u1",
      "enunciation_refs": [
        "actual"
      ],
      "assertion_status": "SOURCE_ASSERTION_NOT_VERIFIED",
      "world_fact_established": false,
      "system_order": false
    },
    {
      "unit_ref": "u2",
      "enunciation_refs": [
        "quote:11"
      ],
      "assertion_status": "INJUNCTIVE_NOT_OBSERVED",
      "world_fact_established": false,
      "system_order": false
    }
  ]
}
```

Les 32 représentations complètes et frames exacts sont dans P5_EXAMPLES.json. Les contrastes sur le verbe inédit venir sont conservés par la vérification indépendante. Toutes les entrées sont des fixtures explicites, pas des sessions privées ni des faits appris.

## 6. Quatre acceptations obligatoires — FAIL non masqués

| Acceptation | Première frontière native observée | Conséquence P5 |
|---|---|---|
| Tu n’es pas obligé de partir → absence d’obligation | OBLIGER participe négatif, PAST/realized=true natifs, sans modality ; EMBEDS prep+inf vers PARTIR | P5 transporte la négation et le complément ; ne prouve pas une relation ABSENCE_OF_OBLIGATION |
| Il est nécessaire de lancer P → nécessité et contenu justifié | EXECUTE EMBEDDED sous infinitive_under_unrecognized_governor, missing conservés ; contrat H16 tient déjà la nécessité hors OBLIGATION | Aucune NECESSITY à portée native démontrée ; aucun raccourci vers OBLIGATION |
| Bien que Paul soit fatigué, il continue → concession | Pas de relation concessive native ; complement_governor_lost ou contenu non analysé selon la variante | P5 n’invente pas CONCESSION depuis une opposition ou un mot isolé |
| Si Paul arrive, Marie partira → condition ciblant PARTIR | P1 produit ARRIVER, MARIER impératif et PARTIR ; CONDITIONS cible MARIER | Le endpoint source est conservé ; le déplacer silencieusement sur PARTIR contournerait P1/P4 |

Les quatre attentes restent dans tests/test_p5_required_capabilities.py, sans xfail, skip ni assouplissement. Elles échouent à l’identique sur le préparé et la source appliquée. Ce sont des capacités requises non démontrées, pas des succès de refus ni des PASS de diagnostic. Elles imposent **P5_PARTIAL**. Les variantes de contrôle avec Nadia ne servent pas à masquer le cas Marie, conservé séparément.

La première dépendance de reprise est la qualification native de l’état d’obligation/passif : les représentations participiales/adjectivales déjà existantes doivent être examinées avant toute nouvelle règle. P5 ne doit pas trancher un état contre un événement par simple plausibilité. Les autres lacunes exigent également des structures natives justifiées ; aucune réparation grammaticale supplémentaire n’a été engagée pendant cette passe.

## 7. Tests et comparaison

| Vérification | Résultat | Classe de preuve |
|---|---|---|
| RED API P5 absente | 0 PASS / 1 FAIL | Exécuté avant implémentation |
| Préparé initial | 31 PASS / 1 FAIL | Cible WH absente ; preuve INITIAL_* conservée |
| Préparé corrigé | 32 PASS / 0 FAIL | Portée modale et cible WH corrigées dans le seul préparé |
| Source P5 appliquée | **32 PASS / 0 FAIL** | Exécuté, sans modifier les tests historiques |
| Acceptations requises, préparé puis source | **0 PASS / 4 FAIL**, dans chaque état | Exécuté ; quatre lacunes contractuelles conservées |
| Référence ciblée avant build | **15 PASS / 3 FAIL** | Exécuté sur code initial de cette passe |
| Même référence après build | **15 PASS / 3 FAIL** | Exécuté, zéro changement de verdict/identifiant, zéro cas manquant ou ajouté |
| Vérification indépendante | **6 PASS / 0 FAIL** | Exécuté sur SHA appliqués ; ne ferme pas les quatre acceptations |
| Préservation frames | **32/32 identiques** sauf champ additif déclaré | Comparaison JSON complète, pas seulement nombre d’unités |

Les trois FAIL de référence sont test_obligation[Il est obligatoire de lancer P.-il], test_not_required[Il n’est pas obligatoire de lancer P.] et test_not_required[Il n’est pas nécessaire de lancer P.]. Les assertions de fermeture native échouaient avant P5 : aucune modification de leurs attentes et aucun attribuage erroné au build P5. Les listes exactes sont dans les XML/logs.

La revue statique indépendante a trouvé puis fait corriger la confusion entre modal négatif et contenu négatif : le test vérifie désormais aussi la relation de modalité et ses alternatives, pas seulement NEGATION.scope. Le FAIL WH a été corrigé en consommant les groupes/fonctions P1 : qui n’est pas simplement dans _WH_WORDS et possède un rattachement natif. Aucune règle particulière à une phrase de test n’a été ajoutée.

Les six sondes indépendantes confirment venir/modalité, citation d’injonction, temps sans cause, subjonctif sans observation, absence de nécessité distincte d’interdiction, question sans réponse et immutabilité. Les sources et gardes correspondantes sont conservées.

Gardes des exécutions : zéro tentative réseau, subprocess, écriture source ou lecture de sessions privées ; corpus SQLite readonly. Les écritures des harnais restent dans les artefacts. Aucun appel Brody/Qwen, POST, génération ou publication. Les anciennes références 250/20 grammaire, 203/5 SENS/B6/B7 et 502/51 étendue ne sont pas réexécutées ici.

## 8. Critères de fermeture P5

| Critère | Statut démontré |
|---|---|
| 1. Opérateurs issus des structures existantes | Démontré sur les opérateurs projetés, sans parser parallèle |
| 2. Portée représentée | Démontrée sur scopes natifs et drafts modaux ; portée manquante laissée ouverte |
| 3. Négations selon portée | Contraste modal/contenu et constituant démontré ; les états déontiques passifs restent une lacune |
| 4. Modalités différenciées | **PARTIEL** : obligation/interdiction/NOT_REQUIRED et alternatives ability/permission ; nécessité et absence d’obligation passive requises non démontrées |
| 5. Questions sans assertions du contenu | Démontré : INTERROGATED, aucune réponse ou fait inféré |
| 6. Hypothèses sans faits | Démontré pour la non-promotion ; la cible sémantique du cas Marie est néanmoins incorrecte nativement |
| 7. Modes sans nouveau conjugueur | Démontré via nature_analyses ; PRESENT non assimilé à indicative |
| 8. Relations entre propositions | **PARTIEL** : cause/conséquence/but/opposition/temps projetés ; concession absente et condition Marie incorrecte |
| 9. Citations et perspectives P3 | Démontré sur les contrôles couverts ; ordre cité jamais ordre à Brody |
| 10. Ambiguïtés ouvertes | Démontré : portées UNKNOWN, catégories modales alternatives, P4/P1 inchangés |
| 11. Sources et statut consultatif | Démontré : champs source, SHA, unités/niveaux ; aucune autorité ou vérité |
| 12. P0–P4 préservés | Hashes contrôlés, 32 frames sans changement hors overlay, même référence 15/3 ; pas GREEN global |

Les critères essentiels 4 et 8 ne sont pas satisfaits intégralement : aucun P5_CLOSED_WITH_EVIDENCE. Une implémentation de projection partielle ne vaut pas compréhension générale.

## 9. Préservation et empreintes

| Fichier livré | SHA-256 appliqué et testé |
|---|---|
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\french_grammar.py` | `e85ba5e6e40a678c5a24415c2085523313baddd683e603d2572ff1d408854fa4` |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\meaning_modifiers.py` | `f81a73c77411b84f339279393aba0e7cadfc68f59aa6df6e6d0cdb690cb6bb32` |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_language_meaning_modifiers.py` | `2f7cd0f1bcb076ee3c99b98e79fd6b789ba03995b66747fc5ea093b4388f38e1` |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_p5_required_capabilities.py` | `22eb6ed99c3dcae4ffc69d64ecf2cda7c49b9eb0f575d3a0a8e57fbac9af1628` |

P1_BINDINGS.diff décrit le seul changement de code P1 : export de meaning_operator_bindings. Les frames entiers sont identiques après retrait de cette **seule** clé nouvelle ; aucun effacement de marqueur, verdict ou alternative ne sert à la comparaison. Primitives, P4, P3, calibration/P2 et tests P4 contrôlés restent exactement aux SHA initiaux. Aucun changement KX108, C273/C274, B8, SENS/B6/B7/B11 ni writer. Le WIP concurrent est préservé par contrôle de hashes avant application et copie ciblée de fichiers ; aucun reset/stash/nettoyage.

Studio : les 69 fichiers suivis contrôlés restent inchangés, ainsi que le manifeste épinglé. La preuve antérieure 1 537 empreintes conformes est préservée ; aucune nouvelle vérification des 1 537 fichiers n’est revendiquée ici. Les services et configurations ne sont pas touchés. Le code reste non commité et non poussé, NON_FREEZE.

## 10. Preuves et carte de reprise

Racine absolue : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\BEFORE.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\GIT_BEFORE.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\before`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\APPLIED.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\P1_BINDINGS.diff`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\NATIVE_BASELINE.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\P5_EXAMPLES.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\P0_P4_FRAME_COMPARISON.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\red.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\INITIAL_prepared.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\prepared.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\prepared_required.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\p5.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\required.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\compat_before.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\compat_after.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\FINAL_VERIFICATION.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\INDEPENDENT_P5_RESULTS_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\INDEPENDENT_P5_GUARD_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\independent_p5_20261105.py`.

Les scripts runner.py, probe_native.py, capture_final.py et final_verify.py sont conservés. Aucun test ni commande de ce run n’est encore en cours. Ne pas réappliquer apply_p5.py : il refuse l’écrasement des fichiers nouveaux. Aucun environnement à reconstruire.

Premières commandes de reprise, sans test automatique :

```powershell
Get-Content -LiteralPath 'C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\docs\BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P5_20261105.md'
Get-Content -LiteralPath 'C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_meaning_20261105\FINAL_VERIFICATION.json'
Get-FileHash -Algorithm SHA256 -LiteralPath 'C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\french_grammar.py', 'C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\meaning_modifiers.py'
```

Priorité : traiter une seule dépendance native démontrée, d’abord l’attribution état/passif de l’obligation, en réutilisant les représentations participiales existantes. Les quatre acceptations demeurent les critères, pas des attentes à réécrire. Ne pas lancer cette correction ni une autre campagne à partir de ce rapport.

**FAIT** — projecteur descriptif P5 et export natif de portée appliqués ; défaut modal local et cible WH corrigés avant application.

**PROUVÉ** — 32 PASS, six sondes indépendantes PASS, référence 15/3 inchangée et 32 frames préservés hors addition.

**INCERTAIN / LIMITÉ** — quatre capacités requises FAIL ; sens des constructions non qualifiées, états passifs, concession et endpoint conditionnel ; aucun readiness runtime ni attestation factuelle.

**RESTANT** — fermer les quatre dépendances avec preuves natives avant toute clôture P5 ; P6/P7 non engagés.

**P0_PRESERVED — P1_CLOSED_WITH_EVIDENCE — P2_CLOSED_WITH_EVIDENCE — P3_CLOSED_WITH_EVIDENCE — P4_CLOSED_WITH_EVIDENCE — P5_PARTIAL.**

**STOP — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE — aucun POST, redémarrage, commit, push, merge, reset ou publication.**


## 11. Réparation ciblée des quatre acceptations — 2026-11-05
Cette section complète le verdict historique P5_PARTIAL ci-dessus, sans le réécrire. Périmètre : quatre capacités P5, projections grammaticales descriptives strictement nécessaires, aucun P6/P7. Aucun service, POST, modèle, publication ni mémoire canonique.
### Causes et modifications
1. Absence d’obligation passive : la construction copule + adjectif/participe + de + infinitif n’était pas qualifiée. `_meaning_construction_bindings()` consomme les clauses, lectures morphologiques attestées et unités déjà natives. Famille lexicale explicitement étendue à `obligé`, avec flexions issues du corpus ; `obligatoire` et `nécessaire` restent des familles distinctes. Une propriété négative produit ABSENCE_OF_OBLIGATION, jamais automatiquement PROHIBITION. Les lectures adjectivale/participiale restent dans les alternatives. Un événement « Paul a obligé Nadia… » et un participe quelconque ne suffisent pas.
2. Nécessité : même construction, mais relation NECESSITY avec référence de contenu infinitif unique. La négation de la copule est distincte de celle du contenu. Aucune unité sémantique ni fermeture canonique H16 n’est inventée : ces liaisons sont des témoins grammaticaux descriptifs exportés dans `meaning_property_bindings`, consommés par `project_meaning_modifiers()`. Une question reste INTERROGATED ; une polarité native inconnue reste ouverte.
3. Concession : `meaning_relation_bindings` relie les clauses natives distinctes, un marqueur concessif lexical identifié et une lecture subjonctive attestée. La construction préposée qualifiée est CONCESSION, pas CONDITION. Une postposition compatible avec adverbe + complétive reste CONNECTIVE_SCOPE_OPEN ; « Je sais bien que… » ne devient pas concession par simple présence des mots. Toute traversée de niveaux énonciatifs P3 reste OPEN.
4. Condition Marie/PARTIR : `_bare_nominal_subject_evidence()` omettait la virgule dans ses frontières de clause. Ajout de cette frontière au mécanisme existant, avec attestation nominale, casse et successeur fini compatibles. Aucun nom propre n’est codé dans la règle. MARIER reste disponible dans « Paul marie Nadia » et la véritable ambiguïté de « Marie porte le dossier » reste ouverte.
Fichiers source modifiés : `app/semantic/lattice/french_grammar.py`, `app/semantic/lattice/meaning_modifiers.py`. Nouveau test : `tests/test_p5_four_blockers_diff.py`. Les fichiers des 32 tests et des quatre acceptations sont inchangés octet pour octet.
### Résultats réellement exécutés
| État | PASS | FAIL | Portée |
|---|---:|---:|---|
| Acceptations historiques avant réparation | 0 | 4 | XML de la passe précédente conservé |
| Préparé initial : acceptations | 4 | 0 | prepared_required |
| Préparé initial : P5 | 32 | 0 | prepared |
| Préparé initial : contrastes | 16 | 0 | prepared_diff |
| Préparé final : citation/question | 2 | 0 | prepared_safety |
| Source finale : acceptations + P5 + contrastes | **54** | **0** | 4 + 32 + 18, source_final.xml |
| Compatibilité ciblée avant/après | **15** | **3** | 18 mêmes cas, aucun verdict changé |
Les trois FAIL H16 de fermeture canonique restent : obligation « Il est obligatoire de lancer P », absence d’obligation avec obligatoire, absence de nécessité avec nécessaire. Ils existaient avant ce lot ; leur maintien ne bloque pas le contrat P5 descriptif : une liaison opérateur–contenu ne prétend pas fermer l’assertion, autoriser une action ou lever un HOLD. Les tests exigent toujours f.closure et leurs attentes ne sont pas modifiées. Aucun GREEN global. Les références larges 250/20, 203/5 et 502/51 sont historiques, non réexécutées.
Comparaison complète de 32 frames : 29 identiques après retrait des seules clés additives déclarées (`meaning_operator_bindings`, `meaning_property_bindings`, `meaning_relation_bindings`). Trois différences intentionnelles concernent les conditions Marie au futur, conditionnel et composé : suppression de la fausse unité impérative MARIER, sélection nominale attestée et référence à PARTIR. Les différences de mentions, accords et acte de surface sont conservées dans FRAME_DELTA_DETAILS.json ; elles ne sont pas masquées comme une simple addition.
Gardes de source_final : zéro tentative réseau, subprocess, écriture source et lecture de session privée ; une connexion SQLite forcée readonly. Revue indépendante statique finale : aucun blocage supplémentaire après verrouillage citation et interrogation ; cette revue ne constitue pas une nouvelle exécution indépendante des suites.
### Critères de fermeture réexaminés
Les critères 1–3 et 5–7,9–11 restent couverts par les 32 contrôles inchangés. Critère 4 : obligation passive/absence et nécessité désormais démontrées par les acceptations et flexions contrastives. Critère 8 : concession distincte et condition ciblant PARTIR démontrées sans relation causale validée. Critère 12 : primitives, P4, P3, calibration/P2 et tests P4 aux empreintes initiales ; seul complément structurel P1 nécessaire explicité ci-dessus. Les trois anciennes fermetures H16 restent des limites connues, aucun nouveau FAIL dans la référence comparable.
### Empreintes finales
| Fichier | SHA-256 |
|---|---|
| `app/semantic/lattice/french_grammar.py` | `4295a903a14737c1a147acade5edaf09c1c8086a4afbcb95dbc25d5fed4e06f6` |
| `app/semantic/lattice/meaning_modifiers.py` | `339499767cd237b752081badb749d3eedbdfa7b4de675cee56f15dfe70f48dd3` |
| `tests/test_p5_four_blockers_diff.py` | `103d5b24ea634699fbcc489c462316021ba6fb7e2b13168c66bdccf510bfc665` |

Studio : 69 fichiers suivis comparés sans écart, manifeste exact inchangé ; aucune nouvelle certification des 1 537 fichiers déployés revendiquée. Le commit concurrent `92c1e13d4b7aa973aa3fb9b570aebf48c4822acc`, déjà présent sur GitHub, intègre les dépendances antérieures ; il n’est pas attribué à ce correctif. Les fichiers de travail sans rapport restent hors livraison.
### Limites, preuves et reprise
Concessions postposées ambiguës, états/événements participiaux concurrents et portées natives non uniques restent ouverts. P5 décrit des relations linguistiques : ce n’est ni une vérité factuelle ni une autorité d’exécution. P0–P4 préservés ; MEMORY_WRITE_HOLD et KX108_ONLY inchangés.
Preuves originales : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_blockers_20261105` (BEFORE.json, APPLIED.json, source_final.xml/log/guard, compat_final.xml/log, FINAL_VERIFICATION.json, FRAME_DELTA_DETAILS.json et diffs). Une copie documentaire portable des preuves ciblées accompagne la branche GitHub ; les preuves historiques originales ne sont pas modifiées. La validation du clone est décrite séparément dans `docs/REPRISE_PC_FIXE_P5_20261105.md`.
**P5_CLOSED_WITH_EVIDENCE** dans le périmètre descriptif couvert — pas de GREEN global ni de freeze. P6/P7 non ouverts. L’autorisation utilisateur ultérieure permet un commit/push ciblé sur branche dédiée et la préparation du PC fixe ; elle remplace seulement l’interdiction antérieure de commit/push.

### Vérification de reprise avant push

Clone de livraison séparé, corpus exact restauré depuis l’archive SHA-256 vérifiée, Python lancé avec `-I -B` : **54 PASS / 0 FAIL**, imports applicatifs exclusivement dans le clone, gardes réseau/subprocess/écriture hors artefacts/session privée à zéro pendant les tests. Le premier lancement de l’outillage portable s’était arrêté avant collection sur une initialisation readline/platform Windows ; le préchargement de la métadonnée OS avant les gardes et la désactivation du readline optionnel corrigent ce défaut de runner, sans changement du code ni des attentes P5. Preuves portables : `PORTABLE_CLONE_VERIFICATION.json`, `portable_clone.xml`.

Reprise sur PC fixe : lire `docs/REPRISE_PC_FIXE_P5_20261105.md`. Le code est clonable depuis la branche dédiée ; le corpus lexical exact, absent de Git, doit être copié séparément avec son archive et contrôlé. Aucun secret ni mémoire canonique à recopier.
