# Brody P6-V2 — analyse des causes et retest

Date : 2026-11-06
Branche : `codex/brody-p6-v2-rule-repair-20261106`
HEAD de départ : `9efb2fde53388afdac097792a910fdee62b98e79`

## Verdict synthétique

- `LEXICAL_FAILURE_ROOT_CAUSE`: principalement couverture de ressources et distinction de métrique. Le chiffre historique 19/250 mesure les correspondances de surface exactes; il ne mesure pas toutes les intersections entre candidats morphologiques P1 et entrées FreeDict.
- `PHONETIC_FAILURE_ROOT_CAUSE`: aucune erreur générale du décodeur n'est démontrée. Les divergences incluent des différences de transcriptions entre sources/conventions; elles restent non résolues sans source d'autorité phonétique indépendante pour ces formes.
- `SYLLABIC_ABSTENTION_ROOT_CAUSE`: les refus observés sont justifiés par des séquences phonétiques non comparables ou par des frontières concurrentes; aucun défaut d'ordre ou de précondition de règle n'a été reproduit.
- `RULE_EXECUTION_REPAIR_STATUS`: correctif de l'évaluateur uniquement. Aucun producteur P1/P6 n'a été modifié.
- `END_TO_END_REGRESSION_STATUS`: aucun changement de producteur; les six suites ciblées ont passé, 96 tests au total.
- `FRESH_EVALUATION_STATUS`: retest reproductible sur 250 formes inédites au regard des exemples déjà exposés, mais issu du même jeu LeXiK; indépendance statistique et éditoriale donc partielle.
- `P0–P5 PRESERVED`; `P6 OVERALL PARTIAL`; `P7_NOT_STARTED`.

## État initial et préservation

La branche dédiée a été créée depuis le HEAD de référence. Les trois manifestes déjà modifiés, les corpus, les preuves antérieures et les résultats locaux détaillés sont restés hors du patch P6-V2. Les données détaillées LeXiK et les traces contenant des formes ou transcriptions restent locales et ne sont pas incluses dans les livrables publics.

Empreintes critiques observées avant/après :

| Ressource | SHA-256 |
|---|---|
| `data/linguistic_corpus/lexicon.db` | `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` |
| `DOWNLOAD_MANIFEST.json` | `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd` |
| `MANIFEST.json` | `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1` |
| `PRE_REASONING_CORPUS_PIN_V1.json` | `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76` |
| FreeDict TEI épinglé | `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114` |
| LeXiK formes | `43df3316f4efb4b4192bbd04e15a2abf647b92839313132ffac470008f1bdf6d` |
| LeXiK provenance | `ad10e2e69bbec6bea3ce60357354c2199008f104b4f755d1f5b6d2fbd6e959c4` |

Les identifiants de traces ci-dessous sont des identifiants de diagnostic P6-V2; ils ne prétendent pas être des identifiants historiques de règles.

## Reconstitution des cas

Les détails par forme et par transcription se trouvent dans `docs/evidence/p6_v2_local_20261106/diagnostic_traces.json`. Cet artefact est local, dérivé de références sous licence, et volontairement exclu de toute publication. Les agrégats publiables sont dans `docs/evidence/p6_v2_20261106/fresh_confirmatory_public_summary.json`.

| Étape / diagnostic | Règle ou condition examinée | Résultat observé | Cause établie | Correction |
|---|---|---|---|---|
| P1 → P6-I, 250 formes | intersection des formes/lemmes candidats P1 avec FreeDict | 19 formes ont une correspondance de surface exacte; 34 autres ont un candidat morphologique non ambigu; 2 autres restent ambigus; 190 n'ont pas de lemme candidat dans FreeDict; 5 n'ont ni lemme P1 exploitable ni entrée source correspondante | La mesure 19/250 était une mesure de surface exacte, pas la couverture totale des candidats. La majorité des non-couvertures correspond à des entrées absentes du lexique épinglé pour les lemmes P1 observés. Aucun défaut de normalisation ou de lookup n'a été reproduit dans cet échantillon. | Renommer/interpréter les métriques correctement; aucune table d'exceptions ni changement au grounding producteur. |
| P1 candidats vs LeXiK, échantillon diagnostic | intersection de candidats, pas attestation de lemme | 311/318 candidats concordent; 245/250 formes ont au moins un lemme candidat concordant; 5 abstentions | P1 fournit des candidats, pas un lemme vérifié. Ce test ne justifie pas de promouvoir un candidat ambigu en lemme certain. | Aucun changement à P1. |
| P6-E/F, prononciations comparables | lecture de la notation et comparaison de séquences | 10/20 séquences strictement égales; 10 divergences. Les traces montrent notamment `ʀ`/`ʁ`, ainsi que des différences ponctuelles `o`/`ɔ`, `e`/`ɛ` et le graphème `g`/`ɡ`. | Les symboles `ʀ` et `ʁ` sont distincts; les différences de source, d'édition ou de convention ne prouvent pas une erreur de Brody. Le couple `g`/`ɡ` est une équivalence graphique documentée dans le registre P6-F et ne doit être confondu qu'au niveau du comparateur. | Ajout d'une métrique descriptive séparée pour les valeurs documentées (`g`↔`ɡ`, normalisation Unicode NFC). Les sorties P6-F brutes ne sont pas modifiées; aucun alias phonémique non démontré n'est ajouté. |
| P6-G, 15 refus du jeu diagnostic | entrée phonétique complète et frontières défendables | 10 cas non comparables car la séquence phonétique diverge; 5 cas avec phonèmes comparables mais alternatives liées aux groupes consonantiques/glides/frontières; 5 frontières soutenues comparables sont correctes | Refus justifiés par l'incertitude amont ou par des alternatives conservées. Pas de défaut de précondition, d'ordre de règles ou de segmentation arbitraire reproduit. | Aucun changement à P6-G. |
| P6-H projection sur formes isolées | présence d'une structure de vers/strophe suffisante | projection consultative; les formes isolées n'évaluent pas une métrique de vers ni une rime poétique | Entrée inadéquate pour mesurer H1/H2; capacité de métrique et de rime non démontrée par ce jeu de mots isolés. | Aucun changement à P6-H. |

### Trace d'exécution illustrative

La trace structurée, par cas, respecte les champs `RULE_ID`, `INPUT_REF`, `PRECONDITIONS`, `PRECONDITIONS_SATISFIED`, `EXECUTED`, `BRANCH_SELECTED`, `OUTPUT`, `UNCERTAINTY`, `SOURCE` et `FAILURE_REASON`. Les identifiants portent le suffixe `_DIAG_`. Les sorties agrégées confirment que les chemins exacts sont exécutés; les cas sans entrée FreeDict s'arrêtent au grounding, les cas avec divergence phonétique ne sont pas comptés comme erreurs syllabiques de frontière.

## Correctif démontré

Le sélecteur initial de l'évaluateur choisissait d'abord ses rangs SHA puis découvrait après coup que certains n'avaient pas deux sources de provenance; il retournait alors un échantillon incomplet (248 au lieu de 249 lors d'une tentative préliminaire). Le correctif général dans `tools/evaluate_brody_p6_v.py` sélectionne désormais une fenêtre de rangs parmi les surfaces ayant passé le filtre de provenance, en élargissant le pool déterministement si nécessaire. Il n'introduit aucune règle linguistique ni n'utilise les réponses de référence dans les producteurs.

Un nouveau test synthétique reproduit l'exclusion d'un candidat de rang initial sans provenance suffisante et vérifie que le sélecteur prend le candidat admissible suivant. Des tests contrôlent également le décalage déterministe, la disjonction des fenêtres et les équivalences Unicode/IPA documentées, en gardant `ʀ` distinct de `ʁ`.

Le manifeste confirmatoire avait une empreinte de surface incorrectement enregistrée, alors que son sélecteur et son exécution renvoyaient le même ensemble. Le manifeste a été corrigé après exécution et cette réconciliation est signalée dans ses champs. Recalcul sur les formes casefoldées, triées puis jointes par LF : SHA-256 `314556d11822cc0303dd863c5ea65ced14239e793cecc5a3c1a25c29eb92dad1`. Le runner relancé a reproduit exactement les métriques et les 250 formes. Les recouvrements avec l'échantillon diagnostic de 250 formes et le premier échantillon incomplet de 248 formes sont nuls.

## Retest confirmatoire

Protocole fixé avant le calcul confirmatoire : LeXiK 1.0, lignes confiance A, formes uniques de contenu, IPA et points syllabiques analysables, au moins deux sources de provenance; classement déterministe SHA-256 de la forme casefoldée; fenêtre de 250 formes à partir du rang 500. Les fichiers de référence sont identifiés par les empreintes ci-dessus. L'ensemble de validation est disjoint des 250 formes diagnostiques et des 248 formes de l'exécution préliminaire. Il s'agit d'un nouvel échantillon de formes, mais du même corpus et de la même famille de sources : ce n'est pas une validation indépendante par nouveau corpus.

| Mesure confirmatoire | Résultat | Interprétation |
|---|---:|---|
| Couverture FreeDict, surface exacte | 19/250 (7,6 %) | La couverture exacte reste faible. |
| Candidats morphologiques P1 comparés | 315/323 corrects (97,52 %); 8 non concordants | Précision des candidats émis, non taux de lemme vérifié. |
| Formes avec au moins un candidat P1 concordant | 249/250 (99,6 %); 1 abstention | Intersection avec la référence, pas certification morphologique. |
| Séquence P6-F strictement identique | 10/19 (52,63 %) | Comparaison conditionnelle aux 19 correspondances exactes avec prononciation. |
| Valeurs IPA après équivalences documentées | 11/19 (57,89 %) | Comparateur secondaire; sortie producteur inchangée. |
| Frontières syllabiques concordantes | 6 émises, 6/6 concordantes; 13 abstentions sur 19 | Précision conditionnelle haute, couverture limitée. |
| Finale sonore concordante | 10 émises, 10/10 concordantes; 9 abstentions sur 19 | Ce n'est pas une certification de rime poétique. |

La métrique française, la rime poétique annotée et l'interprétation sémantique figurative restent `NOT_EVALUABLE`/`NOT_IMPLEMENTED` faute de référence indépendante redistribuable et adaptée. La comparaison A/B des ressources est descriptive; aucun run apparié complet « sans ressource / avec FreeDict » n'a été exécuté. La causalité n'est donc pas établie.

## Validation et régressions

Commande exécutée :

```powershell
.venv\Scripts\python.exe -m pytest tests/test_p6_v_evaluation.py tests/test_p6_v2_diagnostics.py tests/test_p6_i_lexical_grounding.py tests/test_p6_f_phonetic_notation.py tests/test_p6_g_phonetic_prosody.py tests/test_p6_h_versification.py -q
```

Résultat : **96 passed / 0 failed**. Le runner confirmatoire a ensuite été relancé avec `--sample-size 250 --sample-offset 500`; ses métriques et son ensemble de formes sont identiques au résultat confirmatoire conservé. La référence technique historique `228 PASS / 0 FAIL` n'est pas revendiquée comme nouvel essai consolidé. Aucun changement producteur P1–P6 n'a été apporté. La base, les manifestes, le TEI FreeDict et les fichiers source LeXiK conservent les empreintes listées plus haut.

Une revue indépendante en lecture seule a confirmé la concordance du manifeste, de l'ensemble de 250 formes, des métriques et des affirmations du rapport. Elle a confirmé l'absence de chevauchement avec les deux ensembles exposés et a validé que l'indépendance est correctement bornée au niveau des formes, pas du corpus.

## Limites et suite

Les sources lexicales expliquent plus de non-couvertures que les règles d'exécution dans l'échantillon examiné. FreeDict ne fournit pas de forme ou prononciation pour la majorité des candidats absents; P1 conserve des alternatives au lieu de les certifier. Les comparaisons phonétiques demeurent bornées par l'absence d'une notation historique entièrement vérifiée pour cette édition FreeDict et par les différences possibles de source/dialecte. La syllabation garde correctement des alternatives; métrique française et rime poétique nécessitent des références spécialisées indépendantes.

Prochaine correction à plus forte valeur démontrée : augmenter la couverture par une ressource lexicale française versionnée et autorisée, après décision séparée d'intégration et validation de provenance. Cela ne justifie pas de modifier maintenant les règles phonétiques ou syllabiques.

La publication GitHub reste conditionnée à la revue des blobs explicitement stagés et à la disponibilité des droits de redistribution des seuls artefacts publics. Les traces détaillées et données brutes restent exclues.
