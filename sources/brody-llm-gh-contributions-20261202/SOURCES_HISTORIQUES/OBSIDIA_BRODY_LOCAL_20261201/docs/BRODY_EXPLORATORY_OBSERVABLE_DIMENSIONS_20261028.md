# Brody / SENS — exploration des dimensions observables — 2026-10-28

Mode APPLY / Layer CONNECTORS / Risque MEDIUM / validation hors réseau / NON_FREEZE.
Référence : obsidia-x108-proofs, worktree `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`, branche `feat/jarvis-advanced-obsidia-integration-v0`, HEAD `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa` + WIP conservé. Les empreintes des fichiers effectivement testés sont dans FINAL_VERIFICATION.json ; HEAD seul ne décrit pas cet état.

## Verdict
- EXPLORATORY_DIMENSIONS_SUPPORTED : axes/questions liés aux relations source, uniquement ; observabilité et métriques non établies.
- CONTEXTUAL_JUSTIFICATION : objectif PURPOSE et contraintes FORBIDS, unités/objets/spans canoniques conservés.
- MULTIPLE_PERSPECTIVES_PRESERVED : perspectives déclarées séparées, aucune priorité ni mesure inférée.
- CONSULTATIVE_V1_V2_OUTPUT : disponible hors réseau sur la question exacte et les contrôles contrastifs, sans POST.
- OPERATIONAL_PLAN_STATUS : service client HOLD ; aucune admission opérationnelle issue de l’exploration.
- FACTUAL_PROMOTION_REJECTED / NEGATIVE_GATES_PASS : 62 tests du nouveau contrat PASS.
- STUDIO_UNCHANGED : 3 803 fichiers contrôlés et déploiement de 1 537 fichiers conformes.

## Ce que le lot ajoute réellement
Le port exploratoire propose de se demander si l’on pourrait examiner les relations déjà présentes dans le brief. EXPLORATORY_OBSERVABLE_DIMENSION n’affirme pas qu’un indicateur observable a été trouvé : observable_property=null, method=null, observability_status=NOT_ESTABLISHED. Aucune mesure de satisfaction, délai ou coût n’est déduite du mot améliorer.
Les deux pistes service client sont l’examen de l’objectif améliorer son service client et l’examen de la contrainte ne pas perdre le contact humain. Elles sont justifiées comme questions par leur rôle dans la demande, pas par une causalité ou une connaissance métier vérifiée. Le résultat est une aide au cadrage, sans richesse informative métier nouvelle. Il ne débloque pas le plan opérationnel.

## Réutilisation et raccords
- SENS : parse_utterance, project_editorial_brief, semantic_closure, source_class et occurrence_projection. Les structures d’origine sont conservées ; aucune règle grammaticale modifiée.
- B6 : contextual_sens_entry et SENS_SITUATED_CONTEXT_V1 via le contrat prospectif existant. Les perspectives restent déclaratives, les alternatives et inconnues restent dans les snapshots.
- Critères : construct_observable_criteria reste inchangé dans ses règles d’admission. Son HOLD est conservé dans criterion_assessment ; aucun passage automatique exploration→critère.
- Qualification : qualificateur lexical existant, arguments canoniques et gardes readonly/KX108/canonical_write/allowed_to_act conservés. Une dépendance inconnue réellement utilisée interdit le port.
- Restitution : native_realization.realize_semantic_relation appelé depuis True Voice ; propositions et provenance de chaque phrase identifiables. Aucun modèle externe ni prose client ne fournit le texte.

## Deux modes source explicites, sans faux préfixe
La question exacte est testée sans ajout de Rédige. SENS identifie le sujet, le but et la contrainte, mais project_editorial_brief conserve editorial_intent=None et supported=False. Le port purement consultatif est un raccord nouveau de ce lot ; ce n’est pas une capacité de rédaction éditoriale précédemment validée.
Le mode question est reconnu avant composition : principale ASKED positive, but PURPOSE exactement lié, absence de WRITE/REQUEST/impératif/source rapportée et aucun prédicat indépendant extérieur à principale/but/contraintes FORBIDS liées. Il consomme les autorités existantes : classification PURE_RESPONSE, Router canonique ALLOW, préraisonnement readonly KX108, NORMAL_REASONING, absence de cibles/contradictions/risques/divergences et calibration canonique complète. Les assertions de réponse restent hypothétiques ; aucune autorité n’est produite par le raccord.
Le mode brief éditorial conserve son exigence DRAFT_AVAILABLE du compositeur existant avant restitution exploratoire. Dans les deux modes, C275 vérifie le nouveau texte. Une instruction RESOLVE_BEFORE_ASSERT, une dépendance inconnue, un HOLD/BLOCK ou une calibration indisponible maintient HOLD. Aucun refus éditorial n’est remplacé par un brouillon et aucun plan refusé n’est déclaré admis.
Le compositeur éditorial par défaut continue de refuser la question exacte sans intention éditoriale : DEFAULT_RAW_EDITORIAL_V1/V2.json. Les fonctions nouvelles ne sont pas raccordées à une route HTTP ou à Studio.

## Représentations service client effectivement construites
```json
[
  {
    "id": "axis:af30d37f5d3ea5352e7f",
    "status": "EXPLORATORY_OBSERVABLE_DIMENSION",
    "epistemic_status": "HYPOTHETICAL_NOT_VERIFIED",
    "observability_status": "NOT_ESTABLISHED",
    "observable_property": null,
    "method": null,
    "source_relation": {
      "unit_id": "u2",
      "lemma": "améliorer",
      "predicate": "AMÉLIORER",
      "subject": null,
      "objects": [
        {
          "head": "service client",
          "text": "son service client",
          "source_span": [
            64,
            82
          ],
          "reference": "LITERAL",
          "antecedent": null,
          "antecedent_unit": null
        }
      ],
      "polarity": "positive",
      "pragmatic": "EMBEDDED",
      "embedded_under": "u1",
      "role": "PURPOSE",
      "epistemic": "NOT_APPLICABLE",
      "predicate_class": "other",
      "purpose_host": "u1",
      "source_class": null,
      "span": [
        54,
        63
      ],
      "obliques": [],
      "factual_status": "BRIEF_RELATION_NOT_VERIFIED"
    },
    "source_object": {
      "head": "service client",
      "text": "son service client",
      "source_span": [
        64,
        82
      ],
      "reference": "LITERAL",
      "antecedent": null,
      "antecedent_unit": null
    },
    "perspective": {
      "id": null,
      "source_ref": null,
      "status": "UNSPECIFIED"
    },
    "justification": {
      "kind": "SOURCE_GOAL",
      "basis": "EXPLICIT_BRIEF_RELATION_NOT_WORLD_CAUSALITY",
      "unit_ref": "u2"
    },
    "unknowns": [
      "DEFINE_OBSERVABLE_PROPERTY",
      "DEFINE_METHOD",
      "DEFINE_COMPARISON",
      "VALIDATE_RELEVANCE_IN_DECLARED_PERSPECTIVE"
    ],
    "scope": "SOURCE_RELATION_QUESTION_ONLY"
  },
  {
    "id": "axis:4be1177ea90c4fd4bdd8",
    "status": "EXPLORATORY_OBSERVABLE_DIMENSION",
    "epistemic_status": "HYPOTHETICAL_NOT_VERIFIED",
    "observability_status": "NOT_ESTABLISHED",
    "observable_property": null,
    "method": null,
    "source_relation": {
      "unit_id": "u3",
      "lemma": "perdre",
      "predicate": "PERDRE",
      "subject": null,
      "objects": [
        {
          "head": "contact humain",
          "text": "le contact humain",
          "source_span": [
            95,
            112
          ],
          "reference": "PRESUPPOSED",
          "antecedent": null,
          "antecedent_unit": null
        }
      ],
      "polarity": "negative",
      "pragmatic": "FORBIDDEN",
      "embedded_under": null,
      "role": "NEGATED",
      "epistemic": "NOT_APPLICABLE",
      "predicate_class": "other",
      "purpose_host": null,
      "source_class": null,
      "span": [
        88,
        94
      ],
      "obliques": [],
      "factual_status": "BRIEF_RELATION_NOT_VERIFIED"
    },
    "source_object": {
      "head": "contact humain",
      "text": "le contact humain",
      "source_span": [
        95,
        112
      ],
      "reference": "PRESUPPOSED",
      "antecedent": null,
      "antecedent_unit": null
    },
    "perspective": {
      "id": null,
      "source_ref": null,
      "status": "UNSPECIFIED"
    },
    "justification": {
      "kind": "SOURCE_NEGATIVE_CONSTRAINT",
      "basis": "EXPLICIT_BRIEF_RELATION_NOT_WORLD_CAUSALITY",
      "unit_ref": "u3"
    },
    "unknowns": [
      "DEFINE_OBSERVABLE_PROPERTY",
      "DEFINE_METHOD",
      "DEFINE_COMPARISON",
      "VALIDATE_RELEVANCE_IN_DECLARED_PERSPECTIVE"
    ],
    "scope": "SOURCE_RELATION_QUESTION_ONLY"
  }
]
```
Les stades distincts sont EXPLORATORY_OBSERVABLE_DIMENSION, PROPOSED_OBSERVABLE_CRITERION, SELECTED_EVALUATION_CRITERION, ACTUAL_OBSERVATION et VERIFIED_RESULT. Les listes proposed_criteria, selected_criteria, actual_observations et verified_results du port exploratoire restent vides. Le diagnostic des critères préexistants est indépendant de cette chaîne : il ne représente pas une promotion d’un axe.

## Perspectives et alternatives
Entreprise, client, collaborateur et perspective non précisée ont été rejoués avec des contextes de test explicitement déclaratifs et sourcés. Leurs identités de contexte et de proposition restent séparées ; aucune fusion, vote, sélection de point de vue ou priorité économique n’est créée. Sans contexte, perspective_id reste None. L’acteur grammatical entreprise n’est pas transformé en observateur authentifié.
Une contradiction réelle dans le texte entraîne HOLD. Les lectures contextuelles indépendantes peuvent rester ouvertes sans devenir des critères sélectionnés. Les tests question + assertion indépendante ont révélé un défaut de portée (2 FAIL / 60 PASS), corrigé par ownership SENS strict. Les assertions étrangères restent présentes dans source_projection/criterion_assessment mais ne fournissent aucun axe. Les tests RED_scope.log et les traces initiales sont conservés.

## Textes natifs service client — question exacte
Brief : Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ?

### V1

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Une vérification pourrait porter sur « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas perdre le contact humain ».

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### V2

Est-ce qu'une vérification peut porter sur « améliorer son service client » ?

L’exploration viserait à préciser l’objectif « améliorer son service client ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas perdre le contact humain » ?

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

Ces textes sont restitués sans réécriture manuelle. Les expressions entre guillemets sont dérivées du lemme, de la polarité et de l’objet SENS ; elles ne sont pas des citations verbatim. La négation est conservée dans l’expression sémantique. Les phrases extérieures parlent d’une piste de vérification, jamais de la survenance de l’événement.
V2 change l’interrogation et l’ordre rhétorique ; cela ne prouve aucune capacité de planification ou connaissance supplémentaire. Le langage demeure répétitif et générique. Les résultats restent à établir, la méthode et la propriété sont encore à définir.

## Contrôles contrastifs
| Cas | Version | Restitution | Axes | Statut du plan legacy |
|---|---|---|---:|---|
| RAW_SERVICE | V1 | CONSULTATIVE_EXPLORATION_AVAILABLE | 2 | HOLD |
| RAW_SERVICE | V2 | CONSULTATIVE_EXPLORATION_AVAILABLE | 2 | HOLD |
| EDITORIAL_SERVICE | V1 | CONSULTATIVE_EXPLORATION_AVAILABLE | 2 | HOLD |
| EDITORIAL_SERVICE | V2 | CONSULTATIVE_EXPLORATION_AVAILABLE | 2 | HOLD |
| TEXT | V1 | CONSULTATIVE_EXPLORATION_AVAILABLE | 2 | HYPOTHETICAL_PLAN_ADMITTED |
| TEXT | V2 | CONSULTATIVE_EXPLORATION_AVAILABLE | 2 | HYPOTHETICAL_PLAN_ADMITTED |
| MACHINE | V1 | CONSULTATIVE_EXPLORATION_AVAILABLE | 2 | HYPOTHETICAL_PLAN_ADMITTED |
| MACHINE | V2 | CONSULTATIVE_EXPLORATION_AVAILABLE | 2 | HYPOTHETICAL_PLAN_ADMITTED |
Les contrôles texte et machine conservent des plans hypothétiques de contrôle déjà admissibles avant ce lot, limités à leurs contraintes inspectives ; ce n’est pas une autorisation d’exécution créée par l’exploration. La question service client brute reste HOLD opérationnel faute d’intention opérationnelle au sens du contrat existant ; son brief éditorial historique conserve MISSING_OBSERVABLE_CRITERION.

## Textes des domaines contrastifs

### TEXT
Brief : Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour vérifier le texte sans le supprimer.

#### V1

L’exploration viserait à préciser l’objectif « vérifier le texte ».

Une vérification pourrait porter sur « vérifier le texte ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas supprimer le texte ».

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

#### V2

Est-ce qu'une vérification peut porter sur « vérifier le texte » ?

L’exploration viserait à préciser l’objectif « vérifier le texte ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas supprimer le texte » ?

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

### MACHINE
Brief : Rédige une publication LinkedIn : une entreprise utilise une machine pour vérifier le moteur sans le modifier.

#### V1

L’exploration viserait à préciser l’objectif « vérifier le moteur ».

Une vérification pourrait porter sur « vérifier le moteur ».

Cette piste reprendrait l’objectif explicite du brief.

Une vérification pourrait porter sur « ne pas modifier le moteur ».

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

#### V2

Est-ce qu'une vérification peut porter sur « vérifier le moteur » ?

L’exploration viserait à préciser l’objectif « vérifier le moteur ».

Cette piste reprendrait l’objectif explicite du brief.

Est-ce qu'une vérification peut porter sur « ne pas modifier le moteur » ?

Cette piste reprendrait la contrainte explicite du brief.

La propriété observable et la méthode resteraient à préciser avant toute décision.

Les résultats resteraient à établir par des observations réelles.

## Validation exécutée
| Suite | PASS | FAIL | ERROR | Total |
|---|---:|---:|---:|---:|
| exploration | 62 | 0 | 0 | 62 |
| criteria | 44 | 0 | 0 | 44 |
| service_dependencies | 40 | 0 | 0 | 40 |
| planning | 49 | 0 | 0 | 49 |
| dependencies | 49 | 0 | 0 | 49 |
| contextual | 55 | 0 | 0 | 55 |
| b11 | 28 | 0 | 0 | 28 |
| wh | 80 | 20 | 0 | 100 |
| all_final | 499 | 54 | 0 | 553 |
Les suites se recouvrent : ne pas additionner ces comptes comme des cas uniques. Les identifiants des 54 échecs de régression élargie et des 20 échecs grammaticaux sont identiques aux références enregistrées avant le lot. Aucun nouvel échec ; aucun GREEN global. Les anciens décomptes 10/22 d’autres passes ne sont pas reclassés automatiquement.
RED initiaux : 33 FAIL, ports absents. Les échecs intermédiaires ont identifié une sérialisation mappingproxy (corrigée par to_dict canonique), des tuples Reverse OS (convertis en tableaux uniquement à la sortie JSON), les gardes de qualification (3 FAIL / 36 PASS), l’absence de mode consultatif brut (4 FAIL / 40 PASS), puis le défaut de portée reproduit. Les journaux sont conservés séparément ; les 62 cas finaux passent. Aucun critère d’admission opérationnelle ni test historique n’a été affaibli.
Les mutations couvrent promotions de stade, valeur/observation/résultat inventés, faux objet, polarité, provenance, portée, autorité, publication, validation humaine, booléen remplacé par un entier et NaN. La validation redérive les structures et compare une identité JSON canonique stricte. Cette identité est une preuve de correspondance de contenu, pas une authentification de faits ou d’une personne.

## Préservation et effets
Studio : 3803 empreintes sans écart. Déploiement : 1537 fichiers conformes, manifeste SHA256 e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc.
Les ensembles grammaire, SENS/B6, B7, B8, B11 et periphery/language sont inchangés. Tous les autres fichiers API sont inchangés. WIP et HEAD initiaux conservés. Les deux brouillons inspectifs legacy V1/V2 sont identiques à leurs références par draft.text. Aucun transfert, redémarrage, POST, commit, push, publication ou écriture mémoire canonique effectué.
Le harnais bloque réseau, subprocess et écritures hors artefacts. Les tentatives Graphiti/ledger des suites publiques élargies sont bloquées et consignées dans *_guard.json : ne pas les confondre avec des accès effectifs ni prétendre que ces suites n’ont fait aucune tentative. Le nouveau lot exploratoire n’a tenté ni réseau, ni subprocess, ni écriture source ; les connexions corpus SQLite sont read-only.

## Fichiers modifiés
- apps/obsidia_api/brody_operational_proposition_adapter.py
- apps/obsidia_api/brody_editorial_composition.py
- apps/obsidia_api/brody_true_voice_adapter.py
- tests/test_brody_exploratory_dimensions.py
- docs/BRODY_EXPLORATORY_OBSERVABLE_DIMENSIONS_20261028.md : ce rapport.

## Références exactes des raccords
- apps/obsidia_api/brody_operational_proposition_adapter.py:413::explore_observable_dimensions — fichier SHA256 e1e8439e8b963e21a4bd1dba9c96abe4b7ce8bb5aa85a9327f94da3cf1a47591 — couvert par tests/test_brody_exploratory_dimensions.py.
- apps/obsidia_api/brody_operational_proposition_adapter.py:511::validate_exploratory_dimensions — fichier SHA256 e1e8439e8b963e21a4bd1dba9c96abe4b7ce8bb5aa85a9327f94da3cf1a47591 — couvert par tests/test_brody_exploratory_dimensions.py.
- apps/obsidia_api/brody_operational_proposition_adapter.py:521::_pure_consultative_question — fichier SHA256 e1e8439e8b963e21a4bd1dba9c96abe4b7ce8bb5aa85a9327f94da3cf1a47591 — couvert par tests/test_brody_exploratory_dimensions.py.
- apps/obsidia_api/brody_operational_proposition_adapter.py:401::_canonical_json_value — fichier SHA256 e1e8439e8b963e21a4bd1dba9c96abe4b7ce8bb5aa85a9327f94da3cf1a47591 — couvert par tests/test_brody_exploratory_dimensions.py.
- apps/obsidia_api/brody_editorial_composition.py:827::compose_native_observable_exploration — fichier SHA256 1baf8b2ad8571d5b88643f5d783969ad044d71e68ae0a234c4c4231a91acad90 — couvert par tests/test_brody_exploratory_dimensions.py.
- apps/obsidia_api/brody_editorial_composition.py:886::validate_native_observable_exploration — fichier SHA256 1baf8b2ad8571d5b88643f5d783969ad044d71e68ae0a234c4c4231a91acad90 — couvert par tests/test_brody_exploratory_dimensions.py.
- apps/obsidia_api/brody_editorial_composition.py:896::_canonical_consultative_exploration_guard — fichier SHA256 1baf8b2ad8571d5b88643f5d783969ad044d71e68ae0a234c4c4231a91acad90 — couvert par tests/test_brody_exploratory_dimensions.py.
- apps/obsidia_api/brody_true_voice_adapter.py:2296::realize_observable_exploration — fichier SHA256 e001cb2258410020bdcd42f4ce22bef8f74d0b9b19bb5dfa34ed81040e77364b — couvert par tests/test_brody_exploratory_dimensions.py.

Dossier des preuves : C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\exploratory_dimensions_20261028. before.json, diffs, *.xml, *_guard.json, CASE_*.json, PERSPECTIVE_*.json, DEFAULT_RAW_EDITORIAL_*.json, LEGACY_INSPECTION_*.json et FINAL_VERIFICATION.json.

## FAIT / PROUVÉ / INCERTAIN / RESTANT
- FAIT : contrat exploratoire borné, garde consultative canonique et projection native V1/V2 raccordés hors réseau.
- PROUVÉ : source liée, négation et perspectives conservées ; refus de promotion, d’assertions étrangères, de directives incompatibles et des HOLD/BLOCK ; aucune admission opérationnelle service client ; baselines et Studio préservés.
- INCERTAIN : observabilité physique et pertinence métier des axes ; aucune amélioration de service, mesure ou connaissance causale démontrée. Aucune validation humaine effective ni intégration HTTP nouvelle.
- RESTANT : choisir explicitement un axe, puis justifier sa propriété observable et sa méthode de vérification avant de demander une admission de critère. Le nouveau contrat ne fait pas cette sélection.

Prochaine action unique : qualifier une propriété observable et une méthode sur un axe explicitement choisi, avec ses sources et limites ; ne pas promouvoir les questions exploratoires en mesures.

KX108_ONLY — MEMORY_WRITE_HOLD — SOURCE_QUESTIONS_ONLY — NO_PUBLICATION — NON_FREEZE. STOP.
