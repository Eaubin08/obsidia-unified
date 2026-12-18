# Brody — validation documentaire d’une relation explicative

## Résultat : HOLD du raccord causal, frontière documentaire démontrée

Le cas logiciel réel est disponible et exécuté hors réseau. Aucune attestation B8 indépendante applicable n’a été retrouvée dans les index inspectés. Le port existant admet exclusivement des liaisons lexicales/sémantiques. Il ne fournit pas de relation causale qualifiée au compositeur. Les étapes de sélection explicative et de réalisation d’une explication documentée ne sont donc pas démontrées.

| Champ | Résultat |
|---|---|
| REAL_CAUSAL_EVIDENCE_AVAILABLE | NO au sens d’une preuve documentaire B8 admissible ; cas logiciel local disponible |
| CAUSAL_PROOF_ACCEPTED | NO |
| EXPLANATORY_PROPOSITIONS_SELECTED | NO |
| NATIVE_EXPLANATION_PRODUCED | NO |
| PROVENANCE_PRESERVED | YES — source réelle et fixtures séparées |
| NEGATIVE_GATES_PASS | YES dans les cas testés ; révocation simulée |
| REGRESSION_RESULTS | 417 PASS / 10 FAIL ; nouveaux FAIL=0 |
| STUDIO_BASELINE_UNCHANGED | YES |

## 1. Source réelle sélectionnée

- Dépôt : `obsidia-x108-proofs`, worktree de développement `C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0`.
- HEAD : `011397c39be7fa1bc34dc31f0670d50331ca49c7`. Les changements éditoriaux précédents restent WIP ; ils ne sont pas assimilés à ce commit.
- Source : `periphery/blockchain/oracle_freshness_gate.py::evaluate_oracle_freshness`, lignes 34–75.
- SHA-256 : `8dc5b03555898103ccbab07266fc4386ff81567a6f1a7dbdaaee0dd158a43049`.
- Test existant : `tests/periphery/test_oracle_freshness_gate.py::test_stale_data_hold`, avec `test_fresh_data_allowed` comme contrôle.
- SHA-256 du fichier de tests : `c64bc88c6af0448b4baa76222302d6421cd341e428e86dc5709f628e6b1218dd`.

Intervention contrôlée : horloge fixe, même oracle, mêmes données d’âge 301 s. Avec un seuil de 302 s : ALLOW ; avec un seuil de 300 s : HOLD, is_fresh=false et stale_risk_flag=true. Le code relie explicitement le dépassement du seuil au résultat. Cela démontre une dépendance du comportement logiciel dans ce périmètre, pas une loi causale du monde, ni une autorisation souveraine KX108.

`REAL_SOURCE_OBSERVATION.json` conserve source, empreintes, fonction, condition, conséquence, portée et limites. Aucun VerificationRecord n’a été créé pour cette source réelle.

## 2. Recherche de l’attestation et contrat applicable

11 index locaux nommés ont été examinés : index documentaire Brody et autres index periphery/agents, index Native Memory, résumé source_registry. Les marqueurs b8ver_, SOURCE_PROVENANCE_VERIFIER et VerificationRecord n’y ont pas été retrouvés. Les chemins et empreintes, sans contenu documentaire privé, sont dans `REGISTRY_SEARCH_EVIDENCE.json`. Cette recherche bornée ne prouve pas une absence dans tous les dépôts ou branches.

`DocumentaryProofAdapter._source_status()` exige notamment :

1. Un PinnedDocument, KnowledgeClaim DOCUMENTARY_CLAIM, EvidenceRef et VerificationRecord indépendamment épinglé.
2. Catégorie exacte LEXICAL_SEMANTIC_BINDING, symbol et scope correspondants.
3. Identités, versions, source_refs et evidence_refs cohérentes ; famille SOURCE_PROVENANCE_VERIFIER, méthode et identité de vérification explicitement approuvées.
4. Validité temporelle et version source compatibles ; chemin autorisé ; SHA exact ; octets UTF-8 identiques à la déclaration attestée.

`brody_cognitive_resolution._qualify()` applique ensuite les transitions B8 CANDIDATE → SUPPORTED → VERIFIED pour cette même catégorie lexicale. VERIFIED n’étend ni la portée ni la catégorie. Le port ne vérifie pas une causalité générale.

La source réelle fournie sans attestation retourne DOCUMENT_CONTRACT_INVALID. La présence du code, son hash et ses tests ne créent ni attestation ni habilitation implicite.

## 3. Simulation contractuelle séparée

Le test réutilise `pinned_document()` et le corpus de fixtures existant : identités fixture:*, fichier SYNTHETIC_ONLY.txt dans le répertoire temporaire isolé. La déclaration de florvaxium n’est pas une connaissance réelle. Les objets synthétiques SATISFIED sont des fixtures de test, jamais des attestations de production.

Le positif lexical appelle réellement DocumentaryProofAdapter.find() puis _qualify() et atteint VERIFIED dans les snapshots B8 en mémoire. Aucun writer de production, aucune admission mémoire canonique et aucun nouveau vérificateur ne sont ajoutés.

Changer la catégorie synthétique en CAUSAL_RELATION, même avec des liaisons d’identités cohérentes, est refusé par le contrat réel. Une preuve lexicale SATISFIED envoyée comme dictionnaire de claim au compositeur est exclue : aucune proposition explicative et aucun plan ne sont sélectionnés. Ce test observe la frontière d’entrée actuelle ; il ne prouve pas un port typé DocumentaryEvidence connecté au compositeur.

## 4. Résultats des refus

| Cas | Observation exigée et obtenue |
|---|---|
| Inférence non étayée | DOCUMENT_ASSERTION_UNVERIFIED ; aucun bundle qualifié |
| Corrélation, séquence ou question « pourquoi » | Aucun CAUSES établi dans les trois formulations testées ; grounded=false |
| Contradiction | DOCUMENT_ASSERTION_CONTRADICTED au port ; CONTRADICTORY_CONTEXT au compositeur |
| Source absente | DOCUMENT_ABSENT ; aucun bundle |
| Portée incompatible | DOCUMENT_SCOPE_MISMATCH |
| Preuve révoquée | DOCUMENT_ATTESTATION_UNVERIFIED après retrait simulé de l’ancre |
| Source modifiée | DOCUMENT_PROVENANCE_INVALID |
| Source expirée | DOCUMENT_STALE selon le contrat temporel de la source |
| Qwen seul | Aucune preuve ; aucun plan ni brouillon ; auto-déclaration VERIFIED ignorée |
| Catégorie causale synthétique | DOCUMENT_CONTRACT_INVALID |

La révocation testée est un retrait d’ancre dans le registre synthétique, pas une preuve de flux de révocation opérationnel. Les exemples de corrélation ne constituent pas un théorème de couverture linguistique générale.

## 5. Tests et régression

- Commande ciblée : `python -X utf8 -B offline_runner.py causal` : **65 PASS / 0 FAIL**.
- Répartition : 23 nouveaux tests de frontière, 5 tests existants du cas réel, 25 tests documentaires et 12 tests du registre.
- Régression : `python -X utf8 -B offline_runner.py all_final` : **417 PASS / 10 FAIL**, 427 tests.
- Référence précédente, empreintes des fichiers runtime recontrôlées avant exécution : 352 PASS / 10 FAIL. Les ensembles de FAIL sont identiques=True.
- Les huit échecs historiques, le fixture Studio ancien et le défaut de projection multirôle des flux restent séparés des nouveaux tests. Aucun GREEN global.
- Les cinq briefs V1/V2, les baselines exactes de référence, les diagnostics, la provenance native et les refus HOLD/BLOCK sont inclus dans la régression.

Échecs exacts conservés :

- `tests.test_language_flow_projection::test_same_object_can_participate_in_temporal_epistemic_and_governance_flows`
- `tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_current_studio_still_accepts_its_pinned_v1_and_rejects_new_producer_identity`
- `tests.test_semantic_grammar_regressions::test_passive_under_modal`
- `tests.test_semantic_grammar_regressions::test_infinitive_under_unrecognized_governor_is_embedded`
- `tests.test_semantic_grammar_regressions::test_substring_is_not_a_verb`
- `tests.test_semantic_grammar_regressions::test_negated_belief_keeps_embedded_event_positive`
- `tests.test_semantic_grammar_regressions::test_requests_in_disguise_hold[essaie de lancer le script]`
- `tests.test_semantic_lattice_primitives::test_connection_kinds_from_language`
- `tests.integration_cognition.test_brody_native_linguistic_ownership_red::test_r8_b6_and_b7_advisory_context_retains_priority`
- `tests.integration_cognition.test_native_editorial_capacity_required::test_level_c_original_brody_draft_and_studio_artifact`

## 6. Préservation et effets

- Fichiers ajoutés uniquement : `tests/integration_cognition/test_brody_documented_causal_boundary.py` et ce rapport dans `docs/BRODY_DOCUMENTED_CAUSAL_BOUNDARY_OFFLINE.md`.
- Aucun changement de brody_editorial_composition.py, DocumentaryProofAdapter, True Voice, grammaire, B8 ou kernel. Les 14 empreintes de sources sauvegardées sont inchangées=True.
- 33 empreintes Studio/manifest inchangées=True ; 1535 fichiers du déploiement conformes au manifeste, écarts=0.
- Aucun POST, appel Qwen réel, serveur démarré/redémarré, publication, commit ou push.
- Les tests documentaires existants simulent admission et stockage seulement sous le répertoire temporaire des artefacts. Aucun writer de production n’est ajouté ni activé ; MEMORY_WRITE_HOLD reste la frontière de production.
- Garde hors réseau : 24 tentatives réseau bloquées et 30 tentatives d’écriture hors artefacts bloquées ; aucune n’a été exécutée. SQLite reste en lecture seule pour les corpus producteurs. La garde de test ne constitue pas un confinement Windows complet.

## FAIT / PROUVÉ / INCERTAIN / RESTANT

| État | Résultat |
|---|---|
| FAIT | Harnais hors réseau ajouté ; source logicielle réelle et fixtures documentaires exercées séparément. |
| PROUVÉ | Dépendance âge/seuil/HOLD du composant réel, qualification lexicale synthétique et maintien des refus causaux. |
| INCERTAIN | Existence d’une attestation causale admissible hors des registres inspectés ; aucun statut global d’absence affirmé. |
| RESTANT | Contrat de qualification causale autorisé, preuve indépendante correspondante, raccord typé au compositeur et explication native fondée sur cette preuve. |

## Blocage et prochaine action unique

Le contrat actuel ne fournit pas le type de preuve nécessaire. Raccorder maintenant son statut lexical VERIFIED à une assertion causale élargirait sa portée sans habilitation. Ce raccord n’a pas été construit.

Prochaine action proposée : spécifier la portée et la méthode d’une attestation documentaire explicative applicable au cas logiciel sélectionné, en réutilisant les objets B8 existants, avant toute extension du raccord. Ne pas fabriquer l’attestation ni lui attribuer une autorité nouvelle.

STOP — HOLD du raccord causal ; aucun moteur causal nouveau, aucun brouillon explicatif prétendument démontré.
