# Brody P6-R2-A — acquisition et inspection de Lexique 4.00

Date : 2026-11-11
Mode : acquisition isolée / inspection / vérification / non-freeze
Dépôt : `Eaubin08/obsidia-x108-proofs`
Branche observée : `codex/brody-p6-r1-resource-audit-20261106`
HEAD initial et final : `f0eb60270e56c437d7e5de01aefaf923d22b8d32`

## Verdict

**`R2_READY_WITH_CONDITIONS`**

Les deux objets officiels autorisés ont été acquis et inspectés. Le TSV fournit des champs phonologiques, syllabiques, grammaticaux et morphologiques utiles, avec une couverture de formes supérieure à l'index FreeDict observé. L'intégration n'est pas directement compatible avec le contrat strict FreeDict de P6-I : il faut un adaptateur isolé, une politique explicite de provenance et de conflits et une référence indépendante avant de mesurer un gain. Ce rapport n'autorise ni cet adaptateur ni l'intégration runtime.

## 1. État Git et préservation

Au démarrage : HEAD et branche correspondaient aux valeurs de reprise. Le worktree contenait déjà trois manifestes modifiés et plusieurs preuves/temp non suivis. Ces éléments sont restés en place; les avertissements `Permission denied` de Git sur des sous-dossiers `temp` n'ont pas été contournés. Il n'y a qu'un worktree observé.

Les chemins protégés conservent les empreintes constatées à la fin de l'inspection, lesquelles concordent avec les empreintes historiques R1/P6-E :

| Ressource | SHA-256 | État |
|---|---|---|
| `data/linguistic_corpus/lexicon.db` | `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` | conservée |
| `DOWNLOAD_MANIFEST.json` | `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd` | WIP préexistant conservé |
| `MANIFEST.json` | `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1` | WIP préexistant conservé |
| `PRE_REASONING_CORPUS_PIN_V1.json` | `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76` | WIP préexistant conservé |
| FreeDict TEI P6-E | `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114` | inchangé; source de comparaison |

Le répertoire isolé `C:\Users\Aubin\AppData\Local\Obsidia\resource_staging\Brody_P6_R2_Lexique400` était absent avant acquisition. Aucun fichier Lexique n'a été placé dans le dépôt. Seul ce rapport est nouveau dans le dépôt; aucun producteur, test, preuve historique ou manifeste n'a été modifié. Aucun test n'a été lancé.

## 2. Objets acquis et identité

Source officielle : [index Lexique 4.00](https://www.lexique.org/databases/Lexique400/). L'index liste `Lexique400.tsv` (33 067 258 octets, daté du 10 février 2026) et `README-Lexique.txt` (2 294 octets, même date). Les tailles observées correspondent exactement. Seuls ces deux fichiers ont été téléchargés depuis les URLs HTTPS officielles ci-dessous; aucune archive ZIP/XLSX/PDF ni autre ressource n'a été téléchargée.

| Nom | URL HTTPS | Taille observée | SHA-256 calculé localement | Résultat |
|---|---|---:|---|---|
| `README-Lexique.txt` | `https://www.lexique.org/databases/Lexique400/README-Lexique.txt` | 2 294 | `c235151260e7c26d0115331ed417c943c8f8d10d6844f59b5d7f9b1da6b70a26` | lu en UTF-8; identité/version cohérentes |
| `Lexique400.tsv` | `https://www.lexique.org/databases/Lexique400/Lexique400.tsv` | 33 067 258 | `fe333b4f9e1797f23922d5863cde28635ee13685813af0f9b4b4b9f7d4610a5a` | taille officielle concordante; UTF-8 et TSV lisibles |

Aucun SHA-256 officiel ou fichier de signature n'a été trouvé dans l'index/README consultés; les empreintes ci-dessus sont celles calculées sur les octets acquis, et ne sont pas présentées comme des pins historiques. La version est établie par le répertoire versionné `Lexique400`, le nom de fichier et le README « Lexique 4 »; le site officiel distingue maintenant Lexique 4.10, mais cette version n'a pas été téléchargée ni substituée. La ressource acquise est donc celle publiée dans le répertoire Lexique400, pas Lexique 4.10.

## 3. Licence et provenance

Le README acquis déclare `CC BY SA 4.0`. La [page officielle Lexique](https://www.lexique.org/) décrit Lexique 4.00 et confirme CC BY-SA 4.0. La licence permet partage et adaptation, y compris commerciale, sous conditions d'attribution, de lien vers la licence, d'indication des modifications et de partage des adaptations sous licence identique ou compatible; voir le [résumé officiel CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.en). La licence mentionne aussi les limites possibles d'autres droits applicables.

La licence référencée comme `LICENSE-CC-BY-SA4.0.txt` dans le README n'a pas été téléchargée, conformément à la limite d'acquisition. Pour un adaptateur local, la licence est suffisamment identifiée pour la qualification technique, avec attribution et traçabilité requises. Toute redistribution substantielle du corpus ou d'un dérivé devra préserver les obligations ShareAlike et être contrôlée séparément. Ce rapport ne redistribue aucune donnée brute.

Le README annonce des mesures de fréquence issues de 316 millions de mots de sous-titres et « 190,000 French word forms ». Ce sont des descriptions éditoriales, à distinguer des mesures de l'objet TSV ci-dessous.

## 4. Schéma et inspection du TSV

Décodage UTF-8 strict réussi, sans BOM; séparateur tabulation; fin de ligne LF. L'en-tête comporte 37 champs et chacune des 189 863 lignes de données contient exactement 37 colonnes. Aucun enregistrement vide ou champ supplémentaire n'a été observé. Les noms de colonnes sont reproduits ici pour fixer le schéma observé, sans publier les lignes du corpus :

`1_Mot`, `2_Phono`, `3_Phono_IPA`, `4_Lemme`, `5_Cgram`, `6_CgramOrtho`, `7_Genre`, `8_Nombre`, `9_InfoVER`, `10_FreqMot`, `11_FreqOrtho`, `12_FreqLemme`, `13_CDOrtho`, `14_IsLem`, `15_NbLettres`, `16_NbPhons`, `17_OLD20`, `18_PLD20`, `19_CVOrtho`, `20_CVPhono`, `21_VoisOrtho`, `22_VoisPhono`, `23_NbHomog`, `24_NbHomoph`, `25_SyllPhono`, `26_SyllNb`, `27_SyllCV`, `28_PUOrtho`, `29_PUPhon`, `30_MorphoBase`, `31_MorphoStruct`, `32_MorphoDecomp`, `33_Preval`, `34_PrevalNb`, `35_RT_FLP`, `36_zRT_FLP`, `37_Err_FLP`.

Le fichier n'intègre pas de dictionnaire de types par colonne; les types suivants sont donc observés/inférés, pas des types formellement garantis par un schéma machine : les fréquences, comptes, indicateurs et temps de réponse sont représentés sous forme de chaînes numériques; les champs `Phono`, `Phono_IPA`, syllabiques, grammaticaux et morphologiques sont textuels. Les données phonologiques comprennent `2_Phono`, `3_Phono_IPA`, `16_NbPhons`, `20_CVPhono`, `22_VoisPhono`, `25_SyllPhono`, `26_SyllNb`, `27_SyllCV` et `29_PUPhon`. La morphologie inclut `4_Lemme`, `5_Cgram`, `6_CgramOrtho`, `9_InfoVER`, `14_IsLem`, `30_MorphoBase`, `31_MorphoStruct`, `32_MorphoDecomp`.

### Couverture mesurée

| Mesure | Résultat observé |
|---|---:|
| Lignes de données | 189 863 |
| Formes `1_Mot` distinctes (NFC + `casefold`) | 170 782 |
| Lemmata non vides distincts | 65 165 |
| Lignes avec IPA non vide (`3_Phono_IPA`) | 189 863 |
| Lignes avec phonologie `2_Phono` non vide | 189 863 |
| Lignes avec syllabation `25_SyllPhono` et compte `26_SyllNb` non vides | 189 863 pour chaque champ |
| Lignes avec `4_Lemme` vide | 2 |
| Lignes indicées comme lemme (`14_IsLem=1`) | 65 650 |
| Doublons de ligne complète | 0 |
| Surfaces ayant plus d'une analyse/ligne (casefold) | 17 130 |
| Surfaces associées à plusieurs lemmes | 10 527 |
| Surfaces ayant plusieurs valeurs IPA | 719 |
| Couples surface-lemme ayant plusieurs valeurs IPA | 358 |

Valeurs vides relevées : `7_Genre` 79 482; `8_Nombre` 20 758; `9_InfoVER` 102 301; `17_OLD20` et `18_PLD20` une ligne chacun; `30_MorphoBase` 150 694; `31_MorphoStruct` 141 790; `32_MorphoDecomp` 142 242; `33_Preval` et `34_PrevalNb` 74 779 chacun; `35_RT_FLP`, `36_zRT_FLP` et `37_Err_FLP` 142 215 chacun. Les champs phonologiques ci-dessus sont non vides partout, mais non-vide ne signifie pas notation comprise ou valeur linguistiquement vérifiée.

Les 21 valeurs distinctes observées dans `5_Cgram` sont : `ADJ`, `ADJ:dem`, `ADJ:ind`, `ADJ:int`, `ADJ:num`, `ADJ:pos`, `ADV`, `ART:def`, `ART:ind`, `AUX`, `CON`, `NOM`, `ONO`, `PRE`, `PRO:dem`, `PRO:ind`, `PRO:int`, `PRO:per`, `PRO:pos`, `PRO:rel`, `VER`.

Dans `3_Phono_IPA`, les symboles Unicode non ASCII observés comprennent `ʁ`, le tilde combinant `̃`, `ɛ`, `ɔ`, `ɑ`, `ə`, `ʒ`, `ʃ`, `œ`, `ø`, `ɥ`, `ɲ`, `ŋ`, et un `ç` et un `é` isolés. Les caractères ASCII comprennent également des lettres, signes et marqueurs. L'existence du champ `Phono_IPA` et des symboles IPA reconnaissables ne fournit pas à elle seule un contrat exhaustif de segmentation, de variantes ou de correspondance vers le décodeur P6-F. Le champ `2_Phono` montre aussi une représentation alternative (par exemple `maRi` pour les formes testées); elle ne doit pas être confondue avec IPA.

### Formes demandées

Les recherches ont conservé les lignes multiples plutôt que de sélectionner un lemme :

| Surface | Lignes Lexique 4.00 | Graphie IPA | Syllabation / compte | Analyse observée |
|---|---:|---|---|---|
| `mari` | 1 | `maʁi` | `ma-Ri` / 2 | lemme `mari`, NOM; morphologie associée à `marier` |
| `Marie` (recherche insensible à la casse, forme stockée `marie`) | 2 | `maʁi` | `ma-Ri` / 2 | analyses NOM/lemme `mari` et VER/lemme `marier` |
| `marié` | 3 | `maʁje` | `ma-Rje` / 2 | ADJ/lemme `marié`, VER/lemme `marier`, NOM/lemme `marié` |

Ces données établissent que Lexique peut fournir une association forme-lemme-catégorie et des données phonologiques pour ces graphies. Elles ne désambiguïsent pas à elles seules un contexte ni le sens d'un énoncé.

## 5. Compatibilité P1/P6 observée

| Champ Lexique | Signification observée | Contrat consommateur actuel | Compatibilité et transformation requise | Risque |
|---|---|---|---|---|
| `1_Mot` | forme de surface | P1 fournit forme brute/normalisée; P6-I recherche par égalité `casefold` | adaptateur de forme explicite, Unicode NFC/casse sans effacer les accents | homographes/casse perdue si seule forme normalisée conservée |
| `4_Lemme`, `5_Cgram`, `6_CgramOrtho`, `9_InfoVER` | lemmatisation et informations grammaticales | P1 produit des analyses candidates; P6-I ne vérifie pas un lemme à partir d'une simple ressemblance | traduire en candidats sourcés; ne pas convertir en lemme vérifié ni remplacer P1 | cardinalités et catégories ne sont pas identiques aux représentations P1 |
| `2_Phono` | représentation phonologique de convention distincte | P6-F ne décode que les représentations admissibles à son contrat FreeDict | convention à documenter; aucun passage direct dans le décodeur | faux décodage si assimilé à IPA |
| `3_Phono_IPA` | champ explicitement nommé IPA | P6-F exige un enregistrement FreeDict portant ID/version/SHA/status attendus | décodeur/version Lexique séparé ou table de mapping documentée à décider | champs Unicode, diacritiques, stress/segmentation et variantes à qualifier |
| `25_SyllPhono`, `26_SyllNb`, `27_SyllCV` | syllabation et informations syllabiques fournies par Lexique | P6-G reçoit un résultat de décodage FreeDict et produit des candidats conditionnels | conserver ces données comme source Lexique; valider les conventions avant comparaison | ne pas assimiler syllabation lexicale à syllabation métrique/versification |
| `30_MorphoBase`, `31_MorphoStruct`, `32_MorphoDecomp` | base et structure morphologiques | aucun chargeur Lexique n'a été trouvé dans `app/`, `tools/`, `tests/` ou les manifestes consultés | adapter seulement après définition d'un contrat d'alternatives et de provenance | champs clairsemés; les frontières de décomposition peuvent être spécifiques à Lexique |
| `14_IsLem`, fréquences, prévalence, voisinage et décision lexicale | métadonnées lexicales/comportementales | aucun consommateur P1/P6 identifié dans cette passe | non requis pour un adaptateur phonétique minimal | ne pas interpréter fréquence comme plausibilité contextuelle ou sens |

`parse_utterance` produit l'analyse P1 (`french_grammar.py:2875`). `ground_p1_tokens` et `analyze_text_with_lexical_grounding` consomment actuellement une extraction FreeDict validée (`lexical_grounding.py:33-45, 155, 282`). Le validateur P6-I impose le schéma E et l'identité FreeDict, URL, licence GPL v2+, SHA et version 0.4.1 (`freedict_phonetics.py:119-145`). Le décodeur P6-F vérifie à nouveau l'identité et le statut de provenance FreeDict (`freedict_phonetics.py:387+`). Aucun chargeur Lexique ni référence Lexique n'a été trouvé dans les producteurs et outils ciblés. Ainsi, Lexique ne peut pas être fourni directement à l'API courante; un adaptateur additionnel et non souverain serait nécessaire.

P1 reste la source de structures et d'alternatives grammaticales; Lexique pourrait apporter des candidats lexicaux/phonologiques de plus, sans établir quelle analyse est correcte en contexte. P6-I ne sélectionne pas automatiquement le premier candidat et ne doit pas être modifié implicitement par la présence de Lexique. Aucune consommation par SENS n'est contractuellement requise : le rapport `BRODY_P6_SENS_CONSUMER_CONTRACT_AUDIT_V0.md` conclut `OPTIONAL_INTEGRATION_NOT_IMPLEMENTED`; cette séparation reste intacte.

## 6. Comparaison descriptive avec FreeDict

La comparaison est limitée aux objets locaux réellement inspectés : extraction de l'édition FreeDict `fra-eng` 0.4.1 et lignes Lexique 4.00. Clé d'intersection : Unicode NFC puis `casefold`; aucune suppression d'accent, heuristique ou rapprochement phonétique. Côté FreeDict, l'index lexical regroupe les candidats de lemmes d'entrée; il ne constitue pas la même unité que chaque forme fléchie de Lexique.

| Mesure | Lexique 4.00 | Extraction FreeDict |
|---|---:|---:|
| Clés de surface/lemme de comparaison | 170 782 formes | 8 249 clés de formes lexicales candidates |
| Clés avec prononciation | 170 782 formes avec IPA | 8 039 clés distinctes avec prononciation dans l'index d'extraction |
| Clés communes | 6 748 | 6 748 |
| Clés uniquement dans cette ressource | 164 034 | 1 501 |
| Clés communes avec prononciation des deux côtés | 6 677 | 6 677 |
| Transcription littérale identique après NFC | 2 830 formes partagées | 2 830 formes partagées |
| Ensembles de chaînes non identiques | 3 847 formes partagées | 3 847 formes partagées |

FreeDict compte également 8 505 entrées TEI, 8 293 prononciations et 212 entrées sans prononciation. Ces unités ne doivent pas être confondues avec ses 8 249 clés lexicales ni ses 8 039 clés distinctes avec prononciation. Les 3 847 divergences de chaîne ne sont pas des erreurs démontrées : par exemple, Lexique écrit `maʁi` alors que le TEI FreeDict fournit `maʀi` pour la clé `mari`; `ʁ` et `ʀ` sont des caractères différents, mais le statut FreeDict historique ne déclare pas la notation des balises. Même là où le champ Lexique est nommé IPA, aucune évaluation phonétique indépendante n'a été conduite ici. Les chiffres mesurent recouvrement et différence de représentation, pas exactitude, qualité, ni compréhension.

## 7. Risques et conditions avant tout adaptateur

1. **Identité/provenance :** chaque candidat doit transporter source `Lexique 4.00`, URL, SHA observé, licence, référence de ligne stable (ou clé reproductible) et champ source. Ne pas fabriquer d'identifiant d'entrée pérenne s'il n'existe pas dans le TSV.
2. **Alternatives :** préserver chaque ligne/analyse, y compris les lignes de même surface avec plusieurs lemmes, catégories et valeurs IPA. Ne pas choisir la première ligne.
3. **Notation :** établir le contrat de `3_Phono_IPA` et `2_Phono`, les diacritiques, caractères composés/combinants, séparateurs et normalisation. Ne pas envoyer les valeurs de Lexique au décodeur FreeDict sans accord de schéma.
4. **Conflits :** conserver séparément les sources et variantes FreeDict/Lexique. Aucun arbitrage de priorité ni fusion des chaînes n'est justifié par cette inspection.
5. **P1 :** distinguer correspondance exacte de surface, analyse grammaticale P1 et candidat Lexique. Un lemme fourni par Lexique n'est pas une confirmation indépendante de P1 et ne désambiguïse pas un sens.
6. **P6-G/H :** les champs de syllabation Lexique peuvent fournir une observation lexicale sourcée; ils ne certifient ni syllabation métrique contextuelle, ni rime, ni convention de versification.
7. **Évaluation :** FreeDict ne peut pas servir de vérité d'exactitude contre lui-même; LeXiK reste isolé des ressources opérationnelles et les évaluations P6-V/V2 sont dépendantes de sa famille de références. Avant tout gain revendiqué, constituer une nouvelle référence indépendante, licite et tenue à l'écart du développement, avec règles fixées d'avance.
8. **Licence :** préserver attribution, lien de licence, modifications et ShareAlike pour tout dérivé redistribué; conserver le TSV hors dépôt tant qu'une décision de publication n'est pas prise.

La couverture plus vaste pourrait aider les formes que FreeDict ne contient pas; elle ne corrigerait pas par elle-même les ambiguïtés, le choix contextuel, une représentation inadéquate ou une liaison absente. Pour `mari`, `Marie` et `marié`, les formes sont déjà disponibles des deux côtés : les lignes Lexique ajoutent des alternatives morphologiques et une autre chaîne phonétique, mais n'établissent pas une correction de sens.

## 8. État des HOLD et décision technique

- `lexicon.db`, les trois manifestes, FreeDict et LeXiK : préservés et non modifiés.
- LeXiK : diagnostic/évaluation seulement, toujours hors du chemin opérationnel.
- SENS : aucune liaison P6-I/SENS ajoutée ou requise.
- Phonétique acoustique, audio, maîtrise générale des rimes et généralisation : HOLD inchangés.
- P6-A/P6 global : pas de fermeture revendiquée par l'acquisition d'un lexique écrit.
- Aucun adaptateur, changement runtime, test global, commit ou push dans cette mission.

**Décision technique unique :** préparer une mission distincte pour spécifier puis construire un adaptateur P6 optionnel Lexique 4.00, seulement après définition de son contrat de notation/provenance et de la politique de coexistence avec FreeDict; ne pas raccorder les données au runtime avant ces conditions et une référence indépendante.

## Reproduction et état final

Les objets restent dans le staging isolé indiqué en §1. SHA/tailles peuvent être revérifiés avec `Get-FileHash -Algorithm SHA256` et `Get-Item`. Le TSV est lu en UTF-8 strict avec séparateur tabulation; les agrégats de couverture se recalculent en comparant `1_Mot` aux `lemma_candidates` de l'extraction FreeDict, clé Unicode NFC + `casefold`, et les transcriptions `3_Phono_IPA` aux `raw_pronunciation` sans normalisation phonologique.

HEAD et branche finaux identiques à l'initial. L'état Git final contient uniquement l'ajout de ce rapport dans le périmètre de mission; les trois manifestes apparaissent toujours comme WIP préexistant. Aucun corpus canonique, producteur, test, référence LeXiK ou preuve historique n'a été changé.

`KX108_ONLY — MEMORY_WRITE_HOLD — NON-FREEZE`
