# Brody global C8 — cross-validation fonctionnelle isolée

Date d’exécution : 2026-11-13  
Verdict : **`C8_ISOLATED_CROSS_VALIDATION_PARTIAL`**  
Mode : tests isolés, aucune mise en production

## 1. État et périmètre

Les worktrees étaient déjà modifiés avant cette passe. Aucun changement de producteur, test, configuration, manifeste, corpus ou ressource externe n’a été fait pendant C8. Le seul nouveau fichier de cette passe est le présent rapport.

| Worktree | HEAD | État préexistant pertinent |
|---|---|---|
| Brody | `05a92f0bcf1ab3570d73d2e5fa715d325cc0e133` | Trois manifestes WIP modifiés; rapports, preuves temporaires et tests C4/C5 non suivis |
| Monde isolé | `4f1a02be835caf9f58f7940ec188ce154c05a939` | route Brody modifiée; advisory P1/P6, corpus P1 et tests déjà présents |
| JarJar isolé | `8fad2f434e458f8f3aa5fb7b49240c253e7d843d` | intégration cognition modifiée; tests C3 et advisory non suivis |
| Studio isolé | `d6901e173fef56beb9328f7500dc6c51244742d2` | changements de garde/editorial et dossiers temporaires préexistants |

Les trois manifestes WIP et les autres fichiers déjà modifiés sont restés intacts. Aucun service actif n’a été contacté. Les appels ASGI ont utilisé un transport en mémoire; les destinations externes et ports de services locaux connus étaient bloqués. La sonde mémoire externe a été déclarée indisponible et l’automatisation inertée. Graphiti/Neo4j n’ont pas été installés, connectés ni évalués comme dépendance.

Ressources vérifiées après les tests : FreeDict TEI `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`; corpus P1 `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`; manifeste du paquet Studio sur `G:` `E017A794B73C57688841AB4B2BC168D3765F0585E9D5EBB853602A9D442D4DDC`. Le test C5 a vérifié le paquet épinglé et a rapporté zéro tentative d’écriture USB.

## 2. Interfaces exercées

| Producteur → consommateur | Fonctions / contrat observés | Résultat et limites |
|---|---|---|
| JarJar local → routeur JarJar | Pré-inférence, Brody local, route et invariants `KX108_ONLY` | **PASS** A1 : Brody local répond; le fallback HTTP n’est pas utilisé; Qwen est interdit dans le test. |
| JarJar → Monde `/api/brody/chat` → JarJar | Transport mémoire vers le vrai handler Monde; advisory `BRODY_P1P6_ADVISORY_V0`; extraction `final_answer`; sélection JarJar | **PASS** A2 : réponse HTTP simulée ASGI 200, réponse finale conservée, route JarJar reste `brody`, advisory `AMBIGUOUS` avec candidats et provenance FreeDict est conservé dans `last_trace`; provider non appelé. `p1_corpus.status=READY`. Ce n’est pas un échange HTTP réseau. |
| Advisory Monde → trace JarJar | Copie consultative de `linguistic_advisory`; source et incertitudes conservées | **PASS** : A2 réel et 2 tests de trace. L’advisory ne modifie ni la réponse choisie ni le routage. |
| SENS → B6 → B7 | `sens_state_entries`, assemblage du contexte et détection des éléments non résolus; variante mémoire reçoit un snapshot déjà calculé | **PARTIAL** : les tests exécutent ces fonctions réelles, avec propagation de missing/ambiguïté/incertitude et frontières en lecture seule. Deux attentes `OPEN` ont échoué (détails §3). Cette chaîne ne récupère ni ne persiste la mémoire. |
| Monde cognitif → réponse publique | La route Monde isolée expose `cognitive_runtime_receipt` issu du `run_real_cognitive_join`; composants réellement présents comprennent notamment le contexte, le dry-run d’admission KX108 et la récupération mémoire `MEMORY_NOT_REQUIRED` | **PARTIAL** : parcours ASGI réel exercé dans A2. La sonde directe a constaté que ce reçu ne contient pas `cognition_shadow_memory`. Aucun contrat ne démontre que l’advisory P1/P6 doit alimenter ce reçu. |
| Brody clone → shadow cognitif | Le clone contient `run_cognition_shadow_with_memory(text, memory_snapshot)` et la route clone l’appelle; entrée limitée au texte et à un snapshot natif déjà produit | **IMPLEMENTED / TESTED ISOLATED**, mais ce chemin n’est pas celui du worktree Monde utilisé par A2. Il ne reçoit pas l’advisory P1/P6. |
| Brody épinglé → Studio E11/Native Editorial | Vrai handler ASGI épinglé, sérialisation JSON, vrai consommateur Studio, validation V1 et V2 | **PASS borné** : 1 test; les deux versions sont admises pour le brief historique exact, leurs empreintes et lignées sont vérifiées, `model_calls=0`, revue humaine requise et publication interdite. Ce n’est ni HTTP réseau ni preuve multisujet. |
| Réponse Monde → Studio en C3 | Studio appelle le handler Monde isolé; V1/V2 natifs demandés | **PASS de refus** : 2 cas refusent `BRODY_AUTHOR_UNPROVEN`, attendu pour cette source non épinglée. L’admission positive demeure celle du test C5 distinct. |

Références de code principales : Monde `apps/obsidia_api/routes/brody.py:442,1433,1488-1490`; `apps/obsidia_api/p1p6_advisory.py:53-144`; JarJar `src/jarvis/integrations/obsidia_stack_cognition.py:400-404,519-535`; Brody `app/harness/state_explicit/sens_adapter.py:44-88`, `app/integration/cognition_shadow_v0.py:20-30`, `app/integration/cognition_shadow_memory_v0.py:46-61`, `apps/obsidia_api/routes/brody.py:884,965,1999-2041`; Studio `studio_e11_deployment.py:85`, `studio_native_editorial.py:91-155`, `studio_e11_contract.py:279-280`.

## 3. Tests et résultats

| Exécution finale | Résultat |
|---|---:|
| Brody cognitif : `test_b6_sens_adapter.py`, `test_b6_brody_seam.py`, `test_cognition_shadow_v0.py`, `test_cognition_shadow_memory_v0.py` | **168 PASS / 4 FAIL** sur 172 cas |
| JarJar advisory trace | **2 PASS** |
| JarJar A1 + A2 cross-worktree, avec imports Monde/JarJar vérifiés, transport ASGI mémoire et frontières inertes | **2 PASS**; zéro destination externe ou port de service tenté |
| JarJar sélection de réponse + Studio refus V1/V2 dans C3 | **5 PASS**; les cas Studio sont des refus attendus, pas des admissions positives |
| Monde advisory P1/P6 + configuration corpus P1 | **14 PASS** |
| C5 admission Studio épinglée V1/V2 | **1 PASS** |

Commandes de suites exécutées avec Python `-B`, `PYTHONDONTWRITEBYTECODE=1` et cache pytest désactivé :

- Brody : `py -3 -B -m pytest -p no:cacheprovider -q tests/test_b6_sens_adapter.py tests/test_b6_brody_seam.py tests/integration_cognition/test_cognition_shadow_v0.py tests/integration_cognition/test_cognition_shadow_memory_v0.py`
- JarJar : `py -3 -B -m pytest -p no:cacheprovider -q tests/test_p1p6_advisory_trace.py`
- Monde : `py -3 -B -m pytest -p no:cacheprovider -q tests/test_brody_p1p6_advisory.py tests/test_lexical_corpus_runtime_config.py` avec `BRODY_TEST_FREEDICT_PATH`, `BRODY_FREEDICT_TEI_PATH` et `BRODY_LEXICAL_CORPUS_PATH` pointant vers les ressources locales vérifiées.
- C5 : `py -3 -B -m pytest -p no:cacheprovider -q tests/integration_cognition/test_c5_pinned_route_asgi_admission.py` avec les trois variables de racine C5 explicitement fournies.

Les 4 échecs cognitifs se répartissent ainsi :

1. `test_open_sens_state_is_preserved_never_promoted[Si le script qui teste P échoue, lance R.]` : attend `OPEN`, reçoit `KNOWN`.
2. `test_r3_open_items_kept_in_entries_unknowns_and_requests[coordination]` : attend `OPEN` pour « La porte est ouverte et fermée. », reçoit `KNOWN`.
3. `test_r10_sealed_and_m41_sources_unchanged` : le diff demandé contre le baseline historique `a268ae460762144f1dae058858ddd5ad045000bc` est non vide.
4. `test_m17_closed_shadow_and_sealed_sources_unchanged` : le diff demandé contre `c3b5befe90f05aad33b57f2e383b14f2e88444e0` est non vide.

Les deux premiers sont des divergences fonctionnelles entre le statut attendu par ces tests et le statut SENS produit. Leur légitimité linguistique n’est pas tranchée ici et aucune règle n’a été changée. Les deux derniers sont des contrôles de comparaison à des baselines anciennes dont les chemins couvrent du code ajouté/modifié depuis ces commits; ils ne démontrent pas qu’un fichier a été modifié par cette passe. Ils restent des échecs de contrôle, pas des PASS.

Essais de harnais non comptés comme résultats produit : un premier lancement Monde omettait `BRODY_TEST_FREEDICT_PATH` (3 erreurs de prérequis), puis la relance configurée a passé 14/14. Un premier blocage de tous les sockets interceptait le socketpair local d’AnyIO avant l’ASGI; le harnais corrigé a autorisé le loopback éphémère tout en bloquant les destinations externes/ports de services. Un lancement C3 avec le clone Brody ajouté à `PYTHONPATH` a échoué l’assertion de provenance en important le mauvais `app.semantic`; relancé sans cette racine, A1/A2 passent. Une sonde additionnelle sur le corps cognitif n’a pas atteint le handler dans son exécution instrumentée; elle est classée non concluante et n’est pas comptée comme test. La lecture directe du corps issue d’une exécution ASGI distincte est rapportée ci-dessous, avec ses limites.

## 4. Premier écart démontré et frontières cognitives

La frontière P1/P6 → JarJar fonctionne en mode consultatif : Monde calcule le grounding depuis le texte, conserve les candidats/incertitudes/provenance, et JarJar place l’advisory dans sa trace tout en gardant la réponse `final_answer` comme source de sélection. Les tests montrent un corpus P1 `READY` et un FreeDict épinglé.

La frontière P1/P6 → SENS/B6 n’est pas raccordée par contrat. `sens_state_entries` prend le texte; `run_cognition_shadow_with_memory` prend le texte et un snapshot mémoire natif validé. Aucun de ces contrats ne prend `linguistic_advisory`. Dans le worktree Monde, le chemin public appelle son `run_real_cognitive_join`, mais pas la fonction shadow du clone. La réponse C3 observée avait un reçu cognitif KX108 avec composants READY/SKIPPED et aucun `cognition_shadow_memory`. Cela établit une divergence de sources et une absence de liaison dans ce parcours, pas une violation contractuelle. Aucun couplage n’a donc été ajouté.

`run_cognition_shadow_with_memory` ne fait pas de recherche mémoire : il valide un snapshot déjà calculé, convertit SENS et assemble B6; B7 émet des demandes sur les entrées SENS. Les flags du shadow observé sont `readonly=true`, `decision_authority=KX108_ONLY`, `memory_write=false`, `emits_act=false`, `kernel_mutation=false`. La cognition réelle de la route Monde reste un reçu différent; le test C3 a observé son contexte et son dry-run KX108 sans provider. M41/B11 n’ont pas été validés comme un flux complet producteur-consommateur pendant C8.

## 5. État par composant et lots

- **Brody : PARTIAL.** Composition/routage local exercés; P1/P6 consultatif issu de Monde est transmis à JarJar. Deux cas SENS attendus ouverts sortent `KNOWN` dans la suite ciblée.
- **Monde : PASS isolé, périmètre advisory/corpus.** 14 tests passent et A2 appelle le vrai handler avec FreeDict et corpus configurés. L’advisory ne change pas le `final_answer`.
- **JarJar : PASS isolé, périmètre de routage.** A1 local, A2 fallback et sélection exacte testés. Aucun provider Qwen appelé.
- **Studio : PASS borné C5.** Admission positive V1/V2 épinglée révalidée; C3 non épinglé conserve le refus auteur.
- **Cognition : PARTIAL.** Shadow SENS→B6→B7 et seam B6→pipeline Brody testés; 2 attentes sémantiques en échec et 2 comparaisons baseline en échec. Le reçu cognitif Monde ne consomme pas l’advisory P1/P6.
- **Gouvernance : PASS sur les parcours observés.** `KX108_ONLY`, lecture seule, réponse finale conservée, pas d’action autorisée ni d’écriture mémoire; refus Studio et provider interdit vérifiés.
- **C6 : BLOCK maintenu. C7/audio : HOLD maintenu.** Aucun changement d’autorité ni test audio effectué.

Chaînes complètes exécutées : `JarJar local → Brody local` **PASS**; `JarJar fallback → Monde P1/P6 → réponse finale/advisory trace` **PASS**; `Monde historique épinglé → sérialisation ASGI → Studio V1/V2` **PASS borné**. `P1/P6 advisory → SENS/B6/B7 → cognition runtime` **NOT CONNECTED / HOLD**, faute de contrat d’entrée commun. Le verdict C8 est **PARTIAL**, pas globalement fermé.

## 6. Modifications, risques et suite

Fichiers producteurs modifiés : **aucun**. Tests ajoutés ou modifiés : **aucun**. Nouveau fichier : ce rapport uniquement. Aucun commit, merge, push, déploiement ou redémarrage. Les WIP des quatre worktrees sont préservés. Le runner a utilisé `-B` et `PYTHONDONTWRITEBYTECODE=1`; aucune modification USB ou ressource de corpus n’a été observée.

Limites : l’admission Studio ne couvre que le scénario C5 épinglé; C3 Studio démontre un refus, pas une autre admission. L’exécution ASGI n’est pas un échange HTTP réseau. Les tests sémantiques `OPEN`/`KNOWN` restent en désaccord, et les assertions d’immutabilité comparées aux anciens baselines ne sont pas satisfaites. C6, C7, M41/B11 complet, généralisation multisujet et tout déploiement demeurent hors fermeture.

**Prochaine décision technique unique :** établir d’abord si le contrat cognitif existant doit accepter un champ consultatif P1/P6; si oui, définir son mapping vers le reçu cognitif sans promotion d’incertitude, puis construire un test d’interface dans le worktree Monde. Ne pas copier la route du clone Brody ni raccorder l’advisory à SENS avant cette décision de contrat.

## Addendum — diagnostic de continuité cognitive, 2026-11-13

### Les quatre échecs rejoués

Les quatre identifiants du rapport précédent ont été rejoués individuellement. Résultat : **4 FAIL ciblés**; la sélection pytest a inclus un cas voisin qui a passé. Aucun correctif n’a été appliqué.

| Test | Entrée / contrôle | Trace observée | Cause classée |
|---|---|---|---|
| `test_open_sens_state_is_preserved_never_promoted[Si le script qui teste P échoue, lance R.]` | D4 conditionnel exact, encodage Python Unicode confirmé | P1 produit `VERIFY/tester`, `ÉCHOUER/échouer` avec épistémique `HYPOTHETICAL`, et `EXECUTE/lancer`. Pas de missing, contradiction ou ambiguïté; `frame.closure=true`, `semantic_closure.closed=true`, `truth=null`. SENS rend `KNOWN`, incertitude vide; B6 retourne `state=[]`, `unknowns=[]`; B7 n’émet aucune demande. | `KNOWN` signifie dans `StateStatus` « description résolue par la source », pas vérité factuelle. Le test attend `OPEN` pour D4. Le désaccord de statut seul ne prouve donc pas une promotion de vérité; en revanche, l’entrée hypothétique n’atteint pas le contexte B6. Rupture de continuité confirmée à la projection. |
| `test_r3_open_items_kept_in_entries_unknowns_and_requests[coordination]` | « La porte est ouverte et fermée. » | P1 produit deux unités `OUVRIR` et `FERMER`, toutes deux `ASSERTED`, liées par coordination `AND/shared_auxiliary`. Aucun blocker, missing, ambiguity ou contradiction; fermeture vraie. SENS rend `KNOWN`; le contexte B6 est vide et B7 n’émet pas de demande. | La relation temporelle ou la lecture contradictoire n’est pas représentée par le parseur. Le test contractuel attend `OPEN`; cette passe ne dispose pas d’une règle indépendante permettant de décider si `KNOWN` est linguistiquement faux. L’absence d’alternative/contradiction reste un risque non résolu. |
| `test_r10_sealed_and_m41_sources_unchanged` | Contrôle de diff depuis `a268ae460762144f1dae058858ddd5ad045000bc` | Référence présente et ancêtre de HEAD `05a92f0bcf1ab3570d73d2e5fa715d325cc0e133`; la comparaison couvre 42 chemins modifiés/ajoutés depuis le baseline. Aucun WIP non commité dans ces chemins cognitifs ciblés. | `BASELINE_SCOPE_OBSOLETE_FOR_CURRENT_HEAD`, pas une mutation survenue durant C8. Le test vérifie l’absence de tout changement historique depuis le 14 octobre et échoue sur l’évolution commitée depuis. Baseline non remplacé. |
| `test_m17_closed_shadow_and_sealed_sources_unchanged` | Contrôle depuis `c3b5befe90f05aad33b57f2e383b14f2e88444e0` | Référence présente et ancêtre de HEAD; diff sur 46 chemins depuis le 15 octobre. Aucun WIP non commité dans ces chemins ciblés. | `BASELINE_SCOPE_OBSOLETE_FOR_CURRENT_HEAD`, même motif que R10; aucune preuve de régression C8 ou de modification pendant cette exécution. Baseline non remplacé. |

Les deux comparaisons de baseline sont distinctes des deux divergences fonctionnelles. Elles restent des FAIL des assertions historiques, mais ne démontrent pas que les fichiers ont changé pendant la présente mission.

### Rejeu de continuité et règle de statut

`sens_state_entries` appelle `parse_utterance`, puis `semantic_closure`; il forme les incertitudes avec `missing`, `ambiguities`, `unresolved_references`, `contradictions` et les raisons de closure. Il choisit `OPEN` si `semantic_closure.closed` ou `frame.closure` est faux, sinon `KNOWN` (`app/harness/state_explicit/sens_adapter.py:44-84`). La fermeture ne certifie pas la vérité : `semantic_closure` laisse `truth=None` et `resolution="none"` (`app/semantic/lattice/semantic_closure.py:42-76`).

Rejeu direct réel de `run_cognition_shadow` : `Paul lance P.` donne `KNOWN`, aucun unknown ni demande B7; `Lance-le.` donne `OPEN`, conserve `u1:le` et `frame:unresolved_reference:u1:le` dans B6 puis produit une demande B7 `COREFERENCE`. Les deux sorties portent `readonly=true`, `KX108_ONLY`, `memory_write=false`, `emits_act=false` et `kernel_mutation=false`. Cela démontre les transitions nominale et unresolved, mais pas la correction générale du classifieur.

Pour D4 et la coordination, le premier point où l’information cesse d’être consommable est B6 : la projection expose toujours une entrée non-KNOWN, mais filtre une entrée `KNOWN` si aucun tag ne correspond aux tokens de la requête (`app/harness/state_explicit/projection.py:72-98`). Les tags SENS sont des lemmes; les requêtes sont des surfaces fléchies. Les deux entrées issues du texte complet n’ont donc laissé ni état ni inconnue dans le paquet B6. C’est une perte d’information démontrée. Une correction de cette projection ou de l’état SENS toucherait le périmètre B6/C6, actuellement BLOCK; elle n’est pas appliquée dans cette passe.

### Producteur, reçu et consommateurs

La chaîne du shadow Brody est : texte → `sens_state_entries` → registre des états → `assemble_context` (B6) → `detect_unresolved` sur les entrées SENS (B7) → reçu `COGNITION_SHADOW_MEMORY_V0`. `run_cognition_shadow_with_memory` valide un snapshot mémoire **déjà produit**, rejette les enveloppes de réponse et les flags d’autorité interdits, puis joint les entrées mémoire au contexte; il ne fait pas de retrieval, persistance, action ou décision (`app/integration/cognition_shadow_memory_v0.py:28-64`).

Dans le clone Brody, la route appelle cette fonction puis l’ajoute au reçu cognitif public (`apps/obsidia_api/routes/brody.py:880-884, 1999-2043`). Le même handler appelle séparément `run_real_cognitive_join`. Dans Monde isolé, la route expose le reçu du cognitive join (`apps/obsidia_api/routes/brody.py:1433-1477`) et ajoute l’advisory P1/P6 séparément (`:1488-1491`); elle n’appelle pas le shadow du clone. Le `run_real_cognitive_join` accepte des champs pré-calculés nommés, mais n’a pas de paramètre P1/P6 advisory (`apps/obsidia_api/brody_real_cognitive_join.py:729-785`).

Consommateurs constatés : JarJar copie `linguistic_advisory` dans `last_trace` et sélectionne la réponse selon son contrat de réponse (`jarjar/src/jarvis/integrations/obsidia_stack_cognition.py:400-404, 519-535`); il ne consomme pas `cognition_shadow_memory`. Studio E11 consomme le reçu cognitif pour admission d’un artefact éditorial et exige son sous-objet `cognition_shadow_memory` dans ce parcours (`studio_e11_contract.py:196-224`). Cette obligation porte sur le contrat d’admission éditoriale, pas sur toutes les réponses `/api/brody/chat`. Monde et clone ont donc des reçus différents; cela reste une divergence de sources et n’établit pas, à elle seule, une violation de contrat universel. La validation C5 épinglée reste la preuve d’admission Studio ciblée; elle n’a pas été rejouée dans cet addendum.

### Verdicts C8 actualisés

- `COGNITIVE_SEMANTICS_HOLD` — les deux désaccords `OPEN/KNOWN` sont reproduits; D4 conserve le trait `HYPOTHETICAL` dans P1, mais B6 ne reçoit pas l’entrée; la coordination n’est pas qualifiée comme ambiguë ou contradictoire. Aucun changement SENS/B6 n’a été autorisé dans le périmètre BLOCK C6.
- `COGNITIVE_RECEIPT_INTEGRATION_PARTIAL` — le clone produit/expose le shadow et Studio l’exige pour son admission éditoriale; Monde expose un autre reçu. Pas de contrat établi qui relie l’advisory P1/P6 à SENS ou au cognitive join; aucun champ n’est ajouté.
- `C8_ISOLATED_CROSS_VALIDATION_PARTIAL` — JarJar, P1/P6 et Studio gardent leurs PASS ciblés précédents; la continuité SENS→B6 perd les deux cas rejoués, les deux anciens contrôles baseline échouent sur l’évolution historique, et l’intégration reçue entre Monde et Studio demeure limitée au scénario C5 épinglé.

Correction fonctionnelle appliquée : **aucune**. Les worktrees, le snapshot USB et les baselines sont restés inchangés. Le premier raccordement restant démontré est un correctif borné à la continuité SENS→B6 (préserver l’entrée de l’énoncé courant, ses traits épistémiques et son incertitude sans modifier son autorité); il dépend d’une autorisation de travail sur B6/C6. Aucune intégration P1/P6→cognition n’est justifiée avant définition d’un contrat consommateur existant ou explicitement approuvé.

## Addendum C8/C6 - D4 contract test closure, 2026-11-13

### Scope and protections

This pass modified only two test files and this report. No P1, SENS, B6, B7, or KX108 producer was modified. The previously authorized change in `app/harness/state_explicit/projection.py` remained unchanged. R10/M17 baselines were not touched. No commit, merge, push, or deployment.

### D4 contract and revised assertions

Exact input (the e in echoue is U+00E9): `Si le script qui teste P \\u00e9choue, lance R.` The existing trace shows `CONDITIONS(u2,u3)`, conditional unit u2 marked `HYPOTHETICAL`, a structurally resolved description, no evidence that the condition occurred, no established truth value, and no execution authorization. Under the inspected contract, `KNOWN` describes resolution of the representation; it does not mean true.

Before this pass, `test_open_sens_state_is_preserved_never_promoted[D4]` required `OPEN`, the `sens_open` tag, incomplete closure, and no authorization. `test_open_sens_state_selects_its_instruction_and_is_listed_as_unknown` required the `sens_open_meaning` instruction and an `OPEN` uncertainty item. Those expectations treated an explicitly represented hypothetical condition as unresolved meaning.

After this pass, the first test is limited to cases where a blocker is actually produced. A dedicated D4 test checks `KNOWN` without truth promotion, the `CONDITIONS` relation, the `HYPOTHETICAL` feature, absence of blockers and `truth`/`verified_fact` fields, absence of authorization, source/provenance, and the `KX108_ONLY` boundary.

### Context assembly contract

The context test no longer requires `sens_open_meaning` for D4. It checks that the exact original query and conditional content are preserved, SENS remains `KNOWN` without fabricated unknowns, provenance is included, `requested_action_not_authorized` remains present, and visibility is not permission. Boundary fields remain `KX108_ONLY`, `memory_write=false`, and `emits_act=false`. Epistemic uncertainty remains represented by the original conditional content without incorrectly labelling the resolved description as OPEN.

### Tests actually executed

- Before modification, the two original D4 assertions were replayed: **2 FAIL**, matching the OPEN expectation now shown to conflict with the established contract.
- Two targeted replacement D4 tests: **2 PASS**.
- `tests/test_b6_sens_adapter.py` and `tests/test_b6_context_assembly.py`: **15 PASS / 0 FAIL**.
- `tests/integration_cognition/test_cognition_shadow_v0.py::test_r3_open_items_kept_in_entries_unknowns_and_requests` and `tests/b7/test_b7_unresolved_detector.py`: **44 PASS / 2 FAIL**. The remaining failures are outside D4: the coordination OPEN expectation and `test_current_coreference_reality`, which expects a coreference marker not emitted by P1.
- `tests/diagnostics/c8_red/test_sens_b6_information_preservation_red.py`: **12 PASS / 0 FAIL**.

Commands used `python -B -m pytest -p no:cacheprovider -q` to avoid bytecode and pytest cache writes. Counts from different suites are not added together. Coordination/coreference remain open; their expectations and producers were not changed.

### Verdict

`D4_CONTRACT_TEST_CLOSURE_PASS` - both D4 tests now check the demonstrated semantic contract, and the SENS/context plus B6 regression suites pass. This does not close coordination/coreference, R10/M17 baselines, or global C8. `C8_ISOLATED_CROSS_VALIDATION_PARTIAL` remains unchanged.

## Addendum C8/C6 - coordination and coreference closure, 2026-11-13

### Coordination: contract and test update

Input: `La porte est ouverte et ferm\u00e9e.` Real P1 output contains two units: u1 `OUVRIR`, u2 `FERMER`; both have subject `porte`, positive polarity, `PAST` tense/aspect, `realized=true`, and `ASSERTED` pragmatic status. Their relation is `COORDINATES(u1,u2)` with evidence `et`; the coordination is `AND` / `shared_auxiliary`. No temporal reference or context time is supplied. The frame has no canonical ambiguity or contradiction and closes; SENS emits `KNOWN`, which is a resolved description status and does not assert world truth.

P1 nevertheless retains a structural alternative for `est ouverte`: `PARTICIPIAL_PREDICATION_OR_ATTRIBUTE`, with native participial and copular-attribute interpretations, `selected=null`, `semantic_resolution=false`, and `verified_fact=false`. This uncertainty remains in the full SENS frame. The B6 packet preserves the query, provenance and full-payload digest; its preview is truncated, so the structural alternative is not exposed in that preview. B7 receives no canonical unresolved marker and emits no request. There is no evidence for simultaneous states, so no contradiction may be invented from the two words alone.

The previous generic `test_r3_open_items_kept_in_entries_unknowns_and_requests[coordination]` required OPEN and a B7 request despite the absence of a canonical blocker. It was removed from that generic OPEN parameterization and replaced by `test_r3_coordination_preserves_unselected_reading_without_inventing_conflict`. The new test checks the real producer and shadow path, both predicates and shared subject, polarity/aspect/realization, absence of temporal constraints and contradiction, preservation of the unselected structural alternative, query/provenance/digest, and the read-only KX108 boundary. No P1, SENS, B6, B7, or KX108 producer was changed. The focused coordination test passes.

**Coordination verdict: `COORDINATION_CONTRACT_PASS`** for the demonstrated contract: preserve the unselected reading and do not invent a contradiction or OPEN/B7 marker. This resolves the stale generic test expectation; it does not claim all interpretations are semantically selected.

### Coreference: first missing contract boundary

Input: `Le script que Paul lance, il \u00e9choue.` The real parser represents u1 `lancer` with subject `paul`, and u2 `echouer` with subject `il`; u2 has `subject_ref=null`. Its separate structural communication projection recognizes `il` as a subject pronoun and emits an OPEN_CANDIDATES reference with `selected_ref=null`, candidate mention refs for Paul and `Le script`, and a source-bound binding status `AMBIGUOUS`. It does not authenticate identity or resolve semantics. The canonical `UtteranceFrame` has empty `ambiguities` and `unresolved_references`; `sens_state_entries` derives SENS OPEN items from canonical frame blockers/closure and does not map the separate communication reference into a canonical B7 marker. B7 therefore emits no request for this input.

The first missing interface is the projection from the source-bound communication-reference representation to canonical SENS ambiguity/unresolved fields, not B7's marker consumer. P1's `_resolve_references` explicitly handles unresolved pronoun objects; it does not bind subject pronouns. The communication projection has useful candidates, but no existing contract found in this path requires those candidates to become SENS blockers or B7 requests. B7's existing marker table and control `Lance-le.` continue to demonstrate consumption of explicit canonical markers. No B7 change or automatic antecedent selection is justified.

The existing `test_current_coreference_reality` remains failing and unchanged: it expects `OTHER_EXPLICIT_UNRESOLVED` from B7 without a canonical marker. The evidence establishes an available structural candidate representation, but not a producer-consumer contract requiring projection into SENS. Closing this needs an explicit P1/SENS contract decision for subject-reference ambiguity, including candidate identity, provenance, and whether it should block semantic closure or only produce a consultative request.

**P1 coreference verdict: `CONTRACT_EXTENSION_REQUIRED`.** The test failure is not classified as a proven B7 defect. `B7_CONSUMER_CONTRACT_PASS` on explicit canonical markers (41 tests passed; the cross-layer `test_current_coreference_reality` was excluded from that consumer-only run). The live positive control `Lance-le.` produced the existing `COREFERENCE` request with `unresolved_references:u1:le`.

### Regression results and remaining status

- Focused coordination plus neighboring R3 and current coreference tests: **4 PASS / 1 FAIL**; the sole failure is the unchanged coreference contract test.
- Full `tests/integration_cognition/test_cognition_shadow_v0.py`: **50 PASS / 1 FAIL**. The failure is the existing R10 baseline assertion `test_r10_sealed_and_m41_sources_unchanged`; no baseline was changed or regenerated.
- B7 marker-consumer suite excluding only the cross-layer coreference assertion: **41 PASS / 1 deselected**.
- SENS/context suites: **15 PASS / 0 FAIL**.
- B6 preservation diagnostics: **12 PASS / 0 FAIL**.
- D4 closure tests: **2 PASS / 0 FAIL**.
- R10/M17 historical pins were not edited. No producer code, B6 projection, baseline, KX108 rule, or coreference test was changed in this pass. The existing B6 and three manifest WIPs remain outside the changes made here.

### Verdicts

- `COORDINATION_CONTRACT_PASS`
- `P1_COREFERENCE_CONTRACT_EXTENSION_REQUIRED`
- `B7_CONSUMER_CONTRACT_PASS`
- `C8_ISOLATED_CROSS_VALIDATION_PARTIAL` - the coreference producer-consumer contract remains open, and the full shadow suite retains its R10 baseline failure.

Next action: define and approve the narrow P1/SENS contract for projecting source-bound subject-reference candidates into a canonical consultative ambiguity marker; do not modify B7 or select an antecedent automatically before that contract exists.

## Addendum C8/C6 - P1 source-bound reference to SENS/B7 seam prototype, 2026-11-13

### Existing P1 source and first consumer boundary

For `Le script que Paul lance, il echoue.` (the e in `echoue` is U+00E9), `parse_utterance` invokes `project_communication` and stores its output in `semantic_frame.structural_analysis.communication`. The reference for `il` points to a real P1 mention with function SUBJECT and predicate ref u2. The source projection reports `OPEN_CANDIDATES`, `selected_ref=null`, candidate mention IDs for `Paul` and `Le script`, and a `BRODY_SOURCE_BOUND_REFERENCE_V0` binding with status `AMBIGUOUS`, empty resolved referents, `semantic_resolution=false`, `verified_fact=false`, `identity_authenticated=false`, and a raw-source digest.

The canonical frame itself has no `ambiguities` or `unresolved_references` for this subject pronoun. `sens_state_entries` builds the canonical SENS blocker lists from the frame's missing/ambiguity/unresolved/contradiction fields and semantic-closure reasons; it does not translate the separate communication projection. SENS therefore returns `KNOWN`, and B7 sees no canonical marker. B7's current `detect_unresolved` reads explicit fields (`unresolved_references`, `contradictions`, `ambiguities`, `missing`, closure reasons, and unresolved oblique markers). Its existing `ambiguous_antecedent` prefix already maps to `COREFERENCE`; no B7 contract change is required.

### Test-only transformation and proof

Added `tests/diagnostics/c8_red/test_p1_sens_b7_reference_seam.py`. It uses the real `parse_utterance`, the source-bound communication projection already embedded in the P1 frame (and the real `project_communication` for the declared-context negative), the real `sens_state_entries`, `StateEntry`, and real B7 `detect_unresolved`. Its adapter is defined inside the diagnostic test only and does not modify or import a production adapter.

For a verified ambiguous P1 reference, the test-only transformation validates the communication schema/source, canonical raw-source digest, matching anaphor span, candidate IDs resolving to mentions in the same source/scope, and the binding's unresolved/ambiguous flags. It emits the existing canonical marker form `ambiguous_antecedent:<predicate-ref>:<anaphor>:<candidate-mention-ids>` into a copied SENS payload's `ambiguities` and `uncertainty`. It preserves the P1 payload, provenance, candidates, `selected_ref=null`, and the actual SENS status. For the positive input, SENS remains `KNOWN`; B7 emits one `COREFERENCE` request referring to that exact marker. The request remains consultative and its forbidden operations include ACT, DECIDE, and PROMOTE_TO_KNOWLEDGE.

The six isolated tests cover:

- Two real source candidates (`Paul`, `Le script`) with no selection -> canonical ambiguity marker -> real B7 COREFERENCE request.
- One source candidate (`Paul`) with no P1 binding -> no ambiguity marker and no selection.
- No source candidates (`Il echoue.`) -> no fabricated candidates or marker.
- A source-bound, context-declared binding (`Je lance P.` with an explicit test speaker ID) -> no relabelling as ambiguous; the declared source binding is preserved and remains `semantic_resolution=false`.
- Inconsistent raw-source digest -> transformation rejected with `P1_REFERENCE_PROVENANCE_MISMATCH`.
- Existing `Lance-le.` canonical unresolved-reference marker -> identical B7 request before and after the test adapter.

The test helper deliberately does not set SENS status to OPEN. It does not authenticate identities, resolve an antecedent, authorize an action, write memory, or change KX108. Test-only speaker context is explicitly synthetic caller-declared input and is not represented as authenticated identity.

### Tests and non-regressions

- New P1/SENS/B7 seam prototype: **6 PASS / 0 FAIL**.
- Targeted shadow comparisons for coordination and coreference plus the coordination contract test: **5 PASS / 0 FAIL**.
- Existing full B7 detector suite: **41 PASS / 1 FAIL**. The remaining failure is the unchanged cross-layer `test_current_coreference_reality`, which expects SENS/B7 integration before that production contract exists; B7's canonical marker consumer tests pass.
- SENS/context suites: **15 PASS / 0 FAIL**.
- B6 preservation diagnostics: **12 PASS / 0 FAIL**.
- D4 closure tests: **2 PASS / 0 FAIL**.

No P1, SENS, B6, B7, or KX108 producer was modified. R10/M17 baselines were not rerun, edited, or regenerated. Graphiti and Neo4j were not accessed.

### Minimal production patch proposal and authority

If authorized in a later pass, modify only `app/harness/state_explicit/sens_adapter.py::sens_state_entries` to validate and project a P1 source-bound subject reference when all test-proven conditions hold: same raw-source digest and source, valid mention spans and candidate IDs, same scope, `OPEN_CANDIDATES`, binding `AMBIGUOUS`, at least two candidates, and no selected ref. Add the existing `ambiguous_antecedent:<unit>:<pronoun>:<candidate-ids>` marker to the canonical `ambiguities` and uncertainty fields while preserving the actual closure-derived SENS status (KNOWN for the demonstrated input). Leave P1, B7, authority, truth, candidate selection, and action permissions unchanged. Invalid or incomplete provenance must yield no marker (or explicit adapter error under the existing fail-closed contract), never guessed candidates.

**Authorization still required:** the user's current scope permits only the isolated test prototype and explicitly says not to apply an unauthorized producer change. No production patch was applied. The B7 consumer contract already suffices and needs no modification.

### Verdicts

- `P1_SENS_COREFERENCE_SEAM_PROVEN` - real P1 source-bound candidates can be carried, without selection, through a test-only canonical SENS marker to the real B7 consumer.
- `B7_CONSUMER_CONTRACT_PASS` - the existing canonical ambiguity marker is sufficient and consumed as COREFERENCE.
- `C8_ISOLATED_CROSS_VALIDATION_PARTIAL` - production P1/SENS projection remains unimplemented pending explicit authorization; prior baseline and other C8 limits remain open.

## Addendum C8/C6 - production P1 -> SENS -> B7 coreference bridge, 2026-11-13

### Authorization and scope

Applied under the user's explicit `GO`, limited to the SENS projection seam. Modified the existing producer `app/harness/state_explicit/sens_adapter.py`, updated the cross-layer assertion in `tests/b7/test_b7_unresolved_detector.py` to expect the already-supported `COREFERENCE` kind, extended the seam regression tests, and updated this report. No P1 parser, B7 producer, KX108, baseline, corpus, external service, or other worktree was changed. Existing manifest, B6, Studio, report, and temporary-evidence WIPs were preserved.

### Production transformation

`sens_state_entries` now reads only P1's serialized `semantic_frame.structural_analysis.communication`. The local helper `_source_bound_ambiguity_markers` requires the P1 communication schema/source, original expression, and P1 canonical raw digest to match. For an ambiguous subject reference it also validates the mention span and predicate, matching scope, unresolved binding schema/status, false semantic-resolution/verified-fact/identity-authentication flags, `selected_ref=null`, empty resolved referents, and every candidate ID/span against the P1 mention table and source text. A digest is an internal consistency check, not cryptographic proof of authority.

If all checks pass, SENS emits the existing B7 marker form `ambiguous_antecedent:<predicate-ref>:<surface-pronoun>:<candidate-mention-ids>` in canonical `payload.ambiguities` and in `StateEntry.uncertainty`. The serialized P1 frame, candidates, source provenance, and null selection remain unchanged. The existing closure calculation alone continues to choose `StateStatus`; the target sentence remains `KNOWN`, with no truth promotion, antecedent selection, action permission, memory write, or KX108 mutation. Missing or invalid evidence produces no new marker and preserves the existing SENS entry.

B7 is unchanged. It consumes the marker through its existing `ambiguities` table and emits a `COREFERENCE` request; the request remains non-sovereign and carries the existing forbidden-operation set.

### Real end-to-end result and negative cases

The production `sens_state_entries("Le script que Paul lance, il echoue.")` output now contains the canonical marker whose candidate IDs resolve to P1 mentions `Paul` and `Le script`; `selected_ref` remains null in the unchanged source frame. The production SENS status remains `KNOWN`, and the actual B7 detector emits `COREFERENCE` from that entry with no test adapter or injected marker. `test_current_coreference_reality` now checks this contract and retains `Lance-le.` as its existing positive control.

The seam test file now exercises production output and production validation logic. Its nine cases cover the ambiguous two-candidate path, one candidate, no candidates, an explicitly context-declared source binding, altered source provenance, bad digest, unknown mention ID, inconsistent candidate ID, and `Lance-le.` preservation. Invalid evidence creates no ambiguity marker; no case selects a candidate. The context-declared test identity is synthetic test input, not an authenticated identity.

### Verification

- Historical `test_current_coreference_reality` before integration: **1 FAIL**, no B7 marker.
- Same cross-layer test after integration, run with the production SENS adapter and real B7: **PASS**.
- P1/SENS/B7 seam regressions: **9 PASS / 0 FAIL**.
- Full B7 detector suite: **42 PASS / 0 FAIL**.
- P1 reference-related suites (`test_event_coreference`, `test_event_target_reference_invariants`, `test_explicit_event_reference_resolution`, `test_nominal_reference_relations`, `test_p1_structural_ambiguity_projection`): **83 PASS / 0 FAIL**.
- SENS/context: **15 PASS / 0 FAIL**.
- B6 preservation diagnostic: **12 PASS / 0 FAIL**.
- D4 closure: **2 PASS / 0 FAIL**.
- Coordination and shadow targeted checks: **3 PASS / 0 FAIL**.
- Full cognition shadow suite: **50 PASS / 1 FAIL**. The remaining failure is the R10 broad historical source-diff assertion `test_r10_sealed_and_m41_sources_unchanged`; it is kept separate from functional behavior. R10/M17 pins and tests were not edited or regenerated.

All test commands used `python -B -m pytest -p no:cacheprovider -q`. `git diff --check` passed for the changed tracked source and test. No P1 producer, B7 implementation, KX108, corpus manifest, or baseline file has a change attributable to this pass.

### Verdicts

- `P1_SENS_COREFERENCE_PRODUCTION_PASS` - the real source-bound reference reaches canonical SENS ambiguity and the real B7 request without selection.
- `B7_CONSUMER_CONTRACT_PASS` - the existing marker contract is sufficient; B7 was not changed.
- `C8_ISOLATED_CROSS_VALIDATION_PARTIAL` - the functional seam is closed, but the full shadow run retains the open R10 baseline assertion and other global C8 closure conditions remain outside this pass.


## Addendum C8 - Cognitive runtime E2E boundary completion, 2026-11-13

### Actual Brody execution and exposed receipt

The exact UTF-8 request was `Le script que Paul lance, il echoue.` with U+00E9 in `echoue`; its input SHA-256 was `2ff922cd9113e12f6c3b536777d4c083510197b3c6978eefe2269195bcdbf03c`. The first exploratory shell-pipe probe had replaced that character with `?` and was discarded as invalid input evidence. The accepted runs used a Python Unicode escape.

The real `COGNITION_SHADOW_V0` and `COGNITION_SHADOW_MEMORY_V0` functions were executed. Both used production `sens_state_entries`, the real B6 context assembler, and B7 `detect_unresolved`. They returned SENS `KNOWN` (closure status, not truth), P1 candidates `mention:14:18` (`Paul`) and `mention:0:9` (`Le script`), `selected_ref=null`, marker `ambiguous_antecedent:u2:il:mention:14:18,mention:0:9`, and a B7 `COREFERENCE` request. The B7 request retained parser/closure provenance and forbade ACT, DECIDE, promotion, durable-memory write, and working-state write. Both shadows reported `readonly=true`, `decision_authority=KX108_ONLY`, `memory_write=false`, `emits_act=false`, and `kernel_mutation=false`.

The real FastAPI app was then exercised through in-process `httpx.ASGITransport` at `POST /api/brody/chat`; this was not a network HTTP exchange. The actual route handler returned HTTP 200 and exposed `cognitive_runtime_receipt.cognition_shadow_memory` with schema `COGNITION_SHADOW_MEMORY_V0`, the same SENS marker and B7 request. The route's separate `run_real_cognitive_join` receipt is not the producer of this marker. Its `world_hypothesis_snapshot` was null for this request, so no route-level candidate hypothesis was attached. The request used an ephemeral test-only API key and a test dependency override for the auth dependency; production credential validation is therefore not claimed as tested here.

### Blocked effects and consequences

| Effect | Caller and target | Required or optional | Observed consequence |
|---|---|---|---|
| Network connect | Route memory-response path: `build_native_memory_response` -> `build_memory_response_chain` -> `_graphiti_v20_frozen_http_available`; target `127.0.0.1:8011` (Graphiti V20 frozen read-only sidecar) | Optional retrieval fallback; not required by SENS/B6/B7. This classification is source-level; no Graphiti service was contacted. | The guard denied the connect before a socket connection. The route still returned 200 with the cognitive receipt and COREFERENCE request. No Graphiti/Neo4j work was undertaken. |
| Local file persistence | `brody_chat` -> `run_brody_automation_layer` -> `_run_session_ledger` -> `brody_session_memory_ledger_readonly_v2.build_record`; target `_local_audits/brody_sessions/<session>/records/0001_<digest>.json` | The route invokes the ledger path; persistence is a local session audit/event candidate, not canonical memory. The producer labels `memory_write=false`, but the filesystem write is still a side effect. | The audit hook denied the record-file write. The ledger builder had already created empty session and records directories; both uniquely named test-session trees were verified to contain no files and removed with exact-path empty-directory removal. No ledger record or index was persisted. The route still returned 200 and the cognitive receipt. The exact ledger status in the response was not retained by the bounded probe. |

The E2E probes denied file opens for repository writes, socket connections, and subprocess launches. Each of the two ASGI probes attempted one connect to the local port and one ledger-record file write. The file opens were blocked and the two empty session/records directory trees created before those opens were subsequently removed after confirming they contained no files. There were zero successful connections, zero persisted repository files, and zero subprocess launches. The test did not relax the guards to obtain a response. The local ledger attempt is a runtime boundary requiring explicit handling in any future no-persistence harness; it is not evidence of canonical memory mutation.

### Monde and JarJar source alignment

| Producer | Consumer / interface | Source version and evidence | Result | Limit |
|---|---|---|---|---|
| Brody clone `app/harness/state_explicit/sens_adapter.py::sens_state_entries` -> `run_cognition_shadow_with_memory` -> B7 detector | Brody route receipt `cognitive_runtime_receipt.cognition_shadow_memory` | Clone HEAD `05a92f0bcf1ab3570d73d2e5fa715d325cc0e133`; adapter SHA-256 `80207b607e8d8cd6f5a8e01b975897e793c6c438a6bc7b2833e4495b9a6adf69`; ASGI handler source `apps/obsidia_api/main.py` in this clone | Executed; marker and COREFERENCE request exposed in receipt | Test auth dependency overridden; no real HTTP socket or production credential validation. One unrelated Graphiti probe and local ledger write were blocked. |
| Monde route -> `run_real_cognitive_join` | Monde `cognitive_runtime_receipt` | Worktree HEAD `4f1a02be835caf9f58f7940ec188ce154c05a939`; route SHA-256 `EE8C546355CB458F3AD88504F5D1A33B9D1DD30339818E801C896AF4B5C03236`; `app/harness/state_explicit/sens_adapter.py` absent at the expected path; targeted search found no `sens_state_entries`, `run_cognition_shadow*`, or B7 `detect_unresolved` call | Source-level distinct cognitive join exists; P1/SENS/B7 marker path is not connected | No Monde test execution for this seam; no code copied. The route has pre-existing local WIP and was left unchanged. |
| JarJar local Brody adapter -> `run_real_cognitive_join` | JarJar local cognition packet/response flow | Worktree HEAD `8fad2f434e458f8f3aa5fb7b49240c253e7d843d`; embedded Brody route SHA-256 `B49B9F9837F32B4D7954D977CD56F7CEC7E33A6E651D67C7A9F537198F359AAD`; local adapter SHA-256 `A8C7EA7999ABB520ECAF81B61FEAE09A030A1A3A876D1DA976B88A0B55B420F4`; no embedded `sens_adapter.py` at the expected path or shadow SENS/B7 call found | Existing join interface is separate; no proof of this marker in JarJar | No JarJar execution for this seam; pre-existing adapter WIP was preserved. No component was copied or synchronized. |

The source inspection supports a real Brody-clone ASGI cognitive path, but not a claim that Monde or JarJar currently load this corrected SENS producer. Their source worktrees use separate `run_real_cognitive_join` interfaces and their current contracts do not carry this SENS/B7 request. No common receipt was invented.

### R10/M17 baseline recalculation

The two historical checks were run individually in this pass and both failed at their existing `git diff --quiet` assertion:

- R10: `test_r10_sealed_and_m41_sources_unchanged` uses pin `a268ae460762144f1dae058858ddd5ad045000bc`. Recalculation: **42 changed paths at HEAD; 43 in the worktree**. The worktree-only path-set addition is `app/harness/state_explicit/projection.py` (the authorized B6 projection WIP).
- M17: `test_m17_closed_shadow_and_sealed_sources_unchanged` uses pin `c3b5befe90f05aad33b57f2e383b14f2e88444e0`. Recalculation: **46 changed paths at HEAD; 48 in the worktree**. Worktree-only path-set additions are `app/harness/state_explicit/projection.py` and `tests/integration_cognition/test_cognition_shadow_v0.py`, both pre-existing/authorized WIP in this task history.

These are historical source-diff integrity gates, not functional runtime gates. The counts include historical evolution committed before this pass; the two tests fail because the current tree is not identical to the old pins. No baseline, pin, or invariant was changed. No additional unexplained worktree path appeared in these scoped comparisons.

### Boundary matrix and verdict

| Producer | Consumer | Real call | Result | Evidence | Limit |
|---|---|---|---|---|---|
| P1 communication projection | SENS `sens_state_entries` | Yes, through both real shadow functions and the ASGI route | Source-bound ambiguity carried without selection | Public receipt marker and P1 candidate IDs; SENS remains KNOWN | Identity is source-bound but not cryptographically authenticated. |
| SENS state entry | B7 `detect_unresolved` | Yes | `COREFERENCE` request | Request present in the public cognitive shadow receipt | Consultative only; no resolution is made. |
| B7 shadow result | Brody API consumer | Yes, nested in `cognitive_runtime_receipt.cognition_shadow_memory` | HTTP 200 | ASGI response parsed and inspected | Test auth overridden; ASGI, not network HTTP. |
| Brody SENS/B7 result | Monde route | No | HOLD / not connected | Monde source has join path but no SENS/B7 call in the inspected route | Requires a separately authorized, contract-bounded integration if desired. |
| Brody SENS/B7 result | JarJar local adapter | No | HOLD / not connected | JarJar invokes `run_real_cognitive_join`, not the SENS/B7 shadow path | No evidence the distinct join consumes this marker. |

Verdicts:

- `BRODY_COGNITIVE_ASGI_PARTIAL` - actual route and receipt were exercised, but auth was overridden and unrelated side effects had to be blocked; no network HTTP claim is made.
- `MONDE_JARJAR_COGNITIVE_INTERFACE_HOLD` - their checked worktrees do not contain or call the corrected SENS/B7 path; their separate cognition joins remain distinct.
- `COGNITIVE_RUNTIME_E2E_PARTIAL` - Brody clone chain is demonstrated; cross-worktree cognitive propagation is not.
- `C8_ISOLATED_CROSS_VALIDATION_PARTIAL` - no global C8 closure. First unresolved functional boundary: a governed, explicit contract for conveying the consultative SENS/B7 result into Monde/JarJar consumers without collapsing their separate receipts or changing authority.

No source code, external worktree, baseline, KX108 rule, corpus, or service was modified. The two temporary empty local session directory trees created by the guarded probes were removed; no ledger content persisted. No commit, merge, push, or deployment.


## Addendum C8 - Brody-JarJar cognitive receipt consumption, 2026-11-14

### Real Brody response consumed by JarJar

The isolated probe reused the exact UTF-8 input from the previous C8 run (U+00E9 in `echoue`; SHA-256 `2ff922cd9113e12f6c3b536777d4c083510197b3c6978eefe2269195bcdbf03c`). The Brody clone FastAPI app was called through in-process ASGI. Its auth dependency was overridden with a per-process test dependency; this does not validate production credentials and no network HTTP exchange occurred.

The response body was passed unchanged as bytes through the actual JarJar `ObsidiaStackCognition.respond` custom transport seam. JarJar's loaded module was `src/jarvis/integrations/obsidia_stack_cognition.py` from worktree HEAD `8fad2f434e458f8f3aa5fb7b49240c253e7d843d` (working-tree SHA-256 `7446976ea855d134973764ab341b11432bdb3863bfb19331180b403114ac62a7`). Brody's loaded app was `apps/obsidia_api/main.py` from this clone, HEAD `05a92f0bcf1ab3570d73d2e5fa715d325cc0e133`.

Brody returned HTTP 200 with a nested `cognitive_runtime_receipt.cognition_shadow_memory` (`COGNITION_SHADOW_MEMORY_V0`). It contained SENS `KNOWN`, the source-bound P1 candidates `Paul` and `Le script`, marker `ambiguous_antecedent:u2:il:mention:14:18,mention:0:9`, and B7 request kind `COREFERENCE`. The preceding direct composite run verified `selected_ref=null`; the route receipt carries the same P1 candidate IDs without selecting one. JarJar returned exactly Brody's `final_answer` (selected source `API_FINAL_ANSWER`; digest `b86540f92aa8e56bc2a46dd939a29a107490a7c15fefa9c189b1afcffb54d70e`). It did not select a referent or alter the answer.

This proves answer-envelope consumption, not cognitive-receipt consumption. JarJar's `respond` reads answer fields and selected metadata, and only reads a top-level `linguistic_advisory` into `last_trace`. The actual Brody body had no top-level `linguistic_advisory`; the nested cognitive receipt was present at JarJar's input but absent from `last_trace`, and neither the receipt nor `COREFERENCE` appeared in the trace. The current JarJar contract therefore ignores the cognitive receipt; no contract currently requires or defines its consumption. The route's `run_real_cognitive_join` is another distinct path, not a consumer of this SENS/B7 receipt.

### Monde P1/P6 advisory remains a separate, proven interface

The earlier C3 A2 execution remains the evidence for the Monde P1/P6 channel; it was not rerun. `tests/test_c3_isolated_orchestration.py::test_c3_a2_local_disabled_falls_back_to_real_monde_and_traces_advisory` imports JarJar's stack module from the JarJar worktree and `apps.obsidia_api.p1p6_advisory` from the Monde worktree, sends the request through in-memory HTTP to the real Monde app, and asserts the returned `linguistic_advisory` is preserved in `stack.last_trace` while the selected answer equals `body.final_answer`. The C3 report records this A2 test PASS. This advisory remains a separate top-level field and is not merged into `cognitive_runtime_receipt`.

Current source identities checked without modification:

- Monde HEAD `4f1a02be835caf9f58f7940ec188ce154c05a939`; route SHA-256 `ee8c546355cb458f3ad88504f5d1a33b9d1dd30339818e801c896af4b5c03236`; `apps/obsidia_api/p1p6_advisory.py` SHA-256 `b3164ce56623de59efee888ce3f3ec374ae4c907053db47c6723aae18159023d`; The route calls `run_real_cognitive_join` with semantic/intent/authority and other precomputed snapshots; the advisory is not an argument to that join.
- JarJar HEAD `8fad2f434e458f8f3aa5fb7b49240c253e7d843d`; `local_brody_runtime_adapter.py` SHA-256 `a8c7ea7999abb520ecaf81b61feae09a030a1a3a876d1da976b88a0b55b420f4`; embedded Brody route SHA-256 `b49b9f9837f32b4d7954d977cd56f7cec7e33a6e651d67c7a9f537198f359aad`. The local adapter calls `run_real_cognitive_join`; the embedded copy has no `sens_adapter.py` at the expected path and no SENS/B7 shadow call was found in the targeted inspection.

The Monde route and P1/P6 advisory file, and JarJar stack integration file, have pre-existing worktree changes (including the untracked Monde advisory module). They were not changed by this pass. No producer was copied between worktrees.

### Effect isolation

For this probe, socket connections, subprocess launches, worktree file opens for writing, and worktree directory creation were guarded. One attempt to connect to `127.0.0.1:8011` was denied before connection; source inspection attributes this to the optional Graphiti V20 read-only sidecar probe in the memory-response fallback. No Graphiti service was contacted. The local session ledger attempted to create its session directory; `os.mkdir` was denied before creation. No session directory or record file remained, and no subprocess launched. These effects did not prevent the ASGI response or JarJar answer selection. JarJar's request had provider use disabled; no provider call was part of the tested `respond` consumer path.

### R10/M17 classification

The last measured path counts remain R10 42 at HEAD / 43 in the worktree, and M17 46 / 48. No code or baseline path was changed in this pass, so those counts were not recomputed and the two historical assertions were not rerun. They enforce source identity relative to their old pins and remain historical integrity checks, not an interface contract between Brody, JarJar, or Monde. They remain unresolved failures in their respective suites and are not bypassed; no separate C8 policy identifying them as mandatory runtime-interface closure gates was found.

### Interface matrix and verdicts

| Producer | Consumer | Call/result | Contract status | Limit |
|---|---|---|---|---|
| Brody `/api/brody/chat` cognitive receipt | JarJar `ObsidiaStackCognition.respond` | Real ASGI body consumed in memory; HTTP 200; JarJar returns unchanged `final_answer` | Answer-envelope PASS; receipt consumption HOLD | The nested receipt and B7 COREFERENCE request are ignored and are not retained in `last_trace`. |
| Monde P1/P6 `linguistic_advisory` | JarJar `last_trace` | Existing C3 A2 real Monde-to-JarJar test previously passed; answer remains `final_answer` | PASS for this separate advisory interface | No coupling to the Brody SENS/B7 receipt is defined or claimed. |
| Monde `run_real_cognitive_join` | Monde route receipt | Existing route supplies its semantic/intent/authority precomputations | Separate existing cognitive join | It does not receive the P1/P6 advisory as an input and is not evidence of SENS/B7 marker consumption. |
| JarJar local Brody adapter | JarJar join/response flow | Source path calls `run_real_cognitive_join` | Existing path; no SENS/B7 seam | Embedded Brody does not contain the corrected SENS producer. |

Verdicts:

- `BRODY_COGNITIVE_ASGI_PARTIAL` - ASGI cognitive output is present and structurally correct under test authentication; production authentication and network HTTP remain untested.
- `JARJAR_BRODY_COGNITIVE_CONSUMPTION_HOLD` - JarJar consumes the answer envelope, not the nested cognitive receipt; the needed receipt-consumer contract is absent.
- `MONDE_P1P6_INTERFACE_PASS` - the separate advisory-to-trace channel remains supported by the prior C3 A2 real-interface evidence.
- `COGNITIVE_RUNTIME_E2E_PARTIAL` - Brody receipt reaches the HTTP response and JarJar answer consumer, but the cognitive request does not cross that boundary.
- `C8_ISOLATED_CROSS_VALIDATION_PARTIAL` - first unresolved interface is whether JarJar should consume and preserve a bounded, consultative projection of the Brody cognitive receipt. No producer change is authorized or applied here.

No code, baseline, external worktree, corpus, service, or KX108 rule was modified. Existing WIP was preserved. No commit, merge, push, or deployment.


## Addendum C8 - JarJar consultative Brody cognitive receipt, 2026-11-14

### Scope and starting state

Applied under the user's explicit `GO`, limited to JarJar's `ObsidiaStackCognition.respond`, its focused tests, and this report. JarJar was at detached HEAD `8fad2f434e458f8f3aa5fb7b49240c253e7d843d`. The consumer already had pre-existing WIP for the separate Monde `linguistic_advisory` trace and answer-source tracing; those changes were preserved. The local Brody adapter, Monde, Brody producers, KX108, historical baselines, and active services were not modified. Existing untracked JarJar C3/advisory tests were preserved.

Before the patch, the actual Brody ASGI JSON had the receipt at `cognitive_runtime_receipt.cognition_shadow_memory`. The real JarJar consumer selected the unchanged `final_answer` but had no `cognitive_receipt` in `last_trace`. A targeted RED reproduced that gap: **1 FAIL / 7 PASS** (the positive retention assertion failed; negative/selection checks passed).

### Bounded consumer contract

JarJar now validates the outer `REAL_COGNITIVE_JOIN_C1_V1` envelope and its read-only `KX108_ONLY` flags, then separately validates the nested `COGNITION_SHADOW_MEMORY_V0` boundary. It checks bounded entry/request lists, SENS statuses, the source-bound P1 communication schema and provenance consistency, candidate mention spans and IDs, unresolved binding status, and a null `selected_ref`. A B7 COREFERENCE request is retained only when its origin state, source reference, provenance references, and problem marker correspond to the source entry.

Only an allowlist projection is added as `last_trace["cognitive_receipt"]`: schema/status, state statuses, validated ambiguity markers, candidate IDs, B7 request IDs/kinds and bounded problem/source/provenance/uncertainty references, explicit `selected_ref: null`, and governance flags. Raw receipt payloads, input text, arbitrary extra fields, and secret-like/unrecognized fields are not copied. Invalid or unsupported receipts are omitted from the cognitive trace while the pre-existing answer selection continues unchanged. This projection performs no resolution, action, provider routing, or memory write. The separate `linguistic_advisory` remains in its own trace key.

The validator does not treat the P1 digest as cryptographic identity. The public route's transported raw expression and its digest did not always recompute identically in the probe; admission therefore requires the digest value to be well-formed and consistent between the communication provenance and source-bound reference provenance, along with matching source schema, IDs, spans, scopes and unresolved-selection fields. This is an internal consistency check only.

### Verification

- RED before consumer change: **1 failed / 7 passed** in the initial receipt test run; failure was the absent `last_trace["cognitive_receipt"]`.
- Final targeted JarJar run: **23 passed / 0 failed**, one Starlette/httpx deprecation warning. Commands covered `test_cognitive_receipt_trace.py`, `test_p1p6_advisory_trace.py`, `test_cognition_obsidia_stack.py`, and `test_c3_isolated_orchestration.py::test_c4_jarjar_answer_selection_exact_and_fail_closed`.
- The new tests cover valid receipt retention, answer priority when both `final_answer` and `response` exist, response fallback when `final_answer` is absent, separate advisory retention, absent/malformed/unknown-schema receipts, invalid outer/inner governance, non-null selected reference, missing provenance, incoherent P1 binding, and incoherent B7 source provenance. Unallowlisted receipt fields are not present in the trace projection.
- Real cross-interface replay: the Brody route was called through in-process ASGI with the exact input `Le script que Paul lance, il échoue.` (Unicode U+00E9); its actual JSON bytes were passed unchanged through the real JarJar `respond` transport seam. ASGI returned **200**. JarJar selected `API_FINAL_ANSWER`, preserving SHA-256 `b86540f92aa8e56bc2a46dd939a29a107490a7c15fefa9c189b1afcffb54d70e`, and exposed the validated ambiguity marker, candidates `mention:14:18` / `mention:0:9`, B7 kind `COREFERENCE`, and `selected_ref=null` in the separate cognitive trace. No top-level Monde `linguistic_advisory` was present in this Brody body; the existing C3 Monde advisory evidence remains a separate prior test result and was not conflated with this receipt.
- Import provenance during replay: Brody `apps/obsidia_api/main.py` came from the Brody clone; JarJar `obsidia_stack_cognition.py` came from the JarJar worktree. Authentication was overridden for the in-process test; this does not validate production credentials or a network HTTP deployment.
- Effect guards: one optional local sidecar connection attempt was blocked before connection; **0** successful connections, **0** directory creation attempts in the final replay, **0** file-write attempts, and **0** subprocess launches. No provider call was made. The route's automation boundary was inert in the isolated test.
- `git diff --check` passed in JarJar. No commit, merge, push, deployment, service restart, Brody/Monde edit, or baseline change occurred.
- Final JarJar consumer SHA-256: `84b744d792035e101bb55e80f68202f1622854e164f718b03034a9e8fb2979c6`; focused test SHA-256: `6a72e01c9f7473584a55302e88ecd746736c7cf208d2c3f208e8742ebbbd4d91`. JarJar remains detached at the recorded HEAD with the pre-existing WIP plus this consumer/test change; no commit was created.

### Interface matrix and verdicts

| Producer | Consumer | Result | Evidence level | Limit |
|---|---|---|---|---|
| Brody nested `cognition_shadow_memory` | JarJar `ObsidiaStackCognition.respond` -> `last_trace.cognitive_receipt` | PASS, consultative projection retained | Actual Brody ASGI body bytes consumed by actual JarJar consumer | In-process ASGI with test auth override; not network HTTP or production auth. |
| Brody `final_answer` / `response` | JarJar answer selection | PASS, prior priority unchanged | Same ASGI replay plus selection regressions | No receipt field can choose or alter the answer. |
| Monde P1/P6 `linguistic_advisory` | JarJar `last_trace.linguistic_advisory` | PASS, separate channel | Existing C3 A2 real Monde-to-JarJar test and current targeted regressions | A2 was not rerun here; no merge with the Brody cognitive receipt. |
| Brody cognitive receipt | Monde cognitive join | No new linkage | Existing distinct contract remains | No Monde change authorized or required for this JarJar consumer task. |

Verdicts:

- `JARJAR_BRODY_COGNITIVE_CONSUMPTION_PASS` - the actual nested receipt is validated and retained as bounded trace-only data; answer selection and KX108 authority remain independent.
- `MONDE_P1P6_INTERFACE_PASS` - the separate advisory interface retains its prior C3 evidence and passed targeted regression tests; no claim of new Monde execution is made here.
- `COGNITIVE_RUNTIME_E2E_PASS` - the scoped isolated path from actual Brody ASGI handler and serialized JSON through actual JarJar consumer into `last_trace` passed; production authentication, network HTTP, and live deployment remain untested.
- `C8_ISOLATED_CROSS_VALIDATION_PARTIAL` - JarJar's receipt-consumption boundary is closed in isolation; overall C8 remains partial because global runtime/deployment and historical R10/M17 closure are outside this bounded integration.

No Brody or Monde source was changed. The JarJar consumer WIP was extended in place; the isolated receipt regression test and this addendum were added. No commit, merge, push, deployment, service restart, or external memory integration occurred.


## Addendum C8 - final cognitive receipt and linguistic advisory gate, 2026-11-14

### Coexistence contract and test result

The actual JarJar consumer was exercised with a packet containing a `final_answer`, an admissible nested `COGNITION_SHADOW_MEMORY_V0` receipt, and a separate valid `BRODY_P1P6_ADVISORY_V0` advisory. `last_trace` retained `cognitive_receipt` and `linguistic_advisory` under separate keys; `API_FINAL_ANSWER` remained selected. Governance remained `KX108_ONLY`; neither channel resolved a candidate or altered the answer.

Two negative cross-channel cases were added to `tests/test_cognitive_receipt_trace.py`: an invalid cognitive receipt with a valid advisory leaves the advisory intact, and a valid cognitive receipt with a malformed advisory leaves the cognitive projection intact. Both preserve the same `final_answer`. These tests use the true JarJar `respond` consumer and its in-memory transport, but their combined envelope is a contract fixture. No existing producer or route currently composes the Brody receipt and Monde advisory into one response; this test does not claim such a producer-to-consumer path exists.

The real producer paths remain separate evidence: the prior isolated Brody ASGI replay supplied actual JSON bytes to JarJar and verified cognitive receipt retention; the C3 A2 test previously exercised the real Monde P1/P6 advisory through JarJar. C3 A2 was not rerun in this pass. The existing advisory-only and answer-selection tests were reused.

Targeted command:

```text
python -B -m pytest -p no:cacheprovider -q tests/test_cognitive_receipt_trace.py tests/test_p1p6_advisory_trace.py tests/test_cognition_obsidia_stack.py tests/test_c3_isolated_orchestration.py::test_c4_jarjar_answer_selection_exact_and_fail_closed
```

Result: **25 PASS / 0 FAIL**, one Starlette/httpx deprecation warning. `git diff --check` passed. No producer, answer-selection rule, provider routing, KX108 boundary, or baseline was changed.

### R10 and M17: historical integrity classification

| Check | Exact assertion and scope | Latest recorded comparison | C8 classification |
|---|---|---|---|
| R10 `test_r10_sealed_and_m41_sources_unchanged` | Calls the shadow producer, then requires `git diff --quiet a268ae460762144f1dae058858ddd5ad045000bc --` for `app/harness/state_explicit`, `app/cognition`, `app/semantic`, `app/knowledge`, `app/world_model`, `app/primitives`, `app/reconstruction`, `scripts/obsidia_cli.py`, and `app/router`. It asserts those paths have no tracked differences from the historical pin. | **42** changed paths at HEAD / **43** in the worktree in the last recorded calculation. The additional worktree path was the authorized B6 `projection.py` WIP. | A suite-level hard FAIL while run; semantically a historical source-integrity check, not a receipt/advisory contract check. No explicit C8 rule names this pin as a required interface gate. It remains unresolved and is not waived. |
| M17 `test_m17_closed_shadow_and_sealed_sources_unchanged` | Calls the shadow producer, then requires `git diff --quiet c3b5befe90f05aad33b57f2e383b14f2e88444e0 --` across the closed-shadow, state-explicit, cognition, semantic, world-model, CLI, API route/join, and `periphery/context` paths listed in the test. It asserts historical source identity across that broad set. | **46** changed paths at HEAD / **48** in the worktree in the last recorded calculation. Worktree additions were the authorized B6 `projection.py` and pre-existing shadow-test WIP. | Same separation: historical integrity proof and suite-level FAIL if executed, not a direct C8 interface contract. It remains open; its pin and assertion were not changed. |

The C8 inventory describes C8 as requiring cross-interface/early-return comparison, non-regression, resource readiness, and a separate deployment authorization. It does not identify R10 or M17 as named C8 gates. Therefore these two checks are retained as unresolved historical integrity FAILs; this addendum does not reinterpret them as PASS or make them prerequisites to the bounded coexistence-contract verdict. A run that requires the entire shadow suites still reports their failures.

### Readiness levels and closure matrix

| Level | Evidence | Status |
|---|---|---|
| JarJar contract coexistence | Real consumer; valid cognitive + advisory contract fixture; each invalid-channel cross-case; final answer preserved | PASS |
| Brody ASGI -> JarJar cognitive receipt | Actual Brody ASGI JSON consumed by JarJar; test authentication override; in-process only | PASS in isolation |
| Monde P1/P6 -> JarJar advisory | Prior real C3 A2 evidence; current advisory and JarJar selection regressions passed, C3 A2 not rerun | PASS on prior scoped evidence |
| One producer response containing both channels | No existing producer/path demonstrated | NOT IMPLEMENTED / not claimed |
| Production credentials and network HTTP | Not exercised | HOLD |
| Live deployment | Not performed and not authorized by this pass | HOLD |
| R10/M17 full historical assertions | Old pins still differ; baselines unchanged | FAIL, separate historical scope |

Verdicts:

- `C8_CONTRACT_COEXISTENCE_PASS` - the real JarJar contract keeps valid channels separate and failures in one channel do not suppress the other.
- `C8_ISOLATED_CROSS_VALIDATION_PARTIAL` - each real producer-consumer channel has scoped evidence and the combined consumer contract passes, but no actual producer emits a response carrying both fields; global cross-worktree closure is not demonstrated.
- `C8_DEPLOYMENT_READINESS_HOLD` - production authentication, network HTTP, and deployment were not tested or performed. No WIP, baseline, or active service was changed.

No Graphiti/Neo4j work was performed. No commit, merge, push, deployment, or service restart occurred.

## Addendum C8 — final isolated closure classification, 2026-11-14

### Existing closure criteria and evidence

This classification applies only to isolated cross-validation. It does not change the earlier C8 history or claim deployment readiness.

| Existing requirement | Source requirement | Evidence already recorded | Classification |
|---|---|---|---|
| Compare the interfaces and early returns in the isolated worktrees | Inventory V1, C8 row: “Toutes interfaces/early returns comparées”; C3 row requires preservation of response bodies and validation of each early return | The C8 report records the real JarJar local path, the in-memory JarJar → Monde route path, the Monde P1/P6 advisory, the Brody ASGI → JarJar cognitive receipt, the Studio pinned V1/V2 path, and the targeted refusal cases. C3 A2 exercised the real Monde handler with in-memory transport. | **PASS within the documented isolated interfaces.** This is not a claim that every endpoint or every deployment configuration in all repositories was exercised. |
| Preserve response and consultation boundaries | C8 inventory: non-regression; current mission requires no authority promotion or answer mutation | Existing cross-worktree tests and the 2026-11-14 targeted JarJar run establish `API_FINAL_ANSWER` selection, separate `cognitive_receipt` / `linguistic_advisory` trace fields, and per-channel rejection isolation. The combined envelope is a contract fixture; actual Brody and Monde producer paths remain independent. | **PASS for the tested contracts.** No contract requires one producer to emit both fields. |
| Keep provenance, ambiguity, uncertainty, and refusals | C8 scope and existing producer/consumer contracts | Brody ASGI → JarJar preserves the source-bound candidates, `ambiguous_antecedent`, B7 `COREFERENCE`, and no selected referent. Monde P1/P6 → JarJar has prior scoped C3 A2 evidence retaining its advisory. Invalid cross-channel inputs do not suppress the other valid channel. | **PASS on the tested paths**, with production authentication and network transport untested. |
| Run targeted non-regression without changing protected authority | Inventory V1 C8 row; KX108_ONLY / FAIL-CLOSED constraints | The 2026-11-14 targeted JarJar command recorded **25 PASS / 0 FAIL**. Prior targeted P1/SENS/B6/B7, C2, and C5 results are retained in their bounded scopes. No KX108, producer authority, baseline, or deployment changes were made in this gate. | **PASS for targeted isolated non-regression evidence.** Historical R10/M17 assertions remain separate FAILs below. |
| Resources are available for the isolated paths | Inventory V1 C8 row | The C8 report records verified local FreeDict/corpus resources for the Monde path and the pinned Studio package for its C5 path. No new resource acquisition was performed. | **PASS for the paths exercised**, not a general runtime resource budget or production availability claim. |
| Separate deployment authorization | Inventory V1 C8 row and deployment boundary | No production credentials, network HTTP exchange, live service, or deployment was used or authorized in this pass. | **Not a prerequisite to isolated closure; deployment remains HOLD.** |

The existing criteria describe interface comparison, targeted non-regression, resource availability, and a **separate** deployment authorization. They do not require a single producer to compose `cognitive_runtime_receipt` and `linguistic_advisory`. The combined JarJar fixture proves that its consumer retains both independent channels and isolates their validation failures; it is not represented as a combined producer-to-consumer runtime path. The two real producer-consumer paths retain their separate evidence and limits.

### R10 / M17 — retained historical FAILs

The named R10 and M17 tests enforce no-diff identity against old source pins over broad historical path sets. The latest recorded comparisons remain R10 **42 paths at HEAD / 43 in the worktree** and M17 **46 / 48**. Their assertions remain FAIL when those historical suites are run; neither pin nor assertion has been changed. The inventory’s C8 criteria do not name R10 or M17 as mandatory interface-closure gates. These results are therefore recorded as unresolved historical integrity checks, not converted to PASS and not treated as evidence that the tested response/advisory contracts failed. A run requiring the complete historical suites must still report those FAILs.

### Final gate matrix

| Gate | Verdict | Evidence and limits |
|---|---|---|
| `C8_ISOLATED_CROSS_VALIDATION` | **`C8_ISOLATED_CROSS_VALIDATION_CLOSED_WITH_LIMITS`** | The existing isolated interface criteria are satisfied by the scoped producer-consumer evidence and the 25/0 JarJar coexistence run. No combined producer is required by the recorded contract. Limits: the combined envelope is a consumer contract fixture; C3 A2 is prior evidence and was not rerun; R10/M17 remain historical FAILs; the verdict is not global deployment closure. |
| `C8_DEPLOYMENT_READINESS` | **`C8_DEPLOYMENT_READINESS_HOLD`** | Production authentication is unvalidated, network HTTP was not exercised, and no deployment occurred. |
| `C6_COGNITIVE_REMAINING_GATES` | **`C6_BLOCK`** | The bounded P1 → SENS → B7 and B6 preservation paths remain validated in their scopes. Remaining C6 authority/cognition and historical baseline gates are not waived or changed by isolated C8 closure. No authority change is authorized. |
| `C7_AUDIO_REMAINING_GATES` | **`C7_HOLD`** | Independent audio validation and its protocol remain outstanding; no audio path was exercised here. |

No functional build was reopened. No tests were rerun in this reporting pass. The 25 PASS / 0 FAIL result and earlier scoped results above are cited as existing evidence, not new executions. No code, baseline, manifest, corpus, USB resource, other worktree, or active service was modified. No commit, merge, push, or deployment occurred. Graphiti and Neo4j remain excluded.
