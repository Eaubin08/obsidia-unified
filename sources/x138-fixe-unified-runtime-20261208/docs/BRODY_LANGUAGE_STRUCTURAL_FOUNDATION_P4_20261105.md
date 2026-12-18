# Brody — Fondation P4 : déchiffrage structurel et élimination logique

5 novembre 2026 — APPLY ciblé / LANGUAGE / risque MEDIUM / NON_FREEZE.

**P0_PRESERVED — P1_CLOSED_WITH_EVIDENCE — P2_CLOSED_WITH_EVIDENCE — P3_CLOSED_WITH_EVIDENCE — P4_CLOSED_WITH_EVIDENCE.**

Cette clôture porte sur le contrat structurel borné et les constructions exercées, pas sur toute la langue française. Structure reconnue ≠ sens compris ; candidat compatible ≠ démontré ; référence source-borne ≠ vérité ; relation linguistique ≠ autorisation d’action. Aucun GREEN global, aucune intégration HTTP ni ouverture P5–P7.

## 1. État initial et objectif

Construire l’exploitation de l’organisation grammaticale du français : groupes, fonctions, dépendances, morphologies, accords et contextes déjà disponibles. Ne pas réduire le langage à une correction orthographique ou à des mots reconnus.

- Producteur : `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`.
- Branche : `feat/jarvis-advanced-obsidia-integration-v0` ; HEAD : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`. Le WIP existant est conservé ; HEAD seul ne représente pas les fichiers testés.
- Références : `docs/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P1_P2_FULL_CLOSURE_20261030.md`, `docs/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P3_FULL_CLOSURE_20261104.md` et `docs/BRODY_P1_P3_CHECKPOINT_REPRISE_20261104.md`.
- P3 antérieur : 50 PASS ciblés, 16 captures conservées et deux FAIL indépendants dossier/facture ; ces preuves ne sont pas transformées en résultats nouvellement exécutés.
- Grammaire avant P4 : `3e2cf2b5d0263056538b27fbf92e1acdaf56521f16bb12381e743814858901e3` (version après validation du delta P3).
- RED exécuté : API P4 absente, **0 PASS / 1 FAIL** (`red.xml`, ModuleNotFoundError). Référence affectée avant modification : **58 PASS / 0 FAIL**. Aucun inventaire général ni campagne 553/270 cas.

## 2. Composants réutilisés et changements exacts

| Fichier absolu | Modification |
|---|---|
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\french_grammar.py` | Extraction strictement équivalente de deux évaluations d’accord et de leurs descriptions existantes ; P1 appelle désormais ces helpers |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\structural_deciphering.py` | Nouveau projecteur P4 et adaptation des exclusions explicites P2 ; aucun tokenizer, dictionnaire ou moteur cognitif ajouté |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_language_structural_deciphering.py` | 33 contrôles contractuels sur constructions, provenance et frontières |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\docs\BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P4_20261105.md` | Présent rapport |

Fonctions/règles : `_assess_noun_adjective_agreement()`, `_assess_determiner_noun_agreement()`, `_NOMINAL_AGREEMENT_RULE_SPECS` extraits des expressions P1 existantes ; `_structural_language_projection()` les réutilise sans changer ses sorties testées. Nouveau `decipher_frame()` et `decipher_dialogue()` ; gardes `_check_boundary()` et filtrage de catégories `_is_pos()` ; aides locales `constraint`, `checked_mention`, `native_revision`.

P1 fournit nature_candidates/nature_analyses, groupes/head_candidates/head_selection/construction_candidates, dépendances, accords, alternatives, scopes et règle definitions. P2 fournit les mentions, candidats, exclusions, clarifications, sources, tours et versions. P3 fournit les références source-bornes et les niveaux de communication. Les fonctions P1/P2/P3 existantes sont réellement appelées, pas réimplémentées. Aucun corpus ni parser parallèle.

`_qualify_nominal_construction()` reste inchangé : une preuve positive de catégorie ou une sélection de tête ne rend pas toutes les autres lectures impossibles. Cette réserve détermine le contrat P4.

## 3. Contrat et frontières du projecteur

```python
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.structural_deciphering import decipher_frame, decipher_dialogue
frame = parse_utterance("Le chat poursuit le chien.")
projection = decipher_frame(frame)  # peut recevoir communication=<projection P3 native>
# contexte = decipher_dialogue(packet_calibration["dialogue_structure"])
```

Entrée frame : UtteranceFrame natif avec schema P1, original et SHA exact, boundary readonly/KX108_ONLY/memory_write=false. Une projection P3 fournie doit concerner la même expression et l’empreinte calculée avec le digest P3 existant. Les frontières contradictoires (vérité, autre autorité, publication, écriture mémoire) sont refusées.

Sortie `BRODY_STRUCTURAL_DECIPHERING_V0` : tokens et alternatives originaux, groupes/fonctions/refs natifs, prédicats, dépendances, accords natifs, ambiguïtés et contradictions sources, candidats d’affectation morphologique dans un GN, contraintes évaluées, raisons d’élimination, partitions `compatible_candidates`, `open_candidates`, `eliminated_candidates`, références P3 et provenance. Chaque candidat porte groupe/tête/lecture, portée et références de contraintes. Chaque contrainte porte rule_id, implementation, input_refs, statut et candidate_ref.

Les trois états sont distincts : `COMPATIBLE_NOT_PROVEN`, `OPEN_INSUFFICIENT_EVIDENCE`, `ELIMINATED`. Une absence d’information donne UNKNOWN/ouvert, jamais une impossibilité. Un candidat est éliminé seulement lorsqu’une règle d’accord P1 existante produit INCOMPATIBLE pour **cette affectation morphologique dans ce groupe natif**. Les autres catégories, sens, constructions et contextes ne sont pas invalidés globalement. Les candidats et les textes originaux ne sont pas supprimés.

Le résultat conserve PARTIAL si le P1 source est partiel, une ambiguïté/contradiction source existe, un accord natif est inconnu/incompatible ou une affectation reste insuffisamment contrainte. Même `STRUCTURAL_CONSTRAINTS_ASSESSED` ne remplace jamais la fermeture sémantique du frame. Le frame original, ses verdicts et C273/C274 ne sont pas modifiés.

Frontière commune : `readonly=true`, `decision_authority=KX108_ONLY`, `memory_write=false`, `canonical_write=false`, `verified_fact=false`, `semantic_resolution=false`, `execution_authorized=false`, `human_review_required=true`, `publication_permitted=false`. Il n’existe aucun writer, entraînement, appel Qwen ni exécution d’action dans P4.

## 4. ENTRÉE → STRUCTURE → CONTRAINTES → ÉLIMINATION → RÉSULTAT → INCERTITUDE

| Entrée / capacité | Structure et contraintes réutilisées | Élimination / résultat réel | Incertitude conservée |
|---|---|---|---|
| Le maviron transporte trois nérules. | Groupes P1 Le maviron SUBJECT, trois nérules DIRECT_OBJECT ; morphologies absentes | Aucune élimination injustifiée, trois affectations restent ouvertes | maviron/nérules lexicalement inconnus ; le noyau quantifié P1 demeure imparfait (voir limites) |
| Une torbule traverse le seluron. | Deux GN natifs et rôles de la dépendance au prédicat | Deux affectations ouvertes, aucune propriété fictive | Genre/nombre lexicaux et sens non établis |
| Le chat poursuit le chien / Le chien poursuit le chat | Relations SUBJECT/DIRECT_OBJECT avec leurs prédicats et spans | La fonction change avec l’ordre des groupes, pas collection de mots | Aucun fait du monde sur une poursuite |
| Le grand chien noir regarde la maison. | Candidats de tête et morphologies P1 ; accords déterminant/nom et nom/adjectifs | Affectations compatibles conservées ; la sélection native chien est transportée sans suppression des autres analyses | Soutien positif ne prouve pas l’impossibilité de toute substantivation |
| Les chien arrivent. | Les impose pluriel dans la règle P1, lecture chien singulier | Affectation incompatible éliminée avec règle et entrées identifiables | Le frame source n’est ni réparé ni déclaré sémantiquement fermé |
| Le grande chien noire regarde la maison. | Candidats de GN confrontés aux accords natifs | Trois affectations éliminées dans le groupe sujet ; aucune invention de lecture corrigée | Pas de correction orthographique ni de phrase remplacée |
| Le blanc rouge arrive. | Deux têtes morphologiques natives | Deux affectations restent compatibles, choix absent | Ambiguïté légitime visible |
| Préparez-vous le document ? | Sujet pronominal natif d’inversion et complément distinct | Groupes et dépendances conservés sans ordre SVO imposé | Question/action non autorisée par P4 |
| Le robot qui prépare la réponse transporte le dossier. | Relations et groupes relatifs imbriqués P1 | Dépendances de chaque proposition conservées | Aucune causalité ni information lexicale supplémentaire |
| à Nadia, pas à Paul | PP/NP elliptiques et contraste P1 | Groupes transportés ; aucun prédicat écrit inventé | Destinataire/référent réel non certifié |
| Directeur/responsable → il → clarification | Candidats et révisions P2 | Exclusion explicite source-borne réutilisable, jamais élimination par simple rang/probabilité | Avant précision ambiguïté ouverte, conflits persistants |
| Marie explique à Paul : « Je reviendrai. » | Référence je et locuteur du niveau cité fournis par P3 | Référence locale sourcée transportée, pas nouveau résolveur de locuteur | Identité non authentifiée, sémantique non résolue |

Les sorties intégrales sont conservées dans P4_FINAL_EXAMPLES.json et P4_DIALOGUE_EXAMPLE.json. Toutes les phrases sont des fixtures publiques/synthétiques, pas des sessions privées.

### 4.1 Exemple réel d’élimination

```json
{
  "candidate": {
    "id": "candidate:1",
    "kind": "NOMINAL_MORPHOLOGICAL_ASSIGNMENT",
    "group_ref": "g4",
    "head_token_ref": "t2",
    "head": "chien",
    "morphology": {
      "surface_form": "chien",
      "lemma": "chien",
      "lang": "fr",
      "pos": "noun",
      "mood": "",
      "tense": "",
      "person": "",
      "number": "sg",
      "gender": "masc",
      "morpho_tag": "noun;;;;sg",
      "source_id": "morphalou_3_1",
      "verified_fact": false
    },
    "reading_ref": "t2/nature_analyses/0",
    "modifier_token_refs": [],
    "native_selection_support": true,
    "scope": "THIS_NATIVE_NOMINAL_CONSTRUCTION",
    "constraint_refs": [
      "constraint:1"
    ],
    "elimination_refs": [
      "constraint:1"
    ],
    "verified_fact": false,
    "semantic_resolution": false,
    "lexical_status": "ATTESTED",
    "status": "ELIMINATED"
  },
  "elimination_constraints": [
    {
      "id": "constraint:1",
      "candidate_ref": "candidate:1",
      "rule_id": "written_determiner_and_corpus_noun_alternatives",
      "status": "INCOMPATIBLE",
      "input_refs": [
        "t1",
        "t2/nature_analyses/0"
      ],
      "implementation": "app/semantic/lattice/french_grammar.py::_assess_determiner_noun_agreement",
      "verified_fact": false,
      "semantic_resolution": false
    }
  ]
}
```

Les indices de lecture pointent les nature_analyses natives, et les rule_ids renvoient aux règles existantes, non à une appréciation probabiliste.

## 5. P2 et P3 : contexte sans invention

`BRODY_DIALOGUE_DECIPHERING_V0` copie les candidats, interprétations et versions P2. Une exclusion n’est exposée que si P2 possède une clarification SOURCE_BOUND_REFERENCE_INTERPRETATION et une révision cohérente avec la relation native : source/tour/hash/frame, mentions positives/rejetées, cible antérieure, ordre, éligibilité, émetteur/session/scope/perspective. Un candidat simplement non sélectionné demeure disponible. Une clarification sans preuve, étrangère, contradictoire, à hash modifié ou dépourvue de révision ne permet aucune exclusion.

Pour le dialogue enregistré : avant précision, 0 exclusion ; après précision, 1 exclusion explicitement sourcée. Versions par préfixe et originaux préservés. Le contrôle de deux clarifications concurrentes garde CONFLICTING_CLARIFICATIONS, sans dernier-écrit-gagnant.

Ce port consomme des structures **internes P2**. Les recoupements de provenance détectent les incohérences testées ; ils ne sont pas une authentification cryptographique d’un graphe entièrement fabriqué. Aucun client HTTP n’est autorisé par ce port à présenter un dictionnaire arbitraire comme preuve souveraine.

P3 : `communication_references` conserve les bindings et leurs niveaux tels que produits par project_communication ; les référents restent SOURCE_MENTION ou DECLARED_IDENTITY, pas des personnes vérifiées. Le P4 n’identifie pas de locuteur par capitalisation ou proximité. Une dépendance native ambiguë, notamment certains emplois de Marie dit, ne devient pas résolue par P4.

## 6. Vérifications réellement exécutées

| Vérification | Avant / préparé | Source appliquée |
|---|---|---|
| Contrôle RED API manquante | 0 PASS / 1 FAIL | Capacité ensuite implémentée |
| Contrats P4 première préparation | 25 PASS / 0 FAIL ; résultats INITIAL_* conservés | Non présentés comme nouvelle exécution productrice |
| Contrats P4 renforcés par revue | 33 PASS / 0 FAIL | **33 PASS / 0 FAIL / 0 ERROR / 0 SKIP** |
| Compatibilité affectée P1/P2/P3 | 58 PASS / 0 FAIL | **58 PASS / 0 FAIL**, mêmes 58 identifiants et verdicts |
| Captures P1 complètes à frontière JSON identique | 13 captures avant | **13/13 identiques** |
| Vérification indépendante sur formulations inédites | Revue statique avant application, deux gardes renforcées | **7 PASS / 0 FAIL**, trois SHA conformes à APPLIED.json |

La référence de 58 cas comprend 16 contrôles nominaux P1, 31 différentiels P1/P3, deux acceptations naturelles immuables, cinq cas de clarification/version/conflit P2 et quatre cas de parole/citation P3. Les nombres du préparé et de la source ne sont pas additionnés en un prétendu total unique. Aucun test historique ni attente d’acceptation modifié.

La revue indépendante a vérifié La chien arrive, deux inconnus inédits glanorqx/belurqx, les rôles chien/chat, Le rouge blanc, le refus d’un hash P2 altéré, l’immutabilité et le refus publication_permitted=true. La revue statique a confirmé l’équivalence de l’extraction P1 et demandé avant application le renforcement des barrières P2 et le transport des signaux PARTIAL.

Anomalie de l’outil de capture, conservée sans masquer : examples.log et les champs identical_p1 initiaux indiquent 0/13, parce que asdict(frame) en mémoire contient des tuples et le baseline JSON contient des listes. La comparaison des deux captures JSON complètes donne 13/13 égalités dans FRAME_EQUALITY_AUDIT.json. Aucun champ source n’a été supprimé pour obtenir cette égalité ; aucun test d’acceptation n’a été assoupli. Le test d’immutabilité native compare également le frame au deepcopy natif avant/après.

Gardes : zéro tentative réseau, subprocess, écriture source ou lecture de session privée durant les exécutions gardées. Corpus SQLite ouvert readonly ; écritures de test confinées aux artefacts. L’exécution indépendante a d’abord reçu un refus sandbox sur le cwd, avant les sondes, puis s’est terminée sous les mêmes gardes avec accès autorisé.

## 7. Régressions historiques et limites

- **Non réexécutés** : grammaire 250 PASS / 20 FAIL ; SENS/B6/B7 203 PASS / 5 FAIL ; régression étendue 502 PASS / 51 FAIL. Ces résultats restent des références historiques, pas la certification globale de ce build.
- Les deux FAIL historiques dossier/facture restent ouverts : la frame correspondante est exactement égale avant/après et garde FACTURER sans contraste attendu. P4 ne prétend pas réparer cette grammaire ni rendre possible toute correction textuelle.
- Le GN trois nérules est bien complément dans le cas demandé ; P1 transporte toutefois le noyau natif trois. P4 le conserve comme slot insuffisamment contraint, sans prétendre avoir identifié nérules comme noyau ou lui avoir appris un sens. Aucune extension des quantifieurs ajoutée pour embellir le résultat.
- L’élimination morphologique est limitée aux accords attestés dans les GN et aux exclusions source-bornes déjà qualifiées par P2. Les autres morphologies, la conjugaison et les relations sont transportées depuis P1 ; aucun catalogue général de contraintes verbales ni logique cognitive générale créé.
- Corpus absent ou preuves insuffisantes : candidats ouverts, aucune acquisition lexicale implicite. Un choix P1 ou une définition de catégorie ne suffit pas pour éliminer toutes les alternatives.
- L’API P4 Python native est utilisable explicitement ; elle n’a pas été raccordée au responder HTTP Brody, à Studio ou à un writer mémoire. Aucun statut runtime réseau ou qualité de publication n’est revendiqué.
- Les rôles P3, références P2 et indices grammaticaux ne sont pas des faits du monde. La validation des frontières ne remplace pas KX108 et n’authentifie pas cryptographiquement des données arbitraires.

## 8. Matrice des dix critères P4

| Critère | Preuve / conclusion bornée |
|---|---|
| 1. Candidats natifs | tokens/nature_analyses, groupes/head_candidates et mentions P2 réutilisés ; données originales copiées sans suppression |
| 2. Règles exploitées | Les deux règles d’accord P1 sont appelées par P1 et P4 ; aucune nouvelle grammaire |
| 3. Éliminations justifiées | Affectations incompatibles reliées aux contraintes, règles, lectures et tokens ; négatifs accords et La chien indépendants |
| 4. Candidats compatibles conservés | Partitions distinctes compatible / ouvert / éliminé ; inconnus non présentés comme compatibles démontrés |
| 5. Ambiguïtés légitimes | blanc/rouge, rouge/blanc indépendant, conflits P2 et alternatives morphologiques maintenus |
| 6. Mots inconnus | Deux cas contractuels et deux mots inédits indépendants fournissent des fonctions sans sens fictif ; limite quantifiée explicite |
| 7. Relations sujet/verbe/objet | Groupes et dépendances natifs, permutation chat/chien contrôlée et vérifiée indépendamment |
| 8. Inversions / complexes | Question inversée, relative, groupes avec plusieurs adjectifs et ellipse couverts par les contrôles |
| 9. P1/P2/P3 préservés | 13 captures complètes identiques, 58 cas mêmes verdicts avant/après, P2/P3/primitives et tests historiques aux mêmes SHA |
| 10. Vérification indépendante | Revue statique puis sept sondes indépendantes sur code appliqué, gardes à zéro ; avis de clôture bornée sous empreintes finales |

## 9. Empreintes finales et préservation P0

| Fichier livré | SHA-256 testé |
|---|---|
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\french_grammar.py` | `3e4cc8ba68953af4893edfe3467535552feb5c7f32da23588791837adca98e8d` |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\structural_deciphering.py` | `ad5d6aedca3275b97f1c8d35b5b662eb510fc9b9bf152798352769a283ca9031` |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_language_structural_deciphering.py` | `1710b2fce5fdb063056fde6a6ec47d8f4c52024fdaa485ec88ed2269a54abc7f` |

P1 est préservé sur les sorties contrôlées malgré l’extraction de helpers, avec diff exact P1_RULE_EXTRACTION.diff. Primitives, communication/P3, calibration/P2 et les quatre tests historiques contrôlés sont inchangés. Le WIP antérieur a été vérifié par empreintes avant application ; aucun écrasement, reset, stash ou nettoyage.

Studio : **69 fichiers suivis contrôlés inchangés**, manifeste exact inchangé (`e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`). Les 1 537 empreintes conformes restent la preuve de la passe précédente, non une nouvelle vérification exhaustive exécutée pendant P4. Aucun transfert ou écriture Studio. Aucun changement du kernel, B8, C273/C274, B6/B7/B11, de la mémoire canonique ni de la configuration de service. La préservation ne signifie pas audit binaire exhaustif de tout dépôt externe.

## 10. Preuves et reprise

Racine absolue : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\BEFORE.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\GIT_BEFORE_APPLY.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\APPLIED.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\P1_RULE_EXTRACTION.diff`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\red.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\INITIAL_prepared.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\prepared.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\p4.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\compat_before.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\compat_after.xml`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\P1_BASELINE_FRAMES.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\P4_FINAL_EXAMPLES.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\P4_DIALOGUE_EXAMPLE.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\FRAME_EQUALITY_AUDIT.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\FINAL_VERIFICATION.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\INDEPENDENT_P4_REVIEW_RESULTS_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\INDEPENDENT_P4_REVIEW_GUARD_20261105.json`.
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p4_structural_20261105\independent_p4_review_20261105.py`.

Les scripts runner.py, capture_baseline.py, capture_final_examples.py, compare_canonical_frames.py et final_verify.py sont conservés avec les gardes et logs. Ne pas relancer les campagnes déjà terminées et ne pas réappliquer apply_p4.py : il refuse l’écrasement des nouveaux fichiers. En cas de reprise, lire ce rapport et FINAL_VERIFICATION.json, puis comparer les SHA avant toute décision.

**FAIT** — projecteur P4 natif, deux règles P1 partagées, exclusions P2 source-bornes et références P3 transportées.

**PROUVÉ** — 33 PASS sur source, 58 PASS avant/après sans changement de verdict, 7 sondes indépendantes PASS ; 13 captures JSON complètes identiques ; frontières et provenance testées.

**INCERTAIN / LIMITÉ** — langue générale, sens des inconnus, quantifieurs et défauts historiques, authenticité de graphes intégralement forgés, runtime HTTP de cette version.

**RESTANT** — aucun blocage démontré du contrat P4 borné ; défauts hors couverture restent visibles. Aucune suite P5/P6/P7 lancée. Toute extension nécessitera une mission distincte.

**P0_PRESERVED — P1_CLOSED_WITH_EVIDENCE — P2_CLOSED_WITH_EVIDENCE — P3_CLOSED_WITH_EVIDENCE — P4_CLOSED_WITH_EVIDENCE.**

**STOP — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE — P5–P7 NON AUTORISÉS.**
