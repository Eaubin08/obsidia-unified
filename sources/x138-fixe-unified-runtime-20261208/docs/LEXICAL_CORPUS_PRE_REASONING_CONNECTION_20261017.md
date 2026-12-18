# Raccord du corpus lexical au préraisonnement Brody — 2026-10-17

Mode: APPLY
Layer: CONNECTORS
Scope: raccord lexical hors réseau, sans déploiement Studio
Risk: MEDIUM
Files touched: trois modules existants, interface corpus réutilisée, pin de provenance, tests, présent rapport.

## Réutilisation et provenance

Dépôt : Eaubin08/obsidia-x108-proofs.
Worktree : obsidia-jarvis-advanced-integration-v0.
Branche : feat/jarvis-advanced-obsidia-integration-v0.
Base initialement inspectée : 42eb7e8f4e1620e4dc0b16de53a97178438af9f8.
Base au raccord : 8393b859f086b5ba13bcb39efa0eef1843abac92.
Le commit Sigma concurrent n'a pas changé les trois blobs lexicaux ciblés.

Interface réutilisée : `periphery/language/lexical_corpus.py`, fonction
`is_known_lexical_item()`, branche feat/claude-linguistic-repair-m42-v0,
commit d4e93f994155a9bec26cc53c6ea5dc9a781bd71a,
blob 72b991a34fc403f1421f720227db7a1689c10f89.
Cette interface existante est reprise avec un contrôle d'identité des données
et une ouverture SQLite mode=ro + query_only. Aucun nouveau lexique ou moteur
linguistique, aucune ingestion, aucun téléchargement.

Corpus déjà présent : data/linguistic_corpus/lexicon.db, 555843584 octets.
SHA-256 avant/après : a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd.
PRE_REASONING_CORPUS_PIN_V1.json épingle également MANIFEST.json et
INGESTION_REPORT.json. Le module vérifie l'empreinte du pin, la provenance,
la taille et le digest du corpus (digest mis en cache selon son identité fichier).
Rapport d'ingestion : 843969 lemmes, 2002724 formes, 307892 sens.
Provenances déclarées dans les rapports existants : Morphalou 3.1 (LGPL-LR),
UniMorph français/anglais (CC-BY-SA 4.0), exceptions WordNet (licence WordNet),
Open English WordNet 2025 (CC-BY 4.0), French Thesaurus (MPL/LGPL).
Ces versions/licences proviennent des artefacts épinglés ; aucune vérification
ou récupération externe n'a été effectuée pendant cette passe.

Principe R6 repris : 0001f80b, e9f910c6, 63735ba5.
Une preuve de vocabulaire ne résout ni référent, ni proposition, ni fait.

## Chemin raccordé

build_brody_pre_reasoning_snapshot
→ qualify_unknowns
→ calibrate_lexical_with_corpus
→ calibrate_lexical_knownness + is_known_lexical_item
→ unresolved_unknowns qualifiées
→ C265/C266/C273/C274 et reasoning_directive inchangés.

Les formes originales NFC sont utilisées pour interroger le corpus ; la clé
normalisée sans accents reste celle du diagnostic canonique.
Les inconnues brutes ne sont pas effacées de l'IR.
Les attestations sont exposées séparément : lexically_attested_unknowns et
lexical_attestations ; elles ne rejoignent pas semantically_resolved_unknowns.
verified_facts reste vide. Aucun verdict souverain n'est produit.

Les entrées historiques known_concept_ids, entities, retrieval_targets et
semantic_query_snapshot sont conservées. Les dettes IR seules, les champs
conceptual_unknowns/semantic_unknowns/unresolved_references/factual_unknowns et
les entités explicitement non résolues ont priorité sur l'attestation lexicale.
Les chaînes/None/objets ne sont pas traités comme des listes de tokens par
le nouveau raccord de l'adapter. Les listes hétérogènes restent bornées.

Les noms capitalisés restent conservativement non attestables pour éviter
l'effacement d'un nom propre homographe d'un mot courant ou d'un verbe.
Aucun accent n'est deviné : redige/redaction/competences absents du corpus
restent inconnus ; rédige/rédaction/compétences peuvent être attestés.

## Résultats hors réseau

Test de la demande LinkedIn exacte : RED avant raccord (champ corpus absent).
Après raccord : 14 cibles sans corpus → 1 cible, ardennes.
13 formes attestées : petite, entreprise, peut, elle, utiliser, intelligence,
artificielle, gagner, temps, gros, budget, competences, techniques.
Aucun fait vérifié, aucune résolution sémantique fabriquée.
Le parcours réel de fonctions conserve RESOLVE_BEFORE_ASSERT pour ardennes.
La rédaction originale Brody n'est donc pas démontrée par cette passe.

Régression productrice ciblée : **70 PASS, 0 FAIL**, incluant 38 nouveaux tests.
Fichiers de régression : test_unknown_qualifier,
test_brody_unknown_qualification_integration, test_brody_pre_reasoning_adapter,
test_pre_reasoning_calibrator_c265_c274, test_pre_reasoning_directive,
test_reverse_os_pre_reasoning_c265_c274_e2e,
test_brody_pre_reasoning_directive_integration,
test_brody_real_response_pre_reasoning_causal,
test_brody_existing_ir_unknown_lexical_contract,
test_brody_lexical_unknown_context_v2_e2e,
test_brody_lexical_corpus_qualification_connection.

Les nouveaux tests interdisent les connexions réseau. Ils couvrent accents
NFC/NFD, français sans accents, noms propres et homographes, tokens inventés,
inconnues conceptuelles/factuelles, références ambiguës, contradictions,
entrées mal formées, indisponibilité, pin invalide, digest corrompu simulé,
caches lors d'une source indisponible, et SQLite readonly sur fixture.
Les contrôles HOLD/BLOCK vérifient que le raccord ne gagne aucune autorité ;
les refus finaux restent de la responsabilité des gates existantes inchangées.
Aucun appel Qwen/provider/retrieval n'est ajouté.

Régression Studio ciblée : **285 PASS, 0 FAIL** : test_studio_e11_lot1.py et
test_studio_e11_diagnostics.py, données synthétiques et transports simulés.
La première tentative avec temporaires hors Studio a échoué sur le garde
JOURNAL_OUTSIDE_STUDIO (manifesté par REFUSED) ; cette exécution a été arrêtée.
Un second essai en sandbox s'est bloqué dans les tests ASGI et a été arrêté.
L'exécution finale hors sandbox, temporaires sous Studio/data/experiments,
a terminé en 7.51 s. Aucun garde n'a été assoupli pour ces tests.
Les résultats ne constituent pas une régression complète du dépôt producteur.

## Invariants et limites

Empreintes identiques avant/après : pre_reasoning_calibrator.py,
reasoning_directive.py, studio_ai.py, server.py, studio_e11_contract.py,
studio_e11_deployment.py et data/autopilot.json.
Aucune modification du déploiement Studio cbad0125, de C273, de
RESOLVE_BEFORE_ASSERT, de KX108, du corpus ou de ses rapports source.
Les artefacts de tests Studio sont synthétiques et temporaires ; aucun reçu
réel ou contenu privé n'a été ajouté aux journaux expérimentaux opérationnels.

Le premier mot capitalisé peut rester inconnu par prudence.
Un mot courant peut désigner un concept non résolu : la garantie porte sur
les dettes explicitement typées/IR seules réellement transmises, pas sur une
compréhension sémantique universelle. Une absence de métadonnées conceptuelles
ne constitue pas une preuve de résolution.
Les caches/connexions repris ne sont pas conçus pour une base modifiable en
continu. L'identité est contrôlée avant chaque calibration ; une source
absente ou non conforme bloque les nouvelles attestations. Ce corpus doit
rester épinglé, pas remplacé à chaud pendant une calibration.

## Livraison et retour arrière

Modifications locales non commitées. Préserver les WIP concurrents Sigma et
les autres fichiers préexistants. Aucun stage/commit/push, POST réel,
redémarrage, publication ni activation Studio.

Artifacts : visualizations/.../lexical_qualifier_connection : before/, after/,
plan.json, metrics.json, regression.xml, studio_regression.xml,
final_verification.json. Les sauvegardes des trois modules permettent un
retour ciblé uniquement si leurs empreintes courantes correspondent encore
au raccord appliqué ; ne jamais restaurer par-dessus un nouveau WIP.
Retirer seulement les nouveaux fichiers de ce raccord après vérification.
Ne pas modifier ni reconstruire la base lexicon.db.

LEXICAL_CORPUS_CONNECTED=YES
PRE_REASONING_QUALIFIER_CONNECTED=YES
FALSE_UNKNOWN_REDUCTION=14_TO_1_ON_EXACT_QUESTION
REAL_UNKNOWNS_PRESERVED=YES_WITH_TESTED_SCOPE_ABOVE
KX108_ONLY
REGRESSION_PASS=TARGETED_70_PRODUCER_PLUS_285_STUDIO

STOP après validation hors réseau. Aucun déploiement automatique.

Contrôle final : HEAD concurrent a0669dc26a8b3de37db30d4c4c57fe4e9b824345
(fix Sigma), limité aux cinq fichiers Sigma déjà signalés ; aucun recouvrement
avec les sept fichiers du raccord. Les empreintes du raccord et les invariants
ont été revérifiés après ce changement. Aucun commit réalisé par cette tâche.
