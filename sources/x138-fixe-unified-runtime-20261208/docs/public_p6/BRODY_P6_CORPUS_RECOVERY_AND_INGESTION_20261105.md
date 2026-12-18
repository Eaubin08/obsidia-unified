> Public derivative: personal paths/identifiers redacted; originals and snapshots remain local. Historical validator output directories mentioned below are local reproduction paths. Published evidence and original/public SHA mappings: [publication index](../evidence/p6_public_20261105/README.md).

# Brody — P6-C : récupération des sources et réconciliation d'ingestion

2026-11-05 — LANGUAGE / LEXICAL CORPUS / P6 — risque MEDIUM.

**P0–P5 PRESERVED — P6-C PARTIAL — P6-A PARTIAL — P6-B PARTIAL — P6 OVERALL PARTIAL — P7_NOT_STARTED.**

## A. Reprise, protections et ressources

HEAD : `99a71e55c7505fb51871e139a3c632aa099f15ab` ; branche
`codex/brody-p5-four-blockers-20261105`. Les fichiers locaux P6 non committés
constituent la base ; aucune restauration depuis HEAD. Les empreintes finales de
la réconciliation précédente correspondent, ses seize snapshots sont intacts.
Le XML antérieur contient **129 tests, 0 échec** ; aucune réexécution au démarrage.

Avant modification, le checkpoint P6-C a copié et vérifié **20 fichiers** :
sources/tests/runners/rapports P6, métadonnées de preuve antérieures et preuves
combinées 129/0. Leurs SHA sont dans `LOCAL_ONLY_CHECKPOINT (excluded from publication)`.
Les preuves antérieures restent à leur emplacement et ne sont pas réécrites.

Protection de corpus explicitement appliquée : `lexicon.db`, pin et manifestes
historiques sont des entrées readonly ; aucune migration, aucun repinning.
Le builder historique contient `DROP TABLE` dans `init_db` et une écriture directe
de la DB : son main n'a pas été exécuté. Ses fonctions d'import ne sont invoquées
que sur des ZIP synthétiques en mémoire et un collecteur d'INSERT sans SQLite
inscriptible. Aucun chemin protégé KX108/proof/seal/mémoire/Studio ciblé.
L'inventaire `.Codex/context/PROTECTED_SCOPE.md` reste absent du clone ; aucune
autorisation supplémentaire n'est déduite de cette absence.

### Identités effectivement disponibles

| Ressource | Version déclarée | Identité déclarée / licence | État observé |
|---|---|---|---|
| XMLittré | XMLittré (Gannaz / Littre.org), révision exacte non documentée dans les artefacts présents | xmlittre_data.zip ; SHA 7d2f4205b70b49d0d6503cb0f9b70b16ee428350be8f8c3260ad1d5876274448 ; CC-BY-SA 3.0 / Public Domain déclaré | SOURCE_REFERENCED_ONLY ; fichier SOURCE_MISSING aux emplacements examinés ; contenu SOURCE_UNVERIFIED |
| Open English WordNet | 2025-edition | english-wordnet-2025-json.zip ; SHA 7d749f6e2c39e6970e4997839dcf6e42fd281f3c2fae0171d2192bae8cfa4b51 ; CC-BY 4.0 déclaré | SOURCE_REFERENCED_ONLY ; fichier SOURCE_MISSING ; contenu SOURCE_UNVERIFIED |
| Princeton WordNet exceptions | WordNet 3.0 Exceptions | wordnet_exceptions.zip ; morphologie, distinct d'OEWN | SOURCE_REFERENCED_ONLY / SOURCE_MISSING ; pas un remplacement du réseau OEWN |
| Morphalou, UniMorph FR/EN, Dicollecte, FreeDict | versions du registre épinglé | noms, licences et SHA conservés dans resources.json | dérivés présents en DB ; les cinq fichiers bruts correspondants restent SOURCE_MISSING |
| Corpus dérivé actuel | pin P5 actuel | SQLite SHA a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd | SOURCE_PRESENT comme corpus dérivé vérifié, pas comme archive originale |
| Archive portable de reprise | brody-lexical-corpus-a9583d24.zip | SHA 4f82144ef2c6a9c1444667344366b135dc085219cee1ba7cc0c5e51a1d4ecda8 | archive de DB et quatre métadonnées selon son manifeste ; aucune archive brute listée |

Les versions/licences sont les déclarations du registre et des manifestes
épinglés. Le présent travail n'authentifie pas indépendamment une licence, un
commit XMLittré original ou le contenu d'une archive absente. Aucune version
d'un autre téléchargement ou d'un autre corpus n'a été substituée.

### Localisation ciblée, dans l'ordre demandé

1. Pour chaque nom exact du DOWNLOAD_MANIFEST : emplacement brut prévu,
   racine du clone et `data/linguistic_corpus`. Aucune des huit sources retrouvée.
2. Chemin secondaire déclaré `_external_sources/lexicon/download_manifest.json` :
   absent ; aucun `local_path` n'est présent dans le manifeste actuel. Le chemin
   d'archive de l'ancien PC explicitement cité par le document de reprise est
   également absent sur ce PC ; aucun parcours de son répertoire parent.
3. Configuration effective : options CLI `--raw-dir`, `--manifest`, `--db-path` ;
   pas d'autre répertoire local configuré retrouvé dans ces contrats. Aucun scan
   récursif du disque. Le chemin `<REDACTED_ABSOLUTE_PATH>` d'exemple dans le document de reprise
   n'est pas traité comme configuration réelle.
4. Références existantes : l'URL OEWN de la release 2025-edition et les URL
   XMLittré/Morphalou/etc. sont dans le manifeste ; aucune archive téléchargée.
   Le manifeste portable décrit exclusivement le dérivé épinglé. Le listing Git
   ciblé des noms XMLittré/WordNet/ZIP/LFS ne fournit pas d'archive suivie ;
   `.gitattributes` ne déclare pas de filtre LFS. Aucun fetch/LFS/download lancé.

`combined/source_availability.json` conserve les chemins exacts examinés, les SHA
attendus et les deux niveaux : référence documentaire et disponibilité locale.
Ces observations ne prouvent pas une absence sur tout Obsidia ; les emplacements
non déclarés, autres machines et archives externes restent NOT_TESTED.

## B. Chaîne d'ingestion effective

```text
DOWNLOAD_MANIFEST (id, nom exact, URL, SHA, licence)
  → download_linguistic_corpora.py : éventuel téléchargement historique,
    SHA vérifié, local_path dans le manifeste secondaire
  → build_linguistic_corpus.py : raw_dir/filename, puis item.local_path,
    SHA vérifié avant import ; fallback de manifeste dans raw_dir.parent
  → parseurs spécialisés et transformations ci-dessous
  → tables sources / lemmas / inflections / senses de lexicon.db
  → get_senses_and_synonyms : au plus 20 sens exacts, sans ordre SQL explicite
  → grammaire et projections P1–P5 ; projecteur expressif P6
  → NOUVEAU port P6-C optionnel : tous les sens persistés exacts, ORDER BY id,
    dossier additionnel et arêtes de listes sourcées ; aucune réécriture de DB
```

### XMLittré — `scripts/build_linguistic_corpus.py:525`

- Membres ZIP finissant par `.xml`, triés ; ElementTree en événements end ;
  balise exacte `entree`. Attribut terme : strip, minuscules, segment avant
  première virgule. La nature est ramenée à une catégorie POS par fragments.
- `corps//sens` : au plus quatre premiers ; en leur absence, première variante.
- Chaque nœud descendant est visité ; texte et tail sont ajoutés si le nœud
  n'est pas cit/auteur/ref/bibl. **Cela ne supprime pas tout leur sous-arbre** :
  un descendant d'un nœud exclu peut encore contribuer au texte.
- Jointure par espace, suppression d'un préfixe numérique (`n°` ou `n)`),
  normalisation des espaces ; rejet des textes de longueur ≤5 ; `[:400]`.
- ID de stockage `littre_<compteur>` : généré par l'import, non identité XML.
  Sens, catégories et exemples sont aplatis ; synonymes/antonymes forcés vides.
  L'ordre d'import détermine le compteur ; pas de liaison XML originale stockée.

### OEWN — `scripts/build_linguistic_corpus.py:396`

- Membres ZIP `.json` commençant directement par noun./verb./adj./adv. ; les
  noms préfixés par un dossier ne satisfont pas ce filtre.
- Le parseur examine partOfSpeech, definition et members. POS simplifié ;
  liste de définitions jointe avec `; ` ; membres non textuels écartés.
- Une ligne par membre textuel, casse du membre et identifiant du synset
  conservés ; liste synonyms = membres textuels ; antonyms = `[]` explicite.
- Les autres champs ne sont pas transférés ; exception par fichier comptée
  comme rejet. Sans archive, on ne sait pas lesquels existent réellement dans
  le snapshot original, ni combien de relations seraient récupérables.

### Autres contrats effectivement reliés

Morphalou/UniMorph/WordNet exceptions alimentent morphologie et lemmes ;
Dicollecte fournit les groupes de synonymes ; FreeDict extrait orthographe,
catégorie et première traduction/définition. Le stockage lexical courant ne
possède ni colonnes phonétiques ni tables de relations typées. Aucune de ces
sources n'est utilisée ici pour remplacer une version manquante de Littré/OEWN.

## C. Matrice des pertes et niveaux de preuve

| Source | Champ original | Transformation observée | Destination | État / conséquence |
|---|---|---|---|---|
| Littré | sens au-delà du quatrième | sélection [:4] | aucune ligne au-delà | transformation réductrice démontrée sur fixture ; contenu réel supplémentaire SOURCE_UNVERIFIED |
| Littré | définition >400 caractères | aplatissement puis [:400] | senses.definition | réduction démontrée sur fixture ; 2 490 définitions persistées de longueur exactement 400, signal compatible avec le plafond, pas preuve de leur longueur originale |
| Littré | balises, numérotation, espaces | jointure, regex et normalisation | texte aplati | structure non conservée ; aucun inverse fiable depuis la DB |
| Littré | citations/auteurs/ref/bibl | texte/tail des nœuds nommés ignorés, descendants toujours visités | texte partiel | filtre exact démontré ; suppression intégrale des citations non revendiquée |
| Littré | identifiants XML | compteur littre_N substitué dans l'enregistrement | sense_id | identité originale non extraite ; champs originaux et valeurs SOURCE_UNVERIFIED |
| Littré | marques Fig. et exemples | deviennent texte, sous réserve des filtres/plafonds | definition | certaines marques réellement stockées et déjà exposées par P6-B ; structure originale non récupérée |
| OEWN | ID synset, membres | ID et membres textuels conservés | sense_id et synonyms JSON | données réellement présentes ; appartenance au synset réexposée par P6-C |
| OEWN | synonymie | liste des membres, une ligne par tête | synonyms JSON | appartenance stockée attestée ; aucune relation de sens contextualisée déduite |
| OEWN | antonymie | sortie initialisée à [] | antonyms JSON vide | vidage du champ de sortie démontré ; présence d'antonymes dans le ZIP original SOURCE_UNVERIFIED |
| OEWN | hyper/hypo/méro/holonymie | aucun champ correspondant lu | aucune destination dédiée | contrat non consommateur démontré ; contenu et direction source SOURCE_UNVERIFIED |
| DB actuelle | sens anglais au-delà de 20 par lemme | LIMIT 20 de l'interface existante | non exposés par ce lookup | **perte d'exposition réelle**, récupérée par port P6-C ; break 75 contre 20, run 57 contre 20 |
| DB actuelle | ID SQLite, versions/licences/SHA du registre | absents de SenseDefinition courant | sources et senses toujours présents | données stockées mais non exposées dans le contrat lexical courant ; conservées dans le dossier P6-C |
| Sources originales | prononciation/syllabes/accents/G2P | pas de contrat d'extraction établi | aucune structure sonore en DB | SOURCE_UNVERIFIED sans les sources ; P6_A_PHONETIC_RESOURCE_MISSING sur le périmètre local consommable |

La passe ne confond donc pas données potentiellement filtrées, champs source
inconnus et données effectivement récupérables dans le corpus dérivé présent.
Les fixtures prouvent des comportements du code ; elles ne prouvent pas que les
fichiers originaux contiennent les exemples synthétiques ou les mêmes champs.

## D. Réparations appliquées et raccordement P6

Nouveau `app/semantic/lattice/corpus_recovery.py` :

- `recover_stored_lexicon(lemmas, language='fr')` contrôle le SHA du corpus,
  ceux de MANIFEST et INGESTION_REPORT contre le pin, et les SHA/licences du
  registre contre DOWNLOAD_MANIFEST. La version est **copiée du registre épinglé**
  et contrôlée non vide ; elle n'est pas authentifiée depuis l'archive absente.
- Connexion au chemin exact du corpus en `mode=ro`, `PRAGMA query_only=ON`,
  fermeture explicite. Aucun paramètre de DB destination ni migration.
- Requête paramétrée, correspondance exacte et sensible à la casse des lemmes,
  langue explicite fr/en, tri ORDER BY id, aucun LIMIT 20. Au plus 256 formes
  demandées, sans troncature silencieuse. Doublons de requête retirés, pas de
  fusion des sens ou des langues.
- Conservation de tous les champs de ligne : ID SQLite, sense_id, lemme, langue,
  catégorie, définition exacte persistée, chaînes JSON brutes synonyms/antonyms.
  Les listes parsées et le registre de source complet sont des ajouts.
- Dossier déterministe `BRODY_P6_STORED_LEXICAL_RECOVERY_V1`, empreinte native
  digest et portée `ALL_EXACT_MATCHING_PERSISTED_ROWS_NOT_ALL_ORIGINAL_SENSES`.

Arêtes additionnelles réellement produites :

| Source | Arête | Direction / justification |
|---|---|---|
| OEWN persisté | SYNSET_MEMBERSHIP | nœud synset source/version/SHA/langue/ID → lexème membre exact de la liste stockée |
| Dicollecte persisté | SYNONYM_LIST_MEMBER | tête de sens stockée, avec provenance → membre exact de sa liste |
| Antonymes persistés | STORED_ANTONYM seulement si liste non vide | aucune arête produite avec le corpus actuel |

Chaque arête porte rowid, index de membre, champ stocké, empreinte de
l'enregistrement et licence source. Statut **ATTESTED_LEXICAL_RELATION**, portée
**PINNED_CORPUS_STORED_LIST**. Aucune symétrie, transitivité, hiérarchie ou relation
figurative ajoutée. Les arêtes ne remplacent pas les enregistrements bruts et ne
prouvent pas un sens contextuel pour le texte de l'utilisateur.

Sur les dossiers de preuve : break/run = **132 lignes, 330 arêtes d'appartenance** ;
aigle/lion = **6 lignes, 20 arêtes de listes Dicollecte**. Les comptes d'arêtes
incluent leurs occurrences et provenances de ligne, pas une ontologie dédupliquée.
Pour break/run, **92 lignes supplémentaires** sont exposées par rapport aux deux
lookups limités à 20. Ce sont des données déjà présentes dans le dérivé, pas des
antonymes, hyperonymes ou nouveaux sens récupérés depuis les archives originales.

`project_expressive_structures` reçoit seulement une option explicite
`include_stored_lexicon=True`, avec `lexical_language='fr'` ou `'en'`. Elle ajoute
le dossier `stored_lexical_recovery` et des catégories de preuve sans changer les
autres sorties. L'exposition anglaise ne constitue pas une grammaire anglaise.
Sans option, la sortie précédente reste identique. P6 garde son unique moteur
expressif et la projection P5 intacte.

La distinction reste : relation stockée attestée, notes **FIGURATIVE_USAGE_EVIDENCE**
documentaires existantes, candidat d'usage contextuel éventuel et **UNRESOLVED**
pour l'interprétation. Une liste de synonymes ne sélectionne aucun trait figuré.
Les lecteurs P0–P5 et leur LIMIT 20 restent inchangés ; leur évolution serait une
décision séparée.

## E. Preuves, tests et compatibilité

| Vérification exécutée | Résultat |
|---|---|
| Référence de reprise | 129/0 historique, SHA vérifiés ; non réexécutée avant modification |
| Nouveaux tests ciblés | **15 PASS / 0 FAIL** |
| Validation consolidée unique | **144 PASS / 0 FAIL** = 129 acquis + 15 nouveaux |
| Contrôle indépendant | **6 groupes de propriétés PASS** ; processus Python distinct |

Total pytest de cette passe : 159 exécutions de cas, 144 cas distincts, aucun
échec. Les 129 acquis sont revérifiés ici sur le code modifié, sans réécrire leurs
attentes. Aucun audit global P0–P5 ni nouvelle exécution de la compatibilité
historique 15/3. Les trois FAIL historiques ne sont pas effacés par le 144/0 ciblé.

Les tests synthétiques exécutent les fonctions historiques Littré/OEWN sur des
ZIP en mémoire ; le collecteur observe les paramètres d'INSERT réellement
produits. Ils vérifient les limites de sens, la troncature, la casse, les
identifiants, les descendants des balises exclues, les filtres de membres ZIP et
les champs OEWN non transférés. Ils n'exécutent jamais init_db ou le builder sur
le corpus réel.

Les tests réels vérifient tous les champs persistés, la provenance, les versions
copiées, l'ordre reproductible, les limites du lecteur antérieur, les requêtes
invalides, la conservation des alternatives et l'immuabilité du frame/P5. Le
contrôle indépendant compare directement les lignes SQL aux dossiers et démontre
que retirer les deux champs optionnels rend exactement la projection par défaut.

Les entrées critiques (DB, pin, MANIFEST, DOWNLOAD_MANIFEST, INGESTION_REPORT)
sont hachées avant/après chaque gate ; égalité conservée. Le contrôle indépendant
confirme également leur invariance et l'empreinte du dossier anglais :
`7f4b5d1bf926e03b4c4477256449e588494596ef8376746f8bab26799cd531e0`.

Les gardes interdisent réseau, subprocess, lectures privées et écritures hors
du nouveau répertoire de preuves. Tous leurs compteurs de refus restent à zéro.
Les connexions SQLite du gate sont forcées readonly. Sonde indépendante :
**0 réseau / 0 subprocess / 0 écriture / 0 lecture privée, 5 connexions readonly**.
Une erreur de syntaxe dans une première sonde indépendante a arrêté celle-ci
avant exécution ; elle ne constitue pas un défaut de source P6.

Preuves : `targeted/` et `combined/` contiennent XML, gardes, intégrité critique,
origines d'import, dossiers lexicaux, disponibilité des sources et inventaire.
`independent_probe.py` et `independent.json` conservent la sonde indépendante.
`final_verification.json` conserve les SHA finales, préservations et état Git.

## F. Limites et verdict

- **Aucune archive originale récupérée** ; aucun contenu après le caractère 400
  ou après le quatrième sens Littré restauré. La présence d'un texte de longueur
  400 ne permet pas d'inventer sa suite.
- Aucun identifiant XML original reconstitué ; les IDs littre_N restent ceux du
  stockage historique. Aucun antonyme/hyperonyme/hyponyme/méronyme/holonyme
  original restauré ou inféré ; seuls les membres et listes déjà stockés sont exposés.
- **P6_A_PHONETIC_RESOURCE_MISSING** : aucune prononciation fiable retrouvée ou
  inventée. Les contrats conditionnels P6-A antérieurs restent conservés ; ni
  rime française ni métrique n'est fermée.
- P6-B gagne une exposition lexicale complète optionnelle, mais la sélection
  contextuelle figurative reste ouverte. Aucune deuxième autorité sémantique.
- SOURCE_UNVERIFIED pour le contenu brut manquant ; NOT_TESTED pour archives et
  emplacements non déclarés. Prochaine dépendance : disponibilité autorisée des
  **octets exacts** des archives dont les SHA sont déjà connus, puis examen de leurs
  schémas et extraction additive. Toute migration canonique resterait séparée.

**P0–P5 PRESERVED — P6-C PARTIAL — P6-A PARTIAL — P6-B PARTIAL — P6 OVERALL PARTIAL — P7_NOT_STARTED.**

## G. Fichiers et reproduction

Modifié : `app/semantic/lattice/expressive_structures.py` (option additive).
Ajoutés : `app/semantic/lattice/corpus_recovery.py`,
`tests/test_p6_corpus_recovery.py`, `tools/validate_brody_p6_c_offline.py`,
ce rapport et `docs/evidence/p6_c_20261105/`.

Les importeurs, lecteurs lexicaux antérieurs, scripts/runners/tests précédents,
rapports et preuves antérieurs restent inchangés. Les trois manifestes WIP ont
conservé leurs empreintes de reprise. Aucun commit/push/merge/reset/clean.

Depuis la racine du clone avec le corpus épinglé et l'environnement déjà présent :

```powershell
& .\.venv\Scripts\python.exe -B .\tools\validate_brody_p6_c_offline.py --targeted
& .\.venv\Scripts\python.exe -B .\tools\validate_brody_p6_c_offline.py
Get-Content -Raw .\docs\evidence\p6_public_20261105\p6_c_20261105\independent_probe.py | & .\.venv\Scripts\python.exe -B -
```

Exposition lexicale optionnelle, sans téléchargement ni écriture :

```python
from app.semantic.lattice.corpus_recovery import recover_stored_lexicon
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.expressive_structures import project_expressive_structures
records = recover_stored_lexicon(['break', 'run'], language='en')
projection = project_expressive_structures(
    parse_utterance('break'), include_stored_lexicon=True, lexical_language='en')
```

La reprise part des sources locales actuelles et du checkpoint P6-C, jamais d'un
écrasement depuis HEAD. Aucun téléchargement, reconstruction globale de Brody/SENS,
changement de modèle, écriture mémoire canonique, service ou P7 engagé.

STOP — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE.
