# Brody P6-V — évaluation linguistique indépendante

Date de l'évaluation : 2026-11-06\
Branche dédiée : `codex/brody-p6-v-independent-evaluation-20261106`\
HEAD de départ : `a50d59f7ea767a896ff52dfeb6acf2e7aa23b999`

## Résumé

P6-V a mesuré les sorties existantes sans modifier les producteurs P1–P6. Le benchmark lexical et phonétique compare un échantillon déterministe à LeXiK 1.0, une référence indépendante de l'entrée FreeDict, mais constituée par consensus de plusieurs sources et non par annotation humaine. La métrique française, la rime poétique et l'interprétation figurative ne disposent pas ici d'une référence indépendante redistribuable et reproductible : elles sont donc `NOT_EVALUABLE` ou `NOT_IMPLEMENTED`, sans score estimé.

Résultats principaux : sur 250 formes de contenu, FreeDict couvre exactement 19 (7,6 %); le décodage phonétique exact correspond à 10 des 20 enregistrements évaluables; les frontières syllabiques correspondent à la politique LeXiK pour 5 enregistrements, avec 15 abstentions; les finales sonores comparables concordent sur 10 enregistrements. Ces dénominateurs réduits interdisent toute généralisation à la langue française.

## 1. État et périmètre

- Branche d'évaluation créée depuis le HEAD de départ indiqué ci-dessus.
- Les manifestes de corpus étaient déjà modifiés dans le worktree initial et ont été préservés; ils n'ont pas été inclus dans P6-V.
- Aucun changement de moteur linguistique, de base SQLite, de manifeste, de KX108, de mémoire canonique ou de service.
- Le runner importe les API existantes : `parse_utterance`, `ground_p1_tokens`, `analyze_text_with_lexical_grounding`, les fonctions FreeDict E/F, les fonctions prosodiques G et les fonctions métriques/rimes/projection H.
- Le benchmark exercite l'intégration I lorsque l'API le permet. Les vérifications bout en bout établissent des invariants d'intégration, pas une mesure de compréhension linguistique.

## 2. Matrice des capacités évaluables

| Capacité | API observée | Entrées requises | Référence/mesure | Limite |
|---|---|---|---|---|
| Analyse morphologique P1 | `parse_utterance` | texte français | intersection des lemmes candidats avec les lemmes LeXiK | P1 n'émet pas d'attestation de lemme vérifié |
| Grounding P6-I | `ground_p1_tokens`, `analyze_text_with_lexical_grounding` | sortie P1, extraction FreeDict | exactitude de surface et présence de candidats | aucun sélecteur de corpus lexical additionnel dans l'API |
| Prononciation P6-E | `extract_freedict_pronunciations`, recherche FreeDict | TEI vérifié et entrée | couverture des formes échantillonnées | FreeDict est une entrée système, pas une vérité de référence indépendante |
| Décodage P6-F | `decode_freedict_pronunciation` | transcription FreeDict | séquence comparée aux phonèmes LeXiK | notation historique de cette édition FreeDict non résolue; variante/dialecte peuvent expliquer des divergences |
| Syllabation P6-G | `analyze_freedict_syllabification` | résultat décodé | frontières comparées aux points syllabiques LeXiK | comparaison de politiques, pas vérité universelle |
| Finales P6-G | `analyze_freedict_final_sounds` | résultat décodé | segments finaux comparables | ce n'est ni une classification de rime poétique ni un score de rimes |
| Métrique H1 | `analyze_french_meter` | lignes et analyses phonétiques | aucune référence indépendante autorisée retenue | `NOT_EVALUABLE` |
| Rimes H2 | `analyze_french_rhymes` | lignes, finales phonétiques | aucune référence indépendante autorisée retenue | `NOT_EVALUABLE` pour la rime poétique; comparaison des finales seule mesurée |
| Projection H3 / figuratif | `project_expressive_structures` et pipeline I | structures linguistiques | aucune référence figurative annotée redistribuable vérifiée | projection structurelle n'implique pas compréhension sémantique |
| Traçabilité | sorties P6-I/E/F/G/H3 | références d'entrée et de source | présence des identifiants et empreintes | les invariants testés ne prouvent pas l'exactitude des analyses |

## 3. Sources, licences et indépendance

### Référence utilisée : LeXiK 1.0

LeXiK 1.0 (base 1.2.4, octobre 2026), licence CC BY-SA 4.0, fournit des formes, lemmes, UPOS, transcriptions IPA, points syllabiques, confiance et provenance. Seules les lignes à confiance `A`, avec au moins deux sources distinctes au niveau de la ligne, UPOS de contenu et notation IPA simple documentée ont été admissibles. Les sorties `G` générées par modèle ont été exclues. Les empreintes officielles sont consignées dans `docs/evidence/p6_v_20261106/sources_manifest.json`.

La documentation définit les champs phonétiques et le sens de la confiance A; A indique un consensus multi-source, pas une validation humaine. Les sources listées par LeXiK ne comprennent pas FreeDict, ce qui réduit la contamination directe avec la source d'entrée Brody sans garantir l'indépendance de toutes les traditions lexicales.

Sources : [téléchargement et version LeXiK](https://lexique.lectura.world/lexik/telechargement), [documentation des champs et de la provenance](https://lexique.lectura.world/documentation), [licence CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Les archives de référence et les lignes individuelles restent locales dans `docs/evidence/p6_v_20261106/references/` et `local_results.json`; elles ne sont pas destinées à la publication. Seul le résumé agrégé expurgé est publiable.

### Ressources non retenues

- Métrique en Ligne expose des informations métriques/rimaires dans sa description publique, mais la licence de redistribution de l'export candidat n'a pas été vérifiée; aucune donnée n'a été téléchargée. [Dépôt du projet](https://github.com/linhd-postdata/metrique-en-ligne).
- Oupoco comporte des sous-ensembles de provenance et de droits hétérogènes, dont des données non commerciales ou sans licence explicite pour certaines parties; aucune donnée n'a été utilisée. [Article sur le corpus et ses sources](https://reference-global.com/article/10.5334/johd.89?tab=article).
- MetaNet décrit un dépôt français d'exemples métaphoriques, mais les droits de redistribution des données françaises n'ont pas été établis; aucune donnée n'a été utilisée. [Projet MetaNet](https://metanet.english.ubc.ca/).

FreeDict TEI 0.4.1 (2018-08-11), GPL v2+, taille 2 691 924 octets, SHA-256 `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`, est l'entrée P6-E/F, jamais la référence d'exactitude phonétique.

## 4. Protocole et ablations

Le protocole et les filtres ont été fixés avant le calcul final. Le runner trie déterministement les formes admissibles selon SHA-256 de la forme `casefold`, retient les 250 rangs les plus bas, puis joint les analyses et leurs provenances. Le même échantillon et les mêmes règles sont employés dans toutes les configurations disponibles.

- **A — référence de disponibilité sans ressource :** 250 exemples et zéro prédiction lexicale externe par définition; le runner n'a pas exécuté un second pipeline contrefactuel sans ressource.
- **B — structure + FreeDict :** mêmes 250 formes; 19 correspondances exactes de surface. L'écart de 19 décrit la disponibilité de FreeDict par rapport au niveau zéro, mais ce n'est pas une ablation causale contrôlée du pipeline.
- **C — autres ressources locales :** `NOT_AVAILABLE_THROUGH_P6_I_API`; l'API ne permet pas de basculer indépendamment d'autres corpus.
- **D — plafond de référence :** 284 analyses LeXiK pour 250 formes; disponibilité de référence uniquement, pas capacité Brody.

Le contraste A/B est descriptif et limité à la disponibilité des correspondances exactes; il ne démontre pas l'effet causal d'une exécution du pipeline avec/sans ressource. Une ablation appariée véritable reste `NOT_TESTED`. Aucune règle n'a été ajustée après observation des résultats. FreeDict n'est pas utilisé comme vérité terrain. Les sorties P6-F sont comparées à toutes les analyses admissibles LeXiK de la forme; le score exact n'est donc pas un jugement sur des transcriptions hors convention.

## 5. Résultats mesurés

`CORRECT`, `INCORRECT` et `ABSTAINED` sont comptés séparément. La couverture est le nombre de prédictions émises divisé par les exemples; la précision conditionnelle est correcte/prédictions. Les intervalles Wilson à 95 % ne sont fournis que pour les dénominateurs d'au moins 30 et restent descriptifs de cet échantillon.

| Capacité | N / références | Résultat | Couverture | Précision conditionnelle | Abstentions / notes |
|---|---:|---:|---:|---:|---|
| Grounding exact de surface | 250 formes / 250 | 19 couvertes; 231 non couvertes | 7,6 % [Wilson 95 % : 4,92–11,56 %] | — | 4 bindings ambigus, 195 non résolus selon compte runner |
| Lemmes candidats P1, par émission | 318 candidats / références LeXiK | 311 concordants, 7 discordants | 100 % | 97,8 % | IC omis : les candidats issus d'une même forme ne sont pas indépendants |
| Lemmes candidats P1, présence par forme | 250 / références LeXiK | 245 formes avec au moins un candidat concordant; 5 abstentions | 98,0 % [Wilson 95 % : 96,0–99,1 %] | 100 % parmi les 245 émissions évaluées | Ce test vérifie l'intersection des candidats, pas un lemme attesté |
| Disponibilité de prononciation FreeDict | 250 formes | 19 couvertes, 231 absentes | 7,6 % [4,92–11,56 %] | — | N'infère rien sur l'exactitude de FreeDict |
| Décodage phonémique exact P6-F | 20 enregistrements avec prononciation | 10 corrects, 10 divergents | 100 % des 20 choisis | 50 % | N=20; IC non présenté |
| Frontières syllabiques P6-G | 20 enregistrements décodés | 5 concordantes | 25 % | 100 % sur les 5 émises | 15 abstentions/ambigus; N trop faible pour IC |
| Finale sonore P6-G | 20 enregistrements décodés | 10 concordantes | 50 % | 100 % sur les 10 comparables | N trop faible pour IC; ne mesure pas les rimes poétiques |
| Traçabilité des bindings | 19 bindings exacts | 19 avec SHA source, référence d'entrée, forme et variante | 100 % des bindings exacts | — | Invariant technique uniquement |
| Invariants bout en bout | 30 contrôles isolés | 30 pass | — | — | Ce ne sont pas 30 exemples linguistiques indépendants |
| Métrique française | — | `NOT_EVALUABLE` | — | — | Pas de référence indépendante, licenciée et reproductible de scansion de vers |
| Rime poétique | — | `NOT_EVALUABLE` | — | — | Seules des finales sonores sont mesurées |
| Sémantique figurative | — | `NOT_IMPLEMENTED / NOT_EVALUABLE` | — | — | Pas de référence indépendante annotée et licenciée |

La liste exhaustive des sorties demeure dans `local_results.json` à usage local; `public_summary.json` ne contient que les agrégats et empreintes.

## 6. Contrôles et exécution

- Tests du runner : **16 PASS / 0 FAIL** (`.venv\Scripts\python.exe -m pytest tests/test_p6_v_evaluation.py -q`). Les fixtures synthétiques testent le parsing de référence, les métriques, les empreintes, l'échantillonnage et l'expurgation du résumé.
- Runner d'évaluation exécuté sur les références vérifiées : `PASS`, 250 exemples (`tools/evaluate_brody_p6_v.py`).
- Le calcul final a été exécuté après le correctif qui supprime l'intervalle Wilson non valide pour les émissions candidates corrélées.
- La validation consolidée technique historique **228 PASS / 0 FAIL** est une référence antérieure, pas un résultat de P6-V. Les producteurs n'ayant pas été modifiés, la suite consolidée n'a pas été relancée; aucune couverture linguistique n'est déduite de 228.
- `git diff --check` passe pour les modifications suivies visibles. Git signale des sous-répertoires `temp` inaccessibles dans les preuves antérieures H/I/stabilisation; ils n'ont pas été lus ni contournés.
- Empreintes du corpus SQLite et des trois manifestes : voir `docs/evidence/p6_v_20261106/critical_integrity.json`; les valeurs observées sont identiques au checkpoint initial.

### Reproduction

Après obtention légitime des fichiers LeXiK 1.0 et du TEI FreeDict local, vérifier les SHA-256 avec les valeurs de `sources_manifest.json`, puis lancer :

```powershell
.venv\Scripts\python.exe -m pytest tests/test_p6_v_evaluation.py -q
.venv\Scripts\python.exe tools/evaluate_brody_p6_v.py `
  --reference-dir docs/evidence/p6_v_20261106/references/lexik_1_0 `
  --freedict-tei docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei `
  --source-manifest data/linguistic_corpus/DOWNLOAD_MANIFEST.json `
  --sample-size 250 `
  --output docs/evidence/p6_v_20261106/local_results.json `
  --public-summary docs/evidence/p6_v_20261106/public_summary.json
```

La reproduction complète nécessite l'accès local aux ressources sous licence; les archives LeXiK ne sont pas publiées avec le runner.

## 7. Contamination, validité et limites

- Les sources LeXiK et leurs SHA sont contrôlés avant l'évaluation; les lignes modèle `G` sont écartées.
- Aucun exemple n'a été utilisé pour modifier les producteurs ou les règles. Les résultats de benchmark ne sont pas réinjectés dans Brody.
- LeXiK A est un consensus multi-source, pas une vérité absolue; les points syllabiques représentent sa méthode documentée.
- L'échantillon est borné aux formes simples de contenu ayant une prononciation admissible. Il n'est pas représentatif de toutes les formes, flexions, noms propres ou variantes contextuelles.
- La notation de FreeDict 0.4.1 n'est pas historiquement résolue; les 10 divergences sur 20 peuvent inclure des différences d'édition ou de convention.
- Les échantillons phonétiques et syllabiques sont petits et conditionnés à la couverture FreeDict; aucun IC n'est communiqué.
- P1 n'atteste pas un lemme vérifié; le résultat est une concordance de candidats.
- Les configurations C, métrique, rime poétique et sémantique figurative ne sont pas évaluables par les interfaces/références retenues.
- Les données LeXiK brutes et les résultats par forme sont exclus du staging; seuls des agrégats sont destinés à la publication.

## 8. Fichiers P6-V et artefacts

À publier après contrôle du staging :

- `tools/evaluate_brody_p6_v.py`
- `tests/test_p6_v_evaluation.py`
- ce rapport
- `docs/evidence/p6_v_20261106/protocol.json`
- `docs/evidence/p6_v_20261106/sources_manifest.json`
- `docs/evidence/p6_v_20261106/prebuild_checkpoint.json`
- `docs/evidence/p6_v_20261106/public_summary.json`
- `docs/evidence/p6_v_20261106/critical_integrity.json`

À conserver localement : références LeXiK sous licence, résultats détaillés par forme, trois manifestes WIP, base SQLite, autres modifications et preuves préexistantes non liées à P6-V. Aucun fichier de données brutes ne doit être ajouté.

## 9. Verdict et priorités

- Protocole : `P6_V_PROTOCOL_VALID` pour le périmètre déclaré.
- Références indépendantes : `PARTIAL` (LeXiK vérifié et hors FreeDict, mais non gold humain).
- Lexique : `PARTIAL`, couverture FreeDict observée faible dans cet échantillon.
- Phonétique : `PARTIAL`, 10/20 décodages exacts et édition/convention source non résolue.
- Syllabation : `PARTIAL`, 5 résultats concordants sur 5 émis, couverture 5/20.
- Métrique : `NOT_EVALUABLE`.
- Rime : finales sonores mesurables, rime poétique `NOT_EVALUABLE`.
- Expressif : projection structurelle uniquement; sémantique figurative `NOT_IMPLEMENTED / NOT_EVALUABLE`.
- Ablation : `PARTIAL`; différence descriptive de disponibilité A/B mesurée, exécution contrefactuelle causale `NOT_TESTED`; C indisponible, D n'est qu'un plafond de référence.
- Contamination : aucun indice observé; statut `NOT_DETECTED_WITHIN_CONTROLS`, sans prétention à une preuve universelle d'absence.
- P0–P5 : préservés dans le périmètre P6-V; leurs manifestes WIP initiaux restent hors staging.
- P6 global : `PARTIAL`; P7 : `NOT_STARTED`.

### Trois limites majeures observées

1. Couverture exacte de surface FreeDict de 7,6 % sur l'échantillon déclaré.
2. Concordance de décodage P6-F de 50 % sur seulement 20 prononciations.
3. Aucune évaluation indépendante reproductible de la métrique, de la rime poétique ou de l'interprétation figurative.

### Prochaine correction à plus forte valeur démontrée

Établir et vérifier la convention exacte de notation phonétique de FreeDict 0.4.1, puis corriger le décodeur uniquement si les divergences observées sont attribuables à une règle documentée. C'est directement motivé par les 10 divergences phonémiques sur 20; cela ne résoudra pas, à lui seul, la couverture ni les références métriques/rimaires manquantes.
