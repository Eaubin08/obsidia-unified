# Test causal de progression cognitive à deux rencontres — 2026-10-22

Mode: APPLY ciblé tests/connecteurs
Layer: CONNECTORS
Scope: fixtures hors réseau et correction reproduite d'une référence Python
Risk: MEDIUM
Files touched: les quatre fichiers de livraison ci-dessous.

## Périmètre et provenance

Dépôt : Eaubin08/obsidia-x108-proofs.
Worktree : C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0.
Branche : feat/jarvis-advanced-obsidia-integration-v0.
HEAD vérifié avant/après : 457f0ccfc323a369bfcf0e4e862bb6f1c9a28a05.
Les trois WIP lexicaux préexistants sont conservés par empreintes.
Aucun checkout, merge, stage, commit, push, redémarrage ou POST.
Studio, C273, reasoning_directive, B10 et corpus lexical inchangés.

Fichiers de livraison :
- apps/obsidia_api/brody_neural_generation_adapter.py : une référence corrigée.
- tests/integration_cognition/two_encounter_support.py : composition TEST ONLY.
- tests/integration_cognition/test_two_encounter_progression.py : 26 tests.
- docs/TWO_ENCOUNTER_COGNITIVE_REPLAY_20261022.md : présent rapport.

## Reproduction et correctif minimal

Un test exécuté avant correction reproduit NameError: r1_lower is not defined
sur les hypothèses M41 sans inconnues B6, dans reassess_cognitive_evidence_delta.
Remplacement exact : r1_lower -> r1_norm (variable existante).
Aucune règle de fermeture, C273 ou décision de gouvernance modifiée.

## Composants réellement réutilisés

1. build_brody_pre_reasoning_snapshot et qualify_unknowns ; lexical brut conservé.
2. _llm_activation_from_route : fonction pure existante extraite par AST, sans
   importer/démarrer le service Ingress. La route d'entrée est une FIXTURE.
3. exchange_cognitive_evidence_rounds et reassess_cognitive_evidence_delta :
   seule boucle de consultation ; transport _query_evidence_step simulé.
4. Contrats B8 KnowledgeClaim, EvidenceRef, VerificationRecord, SlotSnapshot,
   evaluate_transition et knowledge_slot_id ; transitions effectives
   CANDIDATE -> SUPPORTED -> VERIFIED -> PROMOTED.
5. build_memory_readonly_packet V3 : trace, candidat, education/replay packets,
   gate humaine conservée pending, canon_candidate_allowed=false.
6. evaluate_memzum_activation et build_native_memory_retrieval_snapshot :
   fichier JSONL temporaire explicitement injecté, statut et provenance réels
   des fonctions de récupération existantes.
7. extract_candidate_claims et synthesize_brody_native_claims : texte produit
   par les fonctions Brody, distinto du texte du transport Qwen simulé.

Le répertoire mémoire est uniquement fourni par tmp_path. Aucun B10 importé,
aucune base Graphiti/Neo4j, aucun index canonique écrit. Le runner de régression
interdit socket.connect, create_connection et urllib.request.urlopen avant
collection ; les nouveaux tests interdisent également ces transports.

## Document indépendant et portée des preuves

Sujet inconnu fictif : florvaxium. Contexte : fixture:lab-a:sense-temperature.
Document synthétique indépendant du transport Qwen : source_document(),
épinglé par SOURCE_PINS. Il décrit uniquement la convention du banc fictif.
La vérification documentaire calcule et compare digest, contenu et portée
avant de produire une VerificationRecord SOURCE_PROVENANCE_VERIFIER.
B8 vérifie ensuite les transitions ; il ne vérifie pas lui-même le document.
Il ne s'agit d'aucune mesure physique ou connaissance factuelle sur le monde.

Le retour de Qwen seul laisse la cible C273 ouverte. Aucun known_concept_id
n'est ajouté tant que document indépendant, transitions B8 et autorisation
SIMULÉE ne sont pas réunis. Une dette explicitement conceptuelle/factuelle
reste protégée, même avec un souvenir accepté.

## Rencontre 1

1. Le vrai préraisonnement détecte florvaxium : résolution requise.
2. Une décision Router explicitement simulée éligible passe dans la fonction
   d'activation existante. La route locale brody reste non éligible et n'est
   jamais forcée par le helper.
3. Un appel Qwen simulé exécute la boucle existante et sa réévaluation.
4. La proposition seule ne ferme pas le préraisonnement.
5. V3 prépare un candidat et une revue humaine pending, non modifiés ensuite.
6. Le document indépendant satisfait le vérificateur documentaire fixture,
   puis les transitions B8 sont exécutées réellement en mémoire.
7. FixtureAuthority émet un reçu marqué simulated=true, lié au candidat,
   claim/record B8, digest et portée. Ce reçu n'est ni une approbation humaine
   réelle ni une invocation KX108/Binder.
8. Un JSONL temporaire et un sidecar d'admission sont écrits par du code de
   tests, sans writer runtime. Les fonctions Brody produisent la réponse
   consultative, established_facts=[] et publication_permitted=false.

## Rencontre 2 et causalité

Un NOUVEL objet de lecture rouvre le JSONL et le sidecar : il ne dispose pas
et ne consomme pas du snapshot B8 Python de la première rencontre.
La fonction Native Memory retourne réellement le souvenir. L'admission est
contrôlée contre le registre de l'autorité fixture, le document épinglé, les
identifiants, la portée, le digest et la révocation. Le lexical brut persiste.
Le raccord de contexte justifié est simulé seulement pendant l'appel au vrai
adapter de préraisonnement. Le qualificateur puis C273/directive s'exécutent.
Le mode devient NORMAL_REASONING dans le cas positif ; une fonction piège
interdit tout second appel Qwen. Les fonctions Brody composent le texte.

Contrôle contrefactuel : retirer le souvenir persistant fait disparaître la
réutilisation et l'appel évité avec preuve. Un simple blocage ne compte donc
pas comme un apprentissage. Autres contrôles : source non vérifiée, absence
ou refus d'autorisation, autre sens/portée, source altérée, document v2 avec
ancienne autorisation, empreinte altérée, sidecar CONTESTED restauré en
PROMOTED, candidat d'un autre énoncé, mémoire indisponible, signal canonique
MEMORY_NOT_REQUIRED, erreur modèle, dette conceptuelle/factuelle explicite.

La contradiction est détectée par synthesize_brody_native_claims ; B8 passe
réellement le record à CONTESTED et l'autorisation fixture est révoquée.
Une correction valide utilise T9 : ancien record SUPERSEDED, nouveau PROMOTED,
provenance et version différentes ; les deux documents mémoire sont conservés.

## Mesures du cas positif

| Mesure | Rencontre 1 | Rencontre 2 |
|---|---:|---:|
| Cibles avant contexte justifié | 1 | 1 |
| Cibles après contexte justifié | 0 | 0 |
| Appels Qwen simulés | 1 | 0 |
| Preuves documentaires utilisables | 1 | 1 |
| Connaissance déjà mémorisée réutilisée | non | oui |
| Contradictions du cas positif | 0 | 0 |
| Décision de l'autorité fixture | ALLOW | ALLOW |

Le cas contradictoire séparé conserve le conflit et interdit la réutilisation
comme connaissance admise. Métriques enregistrées dans le XML et evidence.json.

## Résultats exécutés

- Reproduction initiale : 1 FAIL attendu, NameError démontré.
- Premier lot de fixtures : 20 PASS / 2 FAIL. La fixture omettait l'autorité
  consultative et produisait une contradiction légitime de frontière ; elle
  utilise désormais classify_request_authority(), sans supprimer le garde.
- Version finale nouvelle suite : 26 PASS, 0 FAIL.
- Régression ciblée finale : **349 PASS, 0 FAIL, 0 ERROR, 0 SKIP**, 15.01 s,
  dont les 26 nouveaux tests. Aucun test Studio lancé pendant cette passe.
- Revue indépendante statique : liens source/reçu et révocation renforcés ;
  aucun bloqueur restant pour le périmètre fixture.

Fichiers et nombres de tests exécutés :
- tests.integration_cognition.test_two_encounter_progression: 26
- tests.integration_cognition.test_brody_native_grammar_reconnection_red: 7
- tests.b8.test_b8_lifecycle_red: 47
- tests.b8.test_b8_verification_policy_red: 44
- tests.b8.test_b8_t9_supersession_red: 59
- tests.b8.test_b8_authority_boundary_red: 4
- tests.test_brody_v3_memory_candidate_builder: 26
- tests.test_brody_v3_memory_human_validation_gate: 25
- tests.test_brody_v3_memory_replay_packet: 21
- tests.test_brody_v3_memory_readonly_packet: 23
- tests.test_obsidia_native_memory_reader_c2b_m4a2: 8
- tests.test_unknown_qualifier: 5
- tests.test_brody_unknown_qualification_integration: 4
- tests.test_brody_pre_reasoning_adapter: 3
- tests.test_pre_reasoning_calibrator_c265_c274: 4
- tests.test_pre_reasoning_directive: 5
- tests.test_brody_lexical_corpus_qualification_connection: 38

## Limites et raccordements manquants

- FixtureAuthority conserve les grants/révocations dans le même objet entre
  rencontres : aucune persistance/authentification KX108 réelle démontrée.
- La décision Router éligible est injectée ; le Router runtime ne reçoit
  toujours pas automatiquement les inconnues tardives du préraisonnement.
- Le contexte accepté est raccordé par un patch temporaire de test ; aucun
  connecteur de résolution producteur n'est activé par cette livraison.
- Le sidecar est un adaptateur de TEST, pas un nouveau système de mémoire.
- Le fonctionnement après véritable arrêt/redémarrage de processus, le writer
  habilité, la liaison KX108/Binder et la publication de l'index Native Memory
  restent non démontrés. Les fonctions Brody ne prouvent pas une publication
  originale disponible dans l'API Studio.
- Les tests démontrent la lecture et l'utilisation de la connaissance
  documentaire fixture ; ils ne démontrent aucun apprentissage des poids LLM.

## Verdicts

TWO_ENCOUNTER_REPLAY=PASS_FIXTURE_ONLY
AUTHORIZED_MEMORY_REUSE=PASS_SIMULATED_AUTHORIZATION_ONLY
QWEN_CALL_AVOIDED_WITH_PROOF=PASS_FIXTURE_ONLY
UNVERIFIED_QWEN_REJECTED=PASS
KX108_BOUNDARY_PRESERVED=PASS_CONTRACT_TESTS
RUNTIME_INTEGRATION_READY=NO

STOP après tests et rapport. Aucune activation automatique ni écriture mémoire
productrice. Les changements locaux concurrents restent intacts.
