# Brody — P6-D : préservation GitHub et recherche des sources

2026-11-05 — LANGUAGE / LEXICAL CORPUS / P6 — MEDIUM — NON_FREEZE.

**P6_BUILD_PRESERVED — GITHUB_PUBLICATION_VERIFIED — LINGUISTIC_SOURCES_PARTIAL.**

P0–P5 PRESERVED ; P6-A/B/C PARTIAL ; P6 OVERALL PARTIAL ; P7_NOT_STARTED.

## A. Préservation GitHub effectivement réalisée

Base locale : `99a71e55c7505fb51871e139a3c632aa099f15ab`, branche P5
`codex/brody-p5-four-blockers-20261105`. Index vide avant préparation ; branche
cible absente localement et sur GitHub. Création de la branche sans remplacer le
worktree, puis staging explicite des fichiers vérifiés ; aucun add global.

- Branche publiée : **codex/brody-p6-evidence-20261105**.
- Commit complet : **17b85f8c1a386542f2b0f9e79d4b6c027c23819a**.
- Message : `feat(brody): preserve P6 expressive and lexical recovery evidence`.
- [Commit GitHub](https://github.com/Eaubin08/obsidia-x108-proofs/commit/17b85f8c1a386542f2b0f9e79d4b6c027c23819a).
- [Arbre publié](https://github.com/Eaubin08/obsidia-x108-proofs/tree/17b85f8c1a386542f2b0f9e79d4b6c027c23819a).

Le push a créé uniquement cette branche et son upstream. L'API GitHub a ensuite
confirmé la branche et lu le commit exact avec le message attendu. Ce contrôle
distant est distinct du SHA Git local et du succès de la commande push.
Aucune PR créée, aucun merge ni modification de main ou de la référence P5.

### Validation et intégrité

Le validateur existant `tools/validate_brody_p6_c_offline.py` a été exécuté :
**144 PASS / 0 FAIL**, sans nouveau test ni modification du code linguistique.
Gardes : 0 réseau, 0 subprocess, 0 écriture hors artefacts, 0 lecture de session
privée ; 14 connexions SQLite readonly.

Avant cette relance, les sorties combinées précédentes ont été copiées et leurs
empreintes vérifiées dans `docs/evidence/p6_d_local_20261105/prior_validation/`.
La relance autorisée a régénéré les sorties combinées P6-C ; leurs précédentes
versions ne sont donc pas perdues. Les autres preuves originales et rapports
originaux n'ont pas été réécrits pour la publication.

SHA-256 SQLite préservé :
`a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`.
Les trois manifestes WIP et INGESTION_REPORT conservent également leurs SHA de
reprise, contrôlés avant/après validation puis avant commit. Aucun repinning.

### Contenu exact du commit et exclusions

**66 fichiers, 2 241 309 octets de blobs stagés** :

- 9 modules/tests/validateurs P6.
- 3 copies publiques des rapports P6-A/B/C, sous `docs/public_p6/`.
- 54 fichiers de preuves publiques, dont README et manifeste de traçabilité,
  sous `docs/evidence/p6_public_20261105/`.

La liste exacte est dans l'annexe générée depuis le commit et dans
`docs/evidence/p6_d_local_20261105/publication.json`. Aucun fichier non suivi
n'a été présumé P6 par défaut.

Exclusions : `lexicon.db`, ZIP lexical de 135,8 Mo, environnements et caches
ignorés, trois manifestes WIP, rapports originaux, trois répertoires de preuves
originaux et snapshots/checkpoints locaux. Aucun secret, session, .env ou fichier
hors périmètre ajouté.

Les XML contenaient un nom de machine et certaines preuves/rapports des chemins
locaux. Des **dérivés séparés** ont été produits, sans publier ces valeurs.
`PUBLICATION_MANIFEST.json` conserve 55 correspondances original/public avec SHA
et transformations. Chemins absolus, hostname et identifiants locaux de forme
UUID ont été expurgés ; les résultats de tests restent inchangés. Un blanc terminal
dans un ancien XML FAIL a été retiré uniquement du dérivé et tracé. Les octets LF
publics ont été alignés sur les blobs Git avant vérification des empreintes.

Le contrôle a porté sur les **blobs stagés** : sélection exacte, SHA de chaque
dérivé, scan des motifs de chemins/identifiants/credentials, absence de données
corpus et WIP, puis `git diff --cached --check`. La revue indépendante a confirmé
les 55 correspondances et les exclusions. Aucun original n'a été nettoyé pour
le rendre publiable.

Le présent rapport P6-D et ses preuves locales sont créés **après** la sauvegarde
A/B/C. Ils restent locaux ; aucun second commit documentaire automatique.

## B. Recherche des sources, références et vérifications

La recherche a commencé après la confirmation GitHub. Aucun téléchargement
d'archive, extraction distante, exécution de script distant ou ingestion.
Les lectures web/API portent sur métadonnées, documentation et textes source
inspectables ; elles ne constituent pas une récupération locale des archives.

### Périmètre GitHub Obsidia

Les dépôts accessibles ont été inventoriés, puis la recherche de fichiers limitée
à quatre dépôts pertinents : proofs, Brody-world, Jarvis et un dépôt de preuve
apparenté. Les requêtes ciblées XMLittré et linguistic_corpus n'ont produit aucun
résultat indexé ; les limites d'indexation empêchent d'en déduire une absence.

Les releases de proofs et de trois dépôts pertinents ont été examinées. Seule
la release linguistique déjà connue
[brody-p5-corpus-20261105](https://github.com/Eaubin08/obsidia-x108-proofs/releases/tag/brody-p5-corpus-20261105)
fournit le ZIP dérivé épinglé ; aucun brut linguistique identifié dans ces listes.
L'autre archive portable observée concerne un runtime, pas les sources lexicales.

La recherche n'a pas été limitée à la branche courante : références Brody/Jarvis
et sauvegardes portables identifiées ; chemin `_external_sources` interrogé au
commit de provenance `d4e93f994155a9bec26cc53c6ea5dc9a781bd71a`, sur une sauvegarde
portable explicitement nommée et sur
`feat/jarvis-advanced-obsidia-integration-v0` : réponses 404 pour ce chemin.
La configuration Git locale ne déclare pas de filtre LFS. Il ne s'agit pas d'une
preuve d'absence sur toutes les branches, tous les dépôts ou toutes les machines.

### Classification des ressources

FOUND_VERIFIED signifie ci-dessous que **l'objet nommé dans la ligne** a été
inspecté et identifié ; le statut d'un échantillon n'est pas transféré à son ZIP.

| Source / objet | Version / format / licence | Empreinte et emplacement | Statut et limite |
|---|---|---|---|
| ZIP portable Brody dérivé | pin P5 ; ZIP SQLite + 4 JSON | local ignoré, nom brody-lexical-corpus-a9583d24.zip ; SHA calculé 4f82144ef2c6a9c1444667344366b135dc085219cee1ba7cc0c5e51a1d4ecda8, identique au digest de la release | FOUND_VERIFIED pour ce dérivé ; aucune source brute |
| OEWN archive JSON exacte | 2025-edition normale, JSON ; CC-BY 4.0 et attribution WordNet sous-jacent | asset GitHub 350542445, 9 986 555 octets ; digest distant 7d749f6e2c39e6970e4997839dcf6e42fd281f3c2fae0171d2192bae8cfa4b51 égal au manifeste | FOUND_UNVERIFIED pour le contenu du ZIP ; métadonnées concordantes, aucun SHA recalculé sur ses octets |
| OEWN échantillons source YAML | tag 2025-edition → dc343f2683279ecbb13fab4e2fd778d7b162d287 | fichiers noun.Tops, noun.body et entries-y ; Git blob SHA et champs inspectés dans source_discovery.json | FOUND_VERIFIED pour ces textes à cette référence ; pas validation des fichiers JSON générés |
| OEWN 2025+ | distribution distincte, JSON | digest distant 8832b8fa26a14c0ba8c99bb1ef8db6f9e122a6d9193b65ca9e0ef572580fee7e | VERSION_MISMATCH comme remplacement de l'archive attendue ; exclue |
| XMLittré | ZIP master mutable ; textes domaine public, enrichissement XML CC-BY-SA 3.0 | Bitbucket Mytskine/xmlittre-data ; SHA attendu 7d2f4205b70b49d0d6503cb0f9b70b16ee428350be8f8c3260ad1d5876274448 | REFERENCED_NOT_RECOVERED ; dépôt/API non inspectables avec les outils, commit et octets non établis |
| FreeDict fra-eng | TEI P5, édition interne 0.4.1, date 2018-08-11 ; GPL v2 ou ultérieure | fra-eng/fra-eng.tei, 2 691 924 octets selon GitHub ; blob 655b0732cff5066aca428104720739f640b02dea ; SHA attendu de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114 non calculé | FOUND_UNVERIFIED pour l'identité épinglée ; champs source réellement observés sur master |
| Morphalou 3.1 CSV ToutEnUn | ZIP CSV ; LGPL-LR | Hugging Face datasets-CNRS/Morphalou ; SHA affiché 4fc815cbf17aecdf1b47f6bbc263489a460fd8d11ae17e6b522336c72bd0e333 égal au manifeste | FOUND_UNVERIFIED pour le contenu CSV ; pointeur Xet et documentation inspectés, aucun ZIP lu |
| UniMorph FR / EN | TSV, versions déclarées dans le registre ; CC-BY-SA 4.0 | URLs et SHA déjà déclarés dans DOWNLOAD_MANIFEST | REFERENCED_NOT_RECOVERED dans cette passe ; pas de nouvelle inspection des octets |
| Dicollecte thes_fr | groupes lexicaux .dat ; licences déclarées MPL/LGPL/GPL | URL LibreOffice et SHA du manifeste | REFERENCED_NOT_RECOVERED ; données dérivées présentes ne prouvent pas le contenu brut actuel |
| WordNet exceptions Princeton | ZIP morphologique, distinct d'OEWN ; licence WordNet déclarée | URL NLTK et SHA du manifeste | REFERENCED_NOT_RECOVERED ; aucune substitution de version |

Ni ABSENT universel ni LICENSE_BLOCKED ne sont déclarés faute de preuve.
Les octets originaux manquent localement ; une URL inaccessible à un outil ne
prouve pas que la ressource est supprimée.

### Sources primaires consultées

- [Release OEWN 2025](https://github.com/globalwordnet/english-wordnet/releases/tag/2025-edition),
  [métadonnées de release](https://api.github.com/repos/globalwordnet/english-wordnet/releases/tags/2025-edition),
  [licence à la référence immuable](https://github.com/globalwordnet/english-wordnet/blob/dc343f2683279ecbb13fab4e2fd778d7b162d287/LICENSE.md).
- [Source noun.Tops](https://github.com/globalwordnet/english-wordnet/blob/dc343f2683279ecbb13fab4e2fd778d7b162d287/src/yaml/noun.Tops.yaml),
  [source entries-y](https://github.com/globalwordnet/english-wordnet/blob/dc343f2683279ecbb13fab4e2fd778d7b162d287/src/yaml/entries-y.yaml).
- [FreeDict TEI déclaré](https://raw.githubusercontent.com/freedict/fd-dictionaries/master/fra-eng/fra-eng.tei),
  [métadonnées du répertoire à la référence résolue](https://api.github.com/repos/freedict/fd-dictionaries/contents/fra-eng?ref=5bdceeac8d0dba3298c1bebe734f60d54dad30f7).
- [Morphalou : documentation](https://huggingface.co/datasets/datasets-CNRS/Morphalou/blob/main/README.md),
  [pointeur du ZIP exact](https://huggingface.co/datasets/datasets-CNRS/Morphalou/blob/main/Morphalou3.1_formatCSV_toutEnUn.zip).
- [FAQ officielle XMLittré](https://www.littre.org/faq),
  [dépôt déclaré](https://bitbucket.org/Mytskine/xmlittre-data).

## C. Données utiles réellement observées

| Capacité | État | Preuve / distinction |
|---|---|---|
| Lemmatisation, définitions et listes persistées | AVAILABLE sur le corpus dérivé | données déjà validées par P5/P6-C ; pas une récupération des sources originales |
| Relations OEWN au niveau des sens | PARTIAL | entries-y à la référence immuable contient dix champs antonym ; exemple yang%1:09:00:: → yin%1:09:00:: ; les lignes DB correspondantes ont des IDs de synset et des listes antonyms vides |
| Hyperonymie et méronymie OEWN | PARTIAL | noun.Tops contient hypernym, mero_part et mero_substance ; exemple 00001930-n → hypernym 00001740-n ; relations JSON exactes et comptes du ZIP non inspectés |
| Hyponymie et holonymie | UNVERIFIED pour les octets attendus | ne pas produire d'inverses à partir des relations observées ; il faut examiner leur représentation dans l'archive exacte |
| Identifiants de sens et de synsets | PARTIAL | entries-y distingue IDs lexicaux et synset ; l'interface actuelle utilise les IDs de synset comme sense_id OEWN, donc une future extraction doit conserver les deux niveaux |
| Définitions et figures XMLittré intégrales | UNVERIFIED pour l'archive attendue | FAQ et article officiel indexé confirment un contenu riche ; 403 pour la page lion et accès au dépôt impossible ; aucune suite de définition tronquée récupérée |
| Prononciations françaises FreeDict | PARTIAL | champs pron effectivement observés : lion → ljɔ̃, liquide → likid, Abyssin → abisɛ̃ ; intégrité épinglée et qualité non validées |
| Couverture phonétique Morphalou | UNVERIFIED pour le CSV exact | documentation annonce 93 695 lemmes et 522 662 formes transcrites ; aucune colonne ni transcription du ZIP CSV encore inspectée |
| Prononciations OEWN | AVAILABLE dans l'échantillon anglais | entrées de pronunciation et variantes GB observées ; ne constituent pas une ressource française |
| Syllabation française vérifiée | MISSING dans les données raccordées | une chaîne pron ne fournit pas automatiquement une segmentation correcte |
| Sons terminaux et rimes françaises | MISSING comme capacité source raccordée | phonèmes fiables et contexte de prononciation nécessaires ; aucune conformité de rime démontrée |
| Versification et métrique françaises | MISSING | ni TEI lexical ni transcription seule ne vérifie e caduc, liaison, diérèse/synérèse et conventions métriques |

FreeDict fournit également plusieurs sens/traductions là où l'ingesteur actuel
conserve seulement la première glose. Son historique interne attribue la
phonétique à une génération automatique depuis MBRODICT ; des anomalies sont
possibles. Aucun pron n'est promu comme prononciation fiable du runtime.

Le TEI a été observé sur master. Une référence de dépôt
`5bdceeac8d0dba3298c1bebe734f60d54dad30f7` et le blob de fichier sont connus,
mais la lecture du texte à cette référence immuable n'a pas abouti avec l'outil.
Le texte lu sur master n'est donc pas attesté ici byte-for-byte contre cette
référence ni contre le SHA-256 historique du manifeste.

La release OEWN distingue explicitement 2025 normale et 2025+. Les échantillons
du dépôt et les artefacts générés ne sont pas assimilés sans comparaison. En
particulier, les antonymes sont au niveau lexical dans l'échantillon : l'importeur
actuel ne lisant que les fichiers de synsets, remplir simplement un champ vide
à partir d'un lemme serait insuffisant et pourrait rattacher le mauvais sens.

## D. Blocages et plus petite intégration ultérieure

1. Le ZIP OEWN exact est localisé avec métadonnées d'identité concordantes, mais
   son contenu n'est pas lu. Les champs JSON et les relations réellement
   restaurables restent à vérifier avant tout extracteur ou raccordement.
2. XMLittré reste sans archive et sans commit d'origine identifié. L'article web
   ou une nouvelle version master ne peut pas remplacer les octets du pin.
3. FreeDict offre une piste française concrète ; il faut vérifier les octets
   exacts et auditer les transcriptions automatiques avant de les utiliser.
4. Morphalou offre une piste documentée plus large, mais sa disponibilité
   phonétique dans le format CSV attendu reste à démontrer par inspection.

Le plus petit raccordement envisagé, **non réalisé**, est un sidecar FreeDict
préservant vedette, pron brut, identité d'entrée, version, licence, SHA et indices
de qualité, après vérification de la source exacte. Cela ne demanderait ni
réécriture de lexicon.db ni production de syllabes/vers à partir de suppositions.
Le port P6-A actuel reçoit des lignes déjà annotées : le passage d'un pron de mot
à une prononciation de ligne n'est pas acquis et reste une décision séparée.

Pour OEWN, un éventuel raccordement distinct devra conserver identités de sens
lexicaux et synsets, type et direction de relation, version et cibles originales.
Aucun nouveau moteur expressif ni inverse automatique n'est préparé ici.

## E. État final et preuves

- **P6_BUILD_PRESERVED**.
- **GITHUB_PUBLICATION_VERIFIED**.
- **LINGUISTIC_SOURCES_PARTIAL** : sources exactes localisées en métadonnées,
  échantillons inspectés, archives originales non récupérées localement.
- **P6-A PARTIAL — P6-B PARTIAL — P6-C PARTIAL — P6 OVERALL PARTIAL**.
- **P0–P5 PRESERVED — P7_NOT_STARTED**.

Le rapport distingue chaque empreinte attendue, digest distant et SHA réellement
calculé. `source_discovery.json`, `local_archive.json`, `publication.json`,
`staged_review.json` et `final_verification.json` restent dans le dossier local
P6-D. Les données privées retirées des dérivés ne sont pas reproduites ici.

État Git après publication : branche dédiée au commit indiqué, index vide ;
trois manifestes WIP toujours modifiés ; rapports et preuves originaux conservés
non suivis, ainsi que ce rapport et les preuves locales P6-D. Le corpus et le ZIP
restent ignorés. Aucun fichier linguistique n'a changé pendant la recherche.

KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE. Aucun déploiement, migration,
ingestion, modification Studio/SENS/KX108, changement de modèle ou écriture mémoire.

## Annexe ? liste exacte des 66 fichiers committ?s

```text
app/semantic/lattice/corpus_recovery.py
app/semantic/lattice/expressive_structures.py
app/semantic/lattice/verse_evidence.py
docs/evidence/p6_public_20261105/PUBLICATION_MANIFEST.json
docs/evidence/p6_public_20261105/README.md
docs/evidence/p6_public_20261105/p6_20261105/composition.json
docs/evidence/p6_public_20261105/p6_20261105/examples.json
docs/evidence/p6_public_20261105/p6_20261105/guard.json
docs/evidence/p6_public_20261105/p6_20261105/import_origins.json
docs/evidence/p6_public_20261105/p6_20261105/independent.json
docs/evidence/p6_public_20261105/p6_20261105/independent_probe.py
docs/evidence/p6_public_20261105/p6_20261105/initial_resource_failure.xml
docs/evidence/p6_public_20261105/p6_20261105/resources.json
docs/evidence/p6_public_20261105/p6_20261105/results.xml
docs/evidence/p6_public_20261105/p6_20261105/second_provenance_failure.xml
docs/evidence/p6_public_20261105/p6_20261105/third_native_normalization_failure.xml
docs/evidence/p6_public_20261105/p6_20261105/verification.json
docs/evidence/p6_public_20261105/p6_c_20261105/combined/cold_path.json
docs/evidence/p6_public_20261105/p6_c_20261105/combined/composition.json
docs/evidence/p6_public_20261105/p6_c_20261105/combined/critical_integrity.json
docs/evidence/p6_public_20261105/p6_c_20261105/combined/examples.json
docs/evidence/p6_public_20261105/p6_c_20261105/combined/guard.json
docs/evidence/p6_public_20261105/p6_c_20261105/combined/import_origins.json
docs/evidence/p6_public_20261105/p6_c_20261105/combined/recovered_stored_records.json
docs/evidence/p6_public_20261105/p6_c_20261105/combined/resources.json
docs/evidence/p6_public_20261105/p6_c_20261105/combined/results.xml
docs/evidence/p6_public_20261105/p6_c_20261105/combined/source_availability.json
docs/evidence/p6_public_20261105/p6_c_20261105/final_verification.json
docs/evidence/p6_public_20261105/p6_c_20261105/independent.json
docs/evidence/p6_public_20261105/p6_c_20261105/independent_probe.py
docs/evidence/p6_public_20261105/p6_c_20261105/targeted/cold_path.json
docs/evidence/p6_public_20261105/p6_c_20261105/targeted/composition.json
docs/evidence/p6_public_20261105/p6_c_20261105/targeted/critical_integrity.json
docs/evidence/p6_public_20261105/p6_c_20261105/targeted/examples.json
docs/evidence/p6_public_20261105/p6_c_20261105/targeted/guard.json
docs/evidence/p6_public_20261105/p6_c_20261105/targeted/import_origins.json
docs/evidence/p6_public_20261105/p6_c_20261105/targeted/recovered_stored_records.json
docs/evidence/p6_public_20261105/p6_c_20261105/targeted/resources.json
docs/evidence/p6_public_20261105/p6_c_20261105/targeted/results.xml
docs/evidence/p6_public_20261105/p6_c_20261105/targeted/source_availability.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/before_uri_guard.xml
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/combined/cold_path.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/combined/composition.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/combined/examples.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/combined/guard.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/combined/import_origins.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/combined/resources.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/combined/results.xml
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/final_verification.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/independent.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/independent_probe.py
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/targeted/composition.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/targeted/examples.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/targeted/guard.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/targeted/import_origins.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/targeted/resources.json
docs/evidence/p6_public_20261105/p6_reconciliation_20261105/targeted/results.xml
docs/public_p6/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P6_20261105.md
docs/public_p6/BRODY_P6_CORPUS_RECOVERY_AND_INGESTION_20261105.md
docs/public_p6/BRODY_P6_RESOURCES_AND_CLOSURE_20261105.md
tests/test_language_expressive_structures.py
tests/test_p6_corpus_recovery.py
tests/test_p6_resource_reconciliation.py
tools/validate_brody_p6_c_offline.py
tools/validate_brody_p6_offline.py
tools/validate_brody_p6_reconciliation_offline.py
```

**Prochaine action technique unique : récupérer, après autorisation explicite,
le TEI FreeDict fra-eng exact et vérifier son SHA-256 attendu
de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114,
avant toute extraction phonétique.**
