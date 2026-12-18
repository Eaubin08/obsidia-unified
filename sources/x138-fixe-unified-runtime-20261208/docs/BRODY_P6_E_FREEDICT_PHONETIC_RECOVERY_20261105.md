# Brody — P6-E : récupération phonétique FreeDict

2026-11-05 — LANGUAGE / PHONETICS / P6-A — APPLY — risque MEDIUM — NON_FREEZE.

**FREEDICT_SOURCE_VERIFIED — PHONETIC_EXTRACTION_PASS — P6_A_INTEGRATION_PARTIAL.**

P0–P5 PRESERVED ; P6-A PARTIAL ; P6-B PARTIAL ; P6-C PARTIAL ; P6 OVERALL PARTIAL ; P7_NOT_STARTED.

## 1. Source et intégrité

La seule ressource récupérée dans cette passe est le fichier TEI exact déjà épinglé
par `data/linguistic_corpus/DOWNLOAD_MANIFEST.json` :

| Champ | Valeur observée |
|---|---|
| Identifiant / paire | `freedict_fra_eng` / français → anglais |
| URL du manifeste | `https://raw.githubusercontent.com/freedict/fd-dictionaries/master/fra-eng/fra-eng.tei` |
| Format | XML TEI P5, dictionnaire directionnel fra-eng |
| Version du manifeste | non déclarée |
| Édition TEI | `0.4.1`, date `2018-08-11` |
| Licence | GPL v2+ ; également déclarée dans l'en-tête TEI |
| Taille attendue / observée | 2 691 924 octets / 2 691 924 octets |
| SHA-256 attendu / observé | `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114` / même valeur |
| Verdict d'identité | `FOUND_VERIFIED` — octets conformes au manifeste |

Le téléchargement HTTPS a d'abord échoué dans le sandbox, puis a réussi avec
l'autorisation d'exécution. Le hash et la taille ont été contrôlés avant l'analyse.
Le fichier source est conservé localement à
`docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei`, hors du corpus
canonique. Il n'a pas été ajouté à l'index Git, commité ou poussé. L'extraction
complète reste en mémoire; aucune table d'extraction complète n'est écrite.

## 2. Structure et couverture mesurée

L'analyse du fichier réel relève :

- 8 505 entrées TEI, toutes attribuées au français par la direction `fra-eng`
  du jeu et `lang=fr` du manifeste ; aucune balise `xml:lang` explicite n'est
  présente pour contrôler indépendamment chaque entrée.
- 8 293 éléments `<pron>` non vides dans 8 293 entrées ; 8 205 lemmes exacts
  distincts ont au moins une prononciation exposable.
- Une seule prononciation apparaît par entrée dans ce fichier. 87 occurrences
  supplémentaires répètent une même paire exacte lemme/chaîne dans une autre
  entrée; elles restent distinctes et sourcées.
- 212 entrées, correspondant à 212 formes, sans prononciation.
- 1 122 entrées à plusieurs sens. Les références de sens TEI sont préservées si
  présentes; sinon les positions locales sont conservées.
- 0 prononciation vide, 0 liaison prononciation/lemme sans lemme unique, 0 forme
  sans lemme et 0 erreur XML dans cette source.
- 0 attribut de notation sur les 8 293 `<pron>` et 0 attribut `xml:lang` dans
  le document. La notation n'est donc pas déclarée par le TEI.
- Un lemme, `s'occuper`, a deux chaînes différentes (`sɔkype`, `sokype`) dans
  deux entrées distinctes. Elles restent deux enregistrements candidats et ne
  sont pas fusionnées en variantes d'un même sens.

Une seconde lecture XML indépendante a égalé le nombre d'entrées, le nombre de
prononciations, le nombre d'entrées sans prononciation, les entrées à plusieurs
sens et le multiensemble des associations lemme/prononciation : **PASS**.
La couverture et les exemples réduits sont dans
`docs/evidence/p6_e_local_20261105/source_audit.json`; l'ensemble intégral des
enregistrements n'y est pas stocké.

## 3. Extraction et raccordement

`app/semantic/lattice/freedict_phonetics.py` vérifie l'identité, la taille et le
SHA attendu avant le parsing TEI. Il extrait les prononciations brutes sans les
normaliser et conserve : lemme (ou candidats de lemme si l'association est
ambiguë), langue fournie par la direction de source, texte de prononciation,
notation brute/non déclarée, source, édition, date, licence, SHA, références
d'entrée/de forme/de prononciation, références de sens et niveau de vérification.
La confiance est `None`, car FreeDict n'en déclare pas.

Les références d'entrée sont les `xml:id` lorsqu'ils existent; sinon l'extracteur
crée une référence de position déterministe dans le document (`entry:NNNNNN`).
Les prononciations multiples et les sens ne sont ni fusionnés ni appariés par
produit croisé avec plusieurs lemmes.

Le raccordement optionnel passe par `analyze_verse_form(...,
freedict_word_evidence=...)` et le port existant `verse_evidence.py`. Il exige que
l'appelant fournisse les associations explicites ligne/lemme : aucun découpage
ou lemmatisation automatique du texte n'est ajouté. Les chaînes trouvées sont
exposées comme `SOURCE_ATTESTED_NOTATION_UNVALIDATED`; elles ne deviennent pas
des phonèmes segmentés. Les annotations phonétiques ligne existantes sont
préservées. Sans donnée exploitable, l'analyse garde `PHONETIC_UNRESOLVED`.

### Exemples observés

```text
lion → entry:004960/form:1/pron:1 → « ljɔ̃ » → FreeDict 0.4.1, hash vérifié, GPL v2+ → notation non déclarée → prononciation candidate sourcée, phonétique non validée
liquide → entry:004961/form:1/pron:1 → « likid » → FreeDict 0.4.1, hash vérifié, GPL v2+ → notation non déclarée → aucune syllabation dérivée
Abyssin → entry:000011/form:1/pron:1 → « abisɛ̃ » → FreeDict 0.4.1, hash vérifié, GPL v2+ → notation non déclarée → aucune IPA présumée
```

Ces chaînes ressemblent à des transcriptions phonétiques, mais le TEI ne donne
aucun attribut de notation. Le système les préserve donc sans affirmer qu'elles
sont en IPA ni convertir leurs caractères en phonèmes.

## 4. Vérifications

Tests spécifiques : **13 PASS / 0 FAIL**. Huit tests utilisent de petits TEI
artificiels explicitement marqués comme synthétiques; cinq portent sur le fichier
FreeDict vérifié. Couverture testée : entrée avec/sans prononciation, plusieurs
prononciations, plusieurs sens, langue explicitement non française, notation
inconnue, XML malformé, provenance absente, hash erroné, recherche exacte,
liaison consultative, conservation d'annotations existantes et hash de la base
canonique avant/après extraction.

Les premières invocations ont rencontré des erreurs de harnais corrigées avant
les résultats finaux : le test ciblé manquait son répertoire temporaire initial
et attendait l'absence d'une liste vide plutôt que sa présence explicite; le
validateur source avait d'abord un chemin d'import manquant; le validateur
consolidé avait une indentation invalide. Après ces corrections, les commandes
ci-dessous ont été relancées : 13/0 ciblés et 157/0 consolidés. Aucune de ces
erreurs initiales n'a modifié le corpus ou les manifestes.

Validation consolidée P5/P6, après conservation des dix fichiers de preuves P6-C
précédents : **157 PASS / 0 FAIL** (référence précédente 144/0 + 13 nouveaux
tests). Le validateur a observé 0 tentative réseau, 0 subprocess, 0 écriture hors
artefacts, 0 lecture de session privée et 14 connexions SQLite en lecture seule.
Le XML JUnit, les gardes et l'intégrité sont dans
`docs/evidence/p6_c_20261105/combined/`; la copie SHA-vérifiée de la preuve
antérieure est dans `docs/evidence/p6_e_local_20261105/prior_p6_c_combined/`.

Les 5 fichiers critiques sont inchangés avant/après :

| Fichier | SHA-256 final |
|---|---|
| `lexicon.db` | `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` |
| `DOWNLOAD_MANIFEST.json` | `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd` |
| `MANIFEST.json` | `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1` |
| `PRE_REASONING_CORPUS_PIN_V1.json` | `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76` |
| `INGESTION_REPORT.json` | `98972d3ba350937b2647e05b4717f6a08d505b4e857f3a936acab7b984acb38d` |

## 5. Limites et état

- **Extraction phonétique lexicale : PASS** pour les chaînes source exactes et
  leur provenance.
- **Analyse phonémique, comparaison des sons terminaux, rimes et syllabation :
  UNRESOLVED.** La source ne déclare pas sa notation et ne fournit pas de découpage
  syllabique. Aucun résultat phonétique de ligne n'est produit à partir d'un mot
  isolé.
- Les entrées sans `xml:lang` sont attribuées au français en raison de la paire
  source `fra-eng`, pas d'une annotation linguistique individuelle.
- Le hash vérifie l'identité des octets contre le manifeste historique. Il ne
  certifie pas la correction linguistique des prononciations ni une identité de
  sens pour chaque entrée homographe.
- Aucune modification de `lexicon.db`, d'un manifeste historique, d'un service,
  de Studio, SENS, KX108 ou P0–P5. Aucun commit, push, merge ni ouverture de P7.

**P0–P5 PRESERVED — P6-A PARTIAL — P6-B PARTIAL — P6-C PARTIAL — P6 OVERALL
PARTIAL — P7_NOT_STARTED.**

Prochaine dépendance technique : établir une spécification de notation fiable
pour ce TEI avant tout décodage en phonèmes ou comparaison de rimes. Les règles
de versification française exigent ensuite un raccord distinct; cette extraction
ne les démontre pas.

## 6. Reproduction

Depuis le clone et avec le fichier TEI local vérifié :

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
& .\.venv\Scripts\python.exe -B .\tools\validate_brody_p6_e_offline.py
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
& .\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --basetemp .local_verify_p6e\pytest_tmp .\tests\test_p6_e_freedict_phonetics.py
& .\.venv\Scripts\python.exe -B .\tools\validate_brody_p6_c_offline.py
```

Le premier validateur vérifie le hash, les comptes indépendants et l'immutabilité
du corpus. Le test ciblé a produit 13/0. Le dernier validateur consolidé a produit
157/0. Il ne faut pas lancer le dernier validateur sans préserver au préalable
les preuves existantes sous `docs/evidence/p6_c_20261105/combined/`, car il les
régénère.

KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE.
