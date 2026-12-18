# Brody FR/EN Native Grammar Build V1

**Mode:** isolated targeted implementation and verification
**Governance:** KX108_ONLY / FAIL-CLOSED / NON-FREEZE
**Verdict:** `PARTIAL`

## 1. Scope and starting state

This pass targeted native French/English realization for eight concrete grammatical examples, then checked whether the existing parser also understood or corrected those input strings. It did not reopen C2, C5, C8, B11, or M41.

At inspection, the repository was on branch `codex/brody-p6-r1-resource-audit-20261106`, HEAD `05a92f0bcf1ab3570d73d2e5fa715d325cc0e133`. The worktree already contained unrelated WIP in cognitive files, linguistic manifests, tests, evidence, and reports. Those files were preserved. The only implementation file changed in this pass is `app/semantic/lattice/native_realization.py`; the targeted test and this report are new.

The checkout does not contain `.Codex/context/PROTECTED_SCOPE.md`, `.Codex/context/CURRENT_FOCUS.md`, or `.Codex/memory/SCRATCH.md`. No change was made to those absent paths. The implementation edit was limited to the explicitly requested native linguistic realization layer; no authority, memory, or runtime integration code was changed.

## 2. What the real parser did

The actual P1 entry point `parse_utterance` was run on the eight supplied strings, separately from the native generator. Results showed that available lexical data does not mean the parser currently applies a full FR/EN grammar or correction policy:

| Input | Observed parser result | Interpretation |
|---|---|---|
| `Nous est prêts.` | No units; missing `unanalyzed_predicative_content:0-14:root`; `PARTIAL` | Copular predication is not analyzed as a correction candidate. |
| `Elle sont partie.` | One `PARTIR` unit with subject `elle`; `STRUCTURALLY_ANALYZED`; no agreement error | Structure is parsed, but this path does not validate or repair subject/verb agreement. |
| `Je suis prêt.` | No units; missing `unanalyzed_predicative_content:0-12:root`; `PARTIAL` | Correct input is not recognized as a complete predicative parse. |
| `Nous avons été prêts.` | A `BE_PRESENT` unit; `PARTIAL` | Compound/predicative construction remains incomplete. |
| `They is not ready.` | No units; `PARTIAL` | English subject, copula agreement, and attribute are not analyzed here. |
| `He don't know.` | No units; `PARTIAL` | English do-support and agreement are not analyzed here. |
| `She is ready.` | No units; `PARTIAL` | Correct English copular input is not recognized as a complete parse. |
| `We have been working.` | Incorrect French `HAVER` unit for `have`; `PARTIAL` | English parsing is not established; the token was interpreted through the French path. |

The parser is not an automatic grammar-correction API. In particular, its result on `Elle sont partie.` is not evidence that it can detect the agreement error, and generated corrected text below does not demonstrate correction of the original input.

## 3. Resource and rule evidence

The pinned lexical corpus was available and identified as `READY` during the targeted diagnostic. Its SQLite SHA-256 was `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`; the associated pin SHA-256 was `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76`.

Observed corpus-specific gaps relevant to this patch:

- English `be` did not provide the ordinary third-person plural present cell needed for `They are`; the stored `are` analysis was assigned to person 2 plural. The realization layer now uses the corpus first and a closed, explicit irregular paradigm fallback for `be` only.
- The French invariant participle `été` can be produced by the existing inflector when `être` is requested with invariant number. Compound realization had instead requested the subject’s plural number, making `être` itself appear to lack the required participle. The realization layer now requests invariant number for this `être` participle case.
- The existing inflector supports `been` and `working`; the realization layer lacked a `perfect_progressive` composition branch. A native composition branch now builds `have/has/had + been + present participle`.

These are narrow realization rules. No corpus row, manifest, pin, SQLite database, or phonetic notation was changed.

## 4. Implementation

`app/semantic/lattice/native_realization.py` now:

1. Adds `_english_be_form`, which consults the pinned inflector first and supplies only the closed irregular English `be` paradigm when the requested cell is absent.
2. Uses invariant-number inflection for the French past participle `été` in the compound `être` case.
3. Composes English perfect progressive clauses, including the auxiliary, past participle `been`, and present participle.
4. Uses the bounded `be` fallback for simple English `be` clauses when the corpus does not contain the requested person/number cell.

The function remains a structured-input realizer. It receives the intended subject, lemma, person, number, tense/aspect, polarity, and language; it does not infer those features from malformed source text. Existing result fields continue to mark the output as non-established world content and keep `decision_authority` at `KX108_ONLY`.

## 5. Targeted generation tests

New test: `tests/test_native_realization_fr_en_grammar.py`.

The test invokes the real `realize_semantic_relation` function with explicit structured grammatical features. Before the implementation change, the targeted run was **5 PASS / 3 FAIL**. The three failures were:

- `Nous avons été prêts.` → generated `être` instead of `été` (`UNKNOWN_PARTICIPLE`).
- `They are not ready.` → generated `be` instead of `are` because the corpus lacked the requested 3rd-person plural cell.
- `We have been working.` → generated `We work.` because perfect progressive composition was unsupported.

After the patch, all eight generation cases pass:

| Language | Structured input / expected output | Result |
|---|---|---|
| FR | `Nous` + être, 1pl, present, `prêts` → `Nous sommes prêts.` | PASS |
| FR | `Elles` + partir, compound past, 3pl feminine → `Elles sont parties.` | PASS |
| FR | `Je` + être, 1sg, present, `prêt` → `Je suis prêt.` | PASS |
| FR | `Nous` + être, compound past, 1pl, `prêts` → `Nous avons été prêts.` | PASS |
| EN | `They` + be, 3pl, negative, `ready` → `They are not ready.` | PASS |
| EN | `He` + know, 3sg, negative → `He does not know.` | PASS |
| EN | `She` + be, 3sg, `ready` → `She is ready.` | PASS |
| EN | `We` + work, perfect progressive → `We have been working.` | PASS |

The requested English correction example was `He don't know.` → `He doesn't know.` The realizer produces the grammatical expanded form `He does not know.` The test verifies grammatical realization, not contraction-style fidelity. No contraction/style contract was found or introduced.

The test also asserts no linguistic limitation for these cases, `decision_authority == KX108_ONLY`, and `is_world_fact_established is False`.

## 6. Executed commands and results

Command (PowerShell):

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
py -3 -B -m pytest -p no:cacheprovider -q `
  tests/test_native_realization_fr_en_grammar.py `
  tests/test_editorial_grammar_generalization.py `
  tests/test_brody_lexical_corpus_qualification_connection.py `
  tests/test_session_grammar_degree_object.py
```

Result: **88 passed in 2.44s; 0 failed**. This is a targeted set of four suites, not a full repository campaign. `git diff --check -- app/semantic/lattice/native_realization.py` returned no whitespace errors.

## 7. Capability status

| Capability | FR | EN | Evidence | Status |
|---|---|---|---|---|
| Lexical resource available and identified | Yes | Yes, for tested forms | Corpus identity `READY`; pinned SQLite SHA recorded above | PASS for resource identity only |
| Resource/rules actually used in realization | Yes | Yes, with bounded `be` fallback | Real `realize_semantic_relation` and existing inflector | PASS for these cases |
| Agreement/morphology in native generation | Four target outputs | Four target outputs | Eight exact structured realization cases | PASS for these cases only |
| Parsing/comprehension of supplied malformed strings | Partial | Not demonstrated | Real `parse_utterance` observations | PARTIAL / not a correction capability |
| Automatic grammatical correction of source text | Not available in this path | Not available in this path | No correction entry point identified in the inspected path | NOT IMPLEMENTED / unverified elsewhere |
| General syntax, questions, broad conjugation coverage | Not covered | Not covered | Outside the eight structured cases | HOLD |
| Oral/phonetic correspondence | Not tested | Not tested | No phonetic acceptance set in this pass | HOLD |

No overall grammar-engine PASS is claimed. This pass closes a small native-generation defect set while leaving comprehension, grammatical error diagnosis, and source-text correction unproven.

## 8. Limits and regression risk

- The English `be` fallback is intentionally limited to that closed irregular paradigm; it does not derive forms for arbitrary verbs.
- Perfect-progressive composition was verified for the requested present `work` example. Past/perfect-progressive, negated combinations, questions, and broader lexical coverage remain unqualified.
- `He does not know.` is grammatical but does not preserve the requested contraction `doesn't`; contraction policy remains unspecified.
- `Nous avons été prêts.` is generated from explicit intended grammatical features. It does not prove that Brody recognizes or repairs `Nous avons été prêts.` as input.
- The parser’s PARTIAL results and missing English agreement validation remain functional gaps; this patch did not alter parser or correction semantics.
- No full FR/EN grammar, syntax, phonetic, or speech-to-text evaluation was run.
- No changes were made to SENS, B6/B7, KX108, memory, corpus files, manifests, or runtime routes.

## 9. Proposed next sequence

1. **Grammar diagnostics first:** add narrowly scoped tests for actual `parse_utterance` analysis of French copular predication and agreement errors, then define whether the intended behavior is parse-only, diagnostic, or correction. Do not infer that `KNOWN` means grammatical correctness.
2. **French agreement analysis:** trace the existing `PARTIR` subject/verb feature path for `Elle sont partie.` and determine whether an existing agreement contract is violated before adding a rule. Cover correct and incorrect subject/verb combinations.
3. **English grammar path:** establish explicit English tokenization, lexical feature lookup, and subject/verb agreement for `be` and do-support. Start with the four supplied inputs; keep this separate from French heuristics and do not silently route English through the French parser.
4. **Correction contract:** only after analysis behavior is specified, expose or identify a correction path that preserves original text and reports proposed edits, uncertainty, and provenance. Until then, do not call structured generation a correction.
5. **Broaden native generation:** cover negation, interrogatives, conditionals, tense/aspect, contractions, and irregular verbs with paired positive/negative tests and limitation status checks.
6. **Phonetics last:** define an independent pronunciation/reference contract and test set for FR/EN oral-to-written correspondence before making capability claims.

Every later step should remain a separate targeted build and must preserve the current authority and non-memory-writing boundaries.

## 10. F1 / F2 / F3 — Analyse linguistique native, résultats exécutés

### Périmètre et routage F1

Le point d’entrée reste `parse_utterance`. Il accepte désormais `language="fr"` ou `language="en"` ; l’omission conserve le comportement historique français. La branche anglaise n’est choisie que sur indication explicite de l’appelant. Il n’y a pas de détecteur automatique de langue dans ce lot. Une langue non prise en charge est refusée (`ValueError`), et les analyses lexicales anglaises sont recherchées avec `lang="en"` uniquement. L’incertitude de langue n’est donc pas résolue par heuristique.

Le contrôle Unicode est exécuté sur les chaînes Python exactes et leur encodage UTF-8. Les empreintes SHA-256 attendues et observées sont :

| Texte | SHA-256 UTF-8 | Transport |
|---|---|---|
| `Nous est prêts.` | `fbd4f23c0231c32fb323b0093a85a1e9665ea14ee13146cd7c56aa78227544e1` | PASS, original conservé, aucun `?` ni U+FFFD |
| `Elle sont partie.` | `6852c43e8bb9944bd5e9fbb52c1f7a6d1019b58c3086fa50b44be3d1f70d7a40` | PASS, original conservé, aucun `?` ni U+FFFD |
| `Je suis prêt.` | `521b47db0c86f4fb2317ad33f7897422985901e4a862f0b0c5bfb2f9de42b74c` | PASS, original conservé, aucun `?` ni U+FFFD |
| `Nous avons été prêts.` | `ab1561db5b89763b01696f8278eafa1ca6a3054f07450ce0dabe43e34cf5dfa2` | PASS, original conservé, aucun `?` ni U+FFFD |

Verdict F1 : `F1_LANGUAGE_ROUTING_PASS` pour le routage explicite, le filtrage du corpus et le refus des langues non prises en charge. La détection automatique FR/EN reste non implémentée ; par compatibilité, un appel sans argument choisit encore le français.

### F2 — Français

| Entrée | Défaut avant | Analyse après | Résultat |
|---|---|---|---|
| `Nous est prêts.` | La construction attributive n’était pas reliée à un diagnostic d’accord. | Construction copulative et sujet identifiés ; personne/nombre attendus 1/pl, forme finie `est` incompatible. Aucune proposition sémantique ajoutée. | PASS — incompatibilité détectée |
| `Elle sont partie.` | La chaîne comparait le sujet au participe et pouvait déclarer l’accord compatible malgré l’auxiliaire fini pluriel. | Le groupe verbal expose `sont` comme auxiliaire fini et `partie` comme participe ; l’accord sujet/auxiliaire est comparé à la forme finie et déclaré incompatible. | PASS — incompatibilité détectée |
| `Je suis prêt.` | La prédication copulative correcte restait sans analyse structurale complète. | Sujet, copule, attribut adjectival et accord 1/sg compatible sont représentés. | PASS — structure compatible |
| `Nous avons été prêts.` | La chaîne auxiliaire et la forme composée n’étaient pas représentées dans l’analyse structurelle. | `avons` identifié comme auxiliaire fini, `été` comme participe de `être`, temps composé passé exposé ; `verified_fact=false`. | PASS — chaîne représentée, aucune vérité inventée |

La comparaison morphologique s’appuie sur les alternatives du corpus pour la forme finie ; les analyses d’un lemme concurrent ne sont pas utilisées pour faire passer l’accord. Les unités sémantiques d’événement ne sont pas créées pour ces seuls diagnostics structurels. Verdict : `F2_FRENCH_GRAMMAR_ANALYSIS_PASS` sur ces quatre cas et leurs contrôles ciblés, sans prétendre couvrir toute la grammaire française.

### F3 — Anglais

| Entrée | Défaut avant | Analyse après | Résultat |
|---|---|---|---|
| `They is not ready.` | Passage dans l’analyse française ; pas de relation d’accord anglaise. | Pronom `they`, auxiliaire fini `be`, négation et attribut reconnus ; accord 3/pl contre `is` déclaré incompatible. | PASS — incompatibilité détectée |
| `He don't know.` | Pas d’analyse du support `do` ni de son accord. | `don't` est gardé comme forme source et analysé comme auxiliaire `do` négatif ; accord 3/sg incompatible. Le contenu lexical de la phrase reste structurel, sans correction du texte. | PASS — incompatibilité détectée |
| `She is ready.` | Pas d’analyse de la copule anglaise. | Pronom, `be` fini et adjectif attesté ; accord 3/sg compatible. | PASS — structure compatible |
| `We have been working.` | `have` pouvait être analysé par le lexique français comme `haver`; la chaîne anglaise n’était pas reconnue. | Auxiliaire fini `have`, auxiliaire participial `been`, chaîne `PERFECT_PROGRESSIVE`. Les lemmes candidats de `working` (`work`, `worke`) restent exposés sans sélection arbitraire. | PASS — structure et ambiguïté préservées |

Contrôles de généralisation exécutés : `They are ready.`, `I am ready.`, `He doesn't know.`, `She has been working.` ; négation préservée pour `They are not ready.` et `He doesn't know.`. Les analyses anglaises contiennent uniquement des lignes `lang=en`, gardent `KX108_ONLY`, `verified_fact=false`, aucune unité de monde et aucune sélection de référent. Verdict : `F3_ENGLISH_GRAMMAR_ANALYSIS_PASS` pour le sous-ensemble auxiliaire vérifié, pas pour l’anglais général.

### Tests et écarts

Le test ciblé d’analyse a d’abord été exécuté avant correction : **4 PASS / 12 FAIL**, notamment faute de paramètre de langue, d’analyse d’accord copulatif, de contrôle de l’auxiliaire fini français et de chaîne anglaise. Après correction, les suites directes d’analyse et de génération donnent **27 PASS / 0 FAIL** (`test_native_fr_en_grammar_analysis_v1.py` et `test_native_realization_fr_en_grammar.py`).

Commande ciblée après correction :

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
py -3 -B -m pytest -p no:cacheprovider -q --tb=short `
  tests/test_native_fr_en_grammar_analysis_v1.py `
  tests/test_native_realization_fr_en_grammar.py
```

Résultat : **27 passed in 1.78s**.

La régression élargie exécutée sur huit suites donne **176 PASS / 6 FAIL**. Les six FAIL sont :

Commande exécutée :

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
py -3 -B -m pytest -p no:cacheprovider -q --tb=no `
  tests/test_native_fr_en_grammar_analysis_v1.py `
  tests/test_native_realization_fr_en_grammar.py `
  tests/test_editorial_grammar_generalization.py `
  tests/test_brody_lexical_corpus_qualification_connection.py `
  tests/test_session_grammar_degree_object.py `
  tests/test_semantic_grammar_regressions.py `
  tests/test_conditional_si.py `
  tests/test_compound_modal.py
```

Résultat : **176 passed, 6 failed in 11.49s**. Les FAIL sont :

- `test_infinitive_under_unrecognized_governor_is_embedded`
- `test_substring_is_not_a_verb`
- `test_requests_in_disguise_hold[essaie de lancer le script]`
- deux cas `test_nested_meta_event_inside_protasis_is_not_asserted` (`SAY`, `BELIEVE`)
- `test_conditional_si_adversarial_matrix`

Ils ont été reproduits contre le code de `HEAD` chargé isolément : les cas de gouverneur infinitif, de requête masquée, les deux événements imbriqués et la matrice conditionnelle échouaient déjà avec les mêmes assertions ; le cas de sous-chaîne a également le même résultat de parseur sur `HEAD`. Aucun de ces chemins n’a été modifié par F1/F2/F3. Ils restent **FAIL préexistants**, non corrigés dans ce lot. Les baselines R10/M17 n’ont pas été exécutées ni modifiées.

Les huit tests de génération existants sont inclus dans les 27 PASS ciblés. La génération reste distincte de l’analyse : le présent build n’ajoute ni correction automatique du texte source ni règle de sélection d’une correction unique. `We have been working` conserve une ambiguïté lexicale, et `Elle sont partie` est signalée comme incompatible sans choisir une correction.

Verdicts : `F1_LANGUAGE_ROUTING_PASS`, `F2_FRENCH_GRAMMAR_ANALYSIS_PASS`, `F3_ENGLISH_GRAMMAR_ANALYSIS_PASS`, `BRODY_NATIVE_FR_EN_GRAMMAR_GLOBAL_PARTIAL`. Les trois premiers sont bornés aux interfaces et cas testés ; le verdict global reste partiel en raison de la couverture limitée, des six échecs de régression préexistants et des fonctions de correction, syntaxe générale et phonétique non établies.

### Plan de suite ordonné — fondé sur les écarts observés

1. **Règles françaises restantes.** Premier écart concret : `test_substring_is_not_a_verb` et l’ambiguïté participe/adjectif de `la balance est équilibrée` sur la baseline. Interface : `app/semantic/lattice/french_grammar.py`. Preuve : le test échoue déjà à HEAD. Fermeture : distinguer par indices morphosyntaxiques un participe lexical d’un attribut adjectival, avec cas positif/négatif sans masquer ce FAIL.
2. **Règles anglaises restantes.** Le parseur couvre ici un sous-ensemble `be`, `do` négatif et `have been + participe présent`. Interface : `app/semantic/lattice/english_grammar.py`. Fermeture : tester questions, négations composées, temps passés et clauses imbriquées avec corpus EN seulement et statuts explicites pour les cas non couverts.
3. **Conjugaisons et exceptions.** Premier périmètre : paradigmes irréguliers et analyses de formes finies qui n’ont pas d’alternative corpus fiable. Interfaces : `lexical_corpus.py`, `french_grammar.py`, `english_grammar.py`, sans éditer le corpus épinglé. Fermeture : chaque cellule est soit attestée, soit explicitement inconnue, avec formes régulières et irrégulières appariées.
4. **Correction grammaticale native.** Aucun chemin de correction source n’est démontré. Définir une interface qui conserve l’original, propose zéro ou plusieurs corrections, et porte provenance/incertitude ; fermeture par tests où ambiguïté ne devient jamais choix automatique.
5. **Génération depuis une analyse réelle.** Le générateur validé reçoit encore des caractéristiques structurées. Raccorder uniquement après contrat entre l’analyse ci-dessus et `native_realization.py`. Fermeture : les traits analysés pilotent les sorties sans perte d’incertitude, avec aller-retour contrôlé sur entrées correctes et fautives.
6. **Phonétique et oral → écrit.** Aucun jeu de référence ni chemin de reconnaissance évalué dans ce lot. Définir les sources, notations et provenance avant implémentation ; fermeture par mesures séparées de couverture et d’exactitude phonétique.
7. **Tests de généralisation.** Étendre le jeu ciblé à des holdouts FR/EN couvrant personnes, nombres, temps, négation, auxiliaires et ambiguïtés. Garder l’encodage UTF-8 et les empreintes de texte ; rapporter séparément PASS, FAIL et HOLD.
8. **Intégration Brody/JarJar.** À différer jusqu’à validation des contrats d’analyse/correction/génération. Aucun changement de routage ou d’autorité n’est inclus ici ; fermeture ultérieure par tests d’interface dédiés sans promouvoir une analyse linguistique en décision.

## 11. F4 — Runtime Wiring FR/EN

### Parcours constaté et rupture

Le chemin linguistique consommé par `/api/brody/chat` est :

`BrodyChatRequest.message/language → run_cognition_shadow_with_memory → sens_state_entries → parse_utterance → semantic_frame dans SENS_FRAME → assemble_context / B7 → cognition_shadow_memory dans le reçu cognitif`

`BrodyChatRequest.language` existe et vaut `fr` par défaut. Le handler transmettait déjà la langue aux composants de réponse et au join cognitif, mais omettait ce champ à la frontière SENS. Deux appels concernés utilisaient donc implicitement le français : l’appel principal `run_cognition_shadow_with_memory(req.message, _e11_raw)` et le rappel conditionnel `_sens_entries(req.message)` avant B7. L’adaptateur cognitif appelait `sens_state_entries(text)`, qui appelait `parse_utterance(text)` avec son défaut français.

Le test RED de frontière a reproduit **10 FAIL** : huit cas FR/EN et le cas de langue non prise en charge échouaient sur le paramètre `language` absent de l’adaptateur ; le contrôle du handler échouait parce que ses deux appels ne transmettaient pas `req.language`. Aucun accès réseau ou service n’a été nécessaire à cette reproduction.

### Correctif ciblé

- `app/harness/state_explicit/sens_adapter.py` : ajoute le paramètre keyword-only `language="fr"` et le transmet à `parse_utterance`. Les appels historiques sans langue restent français.
- `app/integration/cognition_shadow_memory_v0.py` : ajoute le même paramètre optionnel et le transmet à `sens_state_entries`.
- `apps/obsidia_api/routes/brody.py` : transmet `req.language` à l’adaptateur cognitif réel et au second appel SENS utilisé avant B7.
- `tests/integration_cognition/test_brody_native_fr_en_runtime_wiring_v1.py` : vérifie le consommateur réel sur les huit phrases, les empreintes UTF-8, l’erreur explicite pour `de`, la normalisation `EN` ? `en`, et le passage `req.language` aux deux appels du handler.

Aucune détection automatique de langue ni aucun repli vers le français n’a été ajouté. Si une langue invalide atteint l’adaptateur, SENS conserve une entrée `SENS_FRAME_ERROR` de statut `ERROR` sans analyse française de substitution. Les entrées et analyses F1–F3 restent intactes ; aucun texte n’est corrigé automatiquement.

### Exécution et résultat

Le test F4 exécute `run_cognition_shadow_with_memory`, le vrai adaptateur appelé par le handler : il reçoit les huit entrées, invoque SENS avec la langue choisie, place l’analyse structurale dans `state_entries` puis exécute les consommateurs du contexte et B7. Les langues anglaises ne contiennent que des analyses lexicales `en`. Les accords fautifs restent `INCOMPATIBLE`; les exemples compatibles et la chaîne composée sont conservés. Les empreintes SHA-256 source sont vérifiées dans le test.

Le passage de langue dans le code du handler est vérifié par un test AST qui exige `language=req.language` sur les deux appels réels. **Le handler FastAPI complet, une requête ASGI et le réseau n’ont pas été exécutés dans cette passe.** La preuve est donc celle de l’interface de runtime réelle et de son câblage source, sans prétendre à un échange HTTP ou à un déploiement.

Résultats :

- Avant correctif, test F4 : **10 FAIL / 0 PASS**.
- Après correctif, `test_brody_native_fr_en_runtime_wiring_v1.py` : **11 PASS / 0 FAIL**.
- F1/F2/F3 et génération : **27 PASS / 0 FAIL**.
- Régression ciblée groupée (F4, F1–F3, SENS/B6/B7 et shadow mémoire) : **199 PASS / 1 FAIL**. L’unique FAIL est `test_m17_closed_shadow_and_sealed_sources_unchanged`, qui compare un ensemble de chemins déjà porteurs de WIP à la baseline M17 `c3b5befe…`. Plusieurs chemins couverts par cette assertion étaient déjà modifiés avant F4, notamment `app/harness/state_explicit` et `app/semantic`. Le FAIL est conservé comme dérive de baseline/WIP, pas comme preuve d’une régression fonctionnelle causée par F4. Aucun pin ni baseline n’a été modifié.
- Les six FAIL de la campagne élargie F1–F3 restent distincts et non corrigés ; ils avaient été reproduits sur le HEAD de référence.

Commandes de validation finale :

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
py -3 -B -m pytest -p no:cacheprovider -q --tb=short `
  tests/integration_cognition/test_brody_native_fr_en_runtime_wiring_v1.py

py -3 -B -m pytest -p no:cacheprovider -q --tb=no `
  tests/integration_cognition/test_brody_native_fr_en_runtime_wiring_v1.py `
  tests/test_native_fr_en_grammar_analysis_v1.py `
  tests/test_native_realization_fr_en_grammar.py `
  tests/test_b6_sens_adapter.py `
  tests/b7/test_b7_unresolved_detector.py `
  tests/integration_cognition/test_cognition_shadow_memory_v0.py
```

Verdicts : `F4_LANGUAGE_RUNTIME_WIRING_PASS` pour le passage explicite et la consommation par l’adaptateur cognitif Brody ; `BRODY_NATIVE_FR_EN_GRAMMAR_GLOBAL_PARTIAL`. La route FastAPI complète, l’ASGI, la langue hors `fr`/`en`, la correction automatique et la généralisation grammaticale restent non validées.

### Plan de suite après F4

1. **Généralisation grammaticale française.** Premier défaut observé : `la balance est équilibrée` est interprétée comme prédicat verbal dans `test_substring_is_not_a_verb` (échec déjà présent sur HEAD). Interface : `french_grammar.py`. Fermer par une distinction étayée participe/adjectif, avec tests positifs et négatifs ; préserver l’accord déjà ajouté.
2. **Généralisation grammaticale anglaise.** Le parseur couvre seulement les chaînes testées de `be`, `do` négatif et `have been + participe présent`. Interface : `english_grammar.py`. Ajouter progressivement questions, temps et constructions imbriquées, en signalant explicitement toute structure non analysée.
3. **Conjugaisons et exceptions FR/EN.** Départ : cellules de conjugaison absentes ou concurrentes du corpus, sans toucher aux corpus épinglés. Interfaces : `lexical_corpus.py`, `french_grammar.py`, `english_grammar.py`. Fermer en distinguant forme attestée, alternative et inconnue.
4. **Correction grammaticale native.** Aucun correcteur de texte source n’est établi. Définir une API de propositions qui conserve l’original, peut retourner plusieurs corrections et expose provenance/incertitude ; aucune correction automatique ambiguë.
5. **Compréhension → réalisation native.** Le réalisateur F1–F3 consomme des caractéristiques structurées. Définir puis tester le passage des caractéristiques réellement analysées à `native_realization.py`, sans convertir `INCOMPATIBLE` en correction choisie.
6. **Phonétique et oral → écrit.** Aucun corpus de référence ni chemin mesuré dans ce lot. Définir les ressources, la notation et la provenance avant tout raccordement phonétique.
7. **Validation de robustesse.** Construire un jeu holdout FR/EN versionné couvrant personnes, nombres, auxiliaires, aspects, négation, ambiguïtés et entrées mal formées ; rapporter séparément couverture et exactitude.
8. **Interfaces personnelles.** Après stabilisation des contrats d’analyse et de réalisation, tester les consommateurs Brody existants puis les interfaces personnelles. Garder langue, advisory et autorité distincts ; ne pas étendre les intégrations de cette passe.

## 12. F5 — Participe passé, adjectif et accords français

### Périmètre et état initial

Branche `codex/brody-p6-r1-resource-audit-20261106`, HEAD de départ `9962f2c06852cedbf5c3849b7684591963801b36` (`feat(grammar): wire FR/EN analysis into Brody runtime`). Les fichiers ciblés `app/semantic/lattice/french_grammar.py` et ce rapport étaient propres avant F5. Les WIP cognitifs, corpus et tests non liés ont été préservés. Le manifeste local `.Codex/context/PROTECTED_SCOPE.md` référencé par `AGENTS.md` n'existe pas dans ce checkout ; les chemins touchés ne correspondent pas aux protections listées par la skill locale `freeze-guardian`.

Les essais ont utilisé les vraies chaînes Python, composées avec les points de code Unicode et encodées en UTF-8. Les empreintes source observées sont :

| Phrase | SHA-256 UTF-8 |
|---|---|
| `Elle est partie.` | `4c5cc860f99183706ce406b5a3dce67b0951ec55b7adba0c4e80315df42d6209` |
| `Elles sont arrivées.` | `31c3fcacc2ebd4bfc648a6801c54a6301d08fadbcda5c8b65ebf56c9c32aada7` |
| `La porte est ouverte.` | `e9305ba6792066ea75f56f33246d4d73eaf1ffc9fcb5a5175467923533cbd7b9` |
| `Les portes sont ouvertes.` | `f96b93005e7d26362aa28c47cf839a71ca69ab3279a43e37eb84f29b1059e09e` |
| `Il a mangé.` | `46c35afaf14219f3985ac2bf01c97432b50d2eb1bb3bb4ebd84ef0275e7cd8de` |
| `Les lettres qu'elle a écrites.` | `c863c8ff9e17f360ef7d35e4d1ea41050f6f13e13a9315482294dd65ca024871` |
| `Elles se sont parlé.` | `53991255621bf96453eaf82561ead7e08ceb21707264543afa68ab6f2e1ad9b3` |
| `Elle est prête.` | `cae476980bab4c04d2f08fd936d5e7ae03871fc9e0ef00c7d69523a7d09220a5` |

Une première sonde transmise par le pipeline PowerShell avait remplacé les accents par `?`; ces résultats ont été écartés. La mesure ci-dessus a été refaite avec un script UTF-8 écrit hors du dépôt et `PYTHONDONTWRITEBYTECODE=1`, `python -B`.

### Règles observées et évolution bornée

Avant patch, le parseur reconnaissait déjà les chaînes auxiliaire-participe, les groupes copulatifs, les lectures adjectivales issues du corpus et l'alternative non sélectionnée `PARTICIPIAL_PREDICATION_OR_ATTRIBUTE`. Il comparait l'accord du sujet avec l'auxiliaire fini, pas le genre/nombre du participe. La préqualification `_build_drafts` pouvait aussi promouvoir `lettres`, immédiatement après le déterminant `Les`, en impératif homographe `lettrer`.

Le patch ajoute deux comportements dans le moteur existant :

1. Pour une chaîne non pronominale `être + participe passé`, produire une entrée structurelle `SUBJECT_PARTICIPLE` à partir des traits genre/nombre attestés du sujet et des lectures participiales du corpus. Tous les couples possibles doivent être compatibles pour `COMPATIBLE`; aucun couple correspondant donne `INCOMPATIBLE`; un mélange de candidats concordants et discordants reste `UNKNOWN`. Les couples et leurs références de tokens restent exposés, `verified_fact=false`, sans correction ni sélection d'analyse.
2. Lorsqu'aucun sujet verbal n'est établi et qu'un déterminant précède immédiatement un token ayant une lecture nominale attestée dans le corpus, ne pas construire de prédicat impératif depuis cette lecture homographe. Ce garde n'établit pas d'attachement de relative et ne crée pas de relation COD.

Aucune donnée du corpus n'a été modifiée. L'accord de l'auxiliaire fini reste distinct de l'accord du participe. Les participes après `avoir` ne sont pas comparés au sujet. Les clitiques pronominaux entre sujet et auxiliaire empêchent l'application de la règle sujet-participe tant que le contrat COD/COI n'est pas résolu.

### Résultats par phrase après correction

| Phrase | Analyse constatée | Limite / verdict du cas |
|---|---|---|
| `Elle est partie.` | `partir`, participe passé après `être`; auxiliaire sujet-verbe compatible; `SUBJECT_PARTICIPLE` féminin singulier compatible. La lecture adjectivale corpus de `partie` reste une alternative non sélectionnée. | Analyse morphosyntaxique ciblée PASS; pas de distinction de voix ajoutée. |
| `Elles sont arrivées.` | `arriver`, participe après `être`; accord auxiliaire 3pl compatible et accord participe féminin pluriel compatible. | Analyse morphosyntaxique ciblée PASS. |
| `La porte est ouverte.` | Sujet nominal féminin singulier; accord du participe compatible. Les lectures prédication participiale et attribut adjectival sont exposées sans sélection. | Ambiguïté préservée PASS; passive vs état résultant vs adjectif n'est pas résolu. |
| `Les portes sont ouvertes.` | Sujet féminin pluriel; accord du participe compatible; lecture adjectivale et lecture participiale demeurent disponibles. | Ambiguïté préservée PASS; voix passive non classifiée séparément. |
| `Il a mangé.` | Chaîne composée avec auxiliaire `avoir` et participe `manger`; aucune relation sujet-participe n'est produite. | Traitement conservateur PASS; accord avec éventuel COD antéposé hors de ce cas. |
| `Les lettres qu'elle a écrites.` | Le faux impératif `lettrer` est supprimé. Le parseur garde le participe `écrire`, mais ne relie pas `lettres` comme COD antéposé de la relative; aucune règle d'accord `avoir` n'est évaluée. | HOLD pour l'accord COD antéposé et l'attachement relatif. Le statut général STRUCTURALLY_ANALYZED ne constitue pas une preuve de cette relation manquante. |
| `Elles se sont parlé.` | Le participe et l'auxiliaire sont présents; aucun marqueur source de clitique pronominal COD/COI n'est projeté dans le contrat d'accord. Le garde évite donc de conclure à un accord avec le sujet. | HOLD pour la distinction pronominale COD/COI et l'accord correspondant. |
| `Elle est prête.` | Groupe `COPULAR_CONSTRUCTION` + `SUBJECT_ATTRIBUTE`, accord de la copule compatible, aucun événement verbal créé par la projection adjectivale. | Attribut reconnu PASS; le parseur conserve aussi son marqueur de contenu prédicatif non analysé et retourne PARTIAL. |

Le contrôle fautif supplémentaire `Elle est parti.` produit `SUBJECT_PARTICIPLE=INCOMPATIBLE` sans changer `frame.raw`. Les entrées ne sont jamais corrigées automatiquement. Pour `La porte est ouverte`, l'alternative participe/adjectif garde `selected=null`; la règle ne transforme aucune lecture en fait sémantique.

### Tests et régressions

Le nouveau fichier `tests/test_native_fr_participle_adjective_f5.py` a d'abord reproduit l'absence de relation d'accord : **2 FAIL / 5 PASS**. Un contrôle RED additionnel a reproduit l'impératif parasite `lettrer`. Après patch :

- F5 indépendant : **7 PASS / 0 FAIL**.
- Tests d'analyse FR/EN, réalisation, câblage runtime F4 et fermeture structurelle : **75 PASS / 0 FAIL**.
- Exécution combinée F5 + ces régressions + `test_substring_is_not_a_verb` : **82 PASS / 1 FAIL**. L'unique échec est `test_substring_is_not_a_verb`, déjà recensé parmi les six FAIL historiques F1–F3 et identifié dans le plan F4. Il échoue toujours sur `la balance est équilibrée`; ce test n'a pas été modifié et le défaut de lecture participiale legacy n'est pas masqué par l'alternative structurelle F5.
- M17 n'a pas été relancé ; son écart reste distinct. Les cinq autres FAIL historiques F1–F3 n'ont pas été relancés dans cette passe.
- `git diff --check` sur les fichiers F5 : PASS.

Commandes exécutées :

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
py -3 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_native_fr_participle_adjective_f5.py
py -3 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_native_fr_en_grammar_analysis_v1.py tests/test_native_realization_fr_en_grammar.py tests/integration_cognition/test_brody_native_fr_en_runtime_wiring_v1.py tests/test_language_structural_closure.py
```

Frontières inchangées : `KX108_ONLY`, lecture seule, `verified_fact=false`, aucune écriture mémoire, aucune action autorisée. Aucun changement anglais, corpus, SENS/B6/B7, route API, Studio, Graphiti ou Neo4j. Les essais n'ont lancé aucun service.

### Verdict F5

`F5_FRENCH_GRAMMAR_PARTIAL`. L'accord sujet-participe attesté pour quelques chaînes non pronominales `être + participe`, le maintien de l'ambiguïté adjectif/participe et le refus de l'impératif homographe sont vérifiés. La voix passive n'est pas séparée des autres lectures participiales; le COD antéposé de `avoir`, le rôle COD/COI des pronominaux, les alternatives morphologiques plus larges et la correction restent non traités. Le test historique `test_substring_is_not_a_verb` demeure FAIL.

### Prochain lot — F6 anglais

1. **Établir le sous-ensemble F6** dans `app/semantic/lattice/english_grammar.py` : relever les constructions `be`, `have`, `do`, négation, passif et chaînes composées déjà reconnues, sans modification de règles avant la mesure RED.
2. **Créer un test indépendant F6** pour les chaînes anglaises actif/passif et les participes/adjectifs homographes, en gardant les tokens `lang=en`, les alternatives et les SHA UTF-8 de la source.
3. **Diagnostiquer le premier écart mesuré**, notamment la distinction `be + past participle` (voix passive / adjectif d'état) sans sélection automatique; ne pas réutiliser les règles françaises ni modifier `french_grammar.py` dans F6.
4. **Corriger seulement si le contrat anglais existant suffit**, puis exécuter tests F6, F1–F4 et génération EN ciblée. Si les données ne permettent pas de trancher, exposer une alternative non sélectionnée et garder le cas HOLD.
5. **Clôture F6** : rapporter couverture sur corpus ciblé, ambiguïtés, provenance lexicale, inconnues et régressions; aucun claim de grammaire anglaise globale à partir de quelques exemples.
### Addendum de vérification finale F5

Après avoir resserré le garde nominal pour laisser passer les lectures `INF` et `PP`, les suites directement concernées ont été rejouées : F5, analyse FR/EN, réalisation, F4, fermeture structurelle, projection de l'ambiguïté P1, compléments nominaux et auxiliaires partagés donnent **157 PASS / 0 FAIL**. Le premier essai large avant ce resserrage avait signalé trois régressions de prise en charge des infinitifs après déterminants/prépositions; elles sont corrigées par la condition finale et les mêmes contrôles passent.

`test_substring_is_not_a_verb` a été rejoué séparément et reste **1 FAIL** (même assertion historique sur `la balance est équilibrée`). Ce résultat est indépendant des 157 PASS; il appartient aux six FAIL F1–F3 déjà consignés. M17 n'a pas été exécuté. Le statut F5 reste PARTIAL pour les limites listées ci-dessus.

## F6 — Analyse grammaticale anglaise native

### Périmètre et méthode

F6 reprend le parseur existant `app/semantic/lattice/english_grammar.py` et son routage explicite via `parse_utterance(..., language="en")`. F4 transmet la langue fournie; aucune détection implicite ni modification du parseur français n'a été ajoutée. HEAD de référence : `9962f2c06852cedbf5c3849b7684591963801b36`, branche `codex/brody-p6-r1-resource-audit-20261106`. Les WIP antérieurs ont été préservés.

Le diagnostic initial des 17 phrases a montré une couverture partielle : `be` et ses contractions, la négation `do/does`, et `have been + -ing` étaient déjà reconnus; les verbes lexicaux au présent, le perfect simple, l'inversion avec `did` et les modaux restaient incomplets. La suite F6 a reproduit les défauts avant correction : **20 FAIL / 13 PASS**.

### Règles ajoutées

- Analyse des formes anglaises attestées au présent, au passé et à la base, avec relation `SUBJECT_VERB` et diagnostic d'accord pour les sujets pronominaux couverts.
- Reconnaissance de `have/has + past participle` et contrôle de l'accord de l'auxiliaire fini.
- Questions à inversion avec `did`; contrôle séparé du complément à la base (`Did he go?` compatible, `Did he went?` incompatible).
- Modaux suivis de la base (`He can swim` compatible, `He can swims` incompatible).
- Lectures présent/passé de `You read it.` conservées sans sélection.
- Les chaînes auxiliaires, négations et contractions déjà prises en charge sont préservées. `He don't know` est qualifié relativement à `STANDARD_ENGLISH`; le diagnostic ne prétend pas que cette forme est impossible dans tous les dialectes.

Le texte source, les spans et la provenance lexicale disponible sont conservés. Aucune correction de texte ni autorisation d'action n'est produite.

### Corpus F6 après correction

| Phrase | Classe diagnostique F6 | Résultat / limite |
|---|---|---|
| `He knows.` | `SUPPORTED_CORRECT` | Présent, 3e personne singulier, accord compatible. |
| `He know.` | `SUPPORTED_MISMATCH` | Désaccord du présent standard signalé. |
| `She walks to school.` | `SUPPORTED_CORRECT` | Accord reconnu; complément directionnel partiellement analysé. |
| `She walk to school.` | `SUPPORTED_MISMATCH` | Désaccord signalé, sans réécriture. |
| `They are ready.` | `SUPPORTED_CORRECT` | Auxiliaire `be` et attribut reconnus. |
| `They is ready.` | `SUPPORTED_MISMATCH` | Désaccord sujet-auxiliaire signalé. |
| `He doesn't know.` | `SUPPORTED_CORRECT` | Négation contractée avec `does` reconnue. |
| `He don't know.` | `SUPPORTED_MISMATCH` | Incompatible avec le registre `STANDARD_ENGLISH` évalué; usages dialectaux non exclus. |
| `She has eaten.` | `SUPPORTED_CORRECT` | Perfect simple avec auxiliaire fini et participe reconnus. |
| `She have eaten.` | `SUPPORTED_MISMATCH` | Désaccord de l'auxiliaire fini signalé. |
| `We have been working.` | `SUPPORTED_CORRECT` | Chaîne auxiliaire reconnue; variantes lexicales de `working` préservées. |
| `Did he go?` | `SUPPORTED_CORRECT` | Inversion avec `did`, complément à la base. |
| `Did he went?` | `SUPPORTED_MISMATCH` | Auxiliaire compatible; complément après `did` incompatible. |
| `He can swim.` | `SUPPORTED_CORRECT` | Modal suivi de la base verbale. |
| `He can swims.` | `SUPPORTED_MISMATCH` | Forme fléchie après modal signalée. |
| `She isn't ready.` | `SUPPORTED_CORRECT` | Contraction négative de `be` conservée. |
| `You read it.` | `AMBIGUOUS` | Lectures présent et passé sans sélection. |

Ces catégories sont un classificateur de test, pas un nouveau statut public. La sonde `The letter was written.` reste `UNSUPPORTED` : sujet nominal et relation passive hors couverture.

### Vérifications et non-régressions

- F6 ciblé : **34 PASS / 0 FAIL**.
- Suite combinée F6, analyse FR/EN, réalisation, câblage F4, F5 français et fermeture structurelle : **116 PASS / 0 FAIL**.
- `git diff --check` ciblé : **PASS**.
- F5 et tests ciblés F4/F1–F3 de la suite combinée restent verts; aucun fichier de règles ou test F5 n'a été modifié.
- M17 et les six FAIL historiques F1–F3 ne sont pas réévalués et ne sont pas déclarés résolus.

La suite F6 a émis un avertissement pytest de cache déjà existant; les tests ont tous été exécutés. Aucun service, fournisseur, mémoire ou corpus n'a été écrit.

### Verdict F6

`F6_ENGLISH_GRAMMAR_PARTIAL`. Le corpus ciblé, les désaccords et l'ambiguïté de `read` sont testés. Les passifs avec sujet nominal, l'analyse complète des compléments et la généralisation des paradigmes irréguliers et des dialectes restent hors couverture. Ce verdict ne certifie pas toute la grammaire anglaise.

### Plan F7 — conjugaisons et couverture morphologique FR/EN

1. Étendre les formes régulières et irrégulières anglaises à partir des ressources attestées, en gardant distinctes les lectures homographes.
2. Mesurer séparément les paradigmes FR/EN : auxiliaires, irrégularités, contractions et accords; garder les lacunes `UNSUPPORTED` plutôt que fabriquer une analyse.
3. Ajouter des cas de généralisation par personne, nombre, temps, négation et interrogation, avec provenance et spans vérifiés.
4. Traiter ensuite passifs/sujets nominaux si les contrats et ressources suffisent, puis valider la génération depuis une analyse réellement produite.
5. Garder correction grammaticale et phonétique/oral-écrit comme lots distincts après la mesure morphologique F7.

## F7 — Morphologie et conjugaison natives FR/EN

### Ressource et méthode

Mesure sur `data/linguistic_corpus/lexicon.db` (555 843 584 octets), dont le SHA-256 observé est `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`. L'identité retournée par `periphery.language.lexical_corpus.corpus_identity()` est `READY` et correspond au pin local. Les lectures d'inventaire utilisent SQLite `mode=ro&immutable=1`; le chargeur applicatif F7 ouvre désormais lui aussi une URI immuable en lecture seule et active `PRAGMA query_only=ON`. Le mode de journal observé est `delete`; aucun fichier `lexicon.db-*` n'a été trouvé après les tests. Aucun corpus n'a été modifié.

Les comptages ci-dessous sont des nombres de lignes, de formes de surface distinctes et de lemmes distincts dans le corpus, pas une estimation de la langue :

| Inventaire | Français | Anglais |
|---|---:|---:|
| Toutes catégories : lignes / formes / lemmes | 1 237 736 / 814 375 / 148 096 | 655 103 / 581 645 / 399 826 |
| Verbes : lignes / formes / lemmes | 925 186 / 578 681 / 20 721 | 128 067 / 103 756 / 31 918 |

### Couverture des paradigmes ciblés

La couverture signifie ici qu'au moins une cellule du groupe demandé existe pour le lemme dans `get_verb_paradigm`; elle ne garantit pas que toutes les personnes sont présentes.

| Groupe de paradigmes français | Lemmata couverts / testés | Observation |
|---|---:|---|
| Indicatif présent | 14/14 | Tous les lemmes de l'échantillon ciblé |
| Indicatif imparfait | 14/14 | Tous les lemmes de l'échantillon ciblé |
| Indicatif futur | 14/14 | Tous les lemmes de l'échantillon ciblé |
| Conditionnel présent | 14/14 | Tous les lemmes de l'échantillon ciblé |
| Subjonctif présent | 14/14 | Tous les lemmes de l'échantillon ciblé |
| Impératif présent | 13/14 | Cellule absente pour `pouvoir` |
| Participe présent / passé | 14/14 chacun | Les formes de `venir` sont attestées |
| Passé composé | non stocké comme cellule simple | Le parseur compose auxiliaire fini + participe; `Nous avons parlé.` est couvert par les tests existants, tandis que les paradigmes composés ne sont pas comptés comme cellules du lexique. |

Échantillon français : `parler, finir, vendre, marcher, choisir, être, avoir, aller, faire, venir, prendre, pouvoir, vouloir, devoir`.

| Groupe de paradigmes anglais | Lemmata couverts / testés | Lacunes mesurées |
|---|---:|---|
| Indicatif présent | 12/15 | `play`, `talk`, `run` sans groupe présent exploitable dans l'API de paradigme |
| Indicatif passé | 13/15 | `play` et `talk` n'ont que l'infinitif; ces formes ne sont pas généralisées par suffixe dans cette passe |
| Participe présent | 12/15 | Données absentes pour `play`, `talk`, `run` |
| Participe passé | 12/15 | Données absentes pour `play`, `talk`, `run`; `run` a une forme de passé `ran`, mais aucune cellule participe passé |

Échantillon anglais : `walk, play, work, talk, open, be, have, do, go, come, eat, write, know, read, run`. Les lignes attestent notamment `go/went/gone`, `write/wrote/written` et `eat/ate/eaten`. `be` expose ses formes irrégulières via les données existantes; la cellule demandée `be`, indicatif passé, deuxième personne singulier n'est pas fournie par le paradigme, et le réalisme retourne `None` plutôt que de la régulariser.

### Analyses et corrections F7

| Cas mesuré | Avant | Après | Limite conservée |
|---|---|---|---|
| Réalisation du participe passé anglais de `run` | Le fallback indicatif `-ed` produisait `runed` malgré l'absence de cellule participe passée. | Retour `None`; aucune conjugaison irrégulière n'est inventée. | La cellule `run/gone` n'est pas dans ce corpus; le système ne la complète pas par intuition. |
| Lecture applicative de SQLite | `_get_connection()` ouvrait la base sans URI read-only. | URI `mode=ro&immutable=1`, `uri=True`, `query_only=ON`; testé sur le vrai chargeur. | Le test de lecture ne prouve pas la disponibilité de la ressource en dehors de ce checkout. |
| `She is walking.` / `They were working.` | Le parseur privilégiait une analyse copulative/adjectivale et perdait la chaîne progressive. | Chaîne `PROGRESSIVE` avec temps présent/passé et candidats de lemme du corpus; alternative adjectivale conservée avec `selected=None`. | `frame.units` reste vide; aucune lecture sémantique ou adjectivale n'est choisie. |
| `Ils viendront.` | La forme corpus `venir/FUT/P3P` était reconnue lexicalement mais ne produisait ni unité finie ni accord sujet-verbe. | Unité finie `venir`, futur, accord sujet `3/pl` compatible via traits attestés. | Résultat structurel descriptif seulement : `verified_fact=false`, exécution non autorisée. |
| Homographes | Les formes disposaient de lectures multiples dans le corpus, avec risque de sélection prématurée par le chemin d'analyse. | `suis` conserve `être/suivre`; `parle` conserve indicatif/subjonctif/impératif; anglais `read` conserve base/passé/participe. | La conservation d'alternatives ne certifie pas leur résolution en contexte. |

La couverture de `venir` a été reliée au sujet écrit sans altérer la gestion préexistante de `venir de + infinitif` ni de `venir + infinitif`. L'analyse de `walk / walked`, des cellules régulières absentes de `play` et `talk`, des personnes, temps, modes et exceptions reste limitée aux formes et relations effectivement attestées. Les chaînes progressives `be + -ing` acceptent explicitement une ambiguïté progressive/adjectivale, sans marquer le token comme participe sélectionné. Le perfect progressive F6 n'a pas été modifié.

### Évaluation et tests

Le fichier indépendant `tests/test_native_fr_en_morphology_f7.py` contient 33 tests. Il vérifie l'identité du corpus, les comptages reproductibles de groupes de paradigmes, l'ouverture applicative read-only, des réalisations attestées, les absences de cellules, les homographes, `Ils viendront`, les chaînes progressives et quelques phrases holdout distinctes des tests de réalisation. Cette petite sonde n'est pas un corpus annoté exhaustif; aucune précision ni aucun rappel n'est calculé.

Résultats avant/après établis pendant le build :

- Avant correction : le test dédié a reproduit l'ouverture applicative non strictement read-only (`query_only=0`) et `runed`; les deux cas progressifs et `Ils viendront` ont aussi reproduit les ruptures décrites ci-dessus.
- Après correction : F7 dédié **33 PASS / 0 FAIL**.
- Non-régressions ciblées F7, F6, F5, analyse et réalisation FR/EN, F4 runtime wiring, fermeture structurelle, qualification corpus et impératif : **207 PASS / 0 FAIL**.
- `git diff --check` ciblé : PASS.
- Les tests M17 et les six FAIL historiques F1–F3 n'ont pas été relancés; ils ne sont pas déclarés résolus par F7.

Aucun changement des corpus, de KX108, des routes API, de la mémoire ou des effets d'action n'a été réalisé dans ce lot. Les changements de parser restent linguistiques et descriptifs; aucune correction automatique n'est introduite.

### Verdict F7

`F7_FR_EN_MORPHOLOGY_PARTIAL`. Les cellules et réalisations attestées de l'échantillon sont conservées, les lacunes ne sont pas régularisées artificiellement, la chaîne progressive anglaise demeure ambiguë quand sa lecture adjectivale est disponible, et `venir` futur est relié au sujet dans le parseur français. La couverture n'est pas exhaustive : paradigmes anglais incomplets (`play`, `talk`, `run`), cellules de personnes absentes, impératif français de `pouvoir`, constructions françaises composées non représentées comme cellules simples, passifs et résolution générale des ambiguïtés restent ouverts.

### Plan F8 — généralisation contrôlée des paradigmes

1. Exposer une mesure reproductible de complétude par personne/temps/mode pour les paradigmes français et anglais; ne pas agréger les langues.
2. Traiter les lacunes de formes régulières anglaises `play` et `talk` uniquement à partir d'une classe morphologique déjà contractuelle et d'une provenance vérifiable; sinon maintenir `UNSUPPORTED`.
3. Maintenir l'absence du participe passé anglais de `run` comme donnée manquante tant qu'aucune ressource admissible ne l'atteste; vérifier séparément les tables d'exceptions existantes sans modifier le corpus.
4. Compléter les cellules de paradigmes manquantes et l'impératif `pouvoir` seulement si les données locales autorisées les fournissent; ajouter des contrôles négatifs de non-invention.
5. Étendre le jeu holdout annoté par traits, spans et alternatives, incluant homographes, auxiliaires, négation et accords; séparer données de développement et d'évaluation.
6. Après cette base morphologique, traiter la correction grammaticale et la génération depuis une analyse réelle comme des lots distincts; phonétique/oral-écrit reste ultérieur.

## F7b — Complétude morphologique et conservation des preuves

### Périmètre et classification

HEAD et branche restent `9962f2c06852cedbf5c3849b7684591963801b36` / `codex/brody-p6-r1-resource-audit-20261106`. Les modifications F5/F6/F7 préexistantes ont été préservées. Les protections `.Codex/context/PROTECTED_SCOPE.md`, `MODULE_MAP.md`, `CURRENT_FOCUS.md` et `SCRATCH.md` référencées par `AGENTS.md` sont absentes de ce checkout; les changements F7b sont limités à un test ciblé et à cet addendum du rapport. Aucun manifeste ni fichier de corpus n'a été modifié.

La classification de cette mesure est locale au banc de test et ne change pas le contrat d'analyse partagé : `ATTESTED` signifie qu'une ligne source renseigne la cellule exacte; `RULE_VALIDATED` signifie qu'une règle déjà présente produit la forme et réussit plusieurs contrôles de classe; `UNATTESTED` signifie que le lemme/cellule n'a pas de preuve suffisante; `NOT_APPLICABLE` signifie que la cellule n'entre pas dans le paradigme standard considéré. Les formes concurrentes restent exposées par les API lexicales; une forme n'est pas réaffectée à un lemme ou à des traits uniquement par ressemblance.

### Français — cellules bornées

Pour les 14 lemmes F7 (`parler, finir, vendre, marcher, choisir, être, avoir, aller, faire, venir, prendre, pouvoir, vouloir, devoir`), les groupes finis sont mesurés sur les six cellules personne × nombre par lemme. Les participes sont mesurés séparément par présence d'au moins une cellule par lemme; ce décompte ne certifie pas toutes les variantes de genre/nombre.

| Paradigme ciblé | Cellules applicables évaluées | ATTESTED | RULE_VALIDATED | UNATTESTED | NOT_APPLICABLE |
|---|---:|---:|---:|---:|---:|
| Indicatif présent | 84 | 84 | 0 | 0 | 0 |
| Indicatif imparfait | 84 | 84 | 0 | 0 | 0 |
| Indicatif futur | 84 | 84 | 0 | 0 | 0 |
| Conditionnel présent | 84 | 84 | 0 | 0 | 0 |
| Subjonctif présent | 84 | 83 | 0 | 1 | 0 |
| Impératif présent (2sg, 1pl, 2pl) | 39 | 39 | 0 | 0 | 0 |
| Impératif de `pouvoir` (2sg, 1pl, 2pl) | 0 applicables | 0 | 0 | 0 | 3 |
| Participe présent (présence par lemme) | 14 | 14 | 0 | 0 | 0 |
| Participe passé (présence par lemme) | 14 | 14 | 0 | 0 | 0 |
| **Total applicable** | **487** | **486** | **0** | **1** | **3** |

Trois cellules d'impératif de `pouvoir` (2sg, 1pl, 2pl) sont explicitement `NOT_APPLICABLE` et exclues du dénominateur applicable; elles ne sont pas comptées comme lacunes de corpus. La cellule française non établie est le subjonctif présent 2sg de `pouvoir` : la forme source `puisses` existe, mais ses lignes sont étiquetées 3sg. La mesure ne réattribue pas cette preuve; le résultat est `UNATTESTED`, et non une affirmation que la forme de surface n'existe pas.

Les formes demandées `viens/venons/viendra/viendront`, `vais/allons/irai`, `fais/fait/ferons`, `prends/prenons/pris`, et les formes sélectionnées de `pouvoir`, `être` et `avoir` sont présentes avec provenance dans les cellules exactes testées. Parmi 27 surfaces françaises du jeu borné, **16** portent plusieurs analyses verbales distinctes. Exemples : `viens` (personne/impératif), `fait` (présent/participe), `suis` (être/suivre), `pris` (plusieurs lemmes et traits). Ces alternatives sont conservées, pas résolues par la mesure.

### Anglais — cellules bornées

Pour les 15 lemmes F7 (`walk, play, work, talk, open, be, have, do, go, come, eat, write, know, read, run`), l'évaluation considère une cellule indicative présent 3sg et une cellule par lemme pour le passé simple et les deux participes. Les cellules personless du passé et des participes suivent la représentation disponible dans le corpus; ce n'est pas un décompte de toutes les chaînes auxiliaires ni de toutes les personnes.

| Paradigme ciblé | Cellules applicables évaluées | ATTESTED | RULE_VALIDATED | UNATTESTED | NOT_APPLICABLE |
|---|---:|---:|---:|---:|---:|
| Indicatif présent (3sg) | 15 | 12 | 0 | 3 | 0 |
| Indicatif passé simple | 15 | 13 | 2 | 0 | 0 |
| Participe présent | 15 | 12 | 0 | 3 | 0 |
| Participe passé | 15 | 12 | 0 | 3 | 0 |
| **Total applicable** | **60** | **49** | **2** | **9** | **0** |

Les deux cellules `RULE_VALIDATED` sont le passé simple régulier de `play` et `talk`, produit par la règle existante de passé en `-ed` sur des lemmes lexicaux connus; le contrôle comparatif `walk → walked` est directement attesté et évite de compter cette règle seule comme preuve de corpus. Cette règle ne couvre ni l'indicatif présent 3sg, ni les participes dans l'API actuelle.

Les lacunes exactes par groupe sont : présent 3sg (`play, talk, run`), passé simple (`play, talk` avant application de la règle), participe présent (`play, talk, be`), participe passé (`play, talk, run`). Les lignes UniMorph `played/talked/playing/talking` sont rattachées aux lemmes `playe/talke`; elles ne prouvent donc pas les cellules de `play/talk` par identité de lemme. Les lignes `run` participe passé sont rattachées à `rin`, tandis que `run` dispose de l'infinitif, de `ran` via WordNet et de `running` via WordNet. `runed` reste refusé. Parmi 25 surfaces anglaises du jeu borné, **8** ont plusieurs analyses verbales : par exemple `read` (base/passé/participe), `ran` (candidats `run/rin` de sources distinctes), `walked` (passé/participe) et `gone` (passé/participe). La provenance et les alternatives sont gardées; aucun candidat n'est arbitrairement supprimé.

### Rectifications du bilan F7 précédent

La mesure précédente comptait des lemmes disposant d'un groupe, pas la complétude de leurs cellules. Les taux F7 de groupes sont confirmés, mais l'identification de certaines lacunes est rectifiée ici : le participe présent anglais de `run` est attesté (forme `running`, `wordnet_exc`); les trois lemmes sans groupe de participe présent sont `play`, `talk` et `be`. Pour le français, l'ancien `13/14` du groupe impératif ne représente pas une cellule manquante : `pouvoir` est défectif à l'impératif standard, donc les cellules applicables sont **39/39**, plus trois `NOT_APPLICABLE`. Enfin, le groupe de subjonctif présent français contient une cellule `pouvoir` 2sg non établie par les traits source actuels (`puisses` est mal étiqueté 3sg); elle est laissée sans correction automatique.

### Tests, corrections et limites

Nouveau test ciblé : `tests/test_native_fr_en_morphological_completeness_f7b.py` (**9 tests**). Il verrouille les comptes de cellules et de surfaces ambiguës, les provenances, l'exclusion de l'impératif de `pouvoir`, le cas `puisses`, les lemmes source `playe/talke`, le double candidat `ran → run/rin`, et le refus de `runed`. Le correctif de production F7b est **nul** : l'inspection n'a pas établi une règle sûre pour réattribuer les lignes `playe/talke/rin` ou la cellule `puisses`; aucune approximation ni table locale de remplacement n'a été ajoutée. Le défaut de mesure F7 — confondre présence d'un groupe avec couverture des cellules et inclure `pouvoir` dans le dénominateur d'impératif — est corrigé dans l'évaluation et expliqué ci-dessus.

- F7b dédié + F7 : **42 PASS / 0 FAIL**.
- Régressions ciblées F7b/F7/F6/F5/F4, analyse et réalisation FR/EN, fermeture structurelle, corpus et impératifs : **216 PASS / 0 FAIL**.
- Les ressources restent au SHA-256 `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` (555 843 584 octets); l'inspection finale n'a trouvé aucun sidecar `lexicon.db-*`.
- `git diff --check` ciblé : PASS.
- M17 et les six échecs historiques F1–F3 n'ont pas été relancés et restent distincts.

Frontières inchangées : texte source et provenance conservés; alternatives et incertitudes non sélectionnées; aucune correction automatique, écriture mémoire, action, modification KX108 ou changement de corpus. Aucun service n'a été démarré.

### Verdict F7b

`F7B_MORPHOLOGICAL_COMPLETENESS_PARTIAL`. Les cellules bornées et leurs sources sont désormais mesurées avec des dénominateurs applicables exacts. Une cellule française reste insuffisamment étiquetée; neuf cellules anglaises restent sans preuve suffisante dans les paradigmes mesurés. Les deux formes anglaises passées produites par la règle standard sont séparées des attestations directes. Cela ne certifie ni l'ensemble des formes FR/EN ni une précision linguistique globale.

### Suite

Le prochain lot est **F8 — correction grammaticale native avec conservation de l'original et des alternatives**. Il devra proposer des corrections sans remplacer le texte source, garder plusieurs sorties lorsque l'analyse est ambiguë, exposer provenance/incertitude et refuser toute correction automatique non demandée. F9 reste réservé à la phonétique et au passage oral/écrit.


## F8 - Correction grammaticale native consultative FR/EN

### Contrat et integration

Ajout de `app/semantic/lattice/native_grammar_correction.py` et de `tests/test_native_grammar_correction_f8.py`. Le module `build_grammar_correction_advisory(original_text, language=...)` appelle le parseur reel `parse_utterance` avec une langue explicite, consomme uniquement ses relations `INCOMPATIBLE`, et produit le recu `BRODY_NATIVE_GRAMMAR_CORRECTION_ADVISORY_V0`. Il ne modifie ni le texte original, ni le parseur, ni les routes.

Les offsets sont des indices Python en points de code Unicode, demi-ouverts `[debut, fin)`. Chaque proposition est rejetee si sa plage est invalide ou si le fragment extrait ne peut pas etre etabli dans la source exacte. Le SHA-256 porte sur `original_text.encode("utf-8")`; il est compare au digest source fourni par l'analyse. Le recu conserve l'analyse, les desaccords, alternatives, incertitudes, regles, references lexicales et identite du corpus, et fixe `applied=false`, `decision_authority=KX108_ONLY`, `memory_write=false`, `emits_action=false`.

Les propositions francaises reutilisent exclusivement les relations existantes `SUBJECT_PARTICIPLE` (`existing_etre_participle_corpus_agreement`) et `SUBJECT_VERB` (`written_subject_or_determiner_and_corpus_alternatives`), les formes cibles de `realize_inflection`, puis une verification par `lookup_surface_form`. Les propositions anglaises reutilisent les relations `SUBJECT_AUXILIARY` et `AUXILIARY_COMPLEMENT`, les paradigmes fermes et les contractions deja definis dans `english_grammar.py`, ainsi que les lignes de corpus attestant les bases verbales. Aucun registre dialectal n'est declare impossible : les desaccords auxiliaires restent qualifies dans la portee `STANDARD_ENGLISH` du parseur.

### RED, resultats et refus

Avant l'implementation, la suite F8 etait RED a la collecte : le module consultatif n'existait pas (`ModuleNotFoundError`). Apres ajout et corrections ciblees de la frontiere de generation, la suite F8 dediee passe **25/25**.

| Entree | Analyse consommee | Proposition | Resultat |
|---|---|---|---|
| `Elle est parti.` | `SUBJECT_PARTICIPLE=INCOMPATIBLE`, feminin singulier attendu, `partir` atteste | `parti` -> `partie` | PASS |
| `Elles sont arrive.` | `SUBJECT_PARTICIPLE=INCOMPATIBLE`, feminin pluriel attendu, `arriver` atteste | `arrive` -> `arrivees` | PASS |
| `Les portes sont ouvert.` | `SUBJECT_PARTICIPLE=INCOMPATIBLE`, feminin pluriel attendu, `ouvrir` atteste | `ouvert` -> `ouvertes` | PASS |
| `Nous mange.` | `SUBJECT_VERB=INCOMPATIBLE`, 1re personne pluriel attendue, `manger` atteste | `mange` -> `mangeons` | PASS |
| `She don't know.` | `SUBJECT_AUXILIARY=INCOMPATIBLE`, contrat standard anglais, negation conservee | `don't` -> `doesn't` | PASS |
| `They is ready.` | `SUBJECT_AUXILIARY=INCOMPATIBLE`, paradigme ferme `be` | `is` -> `are` | PASS |
| `Did he went?` | `AUXILIARY_COMPLEMENT=INCOMPATIBLE`, base requise apres `did`, `go` atteste | `went` -> `go` | PASS |
| `He can swims.` | `AUXILIARY_COMPLEMENT=INCOMPATIBLE`, base requise apres modal, `swim` atteste | `swims` -> `swim` | PASS |
| `She have eaten.` | `SUBJECT_AUXILIARY=INCOMPATIBLE`, paradigme ferme `have` | `have` -> `has` | PASS |

Les controles sans desaccord n'emettent pas de correction : `Elle est partie.`, `Les portes sont ouvertes.`, `La porte est ouverte.`, `She doesn't know.`, `They are ready.`, `Did he go?` et `He can swim.`. Le parseur ne demontre pas l'accord COD antepose dans `Les lettres qu'elle a ecrites.` ni la relation COD/COI dans `Elles se sont parle.` ; aucune correction n'est proposee. `You read it.` reste `UNRESOLVED` avec son alternative de temps non selectionnee. Une langue non supportee est refusee sans analyse ni proposition.

Les tests de frontiere separes verifient le refus d'une plage hors source et d'une forme de base non attestee, ainsi que la conservation de deux propositions distinctes lorsqu'un jeu d'analyses fournit deux lemmes attestes. Ce dernier cas est un test synthetique du comportement multi-alternatives, pas une nouvelle preuve que le parseur reel produit cette ambiguite pour la phrase testee. Aucune proposition n'est appliquee automatiquement.

### Verification et limites

- Regression F8 + F4-F7b ciblee : **241 PASS / 0 FAIL** (dont les 25 tests F8).
- Corpus consulte : `lexicon.db`, SHA-256 `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`, identique au pin deja documente. Aucun corpus ni manifeste n'a ete modifie.
- `git diff --check` : PASS. Aucun serveur, service externe, ecriture memoire ou action n'a ete lance.
- Les suites historiques F1-F3 et le controle M17 n'ont pas ete relances; leurs echecs anterieurs restent distincts.

F8 ne realise pas une correction de phrase et ne fournit pas encore de preuve pour l'accord du COD antepose, les verbes pronominaux, les registres dialectaux anglais ou les cas ou les analyses ne produisent pas une relation d'incompatibilite. Dans ces situations, le recu garde les incertitudes et ne propose rien. Les regles consultees restent consultatives; aucune autorite ne leur est attribuee.

### Verdict F8

`F8_NATIVE_GRAMMAR_CORRECTION_PASS` - le contrat consultatif et les constructions enumerees ici sont executes et testes. Ce verdict ne certifie que ces regles et ces cas bornes; il ne signifie pas que la correction grammaticale FR/EN generale est couverte.

### Suite

**F9 - phonetique native FR/EN et passage oral -> ecrit.** La realisation de phrases, l'integration audio et la correction grammaticale en temps reel restent des contrats separes jusqu'a demonstration de leurs interfaces.


## F9 - Phonetique native FR/EN et recherche de candidats

### Sources et provenance

Le producteur reutilise est `app/semantic/lattice/freedict_phonetics.py` (P6-E/P6-F), sans copie du moteur. Le module est present dans Brody et Monde avec le meme SHA-256 de fichier `cb65d2c1e032fe6dcd7a311734caa758e234a4e8d9eb1a5e239e3b9022b485f5`. Le worktree Monde est au HEAD `4f1a02be835caf9f58f7940ec188ce154c05a939`; il contient des WIP (route Brody modifiee, composants et preuves non suivis). Les tests P6-E/F ne sont pas presents dans ce worktree Monde; aucun fichier Monde n'a ete modifie.

La ressource reelle est `docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei`, edition FreeDict `fra-eng` 0.4.1, date TEI 2018-08-11, licence GPL v2+, 2 691 924 octets, SHA-256 `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`. L'extraction reelle a donne `SOURCE_SHA256_VERIFIED`, 8 505 entrees, 8 293 enregistrements de prononciation, 8 205 lemmes avec prononciation, 212 entrees sans prononciation. Le manifeste, l'extracteur et le decodeur P6-F ont ete utilises; aucun telechargement n'a eu lieu.

La ressource est directionnelle `fra-eng`; les enregistrements extraits sont francais. Aucun enregistrement anglais utilisable pour `right`, `write` ou `read` n'a ete trouve. Le TEI ne declare pas la notation des 8 293 enregistrements et documente une origine historique MBRODICT. Le HOWTO FreeDict indique l'IPA au niveau du projet, mais la conformite de cette edition n'est pas verifiee independamment. Le decodeur donne donc des candidats IPA conditionnels, avec l'incertitude source visible; il ne certifie ni la prononciation de l'enregistrement ni une realisation acoustique.

`lexicon.db` est une ressource morphologique distincte et n'est pas consultee par F9. Son SHA-256 observe reste `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`; elle n'a pas ete modifiee. Aucune base SQLite n'est ouverte par le nouvel adaptateur.

### Interfaces F9 executees

Ajout de `app/semantic/lattice/native_phonetics_f9.py`, adaptateur pur au-dessus de l'extraction et du decodage P6. `text_to_phonemes(extraction, original_text, language)` exige une langue explicite, conserve le texte et son SHA UTF-8, et retourne les enregistrements exacts avec transcriptions brutes, decodages candidats, alternatives et provenance. Il ne fait aucune inference grapheme/phoneme. La langue anglaise renvoie `PHONETIC_SOURCE_UNAVAILABLE`; une forme francaise sans correspondance exacte renvoie `PHONETIC_UNRESOLVED`.

`phonemes_to_candidates(extraction, phonetic_candidate, language)` ne prend pas une chaine IPA arbitraire : il exige un candidat decode provenant de `text_to_phonemes`, revalide son identifiant de variante et son decodage contre le TEI epingle, puis cherche les sequences de symboles exactes. Il conserve chaque entree et variante, y compris les doublons, et ne choisit aucune graphie. Les symboles ne sont pas normalises. Les resultats restent `CONDITIONAL_EXACT_SEQUENCE_MATCHES` en raison du statut de notation historique.

### Exemples observes

| Forme | Chaine TEI brute | Candidat decode P6-F | Provenance / statut |
|---|---|---|---|
| `ver` | `vɛʀ` | `v - ? - ?` | entry 008114, notation non declaree, conformite historique non verifiee |
| `verre` | `vɛʀ` | meme sequence candidate | entry 008122, provenance distincte |
| `vers` | `vɛʀ` | meme sequence candidate | entries 008125 et 008126, conservees separement |
| `vert` | `vɛʀ` | meme sequence candidate | entry 008131, provenance distincte |

La recherche inverse source-bound trouve ces quatre lemmes et les cinq enregistrements (deux variantes d'entree `vers`) sans selection. `right`, `write` et `read` retournent indisponible pour `en`; la prononciation de `read` au present/passe n'est pas inferee du contexte grammatical F6.

Un autre cas reel de variation est conserve pour `s'occuper` : les deux enregistrements `sokype` et `sɔkype` gardent leurs references de variante distinctes; ils restent tous deux conditionnels quant a la notation historique.

### Tests et limites

Nouveau test F9 : `tests/test_native_phonetics_f9.py`, **7 PASS** sur l'extracteur et le decodeur reels avec la source locale epinglee; les seuls objets alteres servent a verifier les refus de provenance/decode et ne sont pas presentes comme donnees historiques. Tests P6-E, P6-F, F8 et regressions ciblees F4-F7b : **276 PASS / 0 FAIL**. Aucun service actif, appel reseau, corpus externe ou entree acoustique n'a ete utilise. `AUDIO_TO_TEXT_NOT_TESTED`.

Les WIP F5-F8 et les changements anterieurs restent presents dans le statut Git; seules les additions F9 ci-dessous ont ete faites pour cette passe. Aucun sidecar SQLite n'a ete cree. Le TEI et `lexicon.db` sont restes en lecture seule; le SHA observe apres les tests correspond aux pins documentes.

### Verdicts F9

- `F9_TEXT_TO_PHONEMES_PARTIAL` ? la ressource et le chemin reel sont verifies pour des formes francaises exactes; les candidats de symboles sont conditionnels et l'anglais n'est pas couvert.
- `F9_PHONEMES_TO_CANDIDATES_PARTIAL` ? recherche exacte operationnelle a partir d'un candidat P6-F source-bound; la recherche generale depuis toute sequence fournie par un utilisateur n'est pas implementee, et la notation historique reste non validee independamment.
- `F9_AUDIO_TO_TEXT_NOT_TESTED`.
- `F9_NATIVE_PHONETICS_PARTIAL`.

### Prochain lot borne

Etablir d'abord une preuve de convention pour l'edition FreeDict 0.4.1 ou une source francaise dont la notation est attestee au niveau de l'enregistrement. En parallele, identifier une ressource anglaise phonetique epinglee avec provenance et convention verifiables. Ensuite seulement, etendre la requete inverse aux sequences IPA explicitement fournies, avec validation de notation et sans choix automatique. La reconnaissance audio restera un chantier ASR distinct.


## F9b - Qualification de notation FR et recherche source EN

### F9b-A - niveaux de preuve de la ressource francaise

Le TEI epingle `docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei` a ete relu et extrait avec le vrai producteur P6-E. Identite revalidee : FreeDict `fra-eng` 0.4.1, date 2018-08-11, GPL v2+, 2 691 924 octets, SHA-256 `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`. L'en-tete indique une base initiale derivee d'Ergane. L'edition compte 8 505 entrees et 8 293 prononciations; **0/8 293** balises `<pron>` declarent un attribut de notation. La direction du manifeste est `fra-eng`; les entrees sont exposees comme francaises selon cette provenance, sans annotation `xml:lang` independante par entree.

Le HOWTO du projet FreeDict documente l'IPA pour `<pron>`, mais cela n'atteste pas independamment la conformite de cette edition historique. Les trois niveaux F9b restent donc distincts :

| Niveau | Signification | Resultat mesure |
|---|---|---|
| `SOURCE_NOTATION_ATTESTED` | chaine brute presente dans les octets TEI dont le SHA est verifie | PASS pour les enregistrements retrouves |
| `IPA_DECODED_CONDITIONAL` | symboles decomposes suivant le registre IPA documente au niveau du projet, edition historique non certifiee | candidat conditionnel seulement; le decodeur expose aussi `IPA_DECODED_PARTIAL` ou `IPA_DECODE_UNRESOLVED` |
| `IPA_VALIDATED` | convention et conversion certifiees pour l'enregistrement | aucun enregistrement promu; `ipa_validation_status=NOT_VALIDATED`, `ipa_validated=false` |

Le decodeur garde les graphies de symboles distinctes, ne complete pas les caracteres manquants et retourne les inconnus/ponctuations ambigus comme PARTIAL ou UNRESOLVED. L'inventaire P6-F documente 8 289 decodages candidats complets et 4 partiels sur cette edition; aucun de ces candidats complets ne devient `IPA_VALIDATED` en F9b.

L'adaptateur F9 existant est etendu uniquement pour exposer `notation_qualification` sur chaque candidat : `source_notation_status`, `ipa_decoding_status`, `ipa_validation_status`, `declared_notation` et `ipa_validated`. La recherche inverse transmet cette qualification sans la promouvoir. Les tests verifient aussi la transcription reelle partielle de `Jésus-Christ` (`ʒezykʀi(st)`), qui conserve sa chaine source et ses symboles resolus sans interpreter les parentheses ni annoncer IPA validee.

Les cas F9 restent verifies sur les octets epingles : cinq enregistrements pour `ver/vers/verre/vert`, tous avec la notation brute `vɛʀ`, et les variantes distinctes `sokype` / `sɔkype` de `s'occuper`. Aucun candidat n'est selectionne. Les references de variante, forme, entree et les empreintes source restent dans le resultat.

### F9b-B - source anglaise

La recherche locale ciblee dans `data/`, les ressources P6-E a P6-I et leurs manifestes de ressources n'a trouve ni CMU Pronouncing Dictionary, ni ARPAbet, ni dictionnaire anglais de prononciation epingle. Les manifestes repertorient UniMorph English et English WordNet, mais les preuves P6-H/P6-I signalent `phonetic_columns_available=false` et `PHONETIC_UNRESOLVED`. Les paquets deja installes `cmudict`, `pronouncing`, `eng_to_ipa`, `g2p_en`, `phonemizer` et `gruut` sont absents. Aucun telechargement ou ajout de dependance n'a ete effectue.

`right`, `write` et `read` restent `PHONETIC_SOURCE_UNAVAILABLE`; aucune equivalence ou variante de prononciation anglaise n'est inventee. `read` n'est pas desambigue par le parseur grammatical. La recherche inverse anglaise reste indisponible en l'absence d'une source epinglee et d'une convention admissible.

### Tests F9b et limites

La suite F9 contient maintenant **8 PASS** : niveaux distincts de notation, homophones, variantes reelles, transcription partielle, refus d'une reference manquante, refus d'un decode modifie, empreinte source invalide et indisponibilite anglaise. Les tests P6-E/F, F9, F8 et regressions linguistiques ciblees F4-F7b totalisent **277 PASS / 0 FAIL** dans cette execution. Bytecode et cache pytest etaient desactives; `git diff --check` passe.

Aucun producteur P6, corpus, manifeste, parseur, regle F8, baseline, KX108 ou worktree Monde n'a ete modifie. Le TEI et `lexicon.db` restent inchanges aux SHA epingles; aucun sidecar SQLite ou fichier temporaire F9b n'a ete cree.

### Verdicts F9b

- `F9B_FR_NOTATION_PARTIAL` - les chaines source sont attestees et les candidats IPA decodables sont explicitement conditionnels; l'edition historique ne permet pas de revendiquer `IPA_VALIDATED`.
- `F9B_EN_SOURCE_HOLD` - aucune ressource anglaise phonetique admissible n'est deja disponible localement.
- `F9B_EN_PHONETIC_LOOKUP_HOLD`.
- `F9B_REVERSE_LOOKUP_PARTIAL` - recherche exacte preservee pour les candidats francais source-bound; sequence IPA arbitraire utilisateur et source anglaise non prises en charge.
- `F9B_AUDIO_TO_TEXT_NOT_TESTED`.
- `F9B_NATIVE_PHONETICS_PARTIAL`.

La passe s'arrete ici. Aucun traitement audio n'est ouvert.

## F10 - Relations grammaticales complexes FR/EN

### Perimetre et etat de travail

Cette passe a reutilise `parse_utterance`, `_structural_language_projection` et `parse_english_utterance`. Le worktree reste sur `codex/brody-p6-r1-resource-audit-20261106`, HEAD `9962f2c06852cedbf5c3849b7684591963801b36`. Les WIP F5-F9b et cognitifs deja presents ont ete conserves. Le registre `.Codex/context/PROTECTED_SCOPE.md` et la cartographie `MODULE_MAP.md` references par `AGENTS.md` sont absents de ce checkout; aucun parseur, corpus, pin ou composant cognitif n'a donc ete modifie. Le test F10 ajoute documente les interfaces reelles et leurs limites, sans pretendre fermer ces limites.

### Capacites reutilisees et limites observees

| Contrat | Observation reelle | Statut F10 |
|---|---|---|
| Objet direct FR | `Paul lit un livre.` produit un groupe `DIRECT_OBJECT` borne sur `un livre`, relie au predicat `lire` par `existing_predicate_object`. Le sujet source est conserve mais reste `SYNTACTIC_SLOT_ONLY` et une inconnue nominale demeure. | `F10_FR_ARGUMENT_STRUCTURE_PARTIAL` |
| Complements introduits par `a` | `Marie parle a Paul.` et `Paul donne un livre a Marie.` conservent le PP et son complement comme `OBLIQUE` / `OBLIQUE_COMPLEMENT`. `donner` garde aussi son objet direct. Aucune relation `INDIRECT_OBJECT` ou `RECIPIENT` n'est produite. Le parseur ne classe donc pas tout `a` comme COI. | HOLD pour le typage COI |
| Accord avec `etre` | `Elle est partie.` expose l'auxiliaire, le participe, ses traits corpus, `SUBJECT_PARTICIPLE=COMPATIBLE` et ses references de tokens. L'alternative participe/attribut reste non selectionnee; cela ne determine pas une voix ni une verite semantique. | PASS limite au contrat F5 reutilise |
| COD antepose avec `avoir` | `Les lettres que Marie a ecrites.` n'expose pas de relation objet entre `les lettres` et `ecrire`. `Marie les a ecrites.` conserve `les` comme objet de reference `UNRESOLVED`, sans accord du participe produit. Aucune correction n'est justifiee par ces sorties. | HOLD |
| Voix passive FR | `Marie est invitee par Paul.` expose la chaine participee, le PP `par Paul` et une alternative participe/attribut non selectionnee, mais aucun role `AGENT` ou `PATIENT`. `Paul invite Marie.` ne rattache pas `Marie` comme objet de `inviter`; elle est aussi analysee comme un candidat verbal `marier` sans sujet ecrit. | HOLD |
| Voix passive EN et roles | Les exemples anglais a sujet nominal `Paul`/`Mary` et `The door is closed.` retournent `SUBJECT_UNRESOLVED`; `She was invited by him.` retourne `VERBAL_CHAIN_UNRESOLVED`. Aucun role agent/patient n'est emis. | HOLD |
| Controles d'aspect/etat EN | `She is walking.` conserve la chaine `PROGRESSIVE` et l'alternative progressive/adjectivale non selectionnee. `It is closed.` est seulement analyse comme predication copulaire dans l'etat courant; la voix passive n'est pas etablie. | PASS limite pour la conservation de l'alternative progressive |
| Projection et autorite | Les sorties conservees portent l'original, ses spans, la provenance et les alternatives disponibles; la projection francaise indique `semantic_status=NOT_EVALUATED`, `decision_authority=KX108_ONLY`, `memory_write=false` et `execution_authorized=false`. L'analyse syntaxique n'est pas une decision semantique. | PASS sur les cas executes |

Les constructions exemples de ce chapitre sont des donnees de test locales, pas des attestations historiques. La disponibilite READY du corpus morphologique est rapportee dans les sorties reelles; aucun corpus ni pin n'a ete change. Les regles existantes de F5 demeurent la seule preuve d'accord du participe en chaine non reflexive avec `etre`. Les formes avec `avoir`, les verbes pronominaux et les fonctions obliques ne sont pas extrapolees.

### Tests F10 et regressions executees

Nouveau fichier `tests/test_native_complex_grammar_f10.py`: **12 tests PASS / 0 FAIL**. Il verifie la dependance objet direct source-bound, les obliques generiques, l'accord `etre` avec alternatives, l'absence d'accord invente pour le COD antepose, la non-selection des roles passifs, les limites actuelles des sujets nominaux anglais, ainsi que le controle progressif anglais.

La premiere execution du test ajoute pour `Paul invite Marie.` a echoue sur une attente diagnostique trop precise (`BARE_NOMINAL_OR_VERBAL`). L'observation du vrai parseur a montre deux unites, `inviter` et `marier`, plutot que cette alternative. Le test a ete ajuste pour tracer cette sortie reelle et l'absence d'objet rattache; aucun code producteur ni assertion de capacite n'a ete assoupli.

Commande de cloture, avec bytecode et cache pytest desactives :

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
py -3 -B -m pytest -p no:cacheprovider -q --tb=short `
  tests/test_native_complex_grammar_f10.py `
  tests/integration_cognition/test_brody_native_fr_en_runtime_wiring_v1.py `
  tests/test_native_fr_participle_adjective_f5.py `
  tests/test_native_english_grammar_f6.py `
  tests/test_native_fr_en_morphology_f7.py `
  tests/test_native_fr_en_morphological_completeness_f7b.py `
  tests/test_native_grammar_correction_f8.py `
  tests/test_native_phonetics_f9.py
```

Resultat final : **139 PASS / 0 FAIL** (12 nouveaux tests F10 et 127 tests de regression cibles F4-F9b). Une execution intermediaire a eu **1 FAIL de test diagnostique / 138 PASS**; apres correction de son attente, la commande complete ci-dessus est verte. Aucun test global de depot n'a ete lance. Les six FAIL historiques F1-F3 et les controles M17 ne sont pas requalifies par cette passe.

Fichiers modifies pour F10 : `tests/test_native_complex_grammar_f10.py` et le present addendum seulement. Les parseurs, le correcteur F8, P1/SENS/B6/B7, les sources P6, les manifestes et les autres worktrees ne sont pas modifies.

### Verdicts F10

- `F10_FR_ARGUMENT_STRUCTURE_PARTIAL` - objet direct projete dans un cas; COI/destinataire reste une oblique generique sans contrat de gouvernement.
- `F10_FR_PARTICIPLE_AGREEMENT_PARTIAL` - accord borne avec `etre` acquis par F5; accord du COD antepose avec `avoir` et cas pronominaux restent HOLD.
- `F10_FR_PASSIVE_VOICE_HOLD` - agents et patients ne sont pas projetes; les exemples restent partiels ou ambigus.
- `F10_EN_PASSIVE_VOICE_HOLD` - les sujets nominaux et les chaines passives du corpus F10 restent non resolus.
- `F10_SEMANTIC_PROJECTION_PARTIAL` - projection source-bound descriptive et non souveraine disponible; aucun role passif ni destinataire n'est produit.
- `F10_NATIVE_COMPLEX_GRAMMAR_PARTIAL`.

### Premier lot fonctionnel suivant

Le plus petit prochain raccordement a etudier est le **COD antepose avec `avoir`**, d'abord sur `Marie les a ecrites.` : le parseur expose deja le clitique objet `les`, mais sa reference est `UNRESOLVED` et aucun lien vers le participe n'existe. Fermer ce lot exige une reference source-bound vers un antecedent dont genre et nombre sont attestes; sans cet antecedent, le resultat doit rester HOLD. La voix passive et le COI restent des lots separes, car ils demandent respectivement une analyse agent/patient avec alternatives adjectivales et des preuves de gouvernement lexical.

## F10a - Desambiguation de nom propre en position objet

### Etat initial et protection

Branche `codex/brody-p6-r1-resource-audit-20261106`, HEAD `9962f2c06852cedbf5c3849b7684591963801b36`. `app/semantic/lattice/french_grammar.py` est deja modifie en WIP, avec des changements anterieurs dans `_build_drafts` et `_structural_language_projection`; aucun de ces changements n'a ete ecrase. Le fichier `.Codex/context/PROTECTED_SCOPE.md` est absent, ainsi que la cartographie locale. Conformement au garde F10a, aucune modification producteur n'a ete appliquee : `F10A_PRODUCER_CHANGE_HOLD`.

### Trace du defaut

Sur le texte UTF-8 exact `Paul invite Marie.`, le corpus retourne pour `marie` des analyses nom et verbe, notamment le nom feminin `marie` et des formes de `marier` (Morphalou / UniMorph). `_tokenize` conserve ces alternatives; la lecture lexicale n'est pas le defaut. Le premier choix grammatical fautif se produit dans `_build_drafts` (`app/semantic/lattice/french_grammar.py:2279`): le candidat verbal `marie` est admis comme unite independante `marier` sans sujet. Ensuite `_objects_for` (`:2762`) ne peut plus rattacher ce token a l'objet de `inviter`. `_structural_language_projection` (`:5242`) projette les unites deja construites sans refaire leur analyse et ne cause pas l'erreur. Les regles existantes de sujet nominal (`_bare_nominal_subject_evidence`, `:255`, et `_disambiguate_nominal_context`, `:294`) ne resolvent pas ce nom nu dans le slot objet.

Sortie observee : `inviter(subject=paul, objects=[])` puis `marier(subject=None, objects=[])`. La projection ne contient aucune dependance `DIRECT_OBJECT` pour `inviter`; elle signale `IMPLICIT_SUBJECT` pour l'unite parasite. Le SHA-256 du texte original est verifie par le test RED. Le contrat fautif est donc le choix contextuel des drafts, avant attribution du COD, et non la perte des variantes du lexique ni la projection finale.

### Test RED et controles

Nouveau test independant : `tests/test_native_named_object_f10a.py`. Il exige une seule unite `inviter`, le sujet `Paul`, l'objet source-bound `Marie`, la dependance `DIRECT_OBJECT`, l'original et son empreinte, et l'absence d'une unite parasite `marier`.

Execution avant toute correction producteur : **1 FAIL**, sur l'assertion `[unit.lemma for unit in frame.units] == ["inviter"]`; valeur obtenue `['inviter', 'marier']`. L'echec reproduit le defaut exact. Il est conserve RED.

Les controles existants des homographes ont ete rejoues : `tests/test_bare_nominal_homograph.py`, **26 PASS / 0 FAIL**. Ce resultat preserve les tests existants de sujets nominaux, d'emplois verbaux legitimes de `marier` (`Paul marie Luc`, `Il marie Paul`) et de cas maintenus ambigus. Les cinq entrees ciblees ont egalement ete rejouees avec le parseur reel :

| Entree | Sortie observee | Lecture |
|---|---|---|
| `Paul invite Marie.` | `inviter(Paul, aucun COD)` + `marier(sujet absent)` | Defaut RED reproduit |
| `Marie invite Paul.` | `marier(sujet absent)` + `inviter(sujet absent, Paul objet)`; alternative de debut non selectionnee | Ambiguite / attachement non resolu; ne pas deviner |
| `Paul marie Alice.` | `marier(Paul, Alice)` | Emploi verbal conserve |
| `Il marie Paul.` | `marier(il, Paul)` | Emploi verbal conserve |
| `Marie travaille.` | `travailler`, sujet nominal `Marie` selectionne par la construction | Controle nominal sujet conserve |

### Proposition minimale et suite

Le correctif propose se situe au choix contextuel des drafts, avant l'appel de `_objects_for`: lorsque le parseur a deja une construction finite avec sujet et predicat, il doit comparer le candidat suivant aux lectures nominales attestees et au slot objet effectivement consommable. Il pourra alors conserver la lecture nominale `Marie` comme objet de `inviter` sans supprimer ses analyses lexicales globales. La resolution ne doit pas se fonder sur la majuscule seule ni sur un dictionnaire de prenoms; coordination, ponctuation, absence d'objet analysable et constructions verbales concurrentes doivent rester controlees. Les cas non departageables demeurent ambigus. Cette proposition n'a pas ete appliquee faute du registre qui permettrait d'etablir que le producteur est modifiable.

Fichiers ajoutes/modifies par F10a : `tests/test_native_named_object_f10a.py` et le present addendum; aucun fichier producteur ou WIP anterieur n'a ete modifie. Les tests F10 precedents ne sont pas une preuve de correction; leur diagnostic qui encode le comportement observe doit etre revu seulement dans une future passe autorisee apres RED-to-GREEN.

### Verdicts F10a

- `F10A_NAMED_OBJECT_RED_REPRODUCED`.
- `F10A_PRODUCER_CHANGE_HOLD` - registre de protection absent et parseur deja en WIP.
- `F10A_NAMED_OBJECT_FIX_PASS` non atteint; aucun correctif producteur applique.
- `F10A_NAMED_OBJECT_PARTIAL` - diagnostic et proposition disponibles, fonctionnalite non corrigee.
- `F10_COMPLEX_GRAMMAR_PARTIAL` demeure.

### Reprise F10a - verification des protections et WIP

Une nouvelle verification en lecture seule confirme que `.Codex/context/PROTECTED_SCOPE.md` est absent du worktree et n'est pas present dans l'arbre `HEAD`. `git log --all -- <chemin>` ne retourne aucun commit historique disponible pour ce registre; aucune politique historique n'a donc pu etre lue, et son absence ne vaut pas autorisation. Verdict de protection : `F10A_PROTECTION_APPROVAL_REQUIRED`.

Le diff non commite de `french_grammar.py` contient deja deux modifications dans `_build_drafts` (protection d'un homographe nominal apres determinant et reconnaissance d'un `venir` fini), ainsi que des modifications de projection F5. La correction F10a vise le meme `_build_drafts`; la provenance des changements WIP n'etant pas disponible, le chevauchement ne peut pas etre exclu. Verdict WIP : `F10A_WIP_CONFLICT_HOLD`.

Rejeu dans cette passe, sans modification producteur : le test exact `tests/test_native_named_object_f10a.py` reste **1 FAIL** (`['inviter', 'marier']` au lieu de `['inviter']`); `tests/test_bare_nominal_homograph.py` reste **26 PASS / 0 FAIL**. Aucun changement de code n'est applique. Le patch producteur reste arrete jusqu'a disponibilite d'une politique actuelle applicable et clarification de la provenance des modifications preexistantes dans `_build_drafts`.

## F10b - Accord du participe passe avec avoir et COD relatif antepose

### Perimetre et source

Ce lot conserve le parseur F10a et ses WIP. Le registre authentique `.claude/context/PROTECTED_SCOPE.md` a ete lu : les fichiers linguistiques et tests F10b vises ne correspondent a aucun glob protege. La base locale `data/linguistic_corpus/lexicon.db` a ete utilisee en lecture seule, sans copie; son identite reste epinglee au SHA-256 `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`.

### Rupture et correction

Avant correction, le parseur reconnaissait certains participes et groupes nominaux mais ne segmentait pas de facon stable les relatives en `que/qu'` lorsqu'un nom porteur avait aussi une lecture verbale. La projection n'exposait ensuite ni le COD relatif antepose ni l'accord avec le participe sous `avoir`; le correcteur F8 ne pouvait donc pas proposer une correction justifiee. Le premier RED a donne **5 FAIL / 2 PASS** : les quatre accords positifs attendus et la proposition sur `Les lettres qu'elle a ecrit.` manquaient; COD postpose et COI restaient correctement non promus.

Dans la copie isolee, le correctif minimal a :

- conserve les alternatives lexicales, mais reconnaît `que/qu'` comme relative apres un groupe nominal complet, avec maintien des gouverneurs de complement tels que `le fait que`;
- conserve le participe dans la chaine auxiliaire lorsque sa forme est attestee comme participe par le corpus, meme si la tokenisation locale ne portait pas le trait `PP`;
- permet a `_np_from` de terminer un GN determinant + nom lorsque la forme du nom est aussi homographe verbal, sous preuve nominale du corpus;
- projette une dependance descriptive `PREPOSED_DIRECT_OBJECT` pour l'antecedent de la lacune relative, et un accord `ANTECEDENT_PARTICIPLE` uniquement avec chaine native `avoir`, forme nominale/participe attestee et rattachement unique;
- laisse `PredicateUnit.objects` et les relations semantiques inchangees. L'accord demeure descriptif (`verified_fact=False`, autorite `KX108_ONLY`), sans appliquer de correction;
- etend F8 pour proposer une forme cible attestee au bon span du participe, uniquement quand cet accord est `INCOMPATIBLE`.

### Preuves fonctionnelles

Les tests F10b executent les vrais parseur, projection et correcteur. Resultats apres correction : **7 PASS / 0 FAIL**. Cas positifs : `Les lettres qu'elle a ecrites`, `Le livre qu'elle a lu`, `Les lettres que Paul a ecrites` et la meme relative sous negation. Le masculin de `livre` vient ici du determinant ecrit `le`, puisque la ligne nominale du corpus ne fournit pas le genre; son nombre et l'existence du lemme restent corpus-verifies. `Les lettres qu'elle a ecrit` est signale incompatible et F8 propose `ecrites` avec span source-bound; `applied=false`.

Cas negatifs : `Elle a ecrit les lettres` ne reçoit pas d'accord d'antecedent (COD postpose); `Elle leur a ecrit` ne reçoit ni COD fabrique ni marqueur d'accord. Le test F10 portant sur la relative antepose a ete actualise pour exiger cette relation, tandis que le clitique `Marie les a ecrites` conserve sa reference non resolue et n'est pas traite par cette regle.

### Validation et limites

Dans la copie isolee construite sur les fichiers WIP exacts, la suite ciblee F10b, F10/F10a, F8 et les regressions F5/F6/homographes a donne **116 PASS / 0 FAIL**. Un premier lancement incomplet avait montre un echec du controle anglais progressif car le WIP courant `english_grammar.py` n'etait pas encore superpose dans la copie; apres superposition du fichier exact du principal, la suite complete est verte. Ce n'est pas une correction F10b de l'anglais.

La capacite reste limitee aux objets relatifs `que/qu'` a porteur nominal complet et contigu, avec une seule unite relative, une chaine native `avoir + participe passe`, et des traits de genre/nombre etablis par le corpus ou par un determinant explicite. Les COD clitiques, relatives sans traits suffisants, COI, constructions reflexives, relatives imbriquees et autres cas ambigus restent non resolus. Aucune correction n'est automatique.

Les modifications F10b ont ete admises apres comparaison SHA des fichiers WIP preexistants avec la copie isolee; le parseur principal correspondait encore exactement a son SHA initial avant admission (`CD67387DE988AF570D1A32A774143BDFAB83FFFC02621992E49B2156ADE0AD37`). Fichiers ajustes : `app/semantic/lattice/french_grammar.py`, `app/semantic/lattice/native_grammar_correction.py`, `tests/test_native_complex_grammar_f10.py`; nouveau test `tests/test_native_grammar_f10b.py`. Le rapport constitue le seul ajout documentaire. Aucun corpus n'a ete copie ni modifie.

### Verdict F10b

- `F10B_NATIVE_AGREEMENT_PASS` pour les cas source-bound et les limites ci-dessus.
- `Elle leur a ecrit` reste un cas negatif valide; la reconnaissance generale des COI n'est pas couverte.
- F10 (arguments, passif et autres accords complexes) reste partiel; ce PASS ne certifie pas l'ensemble de la grammaire francaise.
## F10c - Reconnaissance du passif anglais

### Point de depart et protection

F10c a ete travaille d'abord dans une copie isolee issue du HEAD `9962f2c06852cedbf5c3849b7684591963801b36`, avec les fichiers WIP necessaires superposes. Le registre `.claude/context/PROTECTED_SCOPE.md` a ete verifie : aucun glob ne couvre `english_grammar.py` ni les tests F10c/F10. Les SHA-256 des fichiers cibles du principal ont ete verifies avant admission; ils correspondaient aux references relevees au debut de F10c. La revue de risque a approuve l'admission apres ajout du controle `The door is closed.`.

La base `data/linguistic_corpus/lexicon.db` est restee en lecture seule. Son SHA-256 apres execution est `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`; aucun fichier `-wal` ou `-shm` n'a ete cree.

### RED et correction

Avant le correctif, les huit premiers cas F10c echouaient : le parseur ne produisait pas de chaine verbale pour les sujets nominaux du corpus (`The door`, `The doors`, `Paul`). Il manquait aussi le traitement des auxiliaires de passif et la distinction entre sujet grammatical, patient et agent.

Le correctif F10c dans `app/semantic/lattice/english_grammar.py` :

- reconnait des groupes nominaux simples source-bound avec determinant et nombre lexical atteste;
- detecte les chaines `be + participe passe`, `be + being + participe passe` et `have + been + participe passe`;
- expose le sujet grammatical passif comme patient candidat, et n'expose un agent que si un syntagme nominal source-bound suit `by`;
- conserve l'alternative evenement passif / etat copulatif sans selection pour `The door was closed.` et `The door is closed.`;
- n'invente pas d'agent ou de patient dans les formes ambigues et marque les analyses `verified_fact=False`, `KX108_ONLY`.

Pour eviter de confondre le controle copulatif `The door is red.` avec un passif, l'ambiguite present/passif n'est produite que si le corpus fournit un lemme de participe passe unique concordant avec ses formes verbales au passe. Pour `red`, les lemmes verbaux attestes ne concordent pas; le parseur conserve donc la lecture copulative du controle.

### Resultats observes

| Phrase | Resultat F10c |
|---|---|
| `The door was closed by Paul.` | Passif simple au passe; sujet/patient `The door`, agent `Paul` source-bound |
| `The doors were closed by Paul.` | Passif pluriel; sujet/patient pluriel, agent source-bound |
| `The door has been closed by Paul.` | Passif perfect; agent source-bound |
| `The door was being closed by Paul.` | Passif progressif; agent source-bound |
| `The door was closed.` | Ambiguite evenement / etat conservee, aucune selection |
| `The door is closed.` | Ambiguite evenement / etat conservee, aucune selection |
| `Paul closed the door.` | Voix active, sujet-agent et objet-patient source-bound |
| `The door is red.` | Copule adjective, pas de passif affirme |
| `The door closed.` | Active intransitif, pas d'agent ni patient invente |

Le premier lancement du controle supplementaire a revele une regression potentielle : `red` possede dans le corpus plusieurs analyses verbales incompatibles. La condition de passif ambigu a ete restreinte aux lemmes de participe et de passe compatibles, puis la suite a ete rejouee.

### Tests et admission

La suite ciblee executee dans la copie isolee puis dans le principal : **122 PASS / 0 FAIL**. Elle couvre les 9 cas/assertions F10c, les regressions F10b, F10a, les homographes, F10, F8, F5 et F6. `git diff --check` passe; Git signale uniquement ses avertissements habituels de conversion LF/CRLF, sans erreur de whitespace.

Fichiers modifies pour F10c :

- `app/semantic/lattice/english_grammar.py`
- `tests/test_native_complex_grammar_f10.py` (remplace le controle anglais obsolete de cas tous non resolus par le controle ditransitif encore partiel)
- `tests/test_native_english_grammar_f6.py` (`The letter was written.` est maintenant classe ambigu en raison des lectures participe/adjectif)
- `tests/test_native_english_passive_f10c.py` (nouveau, avec controle `The door is closed.`)
- `docs/BRODY_FR_EN_NATIVE_GRAMMAR_BUILD_V1.md` (ce compte rendu)

Aucun parseur francais, corpus, KX108, SENS/B6/B7, Qwen ou service n'a ete modifie. Les WIP preexistants hors de cette liste ont ete preserves. Les changements restent non commites.

### Limites et verdict

L'analyse des groupes nominaux est limitee aux syntagmes simples attestes par le corpus. Les passifs sans agent peuvent rester ambigus; les roles plus complexes et les objets ditransitifs ne sont pas resolus par ce lot. Le test en processus n'etablit ni authentification de production ni echange HTTP reseau.

**Verdict : `F10C_EN_PASSIVE_PASS` pour les constructions et controles enumeres ci-dessus.** Cela ne certifie pas une couverture generale des passifs anglais.

## F10d - Constructions ditransitives anglaises avec give

### RED et premiere rupture

Sur les sources WIP exactes du principal, le parseur reconnaissait le verbe fini `gave`, son lemme `give` et le sujet nominal, mais son helper terminal `noun_phrase_after()` n'acceptait qu'un seul GN occupant toute la fin de phrase. Les formes `Paul gave Mary a book.`, `Mary gave Paul a book.` et `Paul gave a book to Mary.` etaient donc `PARTIAL`, avec `NOMINAL_ARGUMENT_UNRESOLVED`, sans roles d'objet ni de destinataire. Les tests F10d ont reproduit **3 FAIL / 2 PASS** : les trois nouvelles expectations ditransitives echouaient; les controles actif/passif passaient deja.

### Contrat et correction limitee

Le corpus epingle atteste les formes et le lemme anglais `give` ainsi que les GN utilises, mais son schema ne contient aucune valence verbale. La resolution ajoutee est donc une regle grammaticale ciblee sur les deux constructions anglaises usuelles de `give`, et non une valence fournie par le corpus :

- Double objet `give + GN destinataire + GN theme` : premier GN source-bound expose comme `INDIRECT_OBJECT`, second GN comme `DIRECT_OBJECT` et `transferred_object`.
- Objet + syntagme en `to` : premier GN expose comme `DIRECT_OBJECT` / `transferred_object`, GN source-bound apres `to` comme `RECIPIENT`; le marqueur `to` garde son span et sa fonction prepositionnelle.
- La regle ne s'applique que lorsque les deux GN et la fin de construction sont reconnus sans reste non analyse. Les cas incomplets ou avec queue supplementaire restent non resolus.
- Les autres verbes conservent le comportement existant. Aucune valence n'est inferee de la seule presence de deux GN.

Les descripteurs conservent le texte, les spans, tetes, references de token et analyses morphologiques source-bound. L'autorite demeure `KX108_ONLY`, `verified_fact=False`; aucune action n'est emise.

### Resultats fonctionnels

| Entree | Sujet | Destinataire | Objet transfere | Resultat |
|---|---|---|---|---|
| `Paul gave Mary a book.` | Paul | Mary (`INDIRECT_OBJECT`) | a book (`DIRECT_OBJECT`) | `STRUCTURALLY_ANALYZED` |
| `Mary gave Paul a book.` | Mary | Paul (`INDIRECT_OBJECT`) | a book (`DIRECT_OBJECT`) | `STRUCTURALLY_ANALYZED` |
| `Paul gave a book to Mary.` | Paul | Mary (`RECIPIENT`, complement en `to`) | a book (`DIRECT_OBJECT`) | `STRUCTURALLY_ANALYZED` |
| `Paul closed the door.` | Paul | aucun | the door (`DIRECT_OBJECT`) | actif existant preserve |
| `The door was closed by Paul.` | The door | aucun | aucun objet ditransitif | passif et agent `by` preserves |

### Tests et limites

La copie isolee a donne **5 PASS / 0 FAIL** pour F10d et **127 PASS / 0 FAIL** avec les regressions ciblees F10a, F10b, F10c, F5, F6, F8, homographes et F10. Apres admission conditionnelle dans le principal, la meme commande ciblee a donne **127 PASS / 0 FAIL**; `git diff --check` passe. Le corpus reste au SHA-256 `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`; aucun sidecar SQLite `-wal` ou `-shm` n'existe.

Fichiers F10d modifies : `app/semantic/lattice/english_grammar.py`, `tests/test_native_complex_grammar_f10.py`, nouveau `tests/test_native_english_ditransitive_f10d.py`, et le present rapport. Les autres WIP ont ete preserves. Aucun commit, push, merge, service ou deploiement n'a ete effectue.

La couverture ne generalise pas la ditransitivite aux autres verbes. Les constructions elliptiques, enchassees, avec arguments modifies ou avec materiel restant apres les GN gardent un statut partiel/non resolu. Le corpus morphologique ne prouve pas les roles semantiques; ceux-ci proviennent de la regle de construction anglaise explicite et des spans observables.

**Verdict : `F10D_EN_DITRANSITIVE_PASS` pour les trois constructions de `give` et les controles enumeres, sans revendiquer une couverture generale des verbes ditransitifs anglais.**

## F10e — Généralisation grammaticale FR/EN

### Périmètre et méthode

Le travail F10e a été exécuté dans la copie isolée `C:\Users\Aubin\source\obsidia-brody-f10c-isolated-20261118`, à partir des fichiers WIP courants, sans modifier les parseurs du worktree principal. Les protections de `.claude/context/PROTECTED_SCOPE.md` ont été vérifiées : les chemins linguistiques, tests F10e et ce rapport ne sont pas couverts par une interdiction d'édition. La branche/HEAD du principal avant cette passe étaient `codex/brody-p6-r1-resource-audit-20261106` / `9962f2c06852cedbf5c3849b7684591963801b36`.

Les appels ont utilisé `parse_utterance` avec langue explicite et corpus épinglé en lecture seule. Le SHA-256 `lexicon.db` observé par les tests est `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`. Pour chaque entrée, le test a vérifié que l'empreinte de la chaîne UTF-8 correspond à la provenance retournée et que la frontière demeure `KX108_ONLY`. Les sorties anglaises conservent `verified_fact=false`; les informations françaises restent consultatives avec provenance déclarée. Les phrases présentes dans les diagnostics qui ont servi à construire les correctifs ne sont pas comptées dans les 30 exemples ci-dessous.

### Correctifs isolés RED → GREEN

Le premier défaut observé était la perte du COD dans une chaîne auxiliaire active : le résolveur de complément ne s'exécutait que si aucun auxiliaire n'était présent. Le test RED a échoué sur `Mary has mailed the parcels.` et `John did not mail the parcel.` (2 FAIL, contrôles passif et `send` partiel passants). Le patch isolé réutilise le span de la partie lexicale déjà identifié par la chaîne et appelle le résolveur de nom après ce prédicat. Les objets restent attachés par les règles existantes ; aucune valence de `send` n'a été ajoutée.

La matrice de diagnostic a ensuite exposé deux faux rattachements : `were` pouvait devenir sujet quand le nom prévu n'avait pas d'analyse nominale, et `wall` pouvait devenir verbe après le déterminant dans `Mary painted a wall.`. Le patch isole le candidat sujet nominal, ne résout une pluralité morphologique qu'avec l'accord univoque de l'auxiliaire `be` immédiatement suivant (en conservant les analyses sources), écarte auxiliaires/prépositions des candidats de secours au sujet, et ne traite pas la tête suivant immédiatement un déterminant comme prédicat de secours. Les cas sans preuve restent partiels/non analysés.

Ces défauts ont été reproduits dans les tests isolés avant patch : **5 FAIL / 2 PASS** au premier lot de garde sujet/prédicat, puis **1 FAIL** pour le cas de préposition `by`. Après correction, les deux fichiers de test F10e donnent **8 PASS / 0 FAIL**. Dans `The letters were copied by Mary.`, le numéro pluriel retenu pour `letters` est explicitement rattaché à `were`; les deux analyses nominales du corpus restent visibles. Dans `The books were being carried by John.`, l'absence de nom attesté ne promeut plus un auxiliaire en sujet. Dans `Mary painted a wall.`, l'absence de forme verbale attestée `painted` ne fait plus promouvoir `wall` en prédicat.

Le correctif n'a pas été admis dans le worktree principal. Le parseur principal `english_grammar.py` a conservé son empreinte de départ `2E28277F21A1DB1730654B360F836B072BE1B4825D83F872298E6C048CFC879C`. Les WIP F5–F10a-d ont été conservés.

### Matrice indépendante de 30 phrases

PASS signifie que les rôles et relations observés sont corrects pour l'entrée. PARTIAL signifie qu'une structure utile est présente mais qu'un élément requis reste non résolu. FAIL indique une attribution grammaticalement erronée. HOLD indique que le corpus ou les éléments disponibles ne permettent pas d'établir la structure.

| # | Langue | Phrase | Observation du vrai parseur | Verdict |
|---:|:---:|---|---|:---:|
| 1 | FR | Nora admire le phare. | Sujet, prédicat `admirer` et COD présents ; nominal non résolu. | PARTIAL |
| 2 | FR | Les voisins n'ont pas vendu la voiture. | Sujet, négation, participe et COD conservés. | PASS |
| 3 | FR | La lettre que Nora a reçue. | Antécédent COD préposé, sujet de relative et accord liés ; nominal résiduel inconnu. | PARTIAL |
| 4 | FR | Les chansons qu’ils ont choisies. | COD préposé et sujet pronominal conservés ; token résiduel non analysé. | PARTIAL |
| 5 | FR | Le colis a été livré par Nora. | Sujet et oblique présents, mais chaîne passive composée non reliée. | PARTIAL |
| 6 | FR | Les fenêtres sont restées fermées. | Deux prédicats `rester` / `fermer` produits pour la construction « rester + état ». | FAIL |
| 7 | FR | Karim prête son manteau à Léa. | Sujet, COD et complément oblique présents ; relation destinataire non établie. | PARTIAL |
| 8 | FR | Léa pense à Karim. | Sujet, prédicat et oblique présents ; valence COI non établie. | PARTIAL |
| 9 | FR | Le bébé dort. | Sujet et prédicat intransitif `dormir` présents. | PASS |
| 10 | FR | Le patient est calmé par le médecin. | Sujet, participe et oblique présents ; passif/état non distingué. | PARTIAL |
| 11 | FR | Les actrices ont vu la pièce. | Sujet, forme composée et COD présents. | PASS |
| 12 | FR | La photo que Karim a prise. | COD préposé, sujet de relative et accord présents ; contexte résiduel incomplet. | PARTIAL |
| 13 | FR | Samira écrit à ses parents. | Sujet, prédicat et oblique présents ; statut COI non établi. | PARTIAL |
| 14 | FR | Les chiens poursuivent le chat. | Sujet, prédicat et COD présents. | PASS |
| 15 | FR | Paul et Lina choisissent une route. | Sujet coordonné, prédicat et COD présents ; nominal résiduel inconnu. | PARTIAL |
| 16 | EN | The actors mailed the invitations. | Le parseur ne peut pas construire un sujet nominal à partir du corpus disponible. | HOLD |
| 17 | EN | The packages were opened by Emma. | Sujet absent du corpus ; aucun rôle n'est inféré. | HOLD |
| 18 | EN | The parcel has been opened by Paul. | Perfect passive, patient, agent et provenance conservés. | PASS |
| 19 | EN | The parcel was closed by Paul. | Passif simple avec agent et patient source-bound. | PASS |
| 20 | EN | The parcel was being packed by Paul. | Passif progressif, agent et patient conservés. | PASS |
| 21 | EN | Mary packed a box. | Actif, sujet et COD conservés. | PASS |
| 22 | EN | The child had eaten the pear. | Past perfect actif, sujet et COD conservés. | PASS |
| 23 | EN | The table is blue. | Sujet et attribut copulatif ; pas de patient/passif inventé. | PASS |
| 24 | EN | The train arrived yesterday. | `yesterday` est attribué à tort comme COD/patient à `arrived`. | FAIL |
| 25 | EN | Emma sent a letter to Noah. | Sujet et prédicat présents ; arguments non résolus, aucun cadre de `give` appliqué. | PARTIAL |
| 26 | EN | Noah showed Emma a drawing. | Chaîne verbale non résolue par les ressources disponibles. | HOLD |
| 27 | EN | Emma offered Noah a ticket. | Sujet et prédicat présents ; arguments restent non résolus. | PARTIAL |
| 28 | EN | John did not open the package. | Négation `did not`, forme de base `open`, sujet et COD conservés. | PASS |
| 29 | EN | The children were singing. | Sujet pluriel et chaîne progressive conservés. | PASS |
| 30 | EN | The woman who mailed the parcel smiled. | Sujet et relative partiellement analysés ; rattachement de la proposition principale incomplet. | PARTIAL |

Résultat : **12 PASS, 13 PARTIAL, 2 FAIL, 3 HOLD**. Une analyse utile (`PASS` ou `PARTIAL`) apparaît pour **25/30 (83,3 %)** ; 3/30 restent HOLD faute de preuve suffisante. L'exactitude complète PASS est **12/30 (40,0 %)**, ou **12/27 (44,4 %)** en excluant les HOLD du dénominateur. Ces mesures portent seulement sur cet échantillon construit, pas sur une précision générale du moteur.

Les provenances et empreintes source ont été validées pour 30/30 entrées ; `KX108_ONLY` a été vérifié pour 30/30. Les statuts de parseur bruts étaient `STRUCTURALLY_ANALYZED` pour 14 entrées et `PARTIAL` pour 16 ; ces statuts bruts ne sont pas assimilés automatiquement au verdict d'exactitude.

### Tests et limites restantes

Régressions exécutées dans la copie isolée avec bytecode et cache pytest désactivés :

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python -B -m pytest -p no:cacheprovider `
  tests/test_native_english_subject_predicate_guard_f10e.py `
  tests/test_native_english_aux_object_f10e.py `
  tests/test_native_english_ditransitive_f10d.py `
  tests/test_native_english_passive_f10c.py `
  tests/test_native_grammar_f10b.py `
  tests/test_native_named_object_f10a.py `
  tests/test_native_named_object_f10a_controls.py `
  tests/test_bare_nominal_homograph.py `
  tests/test_native_complex_grammar_f10.py `
  tests/test_native_grammar_correction_f8.py `
  tests/test_native_fr_participle_adjective_f5.py `
  tests/test_native_english_grammar_f6.py -q
```

Résultat final : **135 PASS / 0 FAIL**. Il comprend les **127 tests ciblés acquis rejoués** et 8 tests F10e. `git diff --check` : PASS. Aucun corpus n'a été modifié ou copié ; la base SQLite demeure en lecture seule et aucun sidecar n'a été observé.

Défauts restant démontrés : (1) le projectionnaire anglais traite `yesterday` comme COD sans preuve de valence ou de fonction temporelle ; (2) le parseur français promeut `fermées` en second prédicat après `sont restées`. L'anglais n'attribue pas encore de valence à `send`, `show` ou `offer` ; ces arguments restent non résolus par conception. Les passifs français composés et plusieurs relatives restent partiels. Aucun de ces cas n'a été corrigé en devinant une valence, un agent ou un statut adjectival.

**Prochain correctif prioritaire :** borner la projection anglaise des arguments à une preuve de valence admissible, afin qu'un complément temporel ne devienne pas silencieusement COD. Le point de code observé est la projection `nominal_extent` → `direct_object` dans `english_grammar.py`; le test de fermeture doit conserver l'objet de verbes attestés et laisser `arrived yesterday` sans COD jusqu'à disponibilité d'une preuve syntaxique/lexicale justifiant la relation.

**Verdict : `F10E_GRAMMAR_GENERALIZATION_PARTIAL`.** Les corrections RED → GREEN restent isolées ; aucun changement de parseur n'a été appliqué au principal. C8/C6, KX108, mémoire, et les WIP linguistiques hors F10e n'ont pas été modifiés par ce lot.


## F10e-R1 ? Adjoint temporel anglais et projection COD

### Diagnostic

Copie de travail : `C:\Users\Aubin\source\obsidia-brody-f10c-isolated-20261118`. Le worktree principal est rest? sans changement de parseur. Avant patch, l'empreinte principale de `english_grammar.py` ?tait `2E28277F21A1DB1730654B360F836B072BE1B4825D83F872298E6C048CFC879C`; elle n'a pas chang?. Les trois fichiers de tests F10e-R1 ?taient absents du principal. Le statut Git initial montrait des WIP pr?existants, pr?serv?s.

La lecture lexicale r?elle donne `arrived` comme verbe indicatif au pass? (`unimorph_eng`, plus une analyse participe pass?), mais `yesterday` seulement comme nom singulier (`unimorph_eng`). La fonction de projection fautive ?tait le chemin anglais `object_extent = nominal_extent(active_predicate_i + 1)` dans `english_grammar.py`, qui traitait la premi?re unit? nominale apr?s tout pr?dicat comme COD. Avant patch, `The train arrived yesterday.` produisait donc `yesterday` comme `direct_object` et `patient`. Inversement, le contr?le `John read the book yesterday.` perdait son objet : la v?rification `trailing(...)` rejetait le GN correct ? cause du token temporel final.

`on` est reconnu par la r?gle locale comme pr?position ; `Monday` est pr?sent comme nom, sans r?gle de jour/date. Avant et apr?s patch, `The train arrived on Monday.` ne re?oit aucun COD. Le parseur ne pr?tend pas identifier ni r?soudre ce groupe temporel.

### Correctif isol?

Le delta anglais ajoute une r?gle grammaticale limit?e au token `yesterday`, dont la valeur `verified_fact` reste fausse. Elle :

- marque la forme comme `ADVERB` / `TEMPORAL_ADJUNCT` et conserve son span dans `verbal_chain.temporal_adjuncts` ;
- refuse de l'utiliser comme candidat `direct_object` ou `patient` ;
- permet ? un objet attest? pr?c?dant `yesterday` de rester projet? ;
- ?vite de g?n?rer un `NOMINAL_ARGUMENT_UNRESOLVED` lorsque le seul ?l?ment restant est cet adjoint reconnu.

Aucune r?gle de valence n'a ?t? ajout?e. Le contr?le `John opened the door.` conserve son COD. Le traitement de `on Monday` reste limit? ? son statut de pr?position et ne re?oit pas de relation s?mantique fabriqu?e. Aucun fichier fran?ais, corpus, KX108 ou m?moire n'a ?t? modifi?.

### RED ? GREEN et non-r?gressions

Le test RED initial a donn? **2 FAIL / 2 PASS** : le train/yesterday ?tait un faux COD et le COD `the book` disparaissait avant l'adjoint. Apr?s le correctif, les 4 tests R1 passent :

1. `The train arrived yesterday.` ? `arrived` reli? ? `arrive`, aucun COD/patient, adjoint temporel conserv?, statut `STRUCTURALLY_ANALYZED`.
2. `The train arrived on Monday.` ? aucun COD/patient ; le groupe pr?positionnel reste non interpr?t?.
3. `John read the book yesterday.` ? objet `the book` conserv? et `yesterday` distinct comme adjoint. Les analyses morphologiques concurrentes de `read` ne sont pas supprim?es.
4. `John opened the door.` ? COD `the door` conserv?.

Suite cibl?e rejou?e : **139 PASS / 0 FAIL** ? les 135 tests F10e/F10a-d d?j? rejou?s plus les 4 contr?les R1. `git diff --check` passe. Corpus `lexicon.db` inchang?, SHA-256 `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`, lecture seule ; aucun sidecar SQLite observ?.

### Pr?paration d'admission

Le patch d'admission propos? contient uniquement le delta anglais F10e courant et trois nouveaux fichiers de tests F10e (auxiliary-object, subject/predicate guard et R1). Il est pr?par? s?par?ment avec un manifeste SHA-256 et v?rifi? par `git apply --check` contre le principal. Aucun changement de parseur n'est admis au principal pendant R1 ; la revue d'admission ult?rieure devra revalider le SHA du fichier cible et pr?server les WIP.

**Verdict : `F10E_R1_TEMPORAL_ARGUMENT_PASS` en isolation.** Le transfert du temps pr?positionnel (`on Monday`) reste HOLD ; aucun COD n'est inf?r?. Prochain lot s?par? : **F10e-R2 ? ? Les fen?tres sont rest?es ferm?es ?**, sans le commencer ici.


## F10f ? Passif français composé et alternatives attributives

### Contrôles et admission

Branche/HEAD conservés : `codex/brody-p6-r1-resource-audit-20261106` / `9962f2c06852cedbf5c3849b7684591963801b36`. La politique `.claude/context/PROTECTED_SCOPE.md` (SHA-256 `f6b7cdf3af90bbf59cc63b44dd6cfced100dfa98ca5ff1157fc21793338eb7fb`) ne couvre ni le parseur français ni les tests ciblés. Juste avant admission, les empreintes des WIP principaux correspondaient aux références : `french_grammar.py` `ed49c0e8d074566b30048975ef876acb5109b0a82b02c30205b80afd4b60a3df`, test R2 `698975700a61590afceb45db9d01a28433d1385d4058ab05b2fc8fd7cb41618e`. `git apply --check` a réussi ; seul le patch F10f a été admis, sans toucher aux autres WIP.

Fichier producteur modifié : `app/semantic/lattice/french_grammar.py`. Test F10f ajouté : `tests/test_native_fr_compound_passive_f10f.py`. Le test R2 a été actualisé pour refléter le contrat de chaîne imbriqué : `tests/test_native_fr_predicative_complement_f10e_r2.py`. Les WIP `english_grammar.py`, corpus, autres parseurs et tests non liés sont restés inchangés par ce patch.

### Défaut et comportement

Avant correction, `Les fenétres ont été fermées.` et `Le contrat a été signé par Marie.` formaient deux unités, `étre` puis le participe lexical détaché ; le patient et l'agent n'avaient pas de représentation commune. Les tests isolés reproduisaient 2 FAIL / 4 PASS.

Le parseur reconnaît maintenant la chaîne `avoir` fini + participe attesté de `étre` + participe lexical attesté, et produit une seule unité lexicale (`fermer` ou `signer`) avec auxiliaire fini et auxiliaire intermédiaire traéables. Il expose une alternative `PASSIVE_EVENT_OR_RESULT_STATE`, `selected = null` : le sujet est seulement un candidat patient ; un groupe `par` existant est seulement un candidat agent. Les dépendances de rôle ne sont pas promues, aucune sélection ni autorité n'est ajoutée.

`Les fenétres restent fermées.` conserve uniquement `rester` et l'alternative attribut/participe non sélectionnée. `Les fenétres sont fermées.` conserve l'alternative participiale/attributive existante. `Marie a fermé les fenétres.` reste actif avec son objet direct. `Le contrat a été valide.` reste sur son chemin non participial existant.

### Matrice F10e rejouée

Les 30 entrées originales ont été rejouées sur le parseur actuel avec corpus `READY` (SHA-256 `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`). Comparaison au premier relevé F10e :

| Mesure | Avant | Après R1/R2/F10f |
|---|---:|---:|
| PASS | 12/30 | 14/30 |
| PARTIAL | 13/30 | 13/30 |
| FAIL | 2/30 | 0/30 |
| HOLD | 3/30 | 3/30 |
| Analyse utile (PASS + PARTIAL) | 25/30 (83,3 %) | 27/30 (90,0 %) |
| PASS strict sur 30 | 12/30 (40,0 %) | 14/30 (46,7 %) |
| PASS strict hors HOLD | 12/27 (44,4 %) | 14/27 (51,9 %) |

La ligne 6 (`Les fenétres sont restées fermées.`) passe maintenant : `rester` + complément non sélectionné. La ligne 24 (`The train arrived yesterday.`) passe : `yesterday` reste adjoint temporel et n'est ni COD ni patient. La ligne 5 (`Le colis a été livré par Nora.`) demeure PARTIAL : la chaîne et les deux interprétations sont exposées, mais les rôles patient/agent ne sont pas sélectionnés. Les trois HOLD historiques et les autres PARTIAL restent ouverts. Ces taux décrivent cet échantillon construit, pas une précision générale.

### Validation

- RED isolé avant patch : 2 FAIL / 4 PASS.
- Tests F10f aprés patch : 6/6 PASS.
- Régressions ciblées F10a-F10f, correction F8, F5/F6 et homographes : 149 PASS / 0 FAIL (143 acquis rejoués + 6 nouveaux tests F10f).
- `git diff --check` : PASS.
- Corpus : SHA-256 inchangé ; lecture seule ; aucun sidecar SQLite détecté.
- Autorité : `KX108_ONLY`, pas de résolution sémantique, pas de correction automatique, pas de mémoire ni d'action.

Empreintes aprés admission : parseur `french_grammar.py` `bf8b4729305043aff2bc80ee25d2066b0f461d75ccf81a1f9478b4bab44a416c`; test R2 `42c09db7eb8aa1a21a3f398d4c762dca1f5c016219abca72e8e176ca2d3b41a4`; test F10f `5bce195b9b328d042257b08c036072e6138471c7a5d8d61a077ce7f891990f63`. Les diff textuels des deux tests correspondent aux fichiers validés de la copie isolée ; les empreintes brutes différent en raison des fins de ligne du worktree. Aucun fichier de corpus ni fichier de gouvernance n'a été modifié.

**Verdict : `F10F_FR_PASSIVE_PASS` pour la reconnaissance de la chaîne passive composée et la conservation fail-closed des alternatives testées.** La distinction passive/attribut reste volontairement non résolue lorsque les indices ne suffisent pas ; la matrice globale demeure partielle (13 PARTIAL, 3 HOLD).


## F10g - Liaison des rôles patient/agent du passif français

### RED et cause

Le test F10g isolé a d'abord reproduit **4 FAIL / 2 PASS**. Le producteur F10f reliait déjà le sujet au candidat patient, mais ne reliait le candidat agent qu'au groupe PP `par ...`, sans référencer le GN complément. Il classait aussi tout PP `par` comme candidat agent : la trace `par bateau` apparaissait dans la même liste que `par Nora`. Le lexique atteste `bateau` comme nom commun, mais ne fournit pas de type sémantique qui prouve agent ou instrument.

### Correctif isolé puis admission

Dans la copie isolée, le correctif ajoute des liens source-bound entre le PP `par`, son GN complément, et le patient candidat. Un GN nu d'apparence nom propre (`Nora`, `Marie`) est exposé comme `AGENT` candidat, avec `role_selected=false`, `verified_fact=false` et une provenance de forme de surface qui n'authentifie pas l'identité. Un PP dont le rôle n'est pas déterminable, comme `par bateau`, est conservée sous `UNRESOLVED_AGENT_OR_INSTRUMENT`, avec les deux rôles candidats et `selected_role=null`. Aucun lien `AGENT` ou `PATIENT` n'est ajouté aux dépendances globales ; les candidats restent conditionnels à l'interprétation passive, elle-méme non sélectionnée face à l'alternative d'état résultant.

Patch isolé : `app/semantic/lattice/french_grammar.py` et nouveau `tests/test_native_fr_passive_roles_f10g.py`. Empreinte source avant admission : `bf8b4729305043aff2bc80ee25d2066b0f461d75ccf81a1f9478b4bab44a416c`. La protection `.claude/context/PROTECTED_SCOPE.md` (SHA-256 `f6b7cdf3af90bbf59cc63b44dd6cfced100dfa98ca5ff1157fc21793338eb7fb`) ne couvre pas ces chemins. `git apply --check` a réussi ; le patch minimal a été admis aprés correspondance du SHA et l'absence de conflit.

### Résultats sur les sept phrases

| Phrase | Analyse aprés F10g |
|---|---|
| `Le colis a été livré par Nora.` | `livrer` ; sujet `Le colis` lié au patient candidat ; PP et GN `par Nora` liés au candidat `AGENT` ; aucun rôle sélectionné. |
| `Les lettres ont été écrites par Marie.` | `écrire` ; sujet patient candidat pluriel ; PP/GN `par Marie` référencés comme candidat `AGENT`, sans sélection. |
| `Le colis a été livré.` | Patient candidat présent ; aucun agent inventé. |
| `Marie a livré le colis.` | Construction active ; sujet et COD préservés ; aucune alternative de passif. |
| `Les fenétres sont fermées.` | Alternative participiale/attributive existante conservée sans rôle passif sélectionné. |
| `Les fenétres restent fermées.` | `rester` et alternative attribut/participe F10e-R2 conservés. |
| `Le colis a été transporté par bateau.` | Le PP/GN est lié ; agent contre instrument reste `UNRESOLVED_AGENT_OR_INSTRUMENT`, sans rôle choisi. |

### Validation et limites

- F10g isolé : **6/6 PASS** aprés le RED initial.
- Régressions F10a-F10f et F10g dans le worktree principal : **155 PASS / 0 FAIL** (149 acquis + 6 nouveaux tests).
- `verified_fact=false`, `KX108_ONLY`, pas de sélection automatique, pas d'action ni d'écriture mémoire.
- Corpus inchangé : SHA-256 `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`, lecture seule ; aucun sidecar SQLite observé.
- `git diff --check` : PASS ; HEAD inchangé ; aucun commit, push, merge ou déploiement.

Le rôle instrumental de `par bateau` reste non résolu : la ressource disponible n'encode pas le type sémantique du nom et aucune règle syntaxique seule ne suffit à le garantir. L'alternative passif/état résultant demeure non sélectionnée par conception.

**Verdict : `F10G_FR_PASSIVE_ROLES_PARTIAL`** ; liens patient/agent candidats traçables et contrôles fail-closed PASS ; distinction agent/instrument et sélection des rôles non généralisées.


## F10e re-evaluation after F10g (2026-11-19)

### Benchmark identity and method

The original 30-row F10e matrix above was reused without changing inputs or its PASS/PARTIAL/FAIL/HOLD rubric. It contains 15 FR and 15 EN rows. Exact input fingerprint (row number, language, phrase; UTF-8): `f2fc8cd3bd7a7b5e8c88ecf85b93296ed869ce36af7682e2c8f27bfdd4a44472`. Fingerprint including the original observation/criterion column: `8e1d62c943e4229c70ddeb3f9c7879300c7b873bde197a94c9e00e0c09325b25`.

The real `parse_utterance(text, language=...)` was called for every row in the main worktree. The existing isolated F10 harness configured the pinned corpus read-only; corpus SHA-256 was `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`. This was a direct parser benchmark, not an HTTP/runtime test. Parser status alone was not treated as the benchmark verdict. The exact phrase for each row is the unchanged phrase in the original matrix above.

### Row-by-row results

`Previous` is the post-R1/R2/F10f score recorded above (14 PASS, 13 PARTIAL, 0 FAIL, 3 HOLD). Current PASS permits a correctly represented candidate relation when alternatives remain explicit and unselected; it does not mean semantic role selection or a verified fact.

| # | Previous -> current | Current parse evidence / remaining cause |
|---:|---|---|
| 1 | PARTIAL -> PARTIAL | `admirer`; subject and direct object found. Lexical nominal remains unresolved. |
| 2 | PASS -> PASS | `vendre`; subject, negation, compound form and direct object preserved. |
| 3 | PARTIAL -> PARTIAL | `recevoir`; relative subject and preposed-object gap link present. Remaining unresolved nominal/evidence prevents full row closure. |
| 4 | PARTIAL -> PARTIAL | `choisir`; relative subject and preposed-object gap link present. Main clause is a fragment; no clause is invented. |
| 5 | PARTIAL -> PASS | `livrer`; patient candidate group, `par` PP and complement GN are linked. Passive-event vs result-state remains explicit and unselected; agent candidate is conditional, `verified_fact=false`. |
| 6 | PASS -> PASS | `rester`; state/complement alternative retained; no spurious independent `fermer` predicate. |
| 7 | PARTIAL -> PARTIAL | `preter`; subject and direct object found; recipient/COI role for the `a` complement unresolved. |
| 8 | PARTIAL -> PARTIAL | `penser`; subject found; role of the `a` complement unresolved. |
| 9 | PASS -> PASS | `dormir`; subject and intransitive predicate present. |
| 10 | PARTIAL -> PARTIAL | `calmer`; subject, participle and `par` PP found; passive vs state/attribute and agent role not selected. |
| 11 | PASS -> PASS | `voir`; subject, compound form and direct object present. |
| 12 | PARTIAL -> PARTIAL | `prendre`; relative preposed-object structure present; surrounding clause/context incomplete. |
| 13 | PARTIAL -> PARTIAL | `ecrire`; subject found; role of the `a` complement unresolved. |
| 14 | PASS -> PASS | `poursuivre`; subject, predicate and direct object present. |
| 15 | PARTIAL -> PARTIAL | `choisir`; coordinated subject and direct object present; one subject nominal remains unresolved. |
| 16 | HOLD -> HOLD | `english_subject_not_recognized`; lexical evidence is insufficient to establish the subject. |
| 17 | HOLD -> HOLD | English subject is not established from available lexical evidence; no passive roles inferred. |
| 18 | PASS -> PASS | `open`; perfect passive, patient and agent source-bound relations retained. |
| 19 | PASS -> PASS | `close`; passive patient and explicit agent retained. |
| 20 | PASS -> PASS | `pack`; progressive passive chain and roles retained. |
| 21 | PASS -> PASS | `pack`; active subject and direct object retained. |
| 22 | PASS -> PASS | `eat`; past perfect, subject and direct object retained. |
| 23 | PASS -> PASS | Copular subject and attribute; no passive patient invented. |
| 24 | PASS -> PASS | `arrive`; temporal adjunct retained; no direct object/patient (`F10e-R1`). |
| 25 | PARTIAL -> PARTIAL | `send` and subject recognized; arguments unresolved. No `give` frame generalized to `send`. |
| 26 | HOLD -> HOLD | `VERBAL_CHAIN_UNRESOLVED`; no argument roles fabricated. |
| 27 | PARTIAL -> PARTIAL | `offer` and subject recognized; nominal arguments unresolved; no unverified ditransitive frame applied. |
| 28 | PASS -> PASS | `open`; subject, negation, base-form verb and direct object preserved. |
| 29 | PASS -> PASS | `sing`; plural subject and progressive structure preserved; no forced alternative selection. |
| 30 | PARTIAL -> PARTIAL | Relative verb/subject recognized; main predicate and clause linkage remain unresolved. |

### Scores and cause ranking

| Measure | Previous | After F10g |
|---|---:|---:|
| PASS | 14/30 (46.7%) | 15/30 (50.0%) |
| PARTIAL | 13/30 | 12/30 |
| FAIL | 0/30 | 0/30 |
| HOLD | 3/30 | 3/30 |
| PASS + PARTIAL | 27/30 (90.0%) | 27/30 (90.0%) |
| Strict PASS excluding HOLD | 14/27 (51.9%) | 15/27 (55.6%) |

Useful-analysis rate is unchanged: F10g improved completeness and traceability of passive role candidates in row 5 without selecting an interpretation. No prior FAIL reappeared. Strict PASS improved by one row; this is an evaluation classification grounded in newly linked source-bound candidate references, not a rubric change. It remains a constructed 30-item sample, not a general accuracy estimate.

Remaining causes, ordered by repeated impact:

1. **Argument valency/dependency typing:** rows 7, 8 and 13 retain `a` complements as oblique but cannot establish recipient/COI roles from the current parser contract. Row 10 also retains an unresolved `par` role and passive/state alternative.
2. **Lexical evidence:** rows 1 and 15 retain unresolved nominals; English rows 16-17 remain HOLD rather than guessed.
3. **Clause/dependency completeness:** rows 4 and 12 are relative fragments; row 30 does not fully link relative and matrix clauses.
4. **Argument frame evidence:** rows 25 and 27 retain unresolved arguments; row 26 has no resolved verb chain. No new frames are inferred for `send`, `show` or `offer`.
5. **Residual local uncertainty:** rows 3 and 10 retain unresolved evidence/role distinctions rather than promoting a candidate to fact.

### Next single correction proposal

**F10h proposal: source-bound French `a`-complement valency typing for the three already observed predicates `preter`, `penser a` and `ecrire a`.** First produce RED tests for rows 7, 8 and 13 against existing lexical valency evidence; emit typed indirect-object/recipient candidates only when that evidence exists, preserve the original PP and provenance, and leave the selected role null where the frame does not decide it. Include an unrelated `a`-PP negative control. Do not change English frames or the unresolved passive/attribute policy in that lot.

### Scope and integrity

No producer, test, corpus, pin, authority or runtime code was modified for this reevaluation. Only this report was appended. `lexicon.db` SHA-256 remained `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`; no SQLite sidecar was found. Final benchmark score: `15 PASS / 12 PARTIAL / 0 FAIL / 3 HOLD`.


## F10h - French `a` complement typing (2026-11-19)

### Scope and before/after evidence

The original F10e benchmark was replayed from its existing 30-row table: 15 FR and 15 EN. Input rows and original criteria are unchanged. The tab-separated fingerprints recorded by the prior evaluation reproduce exactly:

- row/language/phrase: `f2fc8cd3bd7a7b5e8c88ecf85b93296ed869ce36af7682e2c8f27bfdd4a44472`
- row/language/phrase/original criterion: `8e1d62c943e4229c70ddeb3f9c7879300c7b873bde197a94c9e00e0c09325b25`

Before F10h, post-F10g results were 15 PASS / 12 PARTIAL / 0 FAIL / 3 HOLD. The actual French parser now emits source-bound `INDIRECT_OBJECT` dependencies for the three benchmark constructions previously missing them:

- Row 7, `preter` with an existing direct object and `a` NP: the PP remains, the NP receives an indirect-object dependency, and `RECIPIENT` remains an unselected syntactic/semantic candidate.
- Row 8, `penser a` NP: indirect-object relation is exposed; no separate semantic theme interpretation is selected.
- Row 13, `ecrire a` NP: indirect-object dependency and an unselected recipient candidate are exposed.

The unknown identity of proper-name mentions remains explicitly unresolved, but does not erase their source-bound grammatical positions. Under the unchanged row criteria, those three rows move from PARTIAL to PASS. They are grammatical-structure PASS results, not verified semantic facts.

### F10h rule and controls

The isolated RED was 3 FAIL / 9 PASS: each of the three positive rows lacked its requested typed relation; all nine negative controls already remained unresolved or preserved their existing structure. The bounded helper in `app/semantic/lattice/french_grammar.py` types only `preter a` when a preceding direct object exists, `penser a`, and `ecrire a`. It keeps the PP and source spans, adds an `INDIRECT_OBJECT` dependency, leaves role selection false, and keeps `verified_fact=false`, `execution_authorized=false`, `memory_write=false`, and `decision_authority=KX108_ONLY`.

The nine negative controls remain non-generalized: `travailler a Paris`, `tenir a cette promesse`, `ecrire avec un stylo`, `parler avec prudence`, `ecrire` without a complement, `Paul invite Marie`, `Marie parle a Paul`, `Paul donne un livre a Marie`, and `Nora prete a Paul` without a direct object. They receive no new frame-specific relation. In particular, no general `a` mapping and no valency transfer to `donner` were introduced.

### F10e matrix, unchanged rows and criteria

`Previous` is the post-F10g result. The benchmark input is the exact row in the original matrix above; the evidence column records the current parser result and the reason for any remaining non-PASS status.

| # | Previous -> current | Current evidence / remaining limit |
|---:|---|---|
| 1 | PARTIAL -> PARTIAL | `admirer`, subject and direct object; a nominal remains lexically unresolved. |
| 2 | PASS -> PASS | `vendre`, subject, negation, compound form and direct object retained. |
| 3 | PARTIAL -> PARTIAL | Relative subject and preposed-object link; residual nominal evidence unresolved. |
| 4 | PARTIAL -> PARTIAL | Relative subject and object-gap link; fragment remains partial, no matrix clause invented. |
| 5 | PASS -> PASS | Passive-event/result-state alternatives and source-bound patient/agent candidates retained, unselected. |
| 6 | PASS -> PASS | `rester` plus unresolved predicative complement; no independent `fermer` event. |
| 7 | PARTIAL -> PASS | `preter` subject/DO plus typed indirect-object dependency; recipient candidate unselected; proper-name identities unresolved. |
| 8 | PARTIAL -> PASS | `penser` subject plus typed indirect-object dependency; semantic interpretation remains unselected. |
| 9 | PASS -> PASS | `dormir` with subject and intransitive predicate. |
| 10 | PARTIAL -> PARTIAL | `calmer` and `par` PP present; passive/state and agent interpretation not selected. |
| 11 | PASS -> PASS | `voir`, subject, compound form and direct object retained. |
| 12 | PARTIAL -> PARTIAL | Relative preposed-object relation present; surrounding clause/context incomplete. |
| 13 | PARTIAL -> PASS | `ecrire` plus typed indirect-object dependency and recipient candidate; candidate remains unselected. |
| 14 | PASS -> PASS | `poursuivre`, subject, predicate and direct object retained. |
| 15 | PARTIAL -> PARTIAL | Coordinated subject and object retained; one nominal identity unresolved. |
| 16 | HOLD -> HOLD | English subject lacks sufficient lexical evidence. |
| 17 | HOLD -> HOLD | English subject lacks sufficient lexical evidence; passive roles are not guessed. |
| 18 | PASS -> PASS | Perfect passive with source-bound patient and agent relations. |
| 19 | PASS -> PASS | Simple passive with source-bound patient and agent relations. |
| 20 | PASS -> PASS | Progressive passive chain and roles retained. |
| 21 | PASS -> PASS | Active subject and direct object retained. |
| 22 | PASS -> PASS | Past perfect, subject and direct object retained. |
| 23 | PASS -> PASS | Copular subject and attribute; no passive patient invented. |
| 24 | PASS -> PASS | `arrive`; `yesterday` is not projected as direct object/patient. |
| 25 | PARTIAL -> PARTIAL | `send` arguments remain unresolved; no unverified valency frame added. |
| 26 | HOLD -> HOLD | `show` verbal chain remains unresolved. |
| 27 | PARTIAL -> PARTIAL | `offer` arguments remain unresolved; no unverified frame added. |
| 28 | PASS -> PASS | Negation, auxiliary and direct object retained. |
| 29 | PASS -> PASS | Plural subject and progressive structure retained. |
| 30 | PARTIAL -> PARTIAL | Relative predicate is recognized; matrix/relative clause linkage remains incomplete. |

Updated sample totals: **18 PASS / 9 PARTIAL / 0 FAIL / 3 HOLD**. Strict PASS is 18/30 (60.0%), or 18/27 (66.7%) excluding HOLD; PASS+PARTIAL is 27/30 (90.0%). These are sample results, not a general accuracy estimate. No FAIL remains in this fixed matrix; the three HOLD rows remain excluded from positive evidence.

### Tests, integrity, and limits

- F10h isolated RED: 3 FAIL / 9 PASS. F10h isolated GREEN: 12 PASS / 0 FAIL.
- F10a-F10h focused regression selection: 75 PASS / 0 FAIL.
- Broader linguistic regression selection (F10a-F10h plus F5-F8 and F1-F4 analysis/realization suites): 210 PASS / 0 FAIL.
- `git diff --check`: PASS. No parser authority, memory, corpus, pin, or language-routing changes intended by F10h.
- Corpus `lexicon.db` SHA-256 remains `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`; no SQLite sidecar was found.

Remaining uncertainty: this patch does not infer a semantic theme for `penser a`, nor does it authenticate proper-name identities. It does not generalize to other verbs or to every `a`-phrase. Passive/state ambiguity, relative-clause completeness, and English `send`/`show`/`offer` valency remain open.

**Verdict: `F10H_BOUNDED_A_COMPLEMENTS_PASS` for the three bounded grammatical constructions and their negative controls.** The overall F10 grammar remains partial. The next single decision is whether to admit additional verb-specific `a` valency frames, each backed by an admissible construction contract, without broadening the preposition-wide rule.


## F10i - Bounded English ditransitive frames for `show` and `offer` (2026-11-19)

### Protection, source state, and corpus evidence

Main worktree branch/HEAD before admission: `codex/brody-p6-r1-resource-audit-20261106` / `9962f2c06852cedbf5c3849b7684591963801b36`. The parser already contained WIP from prior F10 work; its exact pre-F10i SHA-256 was `06bfdf152cb994180ffc9b49fe8701d822b00c34853616b290dc834b492bdb36`. The F10d test and report were existing WIP and were preserved. `.claude/context/PROTECTED_SCOPE.md` SHA-256 was `f6b7cdf3af90bbf59cc63b44dd6cfced100dfa98ca5ff1157fc21793338eb7fb`; it does not protect `english_grammar.py` or the F10i test. The isolated parser was built from the exact current WIP bytes, and the main source SHA still matched before patch admission. No other WIP was reset or replaced.

The pinned read-only corpus identity remained `READY`, database SHA-256 `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`. Its morphology rows attest `showed` -> `show` (past indicative), `offered` -> `offer` (past indicative and past participle), and noun readings for `drawing` and `ticket`. `Emma` has a singular noun reading; `Noah` has no lexical entry. The corpus schema/rows used here provide lexical forms and morphology, not verb valency. The new construction rule is grammar-side and does not claim corpus-provided valency. The isolated worktree used a same-file hard link to the verified DB, not a DB copy; SQLite access was read-only and the DB hash stayed unchanged.

### RED, bounded correction, and GREEN

With the real corpus available, the initial F10i tests reproduced **5 FAIL / 3 PASS**. The five failures were the four ditransitive positive constructions plus the single-object `show` construction. The real parser either returned `VERBAL_CHAIN_UNRESOLVED` for the `Noah` subject, left `offer` arguments unresolved, or failed to expose the specified show/offer roles. The three controls already refused false roles for `offer a ticket`, `show up`, and `offer to help`.

The isolated patch adds an allowlist for only `show` and `offer`, alongside the existing `give` rule:

- Double-object order: first NP is an `INDIRECT_OBJECT` recipient candidate; second NP is the `DIRECT_OBJECT` theme.
- `to` order: first NP is the `DIRECT_OBJECT` theme; NP after `to` is a `RECIPIENT` candidate.
- Single-object `show`/`offer` keeps only the direct object.
- A corpus-unattested capitalized name in these bounded positions is retained as a source-bound nominal candidate, while its token remains lexically `UNKNOWN`, identity `UNVERIFIED`, and an `UNATTESTED_NOMINAL_IDENTITY` remains in the output. This is not a name dictionary or identity assertion.
- `show up` receives no direct-object or recipient role; its particle/complement remains unresolved. `offer to help` receives no recipient or direct object; the infinitival complement remains unresolved.

Every recipient has `role_selected=false` and `semantic_resolution=false`; spans are sliced from the exact input. All outputs retain `KX108_ONLY`, `verified_fact=false`, and no memory write or emitted action. The RED tests became **8 PASS / 0 FAIL** in isolation. No frame was added for `send`, `tell`, `give` beyond its existing F10d implementation, or any other verb.

### F10e benchmark replay

The original 30 rows (15 FR / 15 EN) and criteria were replayed unchanged. Both prior tab-separated fingerprints reproduce: input rows `f2fc8cd3bd7a7b5e8c88ecf85b93296ed869ce36af7682e2c8f27bfdd4a44472`; input plus criterion `8e1d62c943e4229c70ddeb3f9c7879300c7b873bde197a94c9e00e0c09325b25`. The table below compares the post-F10h statuses to this replay; unchanged rows use the original row evidence and criteria above.

| # | Previous -> current | Current benchmark evidence |
|---:|---|---|
| 1 | PARTIAL -> PARTIAL | Existing lexical nominal uncertainty remains. |
| 2 | PASS -> PASS | No change; prior subject, negation, compound form and object evidence retained. |
| 3 | PARTIAL -> PARTIAL | Relative/object-gap evidence remains incomplete. |
| 4 | PARTIAL -> PARTIAL | Relative fragment remains partial. |
| 5 | PASS -> PASS | Passive/event-state alternatives and unselected candidates remain. |
| 6 | PASS -> PASS | `rester` complement remains non-eventive; no `fermer` predicate added. |
| 7 | PASS -> PASS | F10h `preter` indirect-object relation remains. |
| 8 | PASS -> PASS | F10h `penser a` indirect-object relation remains. |
| 9 | PASS -> PASS | No change; intransitive structure retained. |
| 10 | PARTIAL -> PARTIAL | Passive/state and `par` role remain unresolved. |
| 11 | PASS -> PASS | No change; compound form and object retained. |
| 12 | PARTIAL -> PARTIAL | Relative/object-gap context remains incomplete. |
| 13 | PASS -> PASS | F10h `ecrire a` indirect-object relation remains. |
| 14 | PASS -> PASS | No change; subject, predicate and object retained. |
| 15 | PARTIAL -> PARTIAL | Coordinated subject retained; nominal identity remains unresolved. |
| 16 | HOLD -> HOLD | Subject lacks sufficient lexical evidence. |
| 17 | HOLD -> HOLD | Subject lacks sufficient lexical evidence; passive roles are not guessed. |
| 18 | PASS -> PASS | No change; perfect passive source-bound roles retained. |
| 19 | PASS -> PASS | No change; passive roles retained. |
| 20 | PASS -> PASS | No change; progressive passive roles retained. |
| 21 | PASS -> PASS | No change; active subject/object retained. |
| 22 | PASS -> PASS | No change; past perfect subject/object retained. |
| 23 | PASS -> PASS | No change; copular attribute is not made passive. |
| 24 | PASS -> PASS | No change; `yesterday` is not a direct object. |
| 25 | PARTIAL -> PARTIAL | `send` valency remains unresolved; no frame generalized. |
| 26 | HOLD -> PASS | `show`; source-bound subject candidate, direct-object theme and indirect-object recipient are present. `Noah` identity stays unverified; raw parser status remains PARTIAL for that explicit unknown. |
| 27 | PARTIAL -> PASS | `offer`; direct-object theme and indirect-object recipient are present. `Noah` identity stays unverified; raw parser status remains PARTIAL for that explicit unknown. |
| 28 | PASS -> PASS | No change; negation, auxiliary and direct object retained. |
| 29 | PASS -> PASS | No change; plural subject and progressive structure retained. |
| 30 | PARTIAL -> PARTIAL | Relative/matrix clause linkage remains incomplete. |

Updated benchmark total: **20 PASS / 8 PARTIAL / 0 FAIL / 2 HOLD**, versus post-F10h **18 PASS / 9 PARTIAL / 0 FAIL / 3 HOLD**. Strict PASS is 20/30 (66.7%); PASS+PARTIAL is 28/30 (93.3%); PASS excluding HOLD is 20/28 (71.4%). Rows 26-27 score PASS for the benchmark's grammatical relation criterion, not entity authentication: their runtime analysis remains PARTIAL with the unknown name explicitly surfaced. The two remaining HOLD rows are 16-17. Other partials retain the relative-clause, passive-role, nominal-identity, or unlicensed-valency limits noted in the original benchmark.

### Validation and disposition

- F10i isolated RED: 5 FAIL / 3 PASS; after patch: 8 PASS / 0 FAIL.
- Isolated expanded linguistic regression set (F10a-F10i plus F5-F8 and F1-F4 analysis/realization suites): **218 PASS / 0 FAIL**.
- Same expanded set after main admission: **218 PASS / 0 FAIL**. The existing F10d `give` and F10e `send` controls pass.
- `git diff --check` on F10i code/test: PASS. Corpus SHA unchanged; no SQLite sidecar was found.
- Main parser SHA after F10i: `6274713a1aa95fe06ef6d921832508f65615861046a0e876bca1924f0b41b452`. No commit, push, merge or deployment.

**Verdict: `F10I_EN_SHOW_OFFER_PASS`** for the bounded grammatical constructions and listed controls. Their source-bound subject/theme/recipient roles are exposed and all lexical identity uncertainty is retained; the parser-level status remains PARTIAL for the unattested `Noah` mention. Overall F10 grammar remains partial.

**Next single priority:** evaluate `send` as a separate verb-specific ditransitive frame with its own RED tests and negative controls; do not transfer `show`/`offer` valency automatically.


## F10j ? HOLD anglais #16?17 et jeu ind?pendant de g?n?ralisation (2026-11-19)

### ?tat, protections et reproductibilit?

Le principal est rest? sur la branche `codex/brody-p6-r1-resource-audit-20261106`, HEAD `9962f2c06852cedbf5c3849b7684591963801b36`. La protection `.claude/context/PROTECTED_SCOPE.md` (SHA-256 `f6b7cdf3af90bbf59cc63b44dd6cfced100dfa98ca5ff1157fc21793338eb7fb`) ne couvre pas `app/semantic/lattice/english_grammar.py`, les tests linguistiques ni ce rapport. Le SHA du parseur principal est rest? `6274713a1aa95fe06ef6d921832508f65615861046a0e876bca1924f0b41b452`; aucun changement producteur n?a ?t? admis.

Les essais ont utilis? la copie isol?e `C:\Users\Aubin\source\obsidia-brody-f10i-isolated-20261119`, dont le parseur final correspond octet pour octet au principal. Le corpus a ?t? lu en `mode=ro&immutable=1`, SHA-256 `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`. Aucun corpus, pin ou manifeste n?a ?t? modifi?.

### Causes exactes des deux HOLD

| Ligne | Entr?e | Preuve lexicale ?pingl?e | Premi?re rupture | Conclusion |
|---:|---|---|---|---|
| 16 | `The actors mailed the invitations.` | `mailed` est attest? par UniMorph comme verbe indicatif pass?, participe pass? et adjectif. `actor` et `actors` n?ont aucune entr?e. `invitation` existe seulement au singulier nominal; `invitations` n?a aucune entr?e. | `nominal_extent` ne trouve pas de t?te nominale pour `actors`; `nominal_subject_extent` ?choue, puis le parseur retourne `SUBJECT_UNRESOLVED` avant de construire la cha?ne `mail`. | **HOLD justifi?.** Aucun lemme `actor`, nombre pluriel ou identit? n?est fabriqu?. La nominalit? structurale possible apr?s `the` ne suffit pas au contrat courant, qui conserve le garde n?gatif des t?tes nominales non attest?es.
| 17 | `The packages were opened by Emma.` | `packages` est attest? seulement comme verbe `package`, pr?sent 3sg. `package` existe comme nom singulier, mais aucun nom pluriel `packages` n?est attest?. `opened` est attest? comme pass? et participe pass?; `Emma` comme nom singulier. | La forme `packages` n?a pas de lecture nominale de surface. `nominal_extent` et `nominal_subject_extent` ne construisent donc pas de sujet; le retour `SUBJECT_UNRESOLVED` intervient avant l?analyse passive et l?attachement de `by Emma`. | **HOLD justifi?.** Le parseur n?inf?re ni nom pluriel, ni patient, ni agent ? partir d?une forme concurrente verbale.

Le sch?ma `inflections` contient surface, lemme, langue, POS, traits morphologiques et source, sans champ de valence. Les entr?es de `mail` ne fournissent donc pas de preuve de cadre argumental. Aucun fait ou cadre de `mail` n?a ?t? ajout?.

### Prototypes ?valu?s puis rejet?s

Un prototype isol? d?rivant syst?matiquement les noms pluriels r?guliers en `-s` depuis un singulier attest? a ?t? rejet?. Il faisait ?chouer les gardes existants `test_f10e_missing_subject_noun_does_not_promote_auxiliary_to_subject` (`The books were being carried by John.`) et `test_f10e_preposition_in_by_phrase_is_not_fallback_subject_or_predicate` (`The windows are closed by Sam.`). Ces ?checs d?montrent que la d?rivation propos?e ?largit la politique de reconnaissance au-del? des preuves admises. Une variante r?duite qui cr?ait un GN inconnu uniquement pour un token ayant aussi une lecture verbale ?chouait encore au premier garde. Aucun de ces prototypes n?a ?t? conserv? dans le parseur final.

Tests de diagnostic finaux : 5 PASS v?rifiant les deux HOLD, l?absence de lemme artificiel, le refus de promouvoir un pluriel inconnu sans d?terminant et l?ex?cution du jeu ind?pendant. La suite cibl?e F10a?F10i (218 tests d?j? ?tablis), plus ces cinq tests F10j, donne **223 PASS / 0 FAIL** dans la copie isol?e. Pas de changement de code producteur; les 218 assertions ant?rieures restent inchang?es.

### Rejeu du benchmark F10e original

Les 30 lignes et crit?res stock?s dans la matrice existante ont ?t? rejou?s sans modification. Les empreintes tabul?es se reproduisent exactement : lignes/langue/phrase `f2fc8cd3bd7a7b5e8c88ecf85b93296ed869ce36af7682e2c8f27bfdd4a44472`; lignes/langue/phrase/crit?re `8e1d62c943e4229c70ddeb3f9c7879300c7b873bde197a94c9e00e0c09325b25`. R?sultat courant : **20 PASS / 8 PARTIAL / 0 FAIL / 2 HOLD**. Les lignes 16 et 17 demeurent HOLD pour les causes ci-dessus; aucun crit?re n?a chang?. Le statut F10i `send` de la ligne 25 reste PARTIAL, arguments non r?solus.

### Jeu ind?pendant de 30 phrases

Le jeu a ?t? fig? avant toute tentative de correction, contient 15 phrases FR et 15 EN, et ne reprend aucune des phrases F10e ni les entr?es #16?17. Fixture : `tests/fixtures/native_grammar_f10j_independent_v1.json`, SHA-256 `cb7635082b9117cf58b2faea9d2e23db0c03883a2c121fd641c0ec236d925b3e`. Test de passage r?el : `tests/test_native_grammar_f10j.py`, SHA-256 `cf0188856bdb42a0e542ea8e4bb75ab6643e22933db26372cdccf5e0ffdd685f`. Le tableau applique les annotations fix?es dans cette fixture et une revue grammaticale des d?pendances visibles; aucun de ces exemples n?a servi ? concevoir un patch. Le PP de `to the judge` est not? PARTIAL apr?s revue car il dispara?t de la sortie.

| ID | Langue | Phrase ind?pendante | R?sultat | Cause / preuve |
|---|:---:|---|:---:|---|
| FR01 | FR | Les artistes peignent un mur. | FAIL | Lemme renvoy? peigner au lieu de peindre. |
| FR02 | FR | La voisine prépare le dîner. | FAIL | Un second pr?dicat dîner est cr?? dans le groupe objet. |
| FR03 | FR | Un cheval traverse le champ. | PASS | Sujet, pr?dicat traverser et COD concordent. |
| FR04 | FR | Les touristes visitent le musée. | PASS | Sujet, pr?dicat visiter et COD concordent. |
| FR05 | FR | Le facteur distribue les journaux. | PASS | Sujet, pr?dicat distribuer et COD concordent. |
| FR06 | FR | Le colis semble intact. | FAIL | Attribut intact projet? comme COD. |
| FR07 | FR | Les enfants jouaient dans le jardin. | PARTIAL | Sujet et pr?dicat pr?sents; le groupe pr?positionnel dans le jardin reste incomplet. |
| FR08 | FR | Une amie n'a pas répondu. | PASS | N?gation et forme compos?e de r?pondre reconnues. |
| FR09 | FR | Les fenêtres seront réparées par Léa. | PARTIAL | Sujet et participe pr?sents; la cha?ne passive future et l?agent ne sont pas reli?s. |
| FR10 | FR | Le dossier a été relu par Marc. | PARTIAL | Sujet et participe pr?sents; la cha?ne passive compos?e et l?agent ne sont pas reli?s. |
| FR11 | FR | Cette équipe gagne le match. | PASS | Sujet, pr?dicat gagner et COD concordent. |
| FR12 | FR | Les élèves ont rangé leurs cahiers. | PASS | Sujet, temps compos?, pr?dicat ranger et COD concordent. |
| FR13 | FR | Le témoin parlera au juge. | FAIL | Le groupe au juge est projet? en COD; aucun typage COI n?est ?tabli. |
| FR14 | FR | Les valises attendent près de la porte. | FAIL | Le marqueur pr?s est projet? en COD au lieu d?un compl?ment pr?positionnel. |
| FR15 | FR | La musique paraît calme. | FAIL | L?attribut calme est projet? en COD. |
| EN01 | EN | The artists painted a mural. | HOLD | painted n?a pas d?analyse verbale dans la ressource; aucun groupe verbal n?est construit. |
| EN02 | EN | A neighbor prepared dinner. | PASS | Sujet, pr?dicat prepare et objet dinner concordent. |
| EN03 | EN | A horse crossed the field. | PASS | Sujet, pr?dicat cross et objet field concordent. |
| EN04 | EN | The tourists visited the museum. | PASS | Sujet, pr?dicat visit et objet museum concordent. |
| EN05 | EN | The mail carrier delivered the newspapers. | HOLD | delivered et newspapers sont absents; le sujet nominal compos? n?est pas form?. |
| EN06 | EN | The package seems intact. | HOLD | seems est absent comme forme verbale; le parseur ne forme pas la proposition copulative. |
| EN07 | EN | The children played in the garden. | FAIL | Lemme playe produit pour played au lieu de play. |
| EN08 | EN | An old friend did not answer. | FAIL | Le sujet est tronqu? ? An old; friend n?est pas int?gr? au GN. |
| EN09 | EN | The windows will be repaired by Leah. | HOLD | windows, be et Leah ne sont pas attest?s aux formes requises; la cha?ne passive future ne se construit pas. |
| EN10 | EN | The report was reviewed by Mark. | PASS | Passif reviewed; sujet patient et agent Mark conserv?s. |
| EN11 | EN | This team wins the match. | PASS | Sujet, pr?dicat win et COD concordent. |
| EN12 | EN | The students have arranged their notebooks. | PARTIAL | Sujet et present perfect reconnus; their notebooks n?est pas construit en objet. |
| EN13 | EN | The witness will speak to the judge. | PARTIAL | Sujet et pr?dicat speak reconnus; le PP to the judge n?est pas conserv?. |
| EN14 | EN | The suitcases are waiting near the door. | HOLD | Sujet et forme waiting sont attest?s, mais are waiting near the door ne produit pas de cha?ne progressive. |
| EN15 | EN | The music sounds calm. | FAIL | Attribut calm projet? comme COD. |

Mesure du jeu ind?pendant : **11 PASS / 5 PARTIAL / 9 FAIL / 5 HOLD**. R?ussite stricte : 11/30 (**36,7 %**); PASS+PARTIAL : 16/30 (**53,3 %**). Ce score est propre ? ce jeu distinct et ne s?additionne pas aux 30 lignes F10e. Les r?sultats montrent notamment une confusion de lemme sur `played`, des t?tes de GN mal d?limit?es, des attributs ou PP projet?s comme COD, des passifs incomplets et des formes lexicales absentes.

### D?cision de suite

`send` ne justifie pas encore un lot producteur F10k : la morphologie et les sens WordNet de `send` sont pr?sents, mais les tables ?pingl?es ne portent aucune valence ou cadre syntaxique. Un ajout de frame serait donc une connaissance non justifi?e. **Prochaine priorit? unique :** traiter le d?faut ind?pendant `The suitcases are waiting near the door.` dans la branche progressive de `english_grammar.py`; `suitcases`, `are` et les analyses participiales de `waiting` sont attest?s, mais la cha?ne progressive est abandonn?e quand le PP final suit. Le correctif devra pr?server toutes les analyses de `waiting` et garder `near the door` distinct d?un COD.

**Verdict F10j : `F10J_PARTIAL`.** Les deux HOLD historiques ne sont pas convertis en PASS : #16 reste lexicalement non d?montrable; #17 dispose d?indices morphologiques concurrents, mais aucune analyse nominale plurielle admissible. Aucune modification KX108, m?moire, valence, corpus, Qwen, Graphiti ou Neo4j; aucun commit, push ou d?ploiement.


## F10k - English progressive chain with a prepositional phrase (2026-11-19)

### Defect and evidence

The real parser was replayed with `language="en"` and the pinned corpus in read-only mode. In the `be` branch, the parser treated the final token of the clause as the possible attribute or participle. Thus, in `Emma is waiting near the door`, it inspected `door`, found no adjective/participle reading, and dropped the chain. The same selection failed for `Emma is opening the door` and under negation. In `The suitcases are waiting near the door`, `suitcases` is attested as a plural noun; the subject was not the cause. The first break was participle selection, followed by the lack of a generic projection for the final PP.

Corpus readings: `suitcases` -> plural noun `suitcase` and a distinct verb reading; `are` -> auxiliary `be`; `waiting` -> present participles `wait` and `waite` plus a noun reading; `opening` -> present participle `open` plus adjective and noun readings; `door` -> singular noun. None of this evidence supplies valency for `wait`.

### Isolated fix, then admission

In `english_grammar.py`, the `be` branch now locates an attested present participle after the auxiliary and uses its token span, without requiring it to be the last word. Concurrent analyses of `waiting` remain (`lemma_candidates=["wait", "waite"]`); no lemma is selected. `near` is recognized as a preposition in this context, and an overt preposition followed by a supported NP is projected as a generic `OBLIQUE` PP, without a valency or governed semantic-role claim. A proper name without a lowercase lexical entry, such as `Noah`, remains a source-bound candidate with unresolved identity. Existing `by` and recipient markers are not duplicated; infinitival `to` is not converted into a nominal PP. A trailing PP no longer prevents retaining an adjacent attested direct object such as `the door` after `opening`.

The initial RED reproduced **6 FAIL / 2 PASS** across the eight checks. After the patch: **8 PASS / 0 FAIL**. The expanded isolated suite produced **257 PASS / 0 FAIL**: 249 tests from the targeted linguistic regression files, including the previously acquired 223-test scope, plus 8 F10k tests. After admission, the main worktree tests available there produced **252 PASS / 0 FAIL**; the five F10j diagnostic tests remain only in the isolated copy. `git diff --check` passes; historical test expectations were not changed.

| Input | Executed result |
|---|---|
| `The suitcases are waiting near the door.` | Progressive; attested plural subject; PP `near the door`; no direct object. |
| `Emma is waiting near the door.` | Progressive; oblique PP retained; no direct object. |
| `Emma is waiting.` | Progressive without PP remains supported. |
| `Emma is waiting for Noah.` | Progressive and source-bound PP; `Noah` identity remains unresolved; no direct object. |
| `Emma is opening the door.` | Progressive; attested direct object `the door` retained. |
| `Emma is not waiting near the door.` | Negation, progressive and PP retained; no direct object. |
| `The door is opened by Emma.` | Simple passive, patient and agent retained; not reclassified as progressive/oblique. |

All tested outputs preserve `verified_fact=false` and `KX108_ONLY`. The negative control `The flarnix are waiting near the door` still receives no fabricated subject or chain.

### Fingerprints and scope

The patch was developed in `C:\Users\Aubin\source\obsidia-brody-f10k-isolated-20261119`, copied from the exact current WIP sources. Before admission, the main parser SHA-256 was `6274713a1aa95fe06ef6d921832508f65615861046a0e876bca1924f0b41b452`; `.claude/context/PROTECTED_SCOPE.md` does not cover this path. After admission, main and isolated parser SHA-256 match: `f2b2d91a5301a60453a951b5975a26f8a778ed6ef853a63dd1f0a1edec47fbe4`. The new test SHA-256 is `948bfc49a53a1e16584d27dec7688b396d2d6c07b168f8c00879391b5ddf284e`. `lexicon.db` SHA-256 before and after is `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`; it remained read-only and hard-linked, with no sidecars observed. No changes were made to the corpus, KX108, memory, Qwen, Graphiti or Neo4j.

The historical F10e result remains **20 PASS / 8 PARTIAL / 0 FAIL / 2 HOLD** and was not re-scored or edited in this lot. F10j row EN14 is the exact sentence used to develop F10k; its old result remains archived, but it is no longer independent generalization evidence for later versions. No new generalization score is claimed here.

**Verdict: `F10K_PROGRESSIVE_OBLIQUE_PASS`** for the tested constructions. Limit: PPs are represented as syntactic obliques, without lexical valency or semantic interpretation; unattested nominal candidates remain uncertain.

**Next single priority:** diagnose the independent wrong lemmatization of `played` as `playe` in `The children played in the garden` (F10j EN07), without treating row EN14 as independent evidence.
