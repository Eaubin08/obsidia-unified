# Brody — dépendances du plan service client — 2026-10-27

Mode APPLY / CONNECTORS / validation hors réseau. NON_FREEZE. Résultat partiel : HOLD service client conservé.

Référence : `feat/jarvis-advanced-obsidia-integration-v0` / `78f7c7a0a79e9f9c0bbe5c9168adc40b6a32c4cd` + WIP local. HEAD ne représente pas le contenu complet testé.

## Résultat
- SOURCE_MEANING_DEPENDENCY : identifié et traité pour une construction syntaxique bornée.
- CONTEXTUAL_ATTRIBUTION_STATUS : QUESTION_CONSIDERED_NOT_ASSERTED ; aucune perspective humaine inventée.
- OBSERVABLE_CRITERION_STATUS : MISSING_OBSERVABLE_CRITERION sur le brief service client.
- AUTONOMOUS_SERVICE_CLIENT_PLAN : plan partiel conservé, non admis.
- NATIVE_V1_V2_OUTPUT : HOLD dans les deux versions ; aucun texte service client produit.
- NEGATIVE_GATES_PASS : voir les 40 tests ciblés réellement exécutés.
- GOVERNANCE : KX108_ONLY / MEMORY_WRITE_HOLD ; aucune observation réalisée, aucune autorisation d’exécution.

## Cause et premier point de divergence
Le parseur rattachait les unités u3 (UTILISER) et u4 (AMÉLIORER) à u2 (EXPLAIN, gérondif « expliquant »), via wh_unresolved_governance. Le registre ne couvrait pas cette construction. Les deux blocages de gouvernance du complément étaient transmis à SENS/B6 puis au constructeur de plan.
Le nouveau témoin REQUESTED_EXPLANATION_WH_V1 vérifie le texte brut, les spans, une requête WRITE impérative positive unique, un objet textuel unique (tête publication/article/texte), un gérondif EXPLAIN positif contigu et le complément « comment ». La reconnaissance syntaxique reste dans french_grammar ; seul l’adaptateur canonique d’occurrence consulte le profil d’engagement.
Le profil local REQUESTED_EXPLANATION n’est pas un profil général EXPLAIN : QUESTIONED / PRESENTS_QUESTION / NO_ASSERTION. Les cellules non spécifiées restent ouvertes. Le rebinding est recalculé au point d’usage ; une étiquette de relation falsifiée ne suffit pas. La connaissance, la vérité, la survenance et l’autorité ne sont pas établies par ce profil.

| Dépendance | Source | Rôle réel | Statut après | Preuve |
|---|---|---|---|---|
| Question procédurale u3/u4 | u1 WRITE + objet [7,31], u2 EXPLAIN [32,42] | Contenu demandé dans le texte | Structuré, non asserté | PROBE_0.json, tests requested_procedural_question / forged_edge |
| Acteur u3 | petite entreprise, contenu du brief | Action envisagée | Présupposition du brief, pas fait corroboré | SERVICE_V1/V2.json |
| Objectif u4 | améliorer son service client | Objectif annoncé ; purpose_host=u2 | Pas un résultat observé ; pas une causalité démontrée | situation.relations |
| Contrainte u5 | ne pas perdre le contact humain ; FORBIDS(u1,u5) | Contrainte du plan | Conservée ; pas de procédure de contrôle identifiable | constraints, criteria=[] |
| Émetteur/récepteur/narrateur/perspective/intention située | Aucun contexte attesté | Attribution humaine | Inconnus, aucun remplissage | source_context.snapshot |
| Critère de réussite | Aucun critère précis dans ce brief | Dépendance indispensable au plan opérationnel | HOLD | MISSING_OBSERVABLE_CRITERION |

## Avant / après et limites de fermeture
Avant : ["SOURCE_MEANING_UNRESOLVED", "MISSING_OBSERVABLE_CRITERION"]
Après : ["MISSING_OBSERVABLE_CRITERION"]
Les traces avant correction restent distinctes (BEFORE_PROBE_0.json). Le contexte conserve les alternatives existantes ; sur ce brief, interpretations et local_selections sont vides : aucune alternative n’a été sélectionnée ou effacée pour obtenir le résultat.
Le pipeline final garde son tag PRE_REASONING_UNRESOLVED_SYMBOL et les mentions lexicales redige/linkedin dans pre_reasoning_snapshot. Elles ne sont pas supprimées ni déclarées factuellement résolues. Le compositeur n’émet aucun artefact valide tant que son plan opérationnel reste incomplet. Voir AUTONOMOUS_SERVICE_V1/V2.json.

## Critère proposé, observation et résultat
Aucun défaut n’a été trouvé imposant une observation déjà réalisée pour proposer un critère. L’admission existante accepte un contrôle hypothétique si son objectif est de type inspection et si l’objet de la contrainte est lié par SENS_RESOLVED_INTRA à cet objectif exact. Le présent lot explicite cette frontière par criterion_policy, expected_observation et criterion_diagnostics ; il ne relâche pas les règles d’admission.
PROPOSED_OBSERVATION garde observed_value=null et result_verified=false. expected_observation indique performed=false/outcome=null. Un résultat annoncé sans observation/vérification, un critère modifié ou une provenance absente sont refusés par la revalidation native. « Améliorer » et « ne pas perdre le contact humain » ne définissent ni mesure ni contrôle suffisamment précis : aucune satisfaction client, aucun gain, aucun seuil n’est inventé.

## Plan réellement obtenu
```json
{
  "actions": [
    {
      "id": "bound",
      "actor": "Une petite entreprise",
      "action": "utiliser",
      "object": "l'IA pour améliorer son service client",
      "goal_refs": [
        "u4"
      ],
      "source_unit_refs": [
        "u3",
        "u4"
      ],
      "constraints": [
        "SENS:u5"
      ],
      "epistemic_status": "HYPOTHETICAL_NOT_VERIFIED",
      "verified_fact": false,
      "provenance": {
        "subject_unit_ids": [
          "u3",
          "u4"
        ],
        "kind": "BRIEF_RELATIONS_AND_ADVISORY_CONTROL"
      }
    },
    {
      "id": "choose",
      "actor": "Une petite entreprise",
      "action": "examiner",
      "object": "son service client",
      "goal_refs": [
        "u4"
      ],
      "source_unit_refs": [
        "u4"
      ],
      "constraints": [
        "SENS:u5"
      ],
      "epistemic_status": "HYPOTHETICAL_NOT_VERIFIED",
      "verified_fact": false,
      "provenance": {
        "subject_unit_ids": [
          "u4"
        ],
        "kind": "BRIEF_RELATIONS_AND_ADVISORY_CONTROL"
      }
    },
    {
      "id": "evaluate",
      "actor": "Une petite entreprise",
      "action": "comparer",
      "object": "les résultats de cet essai avec l’objectif retenu",
      "goal_refs": [
        "u4"
      ],
      "source_unit_refs": [
        "u3",
        "u4"
      ],
      "constraints": [
        "SENS:u5"
      ],
      "epistemic_status": "HYPOTHETICAL_NOT_VERIFIED",
      "verified_fact": false,
      "provenance": {
        "subject_unit_ids": [
          "u3",
          "u4"
        ],
        "kind": "BRIEF_RELATIONS_AND_ADVISORY_CONTROL"
      }
    },
    {
      "id": "verify",
      "actor": "Une petite entreprise",
      "action": "vérifier",
      "object": "les limites de cet essai",
      "goal_refs": [
        "u4"
      ],
      "source_unit_refs": [
        "u3"
      ],
      "constraints": [
        "SENS:u5"
      ],
      "epistemic_status": "HYPOTHETICAL_NOT_VERIFIED",
      "verified_fact": false,
      "provenance": {
        "subject_unit_ids": [
          "u3"
        ],
        "kind": "BRIEF_RELATIONS_AND_ADVISORY_CONTROL"
      }
    }
  ],
  "constraints": [
    {
      "kind": "SOURCE_NEGATIVE_CONSTRAINT",
      "relation": {
        "unit_id": "u5",
        "lemma": "perdre",
        "predicate": "PERDRE",
        "subject": null,
        "objects": [
          {
            "head": "contact humain",
            "text": "le contact humain",
            "source_span": [
              138,
              155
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
          131,
          137
        ],
        "obliques": [],
        "factual_status": "BRIEF_RELATION_NOT_VERIFIED"
      },
      "source_ref": "SENS:u5",
      "authorized": false
    },
    {
      "kind": "GOVERNANCE",
      "code": "HUMAN_REVIEW_REQUIRED",
      "authorized": false
    }
  ],
  "criteria": [],
  "presentation_order": [
    {
      "role": "introduction",
      "proposition_ids": [
        "bound"
      ],
      "basis": "ROLE_AND_BRIEF_RELEVANCE"
    },
    {
      "role": "development",
      "proposition_ids": [
        "constraint_u5",
        "choose",
        "verify"
      ],
      "basis": "ROLE_AND_BRIEF_RELEVANCE"
    },
    {
      "role": "conclusion",
      "proposition_ids": [
        "evaluate"
      ],
      "basis": "ROLE_AND_BRIEF_RELEVANCE"
    }
  ],
  "missing_information": [
    "MISSING_OBSERVABLE_CRITERION"
  ],
  "uncertainties": [
    "GOAL_SUCCESS_CRITERION_NOT_ESTABLISHED"
  ],
  "execution_order": [],
  "observations_performed": false,
  "goal_success_verified": false
}
```

## Contrôle positif distinct — pas un brouillon service client
Brief de contrôle déjà conservé : « Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour vérifier le texte sans le supprimer. » Aucun plan ni snapshot positif n’est fourni. Son contrôle porte sur le respect de la contrainte, pas sur une réussite métier. Les brouillons sont issus du compositeur, sans réécriture manuelle. Leur formulation reste générique et ne démontre aucune amélioration du service client.

### V1

Une entreprise utiliserait une ressource pour vérifier le texte.

Elle viserait à ne pas supprimer le texte, examinerait le texte et vérifierait les limites de cet essai.

Elle comparerait les résultats de cet essai avec l’objectif retenu.

### V2

Est-ce qu'une entreprise peut utiliser une ressource pour vérifier le texte ?

Une entreprise utiliserait une ressource pour vérifier le texte, viserait à ne pas supprimer le texte, examinerait le texte et vérifierait les limites de cet essai.

Avant de poursuivre, une entreprise comparerait les résultats de cet essai avec l’objectif retenu.

## Validation exécutée
| Suite | PASS | FAIL | Total |
|---|---:|---:|---:|
| service_dependencies | 40 | 0 | 40 |
| planning | 49 | 0 | 49 |
| dependencies | 49 | 0 | 49 |
| contextual | 55 | 0 | 55 |
| b11 | 28 | 0 | 28 |
| wh | 80 | 20 | 100 |
| all_final | 499 | 54 | 553 |
| baseline_all_final | 499 | 54 | 553 |
Les suites se recouvrent : ne pas additionner ces comptes comme des tests uniques.
WH avant : 80 PASS / 20 FAIL ; après : mêmes identifiants en échec. Suite élargie avant et après dans le même environnement : comparer baseline_all_final.xml et all_final.xml ; le contrefactuel charge en mémoire les quatre fichiers sauvegardés, sans restauration sur disque. Aucun nouvel identifiant en échec. Les anciens 22 FAIL (17 persistants + 5 refus publics du lot C273) et les 10 FAIL historiques ne sont pas ajoutés à ces décomptes ni présentés comme la référence actuelle. Les 54 FAIL actuels ne sont pas un GREEN global et ne sont pas tous attribués à une cause unique.
RED initial du nouveau lot : 29 FAIL / 6 PASS sur 35 cas. Deux attentes historiques de planification ont été modifiées car le nouveau contrat permet une question structurée ; elles exigent désormais la non-assertion, la perspective inconnue, l’absence d’observation et d’autorisation. Leurs versions initiales sont sauvegardées. Aucun critère vague n’a été rendu admissible.
Le harnais interdit réseau, subprocess et écritures hors artefacts. Les suites publiques élargies ont tenté des accès Graphiti et ledger, bloqués : voir *_guard.json. Aucun appel HTTP réel ni écriture ledger/canonique n’a été réalisé. Les 40 tests ciblés n’ont tenté ni réseau ni écriture source.

## Environnement et préservation
Le Router existant a été retrouvé à `C:\Users\User\Desktop\OBSIDIA_WORK\obsidia-router` / `a903fe00d1046e1cb16ecaac43f1e63d94910e7f`. L’ancien chemin Desktop/obsidia-router est absent. Seule la variable du harnais hors réseau a changé ; aucune configuration runtime n’a été modifiée et aucune décision ALLOW n’a été fabriquée.
Studio : 3803 empreintes inchangées ; déploiement : 1537 fichiers vérifiés, zéro écart ; manifeste SHA256 e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc.
Les ensembles B6/B7/B8, periphery/language, B11 et les fichiers API concurrents autres que notre adaptateur sont inchangés depuis before.json. Aucun changement C273/C274, kernel ou writer mémoire effectué. HEAD inchangé ; WIP préexistants conservés. État Git complet enregistré dans FINAL_VERIFICATION.json.

## Fichiers de ce lot
- `app/semantic/lattice/complement_commitment.py`
- `app/semantic/lattice/french_grammar.py`
- `app/semantic/lattice/occurrence_projection.py`
- `apps/obsidia_api/brody_operational_proposition_adapter.py`
- `tests/test_brody_contextual_operational_planning.py`
- `tests/test_brody_service_plan_dependencies.py`
- `docs/BRODY_SERVICE_PLAN_DEPENDENCIES_20261027.md` (ce rapport).

Les modifications métier sont limitées à quatre sources ; deux fichiers de tests accompagnent la correction. Diffs avant/après et empreintes dans le dossier d’artefacts.

## Sources de preuve
Artéfacts : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\service_plan_dependencies_20261027`. before.json, BEFORE_PROBE_0.json, PROBE_0.json, SERVICE_V1/V2.json, AUTONOMOUS_SERVICE_V1/V2.json, INSPECTION_V1/V2.json, *.xml, *_guard.json et FINAL_VERIFICATION.json.
Fonctions : french_grammar.parse_utterance / requested_explanation_question_binding ; complement_commitment.profile_for / resolve_commitment ; occurrence_projection._commitment ; brody_operational_proposition_adapter.derive_contextual_operational_plan ; brody_editorial_composition.compose_native_editorial / validate_native_editorial_artifact ; brody_real_response_pipeline.run_brody_real_response_pipeline. Tests : tests/test_brody_service_plan_dependencies.py et suites ci-dessus.

## FAIT / PROUVÉ / INCERTAIN / RESTANT
- FAIT : contrat de question éditoriale borné raccordé ; diagnostics du critère explicités ; rejeu autonome hors réseau.
- PROUVÉ : dépendance structurelle levée pour cette construction, refus des mutants ciblés, HOLD service client V1/V2 et absence de brouillon inventé ; Studio inchangé.
- INCERTAIN : généralisation à d’autres constructions, calibration humaine et efficacité d’un plan métier ; aucun résultat runtime ou métier nouveau démontré.
- RESTANT : un critère observable justifié pour « améliorer le service client sans perdre le contact humain ». Prochaine action unique : spécifier et tester ce critère comme hypothèse contextuelle traçable avec les contrats existants, sans le présenter comme un résultat acquis.

Verdict : PARTIAL_CORRECTION_VALIDATED / SERVICE_CLIENT_HOLD / KX108_ONLY / MEMORY_WRITE_HOLD / STUDIO_UNCHANGED / NON_FREEZE. STOP.
