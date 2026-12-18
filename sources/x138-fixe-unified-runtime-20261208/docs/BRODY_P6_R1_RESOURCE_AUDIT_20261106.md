# Brody — P6-R1 : audit des ressources lexicales et phonétiques

Date : 2026-11-06
Branche R1 : `codex/brody-p6-r1-resource-audit-20261106`
HEAD de départ : `dc525634dc18fdfe6b1d356c0d1fc6e2f7ec1889`
Périmètre : inventaire, vérification documentaire, agrégats locaux, compatibilité et recommandation R2. Aucun producteur ni corpus n'a été modifié.

## Verdict

- `RESOURCE_INVENTORY_STATUS`: **PASS**, sur le périmètre ciblé et les objets effectivement inspectés.
- `LICENSE_VERIFICATION_STATUS`: **PARTIAL**. Les licences des ressources locales FreeDict et LeXiK et les licences des README officiels Lexique sont vérifiées; les archives absentes et certaines licences composites restent conditionnelles.
- `COVERAGE_COMPARISON_STATUS`: **PARTIAL**. Recouvrement descriptif exact mesuré entre les deux fichiers locaux disponibles. Les fichiers LeXiK locaux ne correspondent pas aux totaux de la publication complète; les résultats ne sont pas extrapolés.
- `PHONETIC_COMPATIBILITY_STATUS`: **PARTIAL**. FreeDict est consommé par P6-E avec notation d'édition incomplètement établie; le schéma SQLite canonique ne contient pas de champs phonétiques repérés.
- `BENCHMARK_ISOLATION_STATUS`: **PASS** pour cette passe. LeXiK reste isolé comme référence diagnostique/évaluatrice; aucun contenu ligne par ligne n'est publié.
- `R2_READINESS`: **READY_WITH_CONDITIONS** — choisir Lexique 4.00 comme candidat unique pour l'adaptateur R2, sous contrôle d'acquisition, de version, de notation, de licence et d'évaluation indépendante.
- `P0–P5 PRESERVED`; `P6 OVERALL PARTIAL`; `P7_NOT_STARTED`.
- `GITHUB_PUBLISHED`: **PASS**. La branche distante `codex/brody-p6-r1-resource-audit-20261106` a été vérifiée avec le SHA `8b8201d374397e0306b409ba439aefdf208c62ac`.

## État initial et préservation

La branche source et le HEAD correspondaient aux valeurs attendues. La branche R1 a été créée à partir de ce HEAD, sans reset ni changement de contenu du worktree. Les trois manifestes WIP et les changements préexistants sont restés non stagés. Des sous-répertoires `temp` de certaines preuves antérieures étaient inaccessibles; aucune tentative de contournement n'a été faite.

Empreintes critiques observées :

| Objet | SHA-256 | Résultat |
|---|---|---|
| `data/linguistic_corpus/lexicon.db` | `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` | inchangé pendant R1 |
| `DOWNLOAD_MANIFEST.json` | `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd` | WIP préexistant conservé |
| `MANIFEST.json` | `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1` | WIP préexistant conservé |
| `PRE_REASONING_CORPUS_PIN_V1.json` | `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76` | WIP préexistant conservé |
| FreeDict TEI local | `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114` | taille 2 691 924 octets, égal au pin |
| LeXiK formes local | `43df3316f4efb4b4192bbd04e15a2abf647b92839313132ffac470008f1bdf6d` | local, référence d'évaluation |
| LeXiK provenance local | `ad10e2e69bbec6bea3ce60357354c2199008f104b4f755d1f5b6d2fbd6e959c4` | local, référence d'évaluation |

Le détail d'état Git avant cette passe montrait plusieurs modifications et fichiers non suivis préexistants. Seuls le rapport, les quatre JSON R1 et l'utilitaire d'audit R1 sont candidats au staging. Aucun fichier de corpus, manifeste, preuve P6 antérieure ou donnée détaillée LeXiK ne fait partie du périmètre publiable.

## Ressources inventoriées

L'inventaire structuré complet se trouve dans [`resource_inventory.json`](evidence/p6_r1_20261106/resource_inventory.json). Les états décrivent l'objet réellement vérifié, pas une ressource qui serait seulement nommée dans un manifeste.

### FreeDict fra-eng — `FOUND_VERIFIED`

Le TEI local concorde avec le SHA et la taille du manifeste. Il contient 8 505 entrées, 8 249 formes de surface distinctes après Unicode casefold, 8 293 éléments `<pron>` et 8 039 formes distinctes avec au moins une prononciation; 212 entrées ne portent pas de prononciation. Aucun élément `<pron>` observé ne porte un attribut de notation ou de langue. Le décompte des balises est ainsi distinct du nombre de formes uniques et du nombre de lemmes mesuré par l'ancien extracteur P6-E.

Le header TEI déclare GPL v2 ou ultérieure et une édition 0.4.1 datée du 11 août 2018. Le manifeste ne pinne pas la version sémantique séparément. FreeDict précise que la licence est propre à chaque dictionnaire et se trouve dans le header TEI ([documentation FreeDict](https://freedict.org/documentation/)). La page officielle des téléchargements répertorie la paire de langues, mais les nombres affichés concernent des versions d'export précises; ils ne remplacent pas l'identité SHA du TEI local ([téléchargements FreeDict](https://freedict.org/de/downloads/)).

Le P6-F reconnaît une convention de type IPA au niveau documentaire du projet, mais l'édition examinée ne déclare pas explicitement une notation sur les balises. La provenance historique via MBRODICT et le TEI source limitent l'assurance sur l'édition. Le statut est donc `FOUND_VERIFIED` pour l'objet et son identité, pas pour la correction indépendante de chaque prononciation.

### Morphalou 3.1 — `REFERENCED_NOT_AVAILABLE` pour l'archive

Le manifeste pinne l'archive CSV, sa taille, son SHA-256, sa licence LGPL-LR et sa provenance ATILF/CNRS–ORTOLANG, mais cette archive n'est pas présente dans les chemins locaux examinés. Les données morphologiques normalisées sont déjà opérationnelles : le rapport d'ingestion déclare 159 182 lemmes et 976 570 formes. Ces nombres ne sont pas recalculés à partir du fichier brut absent.

Le schéma actuel de `lexicon.db` ne contient aucune colonne dont le nom indique phonétique, prononciation ou syllabation. Des descriptions secondaires de Morphalou 3.1 mentionnent des transcriptions pour une partie du corpus, mais elles ne prouvent pas que les champs figurent dans **l'archive exacte** épinglée ici. La possibilité d'extraire une phonétique de cette version demeure `UNVERIFIED` tant que l'archive n'est pas récupérée et inspectée.

### UniMorph français — `REFERENCED_NOT_AVAILABLE` pour la source brute

Le manifeste déclare CC BY-SA 4.0 et 367 732 formes importées. La source brute n'est pas présente; aucun contenu phonétique n'est identifié dans le contrat consommé. UniMorph décrit son objet comme des formes fléchies et des faisceaux de traits morphologiques ([projet UniMorph](https://unimorph.github.io/)). C'est une ressource morphologique, pas une candidate phonétique dans cette passe.

### LeXiK 1.0 — référence évaluatrice isolée

Les fichiers locaux sont des références P6-V/V2, pas des ressources opérationnelles. La publication officielle décrit des formes, lemmes, analyses, IPA syllabée, alignement graphème–phonème, variantes, confiance et provenance. Elle publie pour le sous-lexique Mots 2 240 213 graphies, 2 877 446 analyses et 752 058 lemmes ([présentation LeXiK](https://lexique.lectura.world/lexik), [guide LeXiK](https://lexique.lectura.world/documentation)).

Le fichier local contrôlé contient 2 349 919 lignes, 2 126 486 formes distinctes et 682 276 lemmes distincts, soit des totaux qui ne correspondent pas à la publication complète. Il est donc qualifié `INCOMPLETE_OR_EDITION_MISMATCH`; aucune conclusion sur le volume ou la couverture complète de LeXiK ne découle de cet objet local. LeXiK reste `DIAGNOSTIC_REFERENCES` et `HELD_OUT_EVALUATION_REFERENCES`. Sa mise en production ferait perdre l'indépendance des évaluations P6-V/V2 antérieures et demanderait un nouvel ensemble de référence indépendant.

La compilation LeXiK est publiée sous CC BY-SA 4.0, avec sources amont et attributions propres ([licence et sources LeXiK](https://lexique.lectura.world/licences)). Sa richesse phonétique ne compense pas la contamination d'évaluation ni l'écart de complétude local. Aucun contenu ligne par ligne n'est inclus dans ce rapport ou les artefacts R1.

### Lexique 3.83 et Lexique 4.00 — candidats externes, non téléchargés

Le README officiel de Lexique3.83 documente environ 140 000 mots, des représentations phonémiques, la syllabation, les lemmes et des champs grammaticaux; il déclare CC BY-SA 4.0 ([README 3.83](https://www.lexique.org/databases/Lexique383/README-Lexique.txt)). Les ressources officielles sont listées en TSV, RDS, XLSB, ZIP et manuel ([répertoire 3.83](https://www.lexique.org/databases/Lexique383/)). La convention historique de Lexique3 ne peut pas être considérée directement compatible avec P6-F sans table de correspondance vérifiée.

Le README officiel de Lexique4.00 indique des représentations phonologiques, lemmes et structure morphologique pour 190 000 formes françaises et déclare CC BY-SA 4.0 ([README 4.00](https://www.lexique.org/databases/Lexique400/README-Lexique.txt)). Le répertoire officiel liste TSV/XLSX/ZIP et README, avec fichiers estampillés février 2026 ([répertoire 4.00](https://www.lexique.org/databases/Lexique400/)). Aucun fichier n'a été téléchargé dans R1. La notation exacte, les variantes, la syllabation et le schéma de provenance de l'archive doivent être inspectés avant toute intégration. Il ne faut pas confondre la version 4.00 documentée avec une autre étiquette ou un nouveau fichier.

### Autres ressources déjà consommées

- **Littré / XMLittré** : définitions et données sémantiques déjà normalisées; l'archive brute déclarée dans le manifeste n'est pas récupérée. Aucun champ de prononciation n'est établi dans le schéma canonique.
- **Dicollecte / thes_fr** : relations de synonymie présentes dans le corpus; aucune capacité phonétique dans le contrat existant. Les licences multiples du manifeste doivent être contrôlées au niveau du fichier source avant redistribution.
- **OEWN / WordNet** : données anglaises de relations sémantiques, hors besoin de couverture phonétique française.

## Couverture locale mesurée

Les mesures reproductibles sont dans [`coverage_comparison.json`](evidence/p6_r1_20261106/coverage_comparison.json). La comparaison porte uniquement sur les formes de surface normalisées par `casefold`, sans retirer les accents ni réécrire la ponctuation :

| Mesure | FreeDict local | LeXiK local, évaluation seulement |
|---|---:|---:|
| Lignes/entrées | 8 505 | 2 349 919 |
| Formes uniques | 8 249 | 2 126 486 |
| Formes avec prononciation | 8 039 uniques | 2 126 430 uniques; 2 349 863 lignes avec phone |
| Lemmata distincts | non comparables par la même extraction | 682 276 |
| Intersection exacte des formes | — | 7 305 |
| Formes FreeDict trouvées dans LeXiK local | — | 88,5562 % |
| Formes LeXiK local trouvées dans FreeDict | — | 0,343524 % |

Ces proportions comparent des populations différentes (têtes d'entrées directionnelles et formes lexicales fléchies). Elles indiquent seulement un recouvrement de graphies. Elles ne mesurent ni l'exactitude de prononciation, ni la qualité comparative, ni la couverture complète des versions publiées. La source LeXiK ayant servi aux évaluations demeure exclue de l'opérationnel.

Le corpus SQLite mesure 555 843 584 octets et son SHA est identique à la valeur préexistante. Il contient les tables `lemmas`, `inflections`, `senses`, `sources`, `metadata` et `sqlite_sequence`; aucun champ de colonne repéré ne nomme une transcription phonétique, une prononciation ou des syllabes. C'est une observation du schéma, pas une preuve que les textes de source d'origine ne contenaient aucune donnée supplémentaire.

## Licences et frontières d'évaluation

La matrice complète se trouve dans [`license_matrix.json`](evidence/p6_r1_20261106/license_matrix.json). Les classements sont :

- `LICENSE_VERIFIED` et `REDISTRIBUTION_CONDITIONAL` : FreeDict, LeXiK, Lexique 3.83 et Lexique 4.00, sur la base du TEI ou des README officiels inspectés.
- `LICENSE_PARTIAL` et `REDISTRIBUTION_CONDITIONAL` : Morphalou, UniMorph, Dicollecte et XMLittré, car les objets bruts exacts ne sont pas tous disponibles/inspectés ou les conditions sont composites.
- Aucun corpus de données brutes ou de référence n'est publié par R1. Les agrégats LeXiK sont des dérivés de métadonnées de couverture, attribués dans ce rapport; ils ne contiennent aucune forme ni transcription.

Frontière maintenue :

| Classe | Ressources |
|---|---|
| `OPERATIONAL_RESOURCES` | FreeDict sidecar P6-E; Morphalou/UniMorph normalisés pour morphologie dans le corpus canonique |
| `DEVELOPMENT_RESOURCES` | code P1–P6 et fixtures de test |
| `DIAGNOSTIC_REFERENCES` | objets LeXiK locaux P6-V/V2 |
| `HELD_OUT_EVALUATION_REFERENCES` | échantillons P6-V/V2 tirés de la famille LeXiK |

Si Lexique4 devient opérationnel en R2, les métriques P6-V/V2 ne pourront pas être présentées comme indépendantes de cette famille de sources sans une nouvelle référence indépendante.

## Compatibilité et décision P6-R2

La matrice se trouve dans [`integration_readiness.json`](evidence/p6_r1_20261106/integration_readiness.json).

**Ressource primaire candidate : Lexique 4.00**, seule pour le prochain raccordement phonétique/morphologique, sous conditions. Le choix s'appuie sur une source officielle versionnée et documentée avec environ 190 000 formes, des représentations phonologiques, lemmes et structure morphologique. La disponibilité publique n'est pas une autorisation d'intégration automatique : R2 doit être explicitement autorisée, télécharger uniquement la version attendue, vérifier SHA/licence/champs, mesurer la couverture réelle, inspecter la notation et construire un adaptateur optionnel.

FreeDict reste un secours bilingue existant, avec source/version/provenance séparées. Aucun arbitrage automatique entre leurs prononciations ne doit être activé avant un contrat de priorité, de conflit, de variantes et d'abstention. Lexique 3.83 ne doit pas être fusionné par défaut avec 4.00. Morphalou peut rester une source morphologique déjà opérationnelle; sa phonétique potentielle est à vérifier sur l'archive exacte. LeXiK demeure interdit d'usage opérationnel pour cette décision tant que l'indépendance évaluative n'est pas restaurée.

Tests R2 minimaux : identité d'archive et licence; comptages réels; encodage phonétique et symboles inconnus; accents/Unicode/homographes; alignement forme-lemme P1 sans choix arbitraire; variantes et provenance; conflits avec FreeDict; immutabilité SQLite/manifests; nouveau jeu d'évaluation indépendant, distinct de LeXiK et des sources lexicales opérationnelles.

## Fichiers R1 et commandes reproductibles

Fichiers créés :

- `tools/audit_brody_p6_r1_resources.py` : calcul en lecture seule des agrégats, empreintes et schéma; n'écrit pas dans les ressources.
- [`resource_inventory.json`](evidence/p6_r1_20261106/resource_inventory.json)
- [`license_matrix.json`](evidence/p6_r1_20261106/license_matrix.json)
- [`coverage_comparison.json`](evidence/p6_r1_20261106/coverage_comparison.json)
- [`integration_readiness.json`](evidence/p6_r1_20261106/integration_readiness.json)
- Le présent rapport.

Depuis la racine du dépôt :

```powershell
python tools/audit_brody_p6_r1_resources.py
Get-Content docs/evidence/p6_r1_20261106/*.json -Raw | ConvertFrom-Json | Out-Null
git diff --check
git status --short --branch
```

L'auditeur ne réécrit pas les JSON automatiquement; comparer son JSON stdout à `coverage_comparison.json` et aux empreintes de l'inventaire. Aucun test producteur P1–P6 n'a été relancé, car aucun producteur n'a changé; la référence technique antérieure reste **228 PASS / 0 FAIL**, non revendiquée comme une nouvelle exécution R1.

### Publication contrôlée

Stager uniquement le script, ce rapport et les quatre JSON R1 par chemins explicites. Avant commit, examiner `git diff --cached --name-only`, `--stat`, `--check` et les blobs stagés; vérifier que les trois manifestes WIP, `lexicon.db`, les sources LeXiK ligne par ligne, FreeDict TEI et toutes les autres preuves ne sont pas stagés. L'accès interdit à des dossiers de preuve antérieurs ne doit pas être contourné.

Retour arrière limité avant staging : retirer uniquement les nouveaux chemins R1 listés ci-dessus s'ils doivent être abandonnés; ne pas utiliser reset, clean ou stash et ne toucher à aucun autre chemin du worktree. Après staging, désindexer uniquement ces mêmes chemins si besoin, sans écraser leurs fichiers de travail.

Commit des six livrables : `8b8201d374397e0306b409ba439aefdf208c62ac`, message `audit(brody): qualify French lexical and phonetic resources`. La branche a été poussée seule vers origin; `git ls-remote` a retourné le même SHA. Aucun merge ni changement de `main`. L'URL du commit est [8b8201d](https://github.com/Eaubin08/obsidia-x108-proofs/commit/8b8201d374397e0306b409ba439aefdf208c62ac).

## Blocages et carte de reprise

1. Les sources brutes Morphalou et UniMorph sont absentes; leur contenu exact et leurs champs ne sont pas inspectables sans acquisition séparément autorisée.
2. FreeDict a une couverture de surface limitée par rapport aux formes LeXiK locales et son édition ne déclare pas la notation des balises `<pron>`.
3. Les ressources Lexique3/4 officielles sont documentées mais leurs archives n'ont pas été acquises; le format de notation de Lexique4.00 reste à inspecter avant P6-F.
4. Les fichiers LeXiK locaux ne concordent pas avec les totaux publiés pour l'édition complète, et cette famille de données reste contaminée par son usage évaluatif.

**Prochaine action technique unique :** après autorisation d'acquisition pour R2, récupérer exclusivement l'archive officielle Lexique 4.00 correspondant au README de version, vérifier ses octets et sa licence, puis inspecter son TSV sans l'ingérer. C'est l'étape nécessaire pour trancher la notation et la compatibilité avant tout adaptateur.

`KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE`
