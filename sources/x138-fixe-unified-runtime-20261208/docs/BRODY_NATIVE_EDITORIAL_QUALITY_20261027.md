# Brody — Qualité rédactionnelle native V1/V2 — 2026-10-27

Mode: APPLY  
Layer: CONNECTORS  
Scope: Compositeur et réalisation native, validation hors réseau ; Studio inchangé  
Risk: MEDIUM  
Files touched: deux sources productrices, un nouveau fichier de tests et ce rapport.

## Résultat

Amélioration ciblée démontrée, pas de validation globale de la qualité éditoriale. 29 nouveaux tests PASS ; régression comparée 514 PASS / 10 FAIL avant et après, mêmes identifiants. Aucun test existant ni assertion historique n'a été modifié.

| Verdict | Résultat |
|---|---|
| ROOT_CAUSES_IDENTIFIED | YES, causes réparties entre composition, plan et réalisation |
| NATIVE_LANGUAGE_IMPROVEMENTS | PARTIAL : référents bornés, question fidèle, coordination et faux exemple supprimé |
| V1_QUALITY_BEFORE_AFTER | Moins de répétitions ; manque de substance opérationnelle explicitement conservé |
| V2_QUALITY_BEFORE_AFTER | Moyen/but rétablis dans la question ; développement coordonné, phrase encore longue |
| GRAMMAR_TESTS | 29 tests ciblés PASS ; les échecs grammaticaux historiques restent ouverts |
| DISCOURSE_TESTS | PASS ciblé, sans preuve d'amélioration générale multisujet |
| PROVENANCE_PRESERVED | YES : relations sources, antécédents, propositions et empreintes de phrases rejoués |
| NEGATIVE_GATES_PASS | YES pour les refus ciblés ; aucun GREEN global de gouvernance |
| REGRESSION_RESULTS | 514 PASS / 10 FAIL historiques inchangés + 29 PASS nouveaux, soit 543 PASS / 10 FAIL sur deux commandes disjointes |
| STUDIO_BASELINE_UNCHANGED | YES : 3 803 fichiers surveillés identiques ; 1 537 fichiers déployés vérifiés |
| READY_FOR_STUDIO_TRANSFER | CANDIDAT HORS RÉSEAU ; transfert et admission sous nouvelles empreintes non exécutés |

## Diagnostic causal

| Étape | Observation et correction |
|---|---|
| Brief / IR | Le moyen IA, le but service client et la contrainte contact humain sont déjà représentés. Aucune correction du parser n'est nécessaire pour ce cas. Les inconnues et POSSESSOR_UNRESOLVED restent présentes. |
| Propositions | `_semantic_operations` fabriquait `trial` à partir du seul objet du but : « porter sur son service client ». Ce n'est pas un exemple opérationnel. Cette proposition redondante n'est plus produite ; aucun exemple de remplacement n'est inventé. |
| Plan V1 | Les quatre rôles obligatoires imposaient l'exemple même sans contenu. Le sélecteur et le réalisateur acceptent précisément introduction/développement/conclusion, uniquement pour les opérations sémantiques. Le brief historique conserve son exemple et son plan. |
| Question V2 | `_v2_operations` ajoutait « aider à » sans relation justificative et omettait l'usage de l'IA. La question emploie désormais le prédicat et les arguments de `bound`, sous une modalité interrogative non assertive. « Est-ce qu'une… » était déjà syntaxiquement correct : le défaut était relationnel. |
| True Voice V1 | La répétition du groupe nominal provenait de la réalisation indépendante des sections. L'anaphore utilise le déterminant grammatical, un même agent IR unique, la même portée et modalité et la section immédiatement précédente. Les relations sources complètes restent intactes. Un exemple ou agent intermédiaire interdit cette reprise. |
| True Voice V2 | La section ELABORATES répétait l'agent de main_idea. Une coordination réelle dans une même phrase remplace cette répétition, avec toutes les propositions et réalisations tracées. Aucune élision après un point. |
| Modalités | Les conditionnels reflètent HYPOTHETICAL_NOT_VERIFIED et la perspective source. Ils ne sont pas transformés en certitudes ou impératifs par préférence stylistique. Leur surabondance reste donc partiellement non résolue. |
| Admission publique | V1 avait une publication interdite mais pas de flag explicite de revue humaine. Ajout additif de `human_review_required=true` au contrat commun ; les indications contraires de publication/revue en entrée sont désormais refusées. Les anciens receipts restent inchangés. |

Fonctions modifiées : `brody_editorial_composition.py::_select_and_plan`, `_v2_operations`, `_semantic_operations`, `compose_native_editorial` ; `brody_true_voice_adapter.py::_realize_brody_editorial_v2`, `realize_brody_editorial_plan`, `expose_public_editorial_artifact`.
Fonctions réutilisées : `french_grammar.parse_utterance`, `project_editorial_brief`, `native_realization.realize_semantic_relation`, calibrateur C275 et vérification native par recomposition. Aucun nouveau moteur ni banque de phrases.

## Textes intégraux : même brief, aucune retouche manuelle

Brief : « Rédige une publication LinkedIn expliquant Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ? »

Les textes avant proviennent du rejeu des deux sources sauvegardées, avec leurs propres chemins/empreintes de snapshot. Les textes après proviennent des sources corrigées. Les deux passent par le même harnais, le même corpus en lecture seule et les mêmes entrées. Ce sont des compositions hors réseau ; pas de nouveaux résultats HTTP.

### V1 avant

Une petite entreprise utiliserait l'IA pour améliorer son service client.

Une petite entreprise viserait à ne pas perdre le contact humain, examinerait son service client et vérifierait les limites de cet essai.

Un premier essai porterait sur son service client.

Une petite entreprise comparerait les résultats de cet essai avec l’objectif retenu.

### V1 après

Une petite entreprise utiliserait l'IA pour améliorer son service client.

Elle viserait à ne pas perdre le contact humain, examinerait son service client et vérifierait les limites de cet essai.

Elle comparerait les résultats de cet essai avec l’objectif retenu.

### V2 avant

Est-ce qu'une petite entreprise peut aider à améliorer son service client ?

Une petite entreprise utiliserait l'IA pour améliorer son service client. Une petite entreprise viserait à ne pas perdre le contact humain, examinerait son service client et vérifierait les limites de cet essai.

Par exemple, un premier essai porterait sur son service client.

Avant de poursuivre, une petite entreprise comparerait les résultats de cet essai avec l’objectif retenu.

### V2 après

Est-ce qu'une petite entreprise peut utiliser l'IA pour améliorer son service client ?

Une petite entreprise utiliserait l'IA pour améliorer son service client, viserait à ne pas perdre le contact humain, examinerait son service client et vérifierait les limites de cet essai.

Avant de poursuivre, une petite entreprise comparerait les résultats de cet essai avec l’objectif retenu.

## Évaluation observable

| Critère | V1 | V2 |
|---|---|---|
| Grammaire | Anaphores Elle tracées ; possessif son inchangé | Question réutilisant la bonne relation ; coordination conjuguée |
| Fluidité | Répétition du groupe nominal réduite de 3 occurrences à 1 | Deux phrases centrales regroupées ; la phrase obtenue reste lourde |
| Discours | Trois paragraphes au lieu de quatre ; suppression du pseudo-exemple | Question, proposition/développement, évaluation ; pas d'exemple injustifié |
| Densité | Pas de connaissance opérationnelle supplémentaire ; une redondance retirée | Moyen IA présent dans l'accroche ; contenu encore général |
| Fidélité | IA, service client, contact humain conservés | Ajout non justifié « aider à » retiré |
| Différenciation | Exposé sobre, anaphore entre sections | Question orientée vers le but, coordination explicite et transition finale ; différenciation réelle mais limitée |
| Provenance | Relation source + antécédent + ids de phrase conservés | Coordination inter-rôles explicitement tracée et empreinte recalculée |
| Limites | EXAMPLE_CONTENT_UNAVAILABLE, aucune statistique ou réussite d'entreprise inventée | Même limite ; aucune causalité nouvelle ou fait vérifié revendiqué |

L'amélioration n'est pas une hausse démontrée de richesse éditoriale. Le texte reste largement fondé sur des opérations consultatives générales. Les transitions historiques V2 et le vocabulaire d'opérations existant ne sont pas présentés comme une créativité nouvelle. L'anaphore est bornée aux agents représentés par l'IR : ce n'est pas un résolveur général de tous les référents possibles dans les objets.

## Tests et preuves

- RED initial : 5 FAIL / 12 PASS, avant correction (question, faux exemple V1/V2, coordination V2, répétition V1).
- RED de garde complémentaire : 7 FAIL / 22 PASS avant les gardes finales : flag de revue V1 absent, plan court trop largement admis et indicateurs contradictoires de publication/revue non refusés.
- Final : **29 PASS / 0 FAIL**, nouveau fichier `tests/integration_cognition/test_brody_editorial_language_quality.py`.
- Régression de référence avant : **514 PASS / 10 FAIL**, 103,17 s.
- Régression après première correction : **514 PASS / 10 FAIL**, 77,75 s.
- Régression finale après gardes : **514 PASS / 10 FAIL**, 60,61 s. Même ensemble de dix échecs, sans correction hors périmètre.

Les nouveaux tests couvrent : provenance et recomposition, absence d'exemple inventé, invariance des modalités, exclusion d'une sortie Qwen non qualifiée, HOLD/BLOCK V1/V2, portée/agent différents et intermédiaire, exemple intercalé, restriction du plan sans exemple, altération d'identifiants de phrase, revue humaine et publication, et quatre réponses du vrai responder Python V1/V2 normal/compact. Le modèle est interdit par un adaptateur de test ; réseau et persistance productrice sont bloqués. Ce n'est pas une exécution HTTP ni une preuve de runtime déployé.

La régression existante couvre les baselines IA/gain de temps, le service client, les observations Oracle V1/V2 normal/compact, les preuves falsifiées/absentes, contradictions, substitutions Qwen et inconnues bloquantes. Les tests de l'observation Oracle restent distincts et n'autorisent aucune causalité générale.

### Dix échecs historiques, toujours ouverts
- `tests/integration_cognition/test_brody_native_linguistic_ownership_red.py::test_r8_b6_and_b7_advisory_context_retains_priority`
- `tests/integration_cognition/test_brody_public_editorial_v2_opt_in.py::test_current_studio_still_accepts_its_pinned_v1_and_rejects_new_producer_identity`
- `tests/integration_cognition/test_native_editorial_capacity_required.py::test_level_c_original_brody_draft_and_studio_artifact`
- `tests/test_language_flow_projection.py::test_same_object_can_participate_in_temporal_epistemic_and_governance_flows`
- `tests/test_semantic_grammar_regressions.py::test_infinitive_under_unrecognized_governor_is_embedded`
- `tests/test_semantic_grammar_regressions.py::test_negated_belief_keeps_embedded_event_positive`
- `tests/test_semantic_grammar_regressions.py::test_passive_under_modal`
- `tests/test_semantic_grammar_regressions.py::test_requests_in_disguise_hold[essaie`
- `tests/test_semantic_grammar_regressions.py::test_substring_is_not_a_verb`
- `tests/test_semantic_lattice_primitives.py::test_connection_kinds_from_language`

Les cinq briefs de contrôle restent séparés : REF et A disponibles V1/V2 ; B et D en HOLD faute d'explication causale qualifiée ; C en HOLD avec contenu essentiel grammaticalement non analysé. Aucun test n'a été assoupli pour convertir ces refus en brouillon.

## Fichiers, préservation et frontières

Sources modifiées exclusivement dans le producteur :

1. `apps/obsidia_api/brody_editorial_composition.py`.
2. `apps/obsidia_api/brody_true_voice_adapter.py`.
3. Nouveau `tests/integration_cognition/test_brody_editorial_language_quality.py`.
4. Nouveau présent rapport `docs/BRODY_NATIVE_EDITORIAL_QUALITY_20261027.md`.

Les empreintes avant/après, les deux diffs contre le WIP sauvegardé, les JSON de composition complets, les journaux et les JUnit sont dans le dossier d'artefacts lié ci-dessous. Les 178 fichiers surveillés apps/grammaire ne diffèrent que par les deux sources prévues. Le WIP préexistant n'est ni supprimé ni remplacé par HEAD. HEAD inchangé : `86640b83f6c81f3d4064af4a3fdac89adbc2cfca`.

Studio : les 3 803 fichiers surveillés, dont les configurations et preuves E2E, restent identiques. Manifeste de déploiement inchangé ; 1 537 empreintes vérifiées, zéro écart. Aucune synchronisation ni redémarrage ; LOT1 et autopilot n'ont pas été modifiés. Les imports/tests sont empêchés d'écrire hors des artefacts ; les tentatives de sondes Graphiti et de ledger des anciennes fonctions sont bloquées et consignées, pas exécutées en réseau ou en persistance. Le garde Python n'est pas présenté comme une isolation complète Windows.

KX108, C273/C274, B8, grammaire et réalisation morphologique de base ne sont pas modifiés. MEMORY_WRITE_HOLD conservé ; aucun modèle réel, POST, écriture canonique, publication, commit, push, merge ou reset.

## Prochaine action unique

Examiner les quatre brouillons avant/après et décider si ces gains bornés justifient un transfert ciblé des deux sources vers Studio avec mise à jour explicite du manifeste et tests d'admission. Aucun transfert n'a été lancé ; les nouvelles empreintes ne sont pas acceptées silencieusement par Studio. Pas de GREEN global tant que les dix échecs historiques restent ouverts.

| État | Constat |
|---|---|
| FAIT | Corrections natives ciblées, tests RED puis validation hors réseau et rapport. |
| PROUVÉ | 29 nouveaux PASS, aucune nouvelle régression sur les 524 tests comparés ; provenance et refus ciblés. |
| INCERTAIN | Gain qualitatif général, richesse multisujet et comportement HTTP de cette version non démontrés. |
| RESTANT | Exemple opérationnel qualifié, prose moins lourde sans changement de statut épistémique ; dix échecs historiques ; éventuel transfert Studio séparé. |

STOP — BRODY_NATIVE_AUTHOR / HUMAN_REVIEW_REQUIRED / MEMORY_WRITE_HOLD / NON_FREEZE.

Artefacts : [native_editorial_quality_20261027](C:/Users/User/.codex/visualizations/2026/10/16/01a14555-4da0-79f3-a5bc-76c3d8477dc6/native_editorial_quality_20261027).
