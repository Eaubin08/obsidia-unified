# BRODY — Inventaire fonctionnel multi-chantier et convergence V1

Date : 2026-11-12  
Mode : inventaire ciblé et actualisation documentaire, aucun merge/sync/build global  
Verdict : **MULTI_CHANTIER_INVENTORY_PARTIAL**

## 1. Portée et méthode

Inspection ciblée des racines fournies : métadonnées Git, branches et worktrees déclarés, historiques de commits liés à Brody/cognition, points d’entrée, fonctions et tests représentatifs. Pour Studio, seuls les tests offline ciblés indiqués à la section 4 ont été exécutés; aucun test live n’a été effectué. La présence d’un module ou d’un test ne prouve ni son appel en production ni son exécution live.

Aucun secret n’a été lu. Aucun service n’a été appelé, arrêté ou redémarré. Aucun dépôt, corpus, manifeste, WIP, branche ou worktree n’a été modifié. L’accès préexistant à docs/evidence/p6_c_20261105/combined/temp/ est refusé; ce contenu n’a pas été lu.

## 2. Dépôts, branches, worktrees et WIP

| Racine | HEAD / branche | WIP observé | Worktrees et branches liés |
|---|---|---|---|
| Clone linguistique, C:\Users\Aubin\source\obsidia-brody | 05a92f0bcf1ab3570d73d2e5fa715d325cc0e133 / codex/brody-p6-r1-resource-audit-20261106 | Trois manifestes linguistiques modifiés; rapports convergence et dossiers evidence/temp non suivis | Branches locales P5, P6-Evidence, P6-H, P6-I, P6-S, P6-V, P6-V2, P6-R1; un worktree courant |
| Monde API source, …\OBSIDIA_WORLDS\sources\obsidia-x108-proofs | 4f1a02be835caf9f58f7940ec188ce154c05a939 / repair/brody-native-memory-cleanup-20261008 | .local_obsidia/receipts/obsidia_terminal_receipts.jsonl non suivi | Worktrees F4 generic evidence reasoner, builder-v0, Monde read-model |
| JarJar, C:\Users\Aubin\Desktop\Jarvis-iron-obsidia- | 8fad2f434e458f8f3aa5fb7b49240c253e7d843d / fix/qwen-live-main-20261007 | AGENTS.md non suivi | Worktree portable détaché et worktree P1/P6 détaché; branches Qwen/runtime et expériences sémantiques |
| Monde UI, …\OBSIDIA_WORLDS\monde-obsidia-git | 3a03a581b32eebf8ab5dc870f60c3a278ee7baa5 / main | public/data/local-inventory.json modifié | Worktrees UI V01 bridge et publication; branches Monde/UI et lots Qwen |
| OpenJarvis install, C:\Users\Aubin\Desktop\obsidia-openjarvis-install-v0 | df6ca2fd259170d155844a5229d93b017eca1fdc / build/openjarvis-full-install | Plusieurs répertoires sandbox non suivis | Worktrees X108 create, 4A1 write closure |
| Monde convergence isolé | Base 4f1a02be, detached | Route modifiée, modules/tests/evidence ajoutés | _codex_isolated\brody-p1p6-convergence-v0\monde |
| JarJar convergence isolé | Base 8fad2f43, detached | Intégration trace modifiée, test ajouté | _codex_isolated\brody-p1p6-convergence-v0\jarjar |
| Studio recovery isolé (main) | d6901e173fef56beb9328f7500dc6c51244742d2 / main | Propre; clone isolé, aucun fichier de code modifié | C:\Users\Aubin\Desktop\OBSIDIA_WORLDS\_codex_isolated\obsidia-studio-recovery-v1 |
| Studio recovery isolé (fix) | 6694b0756d29466558ace04f64c3985f2b501ac5 / origin/fix/studio-brody-editorial-auth-20261017 | Propre; worktree détaché, aucun fichier de code modifié | C:\Users\Aubin\Desktop\OBSIDIA_WORLDS\_codex_isolated\obsidia-studio-fix-studio-brody-editorial-auth-20261017 |

Les anciens emplacements locaux connus ont été vérifiés avant récupération et étaient absents. Ancêtre commun Studio : `637dd86dd1dba47dccf7cffa592cab98e1687ea8`. Le diff de `main` vers `fix/studio-brody-editorial-auth-20261017` porte sur 44 fichiers (444 insertions, 6 147 suppressions), ce qui reflète une divergence de lignées; ce n'est pas une proposition de remplacement.

Les racines ont des HEAD et WIP distincts; aucune n’est traitée comme remplacement global d’une autre.

## 3. Matrice fonctionnelle

Statuts stricts. IMPLEMENTED_AND_LIVE n’est attribué à aucune fonctionnalité de cette mission : aucun test live n’a été fait.

| ID | Fonctionnalité | Dépôt / branche / commit | Fichiers et tests représentatifs | Statut | Appelant / dépendances / cible |
|---|---|---|---|---|---|
| L01 | P1 parsing grammatical français | Clone R1; variante dans OpenJarvis HEAD df6ca2fd | app/semantic/lattice/french_grammar.py; tests P1 | PARTIAL | parse_utterance est appelé par adapters du clone (sens_adapter, composition éditoriale, proposition opérationnelle). Versions divergentes à comparer. |
| L02 | Grounding P1 vers lexique | Clone, P6-I a50d59f7 | lexical_grounding.py; test_p6_i_lexical_grounding.py | TESTED_NOT_CONNECTED | Appelé par analyze_text_with_lexical_grounding; appel runtime normal non démontré. Dépend de P1 et extraction lexicale. |
| L03 | FreeDict extraction P6-E | Clone, preuves P6-E | freedict_phonetics.py; test_p6_e_freedict_phonetics.py | TESTED_NOT_CONNECTED | Réutilisé par P6-I seulement. TEI vérifié et staging externe du build isolé. |
| L04 | Décodage phonétique P6-F | Clone, P6-F | freedict_phonetics.py; tests E/F | PARTIAL | Analyse de prononciations sourcées; conventions/variantes et segments non résolus subsistent. |
| L05 | Syllabes, finales, rimes, versification P6-G/H | Clone, P6-H référence 52cc519c | phonetic_prosody.py, french_versification.py, verse_evidence.py, expressive_structures.py; tests G/H | TESTED_NOT_CONNECTED | Pipeline P6-I/tests, pas de consommateur runtime ordinaire démontré. Rimes/métrique générales restent HOLD. |
| L06 | Adaptateur Lexique 4.00 isolé | Clone R2-B1/D1/D2 | lexique400_adapter.py; test_p6_r2b1_lexique400_adapter.py | TESTED_NOT_CONNECTED | Pas d’appel runtime; budget et priorité inter-sources non approuvés. |
| L07 | Benchmark P6-V/V2 | Clone, commits 9efb2fde et dc525634 | tools/evaluate_brody_p6_v.py, evidence locale | HISTORICAL | Outil d’évaluation, pas un consommateur de production; LeXiK reste référence isolée. |
| L08 | Advisory P1/P6 opt-in | Worktrees Monde/JarJar détachés sur bases 4f1a02be/8fad2f43 | Monde p1p6_advisory.py, route, tests; JarJar trace/test; rapport Gate Closure | TESTED_NOT_CONNECTED | Appelé sur route HTTP isolée si activé; JarJar transporte advisory dans last_trace. 29 PASS/6 FAIL/1 exclu; corpus morphologique absent; jamais déployé. |
| B01 | Brody local embarqué/snapshot | JarJar fix/qwen-live-main-20261007 | local_brody_runtime_adapter.py; tests cognition/router | PARTIAL | _try_local_brody appelé conditionnellement par ObsidiaStackCognition; snapshot distinct du clone linguistique. |
| B02 | Fallback HTTP JarJar vers API Brody | JarJar | obsidia_stack_cognition.py; tests stack | PARTIAL | respond tente local puis HTTP selon admissibilité; source de la réponse d’une session live non établie ici. |
| B03 | Pré-inférence et choix du chemin | JarJar | cognition_bridge.py; tests routeur | PARTIAL | respond appelle pre_inference.route; chemins domaine, Brody et Qwen sont conditionnels. |
| B04 | Provider Qwen texte/vision | JarJar branches/freeze Qwen | providers/runtime, tests d’erreurs et routeur | PARTIAL | Choix dépend du type d’intention et de disponibilité; aucune exécution live vérifiée ici. |
| B05 | Wakeword et STT entrant | JarJar | live_runtime.py, openwakeword_provider.py, faster_whisper_stt.py | PARTIAL | Assemblés au démarrage live; session vocale non observée dans cette mission. |
| B06 | TTS Kokoro | JarJar | live_runtime.py, kokoro_engine.py | PARTIAL | Initialisation/warmup existe; synthèse ne prouve ni ASR ni compréhension sonore. |
| B07 | Trace advisory P1/P6 | Worktree JarJar isolé | obsidia_stack_cognition.py, test_p1p6_advisory_trace.py | TESTED_NOT_CONNECTED | Copie le champ consultatif de la réponse HTTP à last_trace; texte/provider inchangés par les tests rapportés. |
| M01 | Route API Brody et réponse finale | Monde repair/brody-native-memory-cleanup | apps/obsidia_api/routes/brody.py, tests de route | PARTIAL | Route avec fastpaths, pipeline, safe_backend_response et early returns; pas une preuve du processus live. |
| M02 | Jointure cognitive/mémoire native | Monde | brody_real_cognitive_join.py et adapters; tests real cognitive join | PARTIAL | La route appelle la jointure sur chemins identifiés; cela ne prouve ni validation complète ni sémantique correcte de tous les reçus. |
| M03 | Language router périphérique | Monde | periphery/language/language_router.py, runtime_loader.py, routes spécialisées | PARTIAL | Importé par loader/routes ciblées; distinct du parseur P1 lattice. |
| M04 | B6 seam/runtime receipt | Monde/OpenJarvis | B6_RUNTIME_WIRING_CLOSURE_20261007.md et tests | PARTIAL | Seam et tests existent; portée varie selon route; préserver frontières SENS/KX108. |
| M05 | B7 rôles/résolution | Clone/Monde/OpenJarvis | B7_COGNITIVE_ROLE_SPEC_V1.md, tests et branche shadow | CONTRACT_ONLY | La spécification dit pas d’implémentation runtime générale; chemins expérimentaux ne prouvent pas résolution live. |
| M06 | B8 promotion connaissance | Clone/Monde | B8_KNOWLEDGE_PROMOTION_SPEC_V1.md | CONTRACT_ONLY | Contrat/spécification, promotion gouvernée non démontrée par ce périmètre. |
| M07 | B11 observation/evidence bridge | Historique Monde; tests RED OpenJarvis | commits 474afd9c, bae94ea3, b8c06be7, 011397c3; tests b11 | RED | Travaux historiques/expérimentaux; tests RED et intégrité de la chaîne live à réconcilier avant réemploi. |
| M08 | M41/M42 hypothèses monde/réparations | Historique Monde/clone | commits 87c4afec, 2da83947; docs/adapters | HISTORICAL | Modules/advisories selon copie, mais usage courant global non établi; hypothèses restent non factuelles. |
| O01 | Variante runtime Brody OpenJarvis | OpenJarvis build/openjarvis-full-install | routes/brody.py, brody_real_response_pipeline.py, contracts packet, tests | PARTIAL | Pipeline cognitif distinct; P6-E/F/G/I et Lexique adapter absents à cette HEAD. |
| O02 | Native cognitive ingress/provider binder | OpenJarvis historique | commits 632f332f, 9442424f, fd302ecc, b2fb1c73; tests CLI/cognition | HISTORICAL | Historique de raccordement et de gates; usage Monde/JarJar courant non prouvé. |
| W01 | Monde UI/read-model/receipts | Monde UI main | src/worldEvidenceIntegration.ts, worldEvidenceReceipts.ts, tests world | PARTIAL | UI construit/contrôle des receipts locaux et projections; pas le produit Obsidia Studio ni une route Brody directe démontrée. |
| S01 | Studio Native Editorial V1 | Studio `main` d6901e17 | `studio_native_editorial.py`; `test_studio_native_editorial.py` | IMPLEMENTED_ISOLATED | Validation de reçu V1 détachée, copie des données et échec fermé; tests complets requièrent des pièces locales absentes du clone propre. Pas de raccordement Monde/JarJar démontré. |
| S02 | Studio Native Editorial V2 | Studio `main` d6901e17 | `studio_native_editorial.py`, `BRODY_STUDIO_V2_OPT_IN.md`, `test_studio_editorial_v2.py` | PARTIAL | Version explicite et provenance/revue humaine exigées; V2 reste opt-in et ne remplace pas V1 par défaut. Tests partiellement bloqués par les fixtures de preuve manquantes. |
| S03 | Studio E11 receipt consumer/diagnostics | Studio `main` d6901e17 | `studio_e11_contract.py`, `studio_e11_deployment.py`, `studio_e11_receipt_diagnostics.py`; tests E11 | IMPLEMENTED_ISOLATED | Consomme un reçu E11 strict, conserve provenance et inconnus, impose le mode consultatif/read-only; route expérimentale loopback et désactivée par défaut. Ne consomme pas directement l'advisory P1/P6 de `/api/brody/chat`; contrats non équivalents. |
| S04 | Studio qualité, journal et diagnostics | Studio `main` d6901e17 | `studio_quality.py`, `studio_experiment_journal.py`, diagnostics; tests dédiés | TESTED_NOT_CONNECTED | Contrôles locaux de contenu/journal; pas d'autorité de publication observée. Tests ciblés qualité/moteur éditorial/intent : 13 pass, 7 sous-tests pass. |
| S05 | Campagnes éditoriales Studio | Studio `main` d6901e17 | `server.py` routes `/api/campaigns`, `/plan`, `/draft`; `studio_editorial_engine.py`; tests éditoriaux | IMPLEMENTED_ISOLATED | Planification et brouillons servis par Studio; aucun auto-publish observé. Absent de Monde/JarJar comme fonction Studio. |
| S06 | Transport authentifié Studio → Brody | Studio `main` d6901e17 et fix `6694b075` | `studio_ai.py`; tests `test_studio_ai.py`, `test_studio_e11_lot1.py` | PARTIAL | Clé explicite, `X-API-Key`, transport sans proxy et protection contre redirection sur les chemins pertinents. La branche fix échoue son test natif avec `NameError: E11NoRedirect` non défini; main possède sa propre implémentation. Tests transport main partiellement HOLD faute de journal/checkpoint local. |
| X01 | Composition éditoriale/proposition opérationnelle P1 | Clone linguistique R1 | brody_editorial_composition.py; brody_operational_proposition_adapter.py | PARTIAL | Appelle parse_utterance dans plusieurs fonctions; ne pas dupliquer dans Studio sans comparaison contractuelle. |
| X02 | F4 generic evidence reasoner / Brody local response bridge | Worktree Monde GPS_CTTC_REPLAY, feat/f4f-generic-evidence-reasoner-v2, HEAD f34f58d5bf29 | periphery/evidence_reasoning/generic_evidence_reasoner_v2.py; periphery/brody_memory_readonly/local_response_engine_readonly/brody_local_response_engine_readonly_v1.py; tests F4H présents | PARTIAL | Worktree WIP modifie les deux producteurs et ajoute tests F4H; branche/worktree isolé, pas une preuve de raccordement au runtime Monde/JarJar. À réconcilier comme traitement consultatif/preuve après C1, sans écraser le WIP. |

## 4. Studio — résultat spécifique vérifié

Récupération dans un nouveau clone et un worktree détaché, sans toucher aux copies concurrentes (aucune copie locale réutilisable n'a été trouvée). `main` pointe sur le commit imposé `d6901e173fef56beb9328f7500dc6c51244742d2`; la branche distante d'auth pointe sur `6694b0756d29466558ace04f64c3985f2b501ac5`. Les deux worktrees sont propres. La branche fix diverge de main depuis `637dd86d`; elle ajoute quatre commits d'auth mais ne contient pas les fonctions Native Editorial/E11/campagnes du commit main. Main a ses propres chemins Brody authentifiés et protégés; l'apport auth n'autorise donc pas à fusionner cette branche entière.

**Fonctions confirmées dans main :**

- Native Editorial V1/V2 valide les reçus/projections en mode détaché et fail-closed; V2 requiert version, provenance et revue humaine. La génération est contrôlée par mode et feature flags; le mode Brody natif requiert une activation explicite. Aucun basculement implicite vers un mode éditorial après un HOLD de gouvernance n'a été trouvé.
- E11 a une route de contexte expérimentale, loopback-only et désactivée par défaut; validation stricte du JSON, limite de corps et `no-store`. Le consommateur contrôle un reçu E11, la provenance, les champs consultatifs/read-only et les inconnus. Les champs absents/malformés donnent `UNKNOWN`, sans inférence de remplacement.
- Les campagnes ont des endpoints de lecture/création/plan/brouillon; aucune publication automatique n'a été observée. La qualité est contrôlée localement via la route de vérification de post.
- Les appels Brody Studio exigent une API key explicite et utilisent un transport qui évite proxy implicite et redirections. La branche fix reproduit une variante de cette protection mais son chemin testé échoue car `E11NoRedirect` n'est pas défini dans cette lignée.
- Aucun usage de B11 ou M42 n'a été trouvé dans les fichiers Python des deux branches inspectées. Il n'existe donc pas de preuve de raccordement Studio à ces composants; les références documentaires ne prouvent pas l'appel.

**Tests offline exécutés, sans appel API réel :** 13 tests qualité/moteur éditorial/intent passent, avec 7 sous-tests pass. Les diagnostics E11 ciblés donnent 31 pass. Le lot E11/auth ciblé main donne 6 pass, 2 échecs liés à l'absence du journal/checkpoint requis; le sous-ensemble Native Editorial gate donne 2 pass et 3 échecs liés à une fixture JSON absente. Un batch plus large de 688 cas donne 272 pass, 41 fail, 375 errors; une partie des erreurs est causée par l'absence des artefacts ignorés `data/experiments/e11_lot1/passe10e2` et des fixtures locales d'observation. Ces résultats ne constituent pas une validation complète de Studio.

Sur la branche fix, `test_studio_ai.py` et `test_editorial_intent.py`: 23 pass, 1 fail (`NameError` sur `E11NoRedirect`). Les chemins testés utilisent des transports simulés; aucun endpoint actif ni campagne réelle n'a été sollicité.

**Contrat à préserver :** Studio E11 attend un reçu cognitif E11 strict. Le champ advisory P1/P6 ajouté dans le worktree isolé Monde/JarJar est un contrat différent; ne pas le faire passer directement pour un reçu E11 ni le faire sélectionner un sens. Une future compatibilité demande une projection/version de schéma explicitement acceptée par Studio. Références : [commit Studio main](https://github.com/Eaubin08/obsidia-studio/commit/d6901e173fef56beb9328f7500dc6c51244742d2), [commit branche auth](https://github.com/Eaubin08/obsidia-studio/commit/6694b0756d29466558ace04f64c3985f2b501ac5).

## 5. Dépendances / flux

### Flux partiellement implémentés

**Flux observés :**
Micro → JarJar STT/wakeword → cognition_bridge / pré-inférence
                              ├─ Brody snapshot local si admissible
                              ├─ chemin domaine/provider suivant routeur
                              └─ HTTP fallback → Monde /api/brody/chat → réponse
P1 parse → adapters éditorial/proposition du clone → projections structurées
P1 + FreeDict → P6-I → P6-F/G/H → sortie descriptive de tests
Studio → transport Brody authentifié → API Brody (chemin de génération distinct)
Studio → endpoint E11 opt-in → contrat de reçu E11 → diagnostics consultatifs

Le flux HTTP dépend du choix de route; code présent ne prouve pas qu’un chemin a servi dans une session donnée. Studio implémente des appels Brody authentifiés et des consommateurs E11 dans son serveur, mais aucune exécution live n'a été faite. Le reçu E11 et l'advisory P1/P6 ne sont pas interchangeables. Le build advisory du worktree isolé n’a jamais été déployé.

### Frontières maintenues

JarJar est interface/orchestrateur, Studio est éditeur/consommateur de reçus, Brody porte les fonctions cognitives/linguistiques réellement attribuées, Qwen est un provider conditionnel et KX108 garde l’autorité. P1/P6 restent consultatifs. Monde UI n’est pas Studio. TTS/STT ne démontrent pas la phonétique écrite ou la compréhension acoustique.

## 6. Collisions fonctionnelles

1. Trois surfaces Brody : clone linguistique, snapshot JarJar, runtime API Monde. Elles divergent en code et contrats; aucune ne peut remplacer globalement les autres.
2. P1 du clone est utilisé par plusieurs adapters; P1/P6 du clone n’est pas dans la base Monde. OpenJarvis a une variante de grammaire mais pas les modules P6 ciblés.
3. Monde API a plusieurs fastpaths et early returns; l’advisory isolé a un seul point d’ajout et doit être comparé à chaque sortie avant tout déploiement.
4. JarJar consomme du texte et son fallback HTTP peut transporter du diagnostic seulement dans la trace. Ne pas transformer cette trace en autorité.
5. FreeDict est source vérifiée pour tests/staging; corpus morphologique P1 est indisponible dans le build isolé. Les 6 échecs et un test exclu persistent; aucun manifeste ne doit être recopié pour les cacher.
6. Lexique 4.00 est isolé et n’a pas de priorité contractuelle face à FreeDict.
7. Studio `main` et la branche fix sont inspectés en isolation; les branches/worktrees Studio non publiés restent inconnus. E11 et V2 demeurent opt-in/partiels et leurs fixtures de déploiement manquent.
8. B11 a des tests RED; B7/B8 sont en grande partie contractuels; M41/M42 incluent du travail historique. Aucun de ces états ne vaut une fonctionnalité live.
9. Monde UI receipts et Studio editorial sont deux produits/interfaces distincts.

## 7. Build P1/P6 isolé existant

Le rapport docs/BRODY_MONDE_JARJAR_P1P6_GATE_CLOSURE_AND_ISOLATED_BUILD_V0.md établit :
- Gate A PASS_ISOLATED, dans le worktree Monde seulement; pas de preuve des imports historiques du serveur actif.
- Gate B PASS_STAGED; FreeDict externe copié et re-vérifié; P6-E réutilisé.
- Advisory P1/P6 optionnel sur la route isolée; JarJar le copie dans last_trace.
- 29 PASS / 6 FAIL / 1 exclu, avec dépendance morphologique indisponible dans le worktree.
- Aucun déploiement, commit ou push.
- Manifest de provenance des modules copiés; modifications toujours détachées et isolées.

Fichiers isolés précis : Monde modifie apps/obsidia_api/routes/brody.py et ajoute apps/obsidia_api/p1p6_advisory.py, tests/test_brody_p1p6_advisory.py et docs/evidence/p1p6_convergence_v0/source_manifest.json; le worktree comprend aussi les modules P1/P6 sourcés par ce manifeste et periphery/language/lexical_corpus.py. JarJar modifie src/jarvis/integrations/obsidia_stack_cognition.py et ajoute tests/test_p1p6_advisory_trace.py.

Aucun élément du build n’a été copié ou modifié dans cette mission.

## 8. Lots de convergence proposés

| Lot | Fonction/source → destination | Conditions PASS | HOLD/BLOCK et interaction | Retour arrière |
|---|---|---|---|---|
| C0 Studio source recovery | Studio `main` d6901e17 + fix `6694b075` → worktrees Studio isolés | Deux branches récupérées et comparées; références et états propres consignés | PARTIAL: branches/worktrees locaux non publiés non accessibles | Conserver les worktrees isolés; ne pas synchroniser |
| C1 Source/contrat par composant | Clone P6, Monde API, snapshot JarJar, OpenJarvis, Studio → registre | Provenance, schémas, appelants et dépendances comparés; aucune sélection par récence | PARTIAL: runtime actif et worktrees privés non prouvés; advisory P1/P6 ≠ reçu E11 | Comparaison offline prête; aucune convergence de code |
| C2 P1 resource closure | Source P1 choisie + corpus morphologique autorisé → environnement Monde isolé | Import, identité, tests P1 pertinents et comportement alternatif concordants | HOLD actuellement : corpus absent; manifestes WIP intouchables | Retirer uniquement le package isolé |
| C3 P1/P6 advisory HTTP | Modules P1/P6 + FreeDict vérifié → route Monde consultative | Corps de réponses préservés, chaque retour anticipé validé, tests ciblés verts, ambiguïtés/provenances propagées | HOLD avec tests P1 dépendants corpus en échec; clients HTTP/OpenAPI à vérifier | Flag off par défaut, patch isolé réversible |
| C4 JarJar trace | Advisory HTTP → last_trace | Texte, provider, fallback et snapshot local identiques; test des chemins | Après C3 seulement | Retirer projection de trace du worktree |
| C5 Studio E11/editorial | Studio `main` d6901e17 (`server.py`, `studio_e11_contract.py`, `studio_ai.py`) ↔ contrat Monde/JarJar | Comparaison offline des enveloppes, auth et statuts UNKNOWN; tests ciblés reproductibles avec fixtures nécessaires; flags restent off | HOLD: journal/checkpoint/fixture absents; E11 reçu ≠ P1/P6 advisory; aucune activation réelle | Worktree Studio uniquement; opt-in inchangé |
| C6 Cognition/mémoire | Monde ou variante OpenJarvis → contrats B6/SENS/M41/M42/B11 | Source et appels choisis par contrat, tests non-RED, aucune extension d’autorité | BLOCK changements KX108; HOLD tests RED | Patch par dépôt, aucun merge global |
| C7 Audio JarJar | STT/wake/TTS existants → orchestration audio | Validation audio indépendante autorisée et protocole séparé | HOLD; hors P6 écrit | Désactivation du provider seulement |
| C8 Cross-validation puis déploiement | Worktrees isolés → runtime cible | Toutes interfaces/early returns comparées, non-régression, ressources disponibles et autorisation distincte | BLOCK en cas de régression, source ambiguë ou WIP non préservé | Déploiement séparé; pas de commit/merge implicite |

## 9. Décisions nécessaires avant les lots

1. Fournir, si elles doivent être inventoriées, les branches/worktrees Studio non publiés; les deux branches publiques ciblées sont récupérées.
2. Choisir les sources candidates composant par composant pour P1, API Monde, snapshot JarJar et cognition; ne pas choisir un dépôt complet.
3. Établir une ressource morphologique autorisée pour le Monde isolé sans altérer les trois manifestes.
4. Approuver séparément l’extension advisory HTTP et vérifier ses clients.
5. Maintenir Lexique 4.00 en isolation tant que son budget, les conflits et une référence indépendante ne sont pas résolus.
6. Maintenir Studio E11, mémoire/cognition et audio en HOLD selon leurs preuves respectives; acquérir les fixtures/journal de déploiement seulement par une source autorisée avant retest.

## 10. État final

Seul ce registre est créé. Les dépôts/source/worktrees examinés, les WIP et les manifestes restent inchangés. Les branches non publiées Studio, les sessions live, l’état de tests des dépôts non exécutés et certains worktrees tiers restent inconnus.

**État final : 34 fonctionnalités tracées (32 entrées déjà présentes, dont X02, plus S05/S06 ajoutées ici); 6 entrées Studio détaillées.**

**Verdict : MULTI_CHANTIER_INVENTORY_PARTIAL**. Les composants publiés Studio sont récupérés et leurs chemins de code/tests sont vérifiés, mais certaines preuves E11/native dépendent de données locales absentes; les branches Studio non publiées et les exécutions runtime restent inconnues.

## 11. Addendum de statut courant — 2026-11-12

Cet addendum actualise l'interprétation des statuts C2/C5/C6/C7/C8 à la date indiquée. Il ne réécrit pas les conclusions historiques ni les 34 fonctionnalités de l'inventaire. Les anciennes lignes du tableau des lots restent la photographie de l'état au moment de leur rédaction; les statuts ci-dessous les supplantent pour l'état courant uniquement.

| Lot | Statut courant | Preuve et limite |
|---|---|---|
| C2 — corpus morphologique P1 | `CLOSED_ISOLATED_NO_DEPLOYMENT` | Le rapport `BRODY_GLOBAL_C2_P1_CORPUS_RUNTIME_CLOSURE_V1.md` établit l'exécution P1/P6 avec le corpus vérifié et configuré dans le build Monde isolé. Cela ne constitue pas un déploiement du runtime actif. |
| C5 — Studio E11 / Native Editorial | `CLOSED_BOUNDED_PINNED_SCENARIO` | Pour le brief historique exact, V1 par défaut et V2 explicitement demandé atteignent le vrai handler ASGI du producteur épinglé, traversent l'encodage/réponse JSON FastAPI et sont admis par le vrai validateur Studio. Le checkpoint, l'overlay, le manifeste et les empreintes de brouillon sont vérifiés. `CONTEXT_LIMITED`, `model_calls=0`, revue humaine obligatoire et publication interdite sont conservés. La sonde Graphiti lecture seule est déclarée indisponible dans ce test et la frontière d'automatisation reste inerte. Il s'agit d'une validation ASGI en processus, sans échange HTTP réseau ni validation Graphiti live. |
| C5 — généralisation multisujet | `NOT_DEMONSTRATED` | Le scénario épinglé ne démontre pas l'admissibilité générale d'autres briefs ou sujets. Les refus d'intention, d'inconnues essentielles et d'artefacts altérés restent applicables. |
| C6 — cognition/mémoire | `BLOCK` | Aucun changement d'autorité KX108 n'est autorisé dans ce lot. Ne pas le débloquer par extension d'autorité ou raccordement non contractuel. |
| C7 — audio JarJar | `HOLD` | La validation audio indépendante et son protocole séparé ne sont pas disponibles dans cette passe. Le test C5 n'apporte aucune preuve acoustique. |
| C8 — cross-validation puis déploiement | `NOT_READY / HOLD` | Le parcours C5 réduit une incertitude de frontière ASGI, mais ne satisfait pas à lui seul la comparaison de toutes les interfaces/early returns, aux non-régressions transversales ni à l'autorisation distincte de déploiement. Aucun déploiement n'a été effectué. |

### Gel de non-régression C5

Le test optionnel `tests/integration_cognition/test_c5_pinned_route_asgi_admission.py` fixe le brief UTF-8 par SHA-256 et utilise seulement des racines explicitement fournies via l'environnement. Il vérifie l'origine réelle des modules importés, le défaut V1, la demande V2 explicite, la sérialisation JSON, les deux empreintes de brouillon, la lignée Studio, les restrictions de revue/publication, et le refus d'un `final_answer` altéré. Les fichiers du paquet épinglé ne sont pas copiés ni modifiés.

Résultat observé avec le paquet monté sur G: : **1 test PASS / 0 FAIL**, couvrant les cas V1 et V2 et leurs refus d'altération. Le test bloque les connexions socket et les écritures dans le paquet; aucune tentative socket ni écriture USB n'a été observée dans l'exécution finale. La dépendance Graphiti lecture seule renvoie explicitement l'état indisponible dans le test. Cette preuve n'est ni un échange HTTP réseau, ni une preuve de généralisation multisujet.

### Suite admissible

Le test C5 ci-dessus est le seul travail fonctionnel supplémentaire exécuté dans cette passe. Aucun lot C6/C7/C8 n'est actuellement admissible sur les preuves et autorisations présentes : C6 demeure bloqué, C7 attend une validation audio distincte, et C8 attend ses contrôles transversaux ainsi qu'une autorisation de déploiement séparée. Ne pas démarrer ces lots par anticipation.


