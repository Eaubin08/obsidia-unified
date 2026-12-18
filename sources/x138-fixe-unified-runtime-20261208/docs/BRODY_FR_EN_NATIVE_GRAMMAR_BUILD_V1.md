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
