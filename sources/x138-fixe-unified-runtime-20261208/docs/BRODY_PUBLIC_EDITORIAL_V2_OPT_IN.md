# Brody Editorial V2 — raccordement public opt-in

24 octobre 2026 — APPLY / CONNECTORS / risque MEDIUM.
Producteur de développement uniquement. Studio et runtime existant inchangés.

## Verdicts

| Contrôle | Résultat |
|---|---|
| V1_DEFAULT_PRESERVED | PASS — V1 par défaut ; texte réel de référence reproduit |
| V2_PUBLIC_OPT_IN | PASS hors réseau — champ explicite et fermé `editorial_version` |
| V2_PROVENANCE_VALID | PASS — version demandée/sélectionnée, schéma, source et réalisation liés |
| NORMAL_COMPACT_PARITY | PASS — artefacts, texte et préraisonnement identiques |
| GOVERNANCE_UNCHANGED | PASS dans le périmètre testé ; KX108/C273/C274/B8 non modifiés |
| REGRESSION_RESULTS | 250 PASS / 8 FAIL historiques identiques / 0 ERROR après patch |
| READY_FOR_STUDIO_V2_DEPLOYMENT | CONDITIONNEL — consommateur V2 et épinglage à préparer |

Le producteur est prêt pour préparer ce raccordement. Cela ne signifie pas que
le Studio actuel accepte V2 ou que les nouvelles sources sont déjà déployées.
**Aucun GREEN global** : les huit échecs historiques restent présents.

## Fichiers et points de raccordement

Trois fichiers existants modifiés, après sauvegarde et vérification d'empreinte :

- `apps/obsidia_api/routes/brody.py` : schéma `BrodyChatRequest`, sélection avant
  le fastpath compact, propagation de l'opt-in au pipeline et à l'exposition.
- `apps/obsidia_api/brody_real_response_pipeline.py` : version interne fermée,
  appel explicite du compositeur, contrôle du schéma retourné, statut de sélection.
- `apps/obsidia_api/brody_true_voice_adapter.py` : exposition finale liée à la
  version demandée, contrat public V2 distinct et contrôle après scrub.

Ajouts : `tests/integration_cognition/test_brody_public_editorial_v2_opt_in.py`
et ce rapport. Le compositeur V2, les tests existants et les autres WIP ne sont
pas modifiés. Les sauvegardes, patchs et XML sont dans
`C:/Users/User/.codex/visualizations/2026/10/16/01a14555-4da0-79f3-a5bc-76c3d8477dc6/public_editorial_v2_opt_in`.
Le snapshot Git avant application est enregistré dans `before.json` ; l'état
final et les empreintes vérifiées figurent dans `result.json`.

## Entrée publique

`BrodyChatRequest.editorial_version: Literal["V1", "V2"] = "V1"`.

Absence du champ ou valeur V1 : parcours V1. La valeur V2 est l'unique opt-in.
Valeurs inconnues, booléens, null, types composites, casse ou espaces différents
sont rejetés par le modèle Pydantic avant exécution. Le pipeline interne refuse
également les versions non conformes. Aucune variable d'environnement ni mention
« V2 » dans le sujet ne sélectionne une version.

Exemple de corps de requête à utiliser seulement après un futur déploiement
autorisé ; **aucun POST n'a été envoyé pendant cette passe** :

```json
{
  "message": "Rédige une publication LinkedIn expliquant comment une petite entreprise des Ardennes peut utiliser l'IA pour gagner du temps sans gros budget.",
  "language": "fr",
  "editorial_version": "V2",
  "compact": false,
  "allow_provider": false,
  "allow_local_model": false,
  "allow_memory_candidate": false,
  "allow_manual_apply": false
}
```

Le même contrat est testé avec `compact=true`. Les demandes V2 non éditoriales,
négatives, hors de la langue prise en charge ou non admissibles restent en HOLD.
Elles n'empruntent pas un fastpath V1 ou une voie modèle, même si le demandeur
met `allow_local_model=true`. Une intention éditoriale reconnue mais incomplète
passe au compositeur qui conserve ses refus et snapshots réels.

Les protections de contenu sensible restent prioritaires. Les réponses de
capacité ne servent pas à contourner la sélection éditoriale V2. V1 conserve
ses chemins par défaut et les mêmes appels internes historiques.

## Sorties distinctes et provenance

| Élément | V1 | V2 opt-in |
|---|---|---|
| Snapshot natif | `BRODY_NATIVE_EDITORIAL_V1` | `BRODY_NATIVE_EDITORIAL_V2` |
| Artefact public | `BRODY_PUBLIC_EDITORIAL_ARTIFACT_V1` | `BRODY_PUBLIC_EDITORIAL_ARTIFACT_V2` |
| Source finale | `BRODY_NATIVE_EDITORIAL_V1` | `BRODY_NATIVE_EDITORIAL_V2` |
| Version de requête requise | défaut ou V1 | V2 explicite |

Pour V2, le pipeline enregistre `editorial_version_requested=V2` puis
`editorial_version_selected=V2` uniquement après validation de la composition.
Le schéma retourné doit correspondre à la version demandée ; un résultat V1
ne peut pas remplacer une tentative V2. Toute divergence du binding dans le
payload ou le pipeline produit HOLD. Un appel du helper sans argument explicite
V2 continue de refuser un snapshot V2.

L'artefact V2 comprend :

- `editorial_version`, `native_composition_schema` et `selection_provenance`
  (`EXPLICIT_REQUEST_FIELD`, champ `editorial_version`, demandé/sélectionné V2).
- `draft`, `provenance` native exacte, `uncertainties`, `editorial_plan`,
  `selected_proposition_ids`, `selected_propositions` et `evidence_refs`.
- `realization` intégrale : opérations natives, phrases, identifiants de
  réalisations/propositions et empreintes.
- `human_review_required=true`, `publication_permitted=false`,
  `readonly=true`, `advisory_only=true`, `decision_authority=KX108_ONLY`,
  `memory_write=false`, `memory_status=MEMORY_WRITE_HOLD`.

Les snapshots et inconnues ne sont pas retirés pour produire un brouillon.
Le reçu C1 original et ses statuts, dont DEGRADED, sont préservés ; ni E11/B6
limité, ni MEMORY_NOT_REQUIRED ne sont transformés en preuve factuelle.
La proposition et chaque phrase restent des opérations Brody, sans texte Qwen
substitué. Après scrub, toute altération de l'artefact ou des snapshots liés
entraîne un refus V2 ; aucune lignée modifiée n'est exposée comme valide.

Cette provenance est une lignée de code et une trace de sélection, pas une
nouvelle autorité de décision ni une attestation cryptographique distante.

## Tests réellement exécutés

| Suite après patch | PASS | FAIL | ERROR |
|---|---:|---:|---:|
| Nouveaux tests publics opt-in | 59 | 0 | 0 |
| Composition V2 existante | 44 | 0 | 0 |
| Régression V1/public/pipeline/C275/contrôles | 108 | 0 | 0 |
| Suites historiques comparées | 39 | 8 | 0 |
| Total après patch | 250 | 8 | 0 |

Avant patch, la même suite historique donnait déjà 39 PASS et les mêmes huit
FAIL. Les identifiants sont comparés exactement dans `result.json` ; le run
avant patch n'est pas ajouté une seconde fois au total après patch.

Les 59 cas comprennent : schéma fermé et défaut V1, V1 explicite/défaut,
V2 normale/compacte, provenance et réalisation exactes, préraisonnement conservé,
contradictions, faits non justifiés, substitutions Qwen, versions contradictoires,
HOLD/BLOCK C1/E11, inconnues bloquantes, transformation de snapshots après scrub,
absence de sélection implicite depuis le sujet ou l'environnement, et refus
des nouvelles identités par le consommateur Studio épinglé.

Les tests appellent la vraie fonction `brody_chat()` puis la sérialisation JSON
finale. **Ce ne sont pas des requêtes HTTP** ; ils ne démontrent pas une nouvelle
exécution de `Depends(require_api_key)` par FastAPI. L'authentification existante
n'est ni retirée ni désactivée. Les modèles sont interdits dans le harnais.

Toutes les connexions applicatives sont bloquées : quinze tentatives de sonde
dans la suite opt-in et neuf dans la régression ont été refusées, ainsi que
quinze et neuf tentatives d'écriture hors artefacts ; la suite historique a six
tentatives d'écriture bloquées. SQLite est en lecture seule, y compris le corpus
du déploiement Studio utilisé pour tester son validateur. Les self-pipes Windows
préparées pour asyncio ne sont pas des consultations réseau applicatives.

Un premier replay de composition manquait sa copie du fichier baseline V1 dans
le nouveau dossier de harnais. Le fichier réel a été recopié comme donnée de
test, puis les 44 tests ont passé sans modification du test ou du produit.
Cet incident de harnais est conservé séparément dans les artefacts.

## Studio et limites de déploiement

Les fichiers Python Studio, le manifeste épinglé et ses **1 535 fichiers** sont
inchangés et vérifiés. L'autopilot reste désactivé. Aucun runtime existant n'a
été démarré, arrêté, redémarré, reconfiguré ou activé en V2 pendant cette passe.

Le validateur Studio actuel accepte toujours ses fixtures V1 de déploiement.
Il refuse correctement :

1. la nouvelle sortie V1 du producteur de développement, dont chemins et hashes
   de provenance ne correspondent pas à son déploiement épinglé ;
2. la sortie V2, dont le contrat public n'est pas encore admis par ce consommateur.

Le schéma et le texte V1 restent compatibles ; l'identité de la nouvelle source
ne doit pas être substituée silencieusement à la référence déployée.
Le runtime ancien n'acquiert pas cet opt-in par la modification du producteur.
Ne pas lui envoyer V2 comme si le nouveau contrat était déjà chargé.

Le prochain raccordement devra adapter explicitement le consommateur Studio V2,
contrôler la version demandée/retournée et épingler les sources et dépendances
du déploiement autorisé, y compris le compositeur V2. Cela n'est pas exécuté ici.
La qualité générale de rédaction, le runtime V2 et la publication restent hors
de cette preuve. Les huit FAIL historiques empêchent tout GREEN global.

**STOP après validation hors réseau.** Aucun POST HTTP, appel Qwen réel,
redémarrage, commit, push, publication ou écriture mémoire de production.

`KX108_ONLY — BRODY_NATIVE_AUTHOR — V1_DEFAULT — V2_OPT_IN — DRAFT_ONLY`
