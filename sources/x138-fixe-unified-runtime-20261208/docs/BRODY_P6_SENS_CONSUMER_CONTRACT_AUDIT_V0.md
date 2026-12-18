# Brody P6 → SENS — consumer contract audit V0

Date : 2026-11-11

Mode : read-only / contract audit / non-freeze

Repository : `Eaubin08/obsidia-x108-proofs`

Branche observée : `codex/brody-p6-r1-resource-audit-20261106`

HEAD : `d026594f05d2343e2c7e708bf8eec8b6a1959d78`

## Résumé du verdict

**Verdict unique : `OPTIONAL_INTEGRATION_NOT_IMPLEMENTED`.**

Le chemin SENS observé prend du texte, appelle P1, construit une frame `StateEntry`, puis transmet ses marqueurs sémantiques/structurels aux consommateurs B6/B7. Le pipeline P6-I est une capacité distincte, de forme `text + extraction FreeDict → dict consultatif`, couvrant le grounding lexical puis P6-E/F/G/H/H3. Les consommateurs SENS examinés ne réclament ni ne lisent cette sortie. Aucun contrat existant n’exige une fusion P6-I→SENS; aucune violation contractuelle n’est donc démontrée.

Ce constat ne prouve pas une décision d’architecture documentée qui interdirait tout raccordement futur. Il établit que l’intégration n’est pas implémentée dans les consommateurs inspectés et n’est pas requise par leur contrat observable. Le maintien de la séparation est la décision adaptée à cette passe.

## 1. État et périmètre

Le rapport source [`BRODY_INFORMATION_PRESERVATION_REPRESENTATION_TRACE_V0.md`](BRODY_INFORMATION_PRESERVATION_REPRESENTATION_TRACE_V0.md) a été lu intégralement. Il identifie déjà les deux chemins distincts, les résultats reproduits pour `mari / Marie / marié`, l’absence d’audio pour `lait / café` et l’absence de preuve d’une obligation SENS→P6.

État Git au début de l’audit : HEAD `d026594f05d2343e2c7e708bf8eec8b6a1959d78`, branche R1 indiquée ci-dessus. Les trois manifestes WIP demeuraient modifiés; le rapport V0 et plusieurs dossiers de preuves/temp demeuraient non suivis. Certains chemins `docs/evidence/.../temp` produisent `Permission denied`. Aucun de ces fichiers/répertoires n’a été modifié, déplacé, nettoyé ou ouvert par contournement. Le chemin de ce rapport n’existait pas avant l’audit.

Périmètre lu : contrat `sens_state_entries`, `StateEntry`, assemblage B6, détecteur B7, adaptateurs de cognition, appelants de routes concernés, pipeline P6-I et rapports P6-I/H. Il s’agit d’un audit des interfaces et appels observables, sans exécution de tests ni appel de route/service.

## 2. Contrat d’entrée SENS

La fonction `sens_state_entries` est définie dans [`sens_adapter.py`](../app/harness/state_explicit/sens_adapter.py:44) avec l’interface :

```text
sens_state_entries(text, state_id="sens:frame", *, context=None, previous_contextual=None)
    -> tuple[StateEntry, ...]
```

Elle appelle `parse_utterance(text)`, `governable_summary(frame)` et `semantic_closure(frame)` (`sens_adapter.py:44-55`). Son payload principal sérialise la frame P1 complète et expose `raw`, `units`, `relations`, `coordinations`, actions demandées, ambiguïtés, éléments manquants, références non résolues, contradictions et clôture (`sens_adapter.py:56-85`). Aucun argument lexical/phonétique P6 n’est prévu dans cette signature; aucun champ P6 n’est ajouté au payload par cette fonction.

`StateEntry` (`contracts.py:98-155`) a un payload JSON générique et un enveloppe explicite de provenance, incertitude, statut, visibilité et tags. Son contrat de base est en lecture seule et non souverain (`contracts.py:1-24`). La généricité du payload permettrait techniquement à un producteur de transporter d’autres informations, mais elle ne crée aucune obligation sémantique d’inclure des données P6.

Le contrat de `sens_state_entries` est donc : **décrire la frame linguistique P1 pour le contexte SENS**, avec fermeture et incertitudes. Il n’est pas un contrat d’enrichissement phonétique ou d’interprétation par dictionnaire.

## 3. Contrat d’entrée/sortie P6-I

`analyze_text_with_lexical_grounding(text, extraction, convention=...)` est défini dans [`lexical_grounding.py`](../app/semantic/lattice/lexical_grounding.py:282). Il :

1. appelle P1 sur le texte;
2. compare tokens, formes normalisées et candidats morphologiques à l’extraction FreeDict;
3. conserve les entrées et variantes lexicales compatibles;
4. décode les prononciations P6-F et calcule les candidats prosodiques P6-G;
5. construit les candidats H1/H2 et la projection expressive H3;
6. retourne un **dictionnaire P6-I** avec provenance et incertitudes (`lexical_grounding.py:282-374`).

Le dictionnaire porte explicitement les statuts `CANDIDATES_CONDITIONAL_ON_HISTORICAL_NOTATION`, `CANDIDATE_OR_UNRESOLVED` et `CONSULTATIVE_PROJECTION`. Les incertitudes indiquent notamment que P1 n’atteste pas un lemme vérifié, que les correspondances lexicales ne sélectionnent pas de sens et que P6-G/H restent conditionnels (`lexical_grounding.py:350-374`). Le rapport P6-I qualifie son périmètre end-to-end de sorties candidates/consultatives P6-E/F/G/H/H3, bornées à la source vérifiée.

P6-I ne retourne pas un `StateEntry` SENS et ne prétend pas remplacer `sens_state_entries`. L’interface P6-I exige l’extraction FreeDict validée; l’interface SENS n’accepte que le texte et le contexte SENS optionnel. Aucun adaptateur entre ces deux contrats n’a été trouvé.

## 4. Appelants et consommateurs SENS observés

### Appelants directs / adaptateurs

- [`cognition_shadow_v0.py`](../app/integration/cognition_shadow_v0.py:20-28) appelle `sens_state_entries(text)`, enregistre les entrées, appelle `assemble_context` et transmet chaque entrée à `detect_unresolved`.
- [`cognition_shadow_memory_v0.py`](../app/integration/cognition_shadow_memory_v0.py:46-58) appelle également SENS, puis ajoute un snapshot mémoire déjà fourni; B7 reçoit toujours les entrées SENS. Le snapshot mémoire n’est pas une sortie P6.
- [`brody_operational_proposition_adapter.py`](../apps/obsidia_api/brody_operational_proposition_adapter.py:194-207) sérialise `sens_state_entries(brief)` et les lie au plan dérivé. Il vérifie la cohérence entre frame P1, projection et entrées B6.
- [`brody_editorial_composition.py`](../apps/obsidia_api/brody_editorial_composition.py:235) appelle `run_cognition_shadow(text=brief)`, dont le chemin passe par SENS → B6 → B7.
- [`routes/brody.py`](../apps/obsidia_api/routes/brody.py:884) appelle conditionnellement `run_cognition_shadow_with_memory`. Une autre branche de résolution appelle `sens_state_entries(req.message)` (`routes/brody.py:1082-1088`) puis donne l’entrée à `detect_unresolved`.

Les autres occurrences de `sens_state_entries` sous `tests/` sont des fixtures/vérifications. Les appels P6-I observés sont dans son module, le runner/diagnostic P6-V/V2 et `tests/test_p6_i_lexical_grounding.py`; aucun appelant SENS/API de `analyze_text_with_lexical_grounding` n’a été trouvé dans `app/`, `apps/`, `periphery/`, `tests/` ou `tools/` lors de la recherche ciblée.

### Consommateurs en aval

- `WorkingStateRegistry` reçoit des `StateEntry`.
- `assemble_context` projette les entrées selon requête/visibilité et sérialise leurs payloads; son contrat est de construire un paquet de contexte, sans résoudre la vérité ou le sens (`context_assembly.py:1-15, 70-...`).
- B7 `detect_unresolved` inspecte explicitement les marqueurs `unresolved_references`, `contradictions`, `ambiguities`, `missing`, `semantic_closure.reasons` et `semantic_frame.oblique_arguments` (`detector.py:18-19, 65-85`). Il ne lit pas de prononciation, résultat P6, syllabe, mètre ou rime.
- La route Brody consomme les demandes B7 dans la branche correspondante; les références de preuve restent les références SENS/StateEntry (`routes/brody.py:1082-...`).

L’assemblage générique pourrait exposer un payload supplémentaire si un producteur l’ajoutait, mais le détecteur B7 n’aurait pas pour autant un contrat d’interprétation des champs P6. Aucun consommateur examiné ne requiert ces champs.

## 5. Distinction entre données P1 et données exclusivement P6-I

| Information | Disponible depuis P1/SENS | Ajoutée par P6-I | Nécessaire au contrat sémantique textuel examiné ? |
|---|---|---|---|
| Texte original, tokens, spans, normalisation | Oui : frame P1 sérialisée | Réutilisés et liés par hash | Oui, le contrat SENS porte sur cette frame. |
| Catégories, analyses morphologiques, alternatives syntaxiques, unités et relations | Oui, dans la frame et le résumé SENS | Utilisées comme preuves candidates au grounding | Oui pour la représentation grammaticale; P1 les fournit déjà avec incertitudes. |
| Entrées FreeDict, IDs/version/SHA, méthode de correspondance, variante | Non dans le contrat SENS | Oui | Non démontré comme exigence de SENS; utile au pipeline lexical/expressif P6. |
| Transcription phonétique brute/décodée et statut de décodage | Non | Oui | Pas pour les contrats `semantic_closure`/`governable_summary` observés sur du texte. |
| Noyaux syllabiques, finales sonores, candidats métriques/rimaires | Non | Oui | Aucune règle/entrée de ces contrats ne les requiert. |
| Sélection de sens lexical final | Non | Non : P6-I dit explicitement qu’il ne choisit pas le sens | Non; aucune sélection sémantique ne doit être supposée. |

### Nécessité de la phonétique pour SENS

Pour l’analyse des entrées textuelles examinées (`mari`, `Marie`, `marié`), le contrat SENS décrit une frame grammaticale à partir de la graphie et des analyses morphologiques P1. La phonétique peut apporter des éléments de comparaison pour homophones ou prononciations, mais aucune précondition de `semantic_closure`, `governable_summary`, du détecteur B7 ou des appelants examinés ne la demande.

Dans un futur scénario d’entrée vocale, les informations acoustiques pourraient être nécessaires pour obtenir une transcription ou départager des formes homophones. Ce scénario est hors contrat actuel et audio reste HOLD. Aucun besoin phonétique de SENS n’est démontré ici.

## 6. Tableau de traçabilité demandé

| CAPACITÉ | PRODUCTEUR | CONSOMMATEUR | CONTRAT | LIAISON RÉELLE | PREUVE | STATUT |
|---|---|---|---|---|---|---|
| Structure grammaticale textuelle | P1 `parse_utterance` | SENS `sens_state_entries`, puis B6/B7 | Texte → frame P1 → `StateEntry` avec uncertainties/closure | Oui | `sens_adapter.py:44-85`; sorties observées en V0 pour les exemples | `CONNECTED_AND_IN_CONTRACT` |
| Résumé et clôture sémantiques SENS | `governable_summary`, `semantic_closure` | Payload de la `StateEntry`; consumers de contexte/B7 | Résumé structuré et marqueurs explicites; pas d’autorité | Oui | `sens_adapter.py:47-85`; contrat `StateEntry` | `CONNECTED_AND_IN_CONTRACT` |
| Grounding P1→FreeDict | `ground_p1_tokens` / pipeline P6-I | Evaluator P6-V/V2, tests et pipeline P6-I lui-même | Correspondances candidates, provenance, ambiguïtés; pas de sélection de sens | Non vers SENS; oui au pipeline P6-I | `lexical_grounding.py:155-280`; appels exclusivement P6/tests/outils | `OPTIONAL_INTEGRATION_NOT_IMPLEMENTED` |
| Prononciation/décodage | FreeDict P6-E, `decode_freedict_pronunciation` P6-F | P6-I/G/H | Variante sourcée et décodage conditionnel | Non vers SENS; oui dans P6-I | `lexical_grounding.py:282-374`; `freedict_phonetics.py:134, 387` | `OPTIONAL_INTEGRATION_NOT_IMPLEMENTED` |
| Syllabation/finales et versification | P6-G/H | H1/H2/H3 dans P6-I | Candidats, alternatives et incertitudes consultatifs | Non vers SENS; oui au pipeline P6-I | `phonetic_prosody.py:101, 235`; `french_versification.py:583`; `expressive_structures.py:86` | `OPTIONAL_INTEGRATION_NOT_IMPLEMENTED` |
| Projection expressive H3 | P6-I appelle `project_expressive_structures` | Sortie P6-I; aucun consommateur SENS observé | Projection consultative; aucune interprétation figurée automatique | Non vers SENS | `lexical_grounding.py:340-374`; `expressive_structures.py:86+` | `OPTIONAL_INTEGRATION_NOT_IMPLEMENTED` |
| Détection d’incertitudes cognitives | SENS `StateEntry` | B7 `detect_unresolved` | Uniquement marqueurs structurés de la frame SENS | Oui | `detector.py:18-19, 65-85`; `cognition_shadow_v0.py:20-28` | `CONNECTED_AND_IN_CONTRACT` |

## 7. Recherche de violation ou de contrat P6→SENS

Les éléments suivants ne montrent **pas** d’obligation P6→SENS :

1. La signature SENS ne reçoit pas d’objet P6, d’extraction lexicale ou d’évidence phonétique.
2. Son payload est dérivé de la frame P1 et de ses propres résumés/incertitudes.
3. Les consommateurs B6/B7 lisent des marqueurs explicitement définis dans ce payload; ils n’inspectent pas P6.
4. L’API P6-I retourne un dictionnaire différent d’un `StateEntry` SENS et marque ses résultats comme candidats/consultatifs.
5. Les rapports P6-I/H décrivent des sorties de la chaîne expressive; aucun contrat consulté n’impose que la route sémantique les consomme.

En conséquence, une liaison manquante n’est pas une rupture de contrat existant. Il n’y a pas de preuve de `CONTRACT_VIOLATION_PROVEN`. Il n’y a pas non plus de base pour dire qu’une séparation P6/SENS est une interdiction architecturale permanente; le statut décrit seulement l’implémentation et les contrats présents.

## 8. Décision technique

**Maintenir la séparation dans l’état actuel.** Ne pas raccorder P6-I à SENS et ne pas corriger un contrat SENS qui n’exige pas P6.

Si un futur besoin utilisateur requiert que SENS voie des preuves lexicales/phonétiques, la première étape devra être une décision/contrat explicite bornant : but sémantique, champs consultatifs admis, provenance, incertitude, règles de non-sélection et consommateurs concernés. Ce rapport ne propose pas ce raccordement comme travail immédiat.

Pas de tests exécutés : aucun code n’a changé et la mission demandait un audit de contrat. Pas de téléchargement, changement de manifeste, commit ou push.

## Conclusion obligatoire

`OPTIONAL_INTEGRATION_NOT_IMPLEMENTED`

Décision : **maintenir la séparation; aucune correction de contrat ni raccordement n’est justifié par les contrats existants.**
