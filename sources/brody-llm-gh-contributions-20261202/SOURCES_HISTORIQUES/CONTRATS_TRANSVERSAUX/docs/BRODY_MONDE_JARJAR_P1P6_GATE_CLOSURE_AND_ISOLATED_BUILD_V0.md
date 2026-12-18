# Brody / Monde / JarJar â€” P1/P6 gate closure and isolated build V0

**Mode:** VERIFY â†’ PREPARE â†’ BUILD â†’ TEST â†’ REPORT
**Governance:** KX108_ONLY / MEMORY_WRITE_HOLD / FAIL-CLOSED / NON-FREEZE
**Verdict:** `CONVERGENCE_ISOLATED_BUILD_PARTIAL`

## 1. RÃ©sultat

Les gates A et B sont fermÃ©s pour les copies isolÃ©es uniquement. Le raccordement consultatif a Ã©tÃ© construit dans deux worktrees dÃ©tachÃ©s, sans modifier le Monde ou JarJar actifs. Le feature flag est dÃ©sactivÃ© par dÃ©faut; le fallback HTTP JarJar copie lâ€™advisory uniquement dans `last_trace`.

Le build reste **PARTIAL** : le corpus morphologique P1 est absent du worktree Monde. `periphery.language.lexical_corpus.corpus_identity()` renvoie `UNAVAILABLE`; 1 test P6-I et 5 tests P1 ciblÃ©s Ã©chouent en attendant cette ressource. Aucun manifeste ni corpus nâ€™a Ã©tÃ© copiÃ© pour masquer cette limite.

## 2. Ã‰tat initial et worktrees isolÃ©s

| DÃ©pÃ´t source | Branche / HEAD au dÃ©part | WIP conservÃ© |
|---|---|---|
| Monde | `repair/brody-native-memory-cleanup-20261008` / `4f1a02be835caf9f58f7940ec188ce154c05a939` | `.local_obsidia/receipts/obsidia_terminal_receipts.jsonl` non suivi |
| JarJar | `fix/qwen-live-main-20261007` / `8fad2f434e458f8f3aa5fb7b49240c253e7d843d` | `AGENTS.md` non suivi |
| Clone P1/P6 | `codex/brody-p6-r1-resource-audit-20261106` / `05a92f0bcf1ab3570d73d2e5fa715d325cc0e133` | Trois manifestes WIP, contrat/rapport non suivis et dossiers de preuves conservÃ©s |

Worktrees dÃ©tachÃ©s crÃ©Ã©s depuis les deux HEAD sources, sans branche ni commit :

- Monde isolÃ© : `C:\Users\Aubin\Desktop\OBSIDIA_WORLDS\_codex_isolated\brody-p1p6-convergence-v0\monde`
- JarJar isolÃ© : `C:\Users\Aubin\Desktop\OBSIDIA_WORLDS\_codex_isolated\brody-p1p6-convergence-v0\jarjar`

Le staging FreeDict est hors des dÃ©pÃ´ts : `C:\Users\Aubin\AppData\Local\Obsidia\resource_staging\Brody_P1P6_Convergence_V0\freedict_fra_eng.tei`.

Les WIP des trois worktrees sources sont restÃ©s inchangÃ©s. Aucun service nâ€™a Ã©tÃ© arrÃªtÃ© ou redÃ©marrÃ©; aucun commit, push, merge ou dÃ©ploiement nâ€™a Ã©tÃ© effectuÃ©.

## 3. Gates

### Gate A â€” source exÃ©cutÃ©e : `PASS_ISOLATED`

Le processus Python neuf a Ã©tÃ© lancÃ© avec le rÃ©pertoire courant et `PYTHONPATH` fixÃ©s au worktree Monde isolÃ©. Les preuves directes de cette exÃ©cution sont :

- `apps.obsidia_api.main.__file__` rÃ©sout dans le worktree Monde isolÃ©.
- `apps.obsidia_api.routes.brody.__file__` rÃ©sout dans le mÃªme worktree.
- Lâ€™OpenAPI de lâ€™application expose `/api/brody/chat`.
- 21 modules chargÃ©s pour lâ€™application et la fermeture P1/P6 ont tous une origine sous le worktree isolÃ©.
- Le manifeste de provenance contient 19 fichiers sÃ©lectionnÃ©s, chacun avec le commit dâ€™origine et son SHA-256; aucun SHA ne diverge.

Manifeste : `monde/docs/evidence/p1p6_convergence_v0/source_manifest.json`.

Cette preuve concerne lâ€™exÃ©cution de test isolÃ©e. Elle ne prÃ©tend rien Ã©tablir sur les imports historiques du PID actif 8000.

Lâ€™appel rÃ©el de `analyze_text_with_lexical_grounding("Bonjour, Marie.", extraction)` sâ€™exÃ©cute aprÃ¨s lâ€™ajout de deux dÃ©pendances P1 manquantes dans la premiÃ¨re fermeture : `periphery/language/lexical_corpus.py`, puis `occurrence_projection.py` et ses dÃ©pendances `complement_commitment.py` et `occurrence_derivation.py`. Le manifeste fixe les origines et empreintes de ces 19 fichiers. Les 21 modules importÃ©s incluent Ã©galement les deux modules API Monde.

### Gate B â€” FreeDict : `PASS_STAGED`

La source du clone et la copie de staging ont les mÃªmes donnÃ©es :

- Source P6-E : TEI FreeDict `freedict_fra_eng`, Ã©dition `0.4.1`, franÃ§ais â†’ anglais.
- Licence dÃ©clarÃ©e par le TEI et le manifeste : GPL v2+.
- Taille source et staging : `2 691 924` octets.
- SHA-256 source et staging : `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`.
- Lâ€™extracteur P6-E existant a renvoyÃ© `SOURCE_SHA256_VERIFIED`, version `0.4.1` et le mÃªme SHA observÃ©.

Le chemin est configurable via `BRODY_FREEDICT_TEI_PATH`; aucun chemin du clone de dÃ©veloppement nâ€™est codÃ© dans le pont. Aucun tÃ©lÃ©chargement nâ€™a eu lieu. Le TEI nâ€™a pas Ã©tÃ© copiÃ© dans Monde, JarJar ou le clone source.

## 4. ImplÃ©mentation isolÃ©e

### Monde

Fichiers ajoutÃ©s ou modifiÃ©s dans le worktree isolÃ© :

- Fermeture P1/P6 de 19 modules, dont les dÃ©pendances rÃ©vÃ©lÃ©es par lâ€™exÃ©cution rÃ©elle de P1.
- `apps/obsidia_api/p1p6_advisory.py` : configuration opt-in, vÃ©rification de chemin/taille/SHA, extraction FreeDict vÃ©rifiÃ©e, appel P1â†’P6-I et rÃ©ponse fail-closed.
- `apps/obsidia_api/routes/brody.py` : ajout de lâ€™advisory uniquement au retour normal final de `/api/brody/chat`.
- `docs/evidence/p1p6_convergence_v0/source_manifest.json` : provenance des modules copiÃ©s.
- `tests/test_brody_p1p6_advisory.py`.

Le flag `BRODY_P1P6_ADVISORY_ENABLED` est inactif par dÃ©faut. Si activÃ©, le chemin prend `BRODY_FREEDICT_TEI_PATH`. Une ressource manquante ou non conforme produit un advisory `UNRESOLVED`; aucun Ã©chec dâ€™analyse nâ€™est propagÃ© dans la rÃ©ponse Brody.

La sortie OpenAPI documente le modÃ¨le facultatif `linguistic_advisory`, tout en gardant les autres propriÃ©tÃ©s dynamiques (`additionalProperties`). Aucun `response_model` filtrant nâ€™a Ã©tÃ© installÃ©; `safe_backend_response` conserve le champ et continue de rÃ©appliquer les invariants souverains.

Le calcul est limitÃ© au chemin principal normal. Les retours anticipÃ©s de capacitÃ©s, de dÃ©tection de contenu sensible et de fastpath restent inchangÃ©s et nâ€™ajoutent pas lâ€™advisory.

### JarJar

Fichiers dans le worktree isolÃ© :

- `src/jarvis/integrations/obsidia_stack_cognition.py` : sur le fallback HTTP seulement, copie du dictionnaire `linguistic_advisory` dans `last_trace` aprÃ¨s construction des champs de routage.
- `tests/test_p1p6_advisory_trace.py`.

La rÃ©ponse reste une chaÃ®ne. Lâ€™advisory nâ€™est pas envoyÃ© au provider, ne change pas le payload HTTP de requÃªte, ne modifie pas les dÃ©cisions de routage, et ne sâ€™applique pas au retour local Brody acceptÃ©. Le snapshot JarJar local et `local_brody_runtime_adapter.py` sont intacts.

### Comportement P1/P6 observÃ©

Sur `Bonjour, Marie.`, lâ€™analyse fournit des candidats lexicaux FreeDict avec rÃ©fÃ©rences dâ€™entrÃ©es, variantes, SHA et provenance; les incertitudes P6-F/G/H restent propagÃ©es. Le corpus morphologique Monde renvoie `UNAVAILABLE`, ajoutÃ© comme `P1_LEXICAL_CORPUS_UNAVAILABLE`. Les candidats restent consultatifs; aucun sens ni variante nâ€™est automatiquement sÃ©lectionnÃ©.

## 5. Tests et rÃ©sultats

Les commandes ont utilisÃ© Python 3.14, `-B`, `PYTHONDONTWRITEBYTECODE=1` et pytest sans cache. Aucun serveur vivant nâ€™a Ã©tÃ© utilisÃ©.

| Groupe | RÃ©sultat final |
|---|---:|
| Tests du helper, ressource absente, SHA invalide, FreeDict rÃ©el et OpenAPI | 6 PASS / 0 FAIL |
| TestClient HTTP isolÃ© : comparaison flag off/on et langue non prise en charge | 2 PASS / 0 FAIL |
| JarJar existant + nouveaux tests fallback/trace | 8 PASS / 0 FAIL |
| Module complet P6-I, 14 cas dans le worktree Monde | 13 PASS / 1 FAIL |
| Tests P1 structurels ciblÃ©s avec corpus Monde absent | 0 PASS / 5 FAIL / 1 cas corpus-dÃ©pendant non lancÃ© |

**Total de cas exÃ©cutÃ©s dans les groupes ci-dessus : 35 â€” 29 PASS / 6 FAIL; 1 cas a Ã©tÃ© exclu explicitement.** Les imports (21) sont un contrÃ´le sÃ©parÃ©, pas un dÃ©compte de tests.

Le cas P6-I en Ã©chec est `test_real_p1_morphological_candidates_are_not_promoted_to_verified_lemmas` : P1 nâ€™Ã©met aucun candidat morphologique pour `aime`, car sa ressource lexicale nâ€™est pas disponible dans Monde. Les cinq cas P1 Ã©chouÃ©s attendent eux aussi des analyses lexicales (formes verbales telles que `partir` ou `Ã©quilibrer`) et Ã©chouent avec corpus non disponible. Ce rÃ©sultat est une limitation de ressource dÃ©montrÃ©e, pas une raison dâ€™ajouter silencieusement la base ou ses manifestes. Les 13 autres tests P6-I passent sans modifier leurs attentes.

Le TestClient compare les mÃªmes champs de rÃ©ponse avec le flag dÃ©sactivÃ© et activÃ© : `response`, `final_answer`, autoritÃ©, readonly, mÃ©moire, action et champs provider restent identiques; seul lâ€™advisory optionnel apparaÃ®t lorsque le flag est activÃ©. Le test JarJar confirme la chaÃ®ne finale identique et la copie de lâ€™advisory dans `last_trace`. Les six tests JarJar existants passent aussi avec les deux nouveaux tests.

Le SHA de `lexicon.db` source reste `A9583D24334169B518521394EFB72F1524267B5B4A79C17FB27CE67CD38E04DD`. Les trois manifestes source sont inchangÃ©s. `corpus_identity=UNAVAILABLE` dans Monde a Ã©tÃ© vÃ©rifiÃ© explicitement; aucun corpus ou pin nâ€™a Ã©tÃ© ajoutÃ© aux worktrees isolÃ©s.

## 6. FrontiÃ¨res et Ã©tat final

- Les worktrees actifs Monde et JarJar nâ€™ont pas Ã©tÃ© modifiÃ©s.
- Les trois manifestes WIP et `lexicon.db` du clone linguistique nâ€™ont pas Ã©tÃ© modifiÃ©s.
- Aucune route ou requÃªte nâ€™a Ã©tÃ© envoyÃ©e au serveur actif.
- Aucun appel Qwen, aucune Ã©criture mÃ©moire, aucune action mÃ©tier et aucun raccordement SENS/B6/B7/KX108 nâ€™ont Ã©tÃ© ajoutÃ©s.
- Lexique 4.00 est absent de cette intÃ©gration.
- Le flag est local Ã  lâ€™environnement de processus et dÃ©sactivÃ© par dÃ©faut; aucune configuration persistante nâ€™a Ã©tÃ© Ã©crite.
- Les deltas de code restent non commitÃ©s dans les deux worktrees dÃ©tachÃ©s; aucun dÃ©ploiement nâ€™est autorisÃ© par ce rapport.

Les WIP actifs restent : Monde `?? .local_obsidia/receipts/obsidia_terminal_receipts.jsonl`, JarJar `?? AGENTS.md`, clone : trois manifestes modifiÃ©s et les preuves/rapports prÃ©existants. Le seul ajout au clone source est le prÃ©sent rapport.

## 7. Reprise et conditions de dÃ©ploiement

Les worktrees isolÃ©s et le staging sont conservÃ©s aux chemins indiquÃ©s en section 2. Pour reproduire les contrÃ´les, fixer le CWD et `PYTHONPATH` au worktree Monde, exporter `BRODY_FREEDICT_TEI_PATH` vers le staging et `BRODY_P1P6_ADVISORY_ENABLED=1`; exÃ©cuter les tests ciblÃ©s indiquÃ©s ci-dessus. Le scÃ©nario par dÃ©faut doit Ã©galement Ãªtre vÃ©rifiÃ© avec le flag absent.

Un futur dÃ©ploiement nÃ©cessite une dÃ©cision distincte sur la disponibilitÃ© du corpus morphologique P1 dans Monde. Il doit aussi utiliser un artefact P1/P6 versionnÃ©, un chemin FreeDict gÃ©rÃ© hors du clone de dÃ©veloppement, les mÃªmes tests sur sa copie candidate, puis une procÃ©dure sÃ©parÃ©e de dÃ©ploiement. Ce build nâ€™a pas prouvÃ© ni changÃ© les imports du processus actif.

**Prochaine dÃ©cision technique unique :** fournir ou autoriser une ressource morphologique P1 vÃ©rifiÃ©e pour Monde, sans toucher aux manifestes WIP; elle est nÃ©cessaire pour lever les Ã©checs P1/P6 observÃ©s avant toute dÃ©cision de dÃ©ploiement.

## 8. Verdict

`CONVERGENCE_ISOLATED_BUILD_PARTIAL`

Gate A : `PASS_ISOLATED` â€” provenance et imports prouvÃ©s dans les worktrees dÃ©tachÃ©s, pas pour le serveur actif.
Gate B : `PASS_STAGED` â€” FreeDict source vÃ©rifiÃ©e, copie staging et extraction P6-E conformes au pin.
Build : raccord consultatif rÃ©alisÃ© et testÃ© sur la route HTTP isolÃ©e; fallback JarJar transporte lâ€™advisory dans sa trace sans changement de rÃ©ponse.
Limite principale : ressource morphologique P1 absente dans Monde, avec 6 tests P1/P6 Ã©chouÃ©s pour cette raison.
