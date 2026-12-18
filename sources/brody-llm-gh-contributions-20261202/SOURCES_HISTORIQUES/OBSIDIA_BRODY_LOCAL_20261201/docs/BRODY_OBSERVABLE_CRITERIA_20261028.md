# Brody / SENS — critères observables contextuels — 2026-10-28

APPLY / CONNECTORS / hors réseau / NON_FREEZE. Lot commencé le 27, repris le 28 après interruption du contrôle automatique de quota. Le lot précédent n’a pas été reconstruit.

## Verdict et périmètre réel
- OBSERVABLE_CRITERION_CONSTRUCTION : SOURCE_BOUND_PROCESS_CHECK_SUPPORTED ; aucune inférence de métrique métier.
- PERSPECTIVE_DEPENDENCY : perspective déclarée conservée et sourcée ; jamais inférée du mot client ou du profil stylistique Reverse OS.
- HYPOTHETICAL_CRITERIA_ADMITTED : propositions locales uniquement, ni sélection humaine simulée ni autorisation de plan/exécution.
- ACTUAL_RESULTS_NOT_INVENTED : observations et résultats vides, valeurs nulles, vérification non réalisée.
- AUTONOMOUS_SERVICE_CLIENT_PLAN : HOLD / MISSING_OBSERVABLE_CRITERION.
- NATIVE_V1_V2_OUTPUT : aucun brouillon service client ; textes de contrôle conservés ci-dessous.
- STUDIO_UNCHANGED : confirmé par 3 803 empreintes et les 1 537 fichiers du déploiement.

## Réutilisation et lacune vérifiée
SENS PredicateUnit fournit acteurs, objets, contraintes et objectifs. review_join_v1.contextualize_review conserve perspective, situation, intention sourcée, temps et alternatives. contextual_sens_entry transporte ces éléments dans une StateEntry B6 OPEN. Le sélecteur natif _semantic_operations / _select_and_plan demeure la source des propositions. La règle déjà admise inspection + contrainte négative + RESOLVED_INTRA sur le même référent est extraite dans _source_observable_constraints et réutilisée sans élargissement.
Ni SENS/B6 ni les comparaisons B11 ne fournissent une dimension métier issue du seul verbe améliorer. B11 compare des essais dont les observations/oracles existent déjà ; il ne crée pas un protocole prospectif. Aucun catalogue objectif→métrique, parseur ou moteur causal nouveau ajouté.

## Contrat et statuts
BRODY_PROSPECTIVE_OBSERVABLE_CRITERIA_V1 conserve quatre stades distincts : PROPOSED_OBSERVABLE_CRITERION, SELECTED_EVALUATION_CRITERION, ACTUAL_OBSERVATION, VERIFIED_RESULT. Le constructeur produit seulement le premier. selected_criteria, actual_observations et verified_results restent vides. Les autres transitions ne sont pas implémentées par ce lot et sont refusées si injectées dans le paquet.
Chaque proposition contient une dimension liée au référent source, la contrainte attendue, une méthode envisagée de revue humaine, deux situations proposées sans valeur observée, sa portée locale, la perspective et la provenance. Aucun seuil numérique, période, gain, identité d’observateur ou donnée initiale n’est inventé. La comparaison vise uniquement la conformité à la contrainte ; elle ne démontre ni progrès métier ni causalité.
validate_observable_criteria reconstruit le frame, le contexte B6 et les propositions, puis compare le paquet intégral par sérialisation canonique, après contrôle récursif des types JSON et refus des valeurs non finies. Une empreinte déclarée ou recalculée par le client ne suffit pas. Les empreintes sont des identités de contenu, pas des authentifications ni des preuves factuelles.
derive_contextual_operational_plan ajoute evaluation_criteria comme diagnostic. Ses critères legacy et toutes ses conditions d’admission sont conservés. Le diagnostic ne fournit ni ALLOW ni résolution C273.

## Perspectives sur le service client
| Perspective déclarée dans le contexte de test | Dimension métier source | Construction | Sélection / observations / résultats |
|---|---|---|---|
| entreprise | absente | HOLD : NO_SOURCE_BOUND_OBSERVABLE_DIMENSION | aucun |
| client | absente | HOLD : NO_SOURCE_BOUND_OBSERVABLE_DIMENSION | aucun |
| collaborateur | absente | HOLD : NO_SOURCE_BOUND_OBSERVABLE_DIMENSION | aucun |
| non précisée | absente | HOLD : NO_SOURCE_BOUND_OBSERVABLE_DIMENSION | aucun |
Les contextes de ces quatre tests sont explicitement déclaratifs et synthétiques : ils ne représentent pas des personnes authentifiées ou une validation utilisateur réelle. Aucun plan ou snapshot positif n’est fourni au parcours autonome. Une perspective ne crée pas à elle seule une mesure de satisfaction, de délai ou de charge. Les fichiers PERSPECTIVE_SERVICE_*.json et PERSPECTIVE_INSPECTION_*.json conservent les représentations calculées.

## Critère réellement construit — contrôle inspectif
Brief : « Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour vérifier le texte sans le supprimer. »
```json
[
  {
    "id": "criterion:235b34f0d2ddf4d548df",
    "status": "PROPOSED_OBSERVABLE_CRITERION",
    "epistemic_status": "HYPOTHETICAL_NOT_VERIFIED",
    "scope": "LOCAL_CONSTRAINT_ONLY",
    "perspective": {
      "id": null,
      "source_ref": null,
      "status": "UNSPECIFIED"
    },
    "dimension": {
      "kind": "SOURCE_CONSTRAINT_COMPLIANCE",
      "object_ref": {
        "unit_id": "u4",
        "source_span": [
          102,
          110
        ],
        "object": "le texte"
      }
    },
    "expected_constraint": {
      "unit_id": "u5",
      "lemma": "supprimer",
      "predicate": "DELETE",
      "subject": null,
      "objects": [
        {
          "head": "le",
          "text": "le",
          "source_span": [
            116,
            118
          ],
          "reference": "RESOLVED_INTRA",
          "antecedent": "texte",
          "antecedent_unit": "u4"
        }
      ],
      "polarity": "negative",
      "pragmatic": "FORBIDDEN",
      "embedded_under": null,
      "role": "NEGATED",
      "epistemic": "NOT_APPLICABLE",
      "predicate_class": "world_action",
      "purpose_host": null,
      "source_class": null,
      "span": [
        119,
        128
      ],
      "obliques": [],
      "factual_status": "BRIEF_RELATION_NOT_VERIFIED"
    },
    "initial_situation": {
      "status": "PROPOSED_NOT_OBSERVED",
      "value": null,
      "source_object_ref": {
        "unit_id": "u4",
        "source_span": [
          102,
          110
        ],
        "object": "le texte"
      }
    },
    "comparison_situation": {
      "status": "PROPOSED_NOT_OBSERVED",
      "value": null,
      "constraint_ref": "u5"
    },
    "method": {
      "kind": "PROPOSED_HUMAN_CONSTRAINT_REVIEW",
      "performed": false,
      "comparison": "CHECK_SOURCE_CONSTRAINT_ON_SAME_REFERENT",
      "constraint_ref": "u5",
      "binding": {
        "kind": "SENS_RESOLVED_INTRA",
        "source_span": [
          116,
          118
        ],
        "antecedent_unit": "u4",
        "antecedent": "texte"
      },
      "numeric_threshold": null,
      "observation_period": null
    },
    "observed_value": null,
    "result_verified": false,
    "goal_success_verified": false,
    "provenance": {
      "source_binding": {
        "kind": "SENS_RESOLVED_INTRA",
        "source_span": [
          116,
          118
        ],
        "antecedent_unit": "u4",
        "antecedent": "texte"
      },
      "frame_sha256": "02e9a6403178fcae368c00ecbf3826412958c00aea1b664ab4a93ec6b90523a3",
      "context_entry_sha256": "deb9406d5eb703509b65e17cc2d80ac006cb1e48a1bb3b80731858d3ab0af443",
      "brief_sha256": "ba596f45a644c7d1cfb3090ffc96a1aabc99a5b1a33b020e05154531e9a8b2ce",
      "identity_scope": "CONTENT_IDENTITY_NOT_AUTHENTICATION_OR_PROOF",
      "source": "SENS_INSPECTION_AND_RESOLVED_INTRA_CONSTRAINT"
    }
  }
]
```
La situation initiale et celle de comparaison sont à construire ; elles ne décrivent aucun état physique connu. Ce protocole de revue n’est pas une mesure d’efficacité du service client.

## Alternatives et refus
ReviewJoin conserve une lecture nominale possible de sans le (EXCLUDED_RESOURCE) alors que la contrainte verbale DELETE est liée au texte par RESOLVED_INTRA. Le nouveau constructeur ne consomme pas cette alternative pour définir son critère. Elle reste dans source_context, local_meaning_closed reste false et CONTEXTUAL_ALTERNATIVES_OPEN est exposé. PROPOSALS_AVAILABLE ne signifie donc pas contexte globalement fermé. La garde globale local_meaning_closed, ajoutée initialement dans ce nouveau port et responsable des échecs intermédiaires, a été retirée ; aucune garde legacy n’a été retirée.
Les dépendances nécessaires ouvertes, objets distincts, absence de contrainte, objectifs vagues et obliques pertinents non résolus maintiennent HOLD. La vraie contradiction « sans le supprimer et supprime le texte » produit contradiction:DELETE(texte):requested_and_forbidden et aucun critère. Une coordination « sans le supprimer ni le modifier » ne donne pas actuellement de liaison unique admissible : HOLD conservé, sans correction grammaticale opportuniste.
Deux perspectives appliquées au même contrôle donnent deux identités de proposition distinctes ; aucune fusion, vote ou sélection n’est faite. Aucun mécanisme général de conciliation entre critères concurrents n’est revendiqué.

## Rejeu autonome service client
BRIEF → SENS → B6 → PLAN → CRITÈRES → BRODY exécuté en Python hors réseau, sans plan ou snapshot injecté, pour V1 et V2. Le plan partiel conserve actions, contraintes et incertitudes. criteria=[] ; evaluation_criteria.status=HOLD ; missing_information conserve MISSING_OBSERVABLE_CRITERION ; aucun artefact éditorial service client émis. Le tag final PRE_REASONING_UNRESOLVED_SYMBOL et les mentions lexicales historiques restent présents : ce lot ne les efface pas.
Artefacts : AUTONOMOUS_SERVICE_V1.json et AUTONOMOUS_SERVICE_V2.json. Les perspectives déclarées sont testées au port prospectif ; aucun nouveau champ de contexte n’est ajouté au contrat HTTP public.

## Textes réellement produits — contrôle distinct, pas service client

### V1

Une entreprise utiliserait une ressource pour vérifier le texte.

Elle viserait à ne pas supprimer le texte, examinerait le texte et vérifierait les limites de cet essai.

Elle comparerait les résultats de cet essai avec l’objectif retenu.

### V2

Est-ce qu'une entreprise peut utiliser une ressource pour vérifier le texte ?

Une entreprise utiliserait une ressource pour vérifier le texte, viserait à ne pas supprimer le texte, examinerait le texte et vérifierait les limites de cet essai.

Avant de poursuivre, une entreprise comparerait les résultats de cet essai avec l’objectif retenu.

Les deux textes de contrôle sont identiques octet pour octet aux champs draft.text du lot précédent. Ils restent génériques ; cette normalisation de contrat n’est pas une amélioration rédactionnelle ni une nouvelle réponse métier.

## Tests réellement exécutés
| Suite | PASS | FAIL | Total |
|---|---:|---:|---:|
| criteria | 44 | 0 | 44 |
| service_dependencies | 40 | 0 | 40 |
| planning | 49 | 0 | 49 |
| dependencies | 49 | 0 | 49 |
| contextual | 55 | 0 | 55 |
| b11 | 28 | 0 | 28 |
| wh | 80 | 20 | 100 |
| all_final | 499 | 54 | 553 |
RED initial : 32 FAIL, fonction absente ; intermédiaire : 14 PASS / 18 FAIL ; après correction et cinq contrôles supplémentaires : 37 PASS. La revue a ensuite reproduit une ambiguïté booléen/entier (2 FAIL / 42 PASS) ; la comparaison canonique stricte la corrige et les 44 tests finaux passent. Aucun test négatif n’a été affaibli. Les suites se recouvrent : ne pas additionner les comptes comme des tests uniques.
La référence communiquée 499 PASS / 54 FAIL est un résultat historique du lot précédent. Les identifiants des échecs actuels sont comparés dans FINAL_VERIFICATION.json. Aucun nouvel échec dans les suites élargie et WH ; les échecs historiques restent ouverts. Aucun GREEN global annoncé.
Une première exécution élargie a donné 414 PASS / 54 FAIL / 85 ERROR de préparation : capture.xml avait été copié sous le nom BASELINE_capture.xml. La copie sous le nom attendu a été vérifiée par empreinte identique, sans modification des preuves Oracle. Le journal INITIAL_missing_capture.log et son XML sont conservés ; les comptes du tableau proviennent de la relance complète après correction du harnais.
Le harnais bloque les connexions réseau, subprocess et écritures hors artefacts. Les tentatives de Graphiti/ledger faites par les suites publiques élargies restent bloquées et comptées dans *_guard.json. Aucun appel réseau effectif, POST, écriture mémoire canonique ou redémarrage effectué. Voir criteria_guard.json pour le lot ciblé.

## État Git et WIP concurrents
HEAD initial 78f7c7a0a79e9f9c0bbe5c9168adc40b6a32c4cd ; reprise bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa ; final bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa ; branche feat/jarvis-advanced-obsidia-integration-v0.
Le nouveau commit de reprise concerne quatre fichiers documentaires/preuves B11. Le WIP concurrent app/cognition/b11/empirical_comparison.py a changé entre le début du lot et la reprise ; son empreinte de reprise est inchangée à la fin. Il n’a pas été corrigé, restauré ou imputé à notre lot. Les autres ensembles SENS/B6/grammaire/B7/B8/periphery/language et les autres fichiers API ont été comparés et préservés.
Studio : 3803 fichiers suivis par empreintes, aucun ajout/retrait/changement. Déploiement : 1537 empreintes conformes ; manifeste e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc.

## Fichiers modifiés par ce lot
- apps/obsidia_api/brody_operational_proposition_adapter.py : extraction de la règle source existante, contrat prospectif, revalidation exacte et diagnostic du plan.
- tests/test_brody_observable_criteria.py : tests contractuels, perspectives, refus, provenance et rejeux V1/V2.
- docs/BRODY_OBSERVABLE_CRITERIA_20261028.md : ce rapport.
Preuves et sauvegardes : C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\observable_criteria_20261027. before.json, RESUME_20261028.json, adapter.diff, *.xml, *_guard.json, CRITERIA_PROBE_*.json, PERSPECTIVE_*.json et FINAL_VERIFICATION.json.

## FAIT / PROUVÉ / INCERTAIN / RESTANT
- FAIT : contrat prospectif borné raccordé à l’adaptateur existant, statuts séparés, tests RED puis correction et régressions hors réseau.
- PROUVÉ : proposition locale source-bound disponible sans observation préalable ; perspective et alternatives conservées ; valeurs/résultats inventés et promotions de stade refusés ; Studio inchangé.
- INCERTAIN : construction de critères métier depuis un objectif abstrait ; utilité d’une dimension selon un acteur réel ; aucune validation humaine réelle, mesure ou amélioration métier démontrée.
- RESTANT : une dimension opérationnalisée, son objet et sa méthode explicitement sourcés pour le service client. Le mécanisme actuel ne les déduit pas du brief seul.

Prochaine action unique : raccorder au port contextuel existant une formulation sourcée d’un contrôle métier observable, puis vérifier sa pertinence et son lien avec l’objectif et la contrainte ; ne pas l’assimiler à un résultat acquis.

Verdict : SOURCE_BOUND_CRITERION_CONSTRUCTION / SERVICE_CLIENT_HOLD / KX108_ONLY / MEMORY_WRITE_HOLD / STUDIO_UNCHANGED / NON_FREEZE. STOP.
