# Brody P6-R2-C1 - performance et gate des references

Date : 2026-11-12  
Mode : forensic / mesures ciblees / producteurs en lecture seule / non-freeze  
Gouvernance : KX108_ONLY - MEMORY_WRITE_HOLD - FAIL-CLOSED

## Verdict

**`R2_C1_GATE_PARTIAL`**

Le comportement cible est reproductible, les recherches sont deterministes sur l'echantillon mesure et le refus d'une ressource absente est fail-closed. En revanche, aucun budget memoire/latence applicatif n'existe pour qualifier le cout. Le chargement laisse le processus a environ 910 MB RSS (environ +885 MB par rapport au processus mesure avant parsing), et aucune reference independante adequate n'est disponible pour mesurer l'exactitude. Le raccordement runtime P6 reste **HOLD**.

## 1. Etat initial et protections

- Branche : `codex/brody-p6-r1-resource-audit-20261106`.
- HEAD initial et final : `2212799e43a77e1643d1a1bfb36b406629ae17fd`, commit `docs(brody): evaluate Lexique 4.00 adapter R2-C0`.
- Worktrees : un, clone courant.
- Le rapport C1 n'existait pas avant cette passe.
- WIP initial conserve : trois manifestes modifies et les dossiers de preuves/temp non suivis. Git a signale un refus d'acces a `docs/evidence/p6_c_20261105/combined/temp/`; aucun contournement ni nettoyage.
- Aucun changement producteur, adaptateur, corpus, test, manifeste ou preuve historique. Pas de commit, push, merge, rebase, reset ni telechargement.

| Objet controle | SHA-256 observe | Etat |
|---|---|---|
| `app/semantic/lattice/lexique400_adapter.py` | `f63e5edbadc08b5841b3e8aaf09969992a7fc97ffbec429cb6cefe43952f53dd` | identique au R2-B1 documente |
| `Lexique400.tsv` (%LOCALAPPDATA% staging) | `fe333b4f9e1797f23922d5863cde28635ee13685813af0f9b4b4b9f7d4610a5a` | taille 33,067,258 octets |
| `README-Lexique.txt` (%LOCALAPPDATA% staging) | `c235151260e7c26d0115331ed417c943c8f8d10d6844f59b5d7f9b1da6b70a26` | taille 2,294 octets |
| `data/linguistic_corpus/lexicon.db` | `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` | inchange |
| `DOWNLOAD_MANIFEST.json` | `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd` | WIP inchange |
| `MANIFEST.json` | `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1` | WIP inchange |
| `PRE_REASONING_CORPUS_PIN_V1.json` | `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76` | WIP inchange |

Le TEI FreeDict historique demeure epingle a `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114` selon les rapports E/R1/C0. Sa source n'a pas ete rechargee pour cette passe. Le SHA du TSV et du README est identique au contrat R2-B0 et au rapport C0.

## 2. Reproductibilite et comportement sans ressource

Environnement mesure : Windows 10 Professionnel 10.0.19045, Python 3.13.16, pytest 9.0.3, environnement virtuel local. Staging sous `%LOCALAPPDATA%\Obsidia\resource_staging\Brody_P6_R2_Lexique400`; aucun chemin personnel n'est requis pour la reproduction.

Commande executee :

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider tests/test_p6_r2b1_lexique400_adapter.py -q
```

Resultat : **18 passed / 0 failed en 5.16 s**. Les tests couvrent des fixtures synthetiques et des acces au TSV reel; ils ne sont pas un benchmark linguistique independant.

Un appel direct a `load_lexique400` avec des chemins de fichiers absents a retourne `RESOURCE_MISSING`; aucun des fichiers absents n'a ete cree et aucun telechargement n'a eu lieu. Les tests reels restent conditionnes a la presence locale des deux artefacts exacts; un clone sans staging ne peut pas reproduire les cas de donnees reelles sans acquisition separee.

## 3. Mesures de temps

Mesures faites sur le meme environnement, cache de fichiers probablement chaud. Pour les phases isolees non instrumentees, trois repetitions; SHA sur cinq repetitions. Le chargement complet comprend validation des deux ressources, controle d'identite du README, parsing et construction de l'index.

| Phase | Repetitions | Echantillons (secondes) | Mediane |
|---|---:|---|---:|
| Validation taille + SHA TSV | 5 | 0.0760, 0.0759, 0.0752, 0.0784, 0.0770 | 0.0760 s |
| Validation taille + SHA README | 5 | 0.000584, 0.000520, 0.000524, 0.000514, 0.000520 | 0.000520 s |
| Parsing TSV seul, 189,863 lignes | 3 | 1.653, 1.637, 1.602 | 1.637 s |
| Construction d'index seule, 170,782 cles de surface | 3 | 0.193, 0.311, 0.297 | 0.297 s |
| Chargeur public complet | 3 | 2.029, 2.037, 2.010 | 2.029 s |

Le parseur et l'index ont aussi ete mesures sous `tracemalloc`; ces temps instrumentes ne sont pas comparables aux temps ci-dessus. Le scan complet du TSV sous tracemalloc a dure environ 6.94 s; la construction d'index environ 0.99 s. La mesure anterieure C0 de 2.009 s pour le chargement non instrumente est coherente avec le median C1 de 2.029 s, sans constituer une mesure a froid.

### Lookup

Echantillon fixe : les 1,000 premieres cles de surface par ordre lexicographique de l'index; 5 lots de 1,000 lookups, meme processus et meme index. Temps par lot : 0.06170, 0.06181, 0.06233, 0.06652 et 0.06264 s. Mediane : **0.06233 s / 1,000 lookups**, soit environ **63 microsecondes par lookup** en moyenne. Il s'agit d'une mesure locale de cles triees, pas d'un p95 representative de distribution de requetes ou de charge concurrente.

`tracemalloc` courant a varie de **+10,192 octets** entre avant et apres les cinq lots; le RSS observe a varie de **+73,728 octets**. Le pic Python trace n'a pas augmente pendant ces lookups.

## 4. Memoire et limites de mesure

RSS obtenu via Windows `GetProcessMemoryInfo` (WorkingSetSize); `psutil` n'est pas installe. `tracemalloc` a ete active avant le parsing, apres les imports Python/adaptateur. La phase a libere la liste de lignes parsees puis execute `gc.collect()`, en gardant l'index vivant.

| Point de mesure | Allocations Python tracees | RSS processus |
|---|---:|---:|
| Avant parsing | reference relative | 24,748,032 octets |
| Apres parsing | delta courant +250,034,483; pic 258,457,549 octets | 700,325,888 octets |
| Apres indexation | increment courant +37,661,537 octets; pic total 306,565,544 octets | 911,507,456 octets |
| Apres liberation des lignes temporaires et GC, index conserve | courant total 286,068,576 octets | 909,987,840 octets |
| Avant/apres les lookups | delta +10,192 octets | 910,671,872 / 910,745,600 octets |

Le RSS retenu apres GC est environ **885,239,808 octets au-dessus du RSS avant parsing** (environ 844 MiB); le processus reste a environ 868 MiB RSS absolu. Les allocations Python tracees retenues sont environ 273 MiB. Le RSS inclut les allocations natives, l'interpreteur, les bibliotheques et les arenas conservees par l'allocateur; il ne doit pas etre assimile a la taille exacte de l'index. La difference entre tracemalloc et RSS est une limite importante, pas une quantite attribuable entierement aux donnees Lexique.

La construction maintient temporairement la liste parsee tout en construisant les groupes de l'index. Le pic RSS constate represente le cout de cette implementation dans un processus neuf; aucune strategie lazy, base mmap, index partiel ou lifecycle partage n'a ete testee.

### Qualification du budget

Aucun budget produit de memoire, demarrage ou latence n'a ete fourni dans les contrats R2-A/B0/B1/C0. Le cout ne peut donc pas etre declare acceptable. Proposition de gate pour un futur raccord : fixer avant build un plafond de RSS incremental et un delai de demarrage selon le budget reel du service; mesurer sur processus froid, puis apres GC, avec une limite separee de memoire transitoire. Pour eviter un index qui consomme une part imprudente du service, proposer comme regle de conception que l'index resident ne depasse pas **10 % du budget memoire du processus** et que le chargement n'absorbe pas plus de **10 % du budget de demarrage**. Ce sont des seuils de proposition, pas des exigences approuvees ni des resultats mesures. Sous le present test, l'increment RSS d'environ 885 MB rend necessaire la qualification d'un budget et probablement une reduction memoire avant raccord.

## 5. Inventaire des references existantes

Inventaire borne aux rapports et ressources locales deja declarees; aucune source, archive ou reference externe nouvelle n'a ete acquise.

| Source | Origine / famille | Dependances et droits documentes | Independance et usage possible |
|---|---|---|---|
| FreeDict fra-eng 0.4.1, TEI, SHA historique ci-dessus | Source lexicale distincte de Lexique; prononciations dans dictionnaire | Header declare GPL v2+ selon R1; donnees operationnelles P6-E | Provenance distincte, mais pas une verite independante de ses propres prononciations. Comparaison descriptive seulement; convention exacte et variantes limites. |
| Lexique 4.00 TSV, SHA ci-dessus | Ressource Lexique; champs morphologiques, `3_Phono_IPA`, syllabation | README CC BY-SA 4.0; attribution et obligations ShareAlike selon R2-A/B0 | Ressource evaluee; ne peut etre sa propre reference. Couverture, pas exactitude. |
| LeXiK 1.0 local / P6-V-V2 | Compilation lexicale avec contributions amont; a servi de references de diagnostic/evaluation | R1 signale edition locale incomplete ou mismatch et CC BY-SA 4.0 avec attributions amont; restrictions de provenance a conserver | Famille et sources phonologiques recouvrantes; explicitement non independante pour evaluer Lexique. Maintenue hors operational. |
| Morphalou 3.1 | Ressource morphologique ATILF/CNRS-ORTOLANG, normalisee dans le corpus canonique | Archive brute specifique `REFERENCED_NOT_AVAILABLE` dans R1; schema canonique ne prouve pas la presence phonologique | Peut servir a des questions morphologiques si licence/source et labels sont qualifies; insuffisante comme reference phonologique. Aucun jeu d'evaluation independant deja inspecte. |
| UniMorph francais | Donnees morphologiques de formes flechies/features | Source brute `REFERENCED_NOT_AVAILABLE` dans R1; aucun champ phonologique identifie | Potentiel morphologique seulement; pas disponible comme reference locale exploitable dans cette passe. |
| Fixtures des 18 tests R2-B1 | Cas synthétiques de schema, Unicode, ambiguite et refus; plus petits cas reels Lexique | Distribuables car synthétiques; cas reel tire de ressource locale et non une annotation de reference | Tests de contrat et d'integrite, pas un benchmark independant de qualite linguistique. |

**Conclusion sur les references :** aucune reference independante adequate, deja accessible dans le perimetre, n'a ete identifiee pour l'exactitude phonologique/morphologique de l'adaptateur. FreeDict a une origine distincte, mais une divergence entre dictionnaires ne permet pas de designer un gagnant. Morphalou/UniMorph sont soit absents comme sources brutes, soit insuffisants pour la phonologie. LeXiK ne peut pas etre reutilise comme gold independant. Aucun resultat de precision ni de comprehension n'est donc calculable.

Le futur jeu de reference devrait avoir une provenance independante de Lexique et FreeDict, une licence et une version verifiees, des annotations explicitant les variantes, l'unite (forme/lemme/sens), la notation IPA et ses conventions, ainsi qu'un protocole et un echantillon fixes avant toute comparaison. Garder un jeu distinct pour morphologie et phonologie si leurs sources et criteres different. Ne pas utiliser le jeu pour modifier les regles puis le presenter encore comme evaluation independante.

## 6. Separation des conclusions

- **Couverture :** l'index Lexique offre 170,782 cles de surface distinctes contre 8,249 cles candidates dans l'extraction FreeDict utilisee dans C0; les populations ne sont pas strictement comparables. Le recouvrement exact NFC/casefold C0 est 6,748 cles. C'est descriptif.
- **Exactitude :** non mesuree, faute de reference independante adequate. Les 18 tests verifient le contrat technique, pas la justesse des analyses.
- **Comprehension :** non mesuree et non inferable du nombre de formes ou de champs disponibles.
- **Ambiguite :** les tests C0/R2-B1 et les cas `marie`/`marié` verifient que les candidats multiples sont conserves; aucune selection automatique n'est demontree.
- **Notation :** les champs source restent bruts. L'absence de correspondance documentee entre les conventions interdit une comparaison phonologique normalisee ou une conversion IPA ajoutee.

## 7. Decision architecturale

1. **Cout : non qualifie, donc pas acceptable ou inacceptable au sens produit.** La mesure locale montre toutefois une charge memoire substantielle: environ 885 MB RSS incremental apres GC dans ce processus et environ 2.03 s de chargement a chaud.
2. **Optimisation : build distinct necessaire avant runtime si le budget du service est inferieur au cout observe.** Une lecture paresseuse/index partiel ou stockage compact peut etre etudiee dans une mission autorisee. Ne pas la commencer ici; mesurer d'abord les acces reels et definir la compatibilite avec la conservation de toutes les analyses.
3. **Comparaison phonologique : HOLD** a cause de l'absence de mapping documente entre les conventions et de l'absence de reference independante. Une divergence littérale n'est pas en soi un defect.
4. **Raccord P6 : HOLD.** Il faut un consommateur P6 demande, un budget valide, une reference indépendante et des tests d'acceptation cibles avant un raccord optionnel. Aucun raccord SENS/KX108 n'est justifie ni propose.

## 8. Etat final et reproduction

- Tests executes : **18 PASS / 0 FAIL**, une suite ciblee, aucun test global.
- Ressource absente : `RESOURCE_MISSING`, sans fichier cree ni telechargement.
- Adaptateur et SHA : inchanges; aucun code modifie.
- SQLite et trois manifestes : SHA identiques a l'etat controle dans C0.
- HEAD/branche : inchanges (`2212799e43a77e1643d1a1bfb36b406629ae17fd`, `codex/brody-p6-r1-resource-audit-20261106`).
- Rapport C1 : absent avant la passe; seul nouveau fichier de cette mission.
- Reproduction complete : disposer dans le staging, sans acquisition automatique, du TSV et README ayant les SHA de la section 1; lancer la commande pytest de la section 2. Les mesures de phase sont reproduites avec Python `time.perf_counter`, les fonctions privees de parsing/index de l'adaptateur, `tracemalloc` et Windows `GetProcessMemoryInfo`.

**Decision technique unique : maintenir le raccordement P6 en HOLD jusqu'a qualification d'un budget de ressources et obtention d'une reference phonologique/morphologique independante; toute optimisation memoire devra etre une passe separee avec ce budget fixe a l'avance.**

`KX108_ONLY - MEMORY_WRITE_HOLD - NON-FREEZE`
