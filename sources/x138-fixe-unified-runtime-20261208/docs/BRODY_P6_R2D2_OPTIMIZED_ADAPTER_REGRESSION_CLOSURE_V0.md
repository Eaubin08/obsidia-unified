# Brody P6-R2-D2 — fermeture de regression de l'adaptateur Lexique 4.00 optimise

**Mode :** TARGETED_TEST / VERIFY / FIX_IF_PROVEN / NON-FREEZE  
**Gouvernance :** KX108_ONLY — MEMORY_WRITE_HOLD — FAIL-CLOSED  
**Verdict :** `R2_D2_REGRESSION_PARTIAL`

## 1. Etat initial et perimetre

- Branche initiale et finale : `codex/brody-p6-r1-resource-audit-20261106`.
- HEAD initial et final : `e16cddc8cd9e7349cdf909639c10e82644854e92`.
- Aucun commit, push, merge ou changement de branche n'a ete effectue.
- L'adaptateur et son test etaient deja modifies localement; le rapport D2 etait absent au debut.
- Trois manifestes WIP modifies et cinq repertoires de preuves `temp` non suivis etaient deja presents. Ils n'ont pas ete modifies ni nettoyes. Git continue de signaler un refus d'acces sur `docs/evidence/p6_c_20261105/combined/temp/`; aucune tentative de contournement n'a ete faite.
- `MODULE_MAP.md`, `WORKFLOW.md` et `PROTECTED_SCOPE.md` referencies par l'index local ne sont pas presents dans ce clone; l'inspection a ete limitee aux chemins et contrats disponibles.

Ressources verifiees :

| Ressource | Taille | SHA-256 observe | Reference |
|---|---:|---|---|
| Lexique400.tsv | 33 067 258 octets | `fe333b4f9e1797f23922d5863cde28635ee13685813af0f9b4b4b9f7d4610a5a` | conforme au pin R2-B0 |
| README-Lexique.txt | 2 294 octets | `c235151260e7c26d0115331ed417c943c8f8d10d6844f59b5d7f9b1da6b70a26` | conforme au pin R2-B0 |
| `lexicon.db` | — | `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` | inchange |

Hashes des manifestes, identiques aux valeurs relevees au debut de la passe :

- `DOWNLOAD_MANIFEST.json` : `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd`
- `MANIFEST.json` : `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1`
- `PRE_REASONING_CORPUS_PIN_V1.json` : `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76`

## 2. Contrat R2-B0 et controles D2

Le contrat R2-B0 §2 et ses controles A01-A03/A06/A08/A10 imposent notamment : identite et version exactes, taille et SHA avant parsing, README attendu, UTF-8 strict, en-tete exact de 37 colonnes, largeur 37 pour chaque enregistrement, 189 863 lignes, limites par champ/ligne, absence de lignes vides, champs requis, absence de sortie partielle de confiance, ordinals stables, conservation des alternatives et de la provenance. A03 exige une extraction complete : toutes les lignes et colonnes doivent etre conservees. Le schema de sortie candidate expose pour sa part les champs contractuels selectionnes; le TSV source complet reste disponible a part.

D1 a remplace les lignes source completes par une projection de 20 champs. C'etait un ecart demonstrable a A03. Le correctif D2 conserve maintenant, pour chaque entree indexee, l'ordinal, l'enregistrement source complet reversible en bytes, et la projection des champs exposee par le contrat. Les lookups ne redecodent pas les 37 colonnes; les candidates continuent d'etre construites a partir de la projection avec les memes refs et provenances.

Les controles de lignes dupliquees/separateurs retires en D1 ont ete examines :

- **Doublons :** R2-B0 exige l'identite exacte de la ressource epinglee et l'extraction de ses lignes; le manifeste R2-A qualifie cette edition comme sans doublon complet. Le chargeur public verifie taille et SHA avant le parseur. Une copie modifiee contenant un doublon, meme de taille identique, est rejetee avant parsing avec `RESOURCE_SHA256_MISMATCH`. Le parseur strict autonome conserve son test de doublons. La ressource officielle exacte, liee par le SHA, ne peut pas introduire un contenu different sans echouer le gate d'identite.
- **Separateurs TSV :** le parseur utilise `csv.reader` strict avec tabulation comme delimiteur et verifie l'en-tete et la largeur. L'encodeur de l'enregistrement conserve g gere les tabulations/newlines entre guillemets; le test unitaire confirme le round-trip d'une valeur avec tabulation. Le TSV officiel est verifie par SHA; une tabulation remplacee dans une copie de meme taille echoue au gate public avec `RESOURCE_SHA256_MISMATCH`.
- **Portee fail-closed :** les ressources alterees sont rejetees au controle d'identite, et les fixtures malformees sont rejetees par les parseurs avec `RESOURCE_SCHEMA_BLOCKED`/`RESOURCE_LIMIT_EXCEEDED`. Le test public ne contourne pas la validation pour injecter des bytes alteres.

## 3. Modifications et resultats

Fichiers changes par cette passe :

- `app/semantic/lattice/lexique400_adapter.py`
- `tests/test_p6_r2b1_lexique400_adapter.py`
- ce rapport

Le changement est limite au stockage interne : conservation reversible des 37 champs avec une projection pour les lookups, test du contenu complet, round-trip TSV avec champ cite, et rejet fail-closed de copies modifiees avec doublon ou separateur altere. Aucune API runtime n'est ajoutee. Aucun changement a FreeDict, P1, P6-I, SENS, B6/B7, KX108 ou SQLite.

### Tests executes

1. Tests adapteur seuls, apres le correctif :

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider tests/test_p6_r2b1_lexique400_adapter.py -q
```

**21 passed / 0 failed** (5,97 s). Les 19 tests publies comme resultat final D1 sont plus anciens; D2 execute 21 tests, dont les controles supplementaires de conservation complete et fail-closed.

2. Regression P6 ciblee E/F/G/H/I :

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider tests/test_p6_r2b1_lexique400_adapter.py tests/test_p6_e_freedict_phonetics.py tests/test_p6_f_phonetic_notation.py tests/test_p6_g_phonetic_prosody.py tests/test_p6_h_versification.py tests/test_p6_i_lexical_grounding.py -q
```

**105 passed / 0 failed** (16,54 s). Aucun validateur consolide global n'a ete relance; aucun producteur P6 existant autre que l'adaptateur isole n'a change.

Les tests de l'adaptateur couvrent les hashes et ressources invalides, le schema, UTF-8/Unicode, `mari / Marie / marié`, homographes, variantes, candidats et ordinals, provenance, absence de champs phonologiques, limites, determinisme, base canonique inchangee, colonnes source completes, separateur cite et copies modifiees rejetees avant parsing public.

## 4. Sorties, provenance et frontieres

- Les 189 863 lignes et 170 782 cles de surface sont produites par le chargeur sur le TSV epingle.
- La projection candidate conserve l'ensemble des champs de sortie, les variantes, l'ordre source, `row:<ordinal>`, `variant_ref`, le SHA, la version et la provenance.
- La suite D2 repasse les assertions d'alternatives et de provenance; le schema externe des candidates n'a pas ete modifie.
- Pas de fusion FreeDict/Lexique, de conversion phonologique, de choix semantique, de raccordement runtime ou de sortie SENS.
- `rg` sur l'adaptateur et son test ne montre qu'un import de l'adaptateur par le fichier de test; aucun import/call vers SENS, B6/B7 ou KX108 n'est present.
- L'equivalence exhaustive historique D1 portait sur 170 782 cles et une forme absente (empreinte D1 publiee : `322fc1fae995261f3d993f0e4ec509c96686117d13bae82dc946b7a7059392b8`). D2 garde la meme projection et le meme constructeur de candidates. Les tests verifies couvrent les variantes et refs; une nouvelle empreinte canonique exhaustive D2 avec le meme outil historique n'a pas ete produite dans cette passe.

## 5. Performances mesurees

Mesures D2 : trois processus Python frais, cache OS probablement chaud, meme TSV/README epingles; RSS via Windows `GetProcessMemoryInfo`; chargement complet incluant validation des fichiers, parsing et indexation; lookups sur les 1 000 premieres cles triees, cinq lots par processus. Les valeurs ci-dessous sont des mesures, pas des budgets produit.

| Mesure | D1 optimise (rapport) | D2 final (3 processus) | Variation D2 vs D1 |
|---|---:|---:|---:|
| RSS incremental retenu median | 219 303 936 B | 262 520 832 B | +43 216 896 B / +19,7 % |
| RSS peak median | 243 617 792 B | 288 632 832 B | +45 015 040 B / +18,5 % |
| Temps de chargement median | 2,0912 s | 2,3500 s | +0,2588 s / +12,4 % |
| Lookup median du lot (1000 x 5) | 21,89 µs environ | 21,77 µs | environ -0,5 % |
| Lignes / cles | 189 863 / 170 782 | 189 863 / 170 782 | identique |

Mesures D2 individuelles de RSS incremental : 262 164 480 B, 262 520 832 B, 262 758 400 B. RSS peak : 287 940 608 B, 288 632 832 B, 288 882 688 B. Chargements : 2,3471 s, 2,3500 s, 2,3538 s. Lookup median des lots par processus : 21,77 µs, 21,50 µs, 22,25 µs. La taille RSS retenue D2 est inferieure de 66 654 208 B (environ 20,2 %) a l'implementation pre-D1 mesuree en D1 (329 175 040 B), mais elle regresse par rapport au D1 optimise. Le stockage complet necessaire a A03 explique cette hausse mesuree; aucun seuil applicatif n'est disponible pour la qualifier acceptable.

## 6. Etat Git et hashes du code

- HEAD reste `e16cddc8cd9e7349cdf909639c10e82644854e92`; branche reste la branche R1 indiquee plus haut.
- SHA-256 adaptateur D2 : `6a02c14b5813c9aa7ac9ce3b55cf2d8a53c6f667c67d9ea5ebf2fbbba167f847`.
- SHA-256 tests D2 : `d44145361ec1cefb6bda70a855d23aad2d51b3e4ac5c8ccc0953a1b340b86443`.
- Les manifestes, le corpus SQLite, le TSV et le README ont conserve les SHA indiques dans ce rapport.
- Aucun commit, push ou reset. WIP et repertoires de preuve anterieurs preserves.

## 7. Limites et verdict

**Fonctionnel :** les controles contractuels executes passent; le defaut D1 de conservation des colonnes est corrige. Le comportement public demeure fail-closed sur une ressource alteree. Les tests P6 E/F/G/H/I ne montrent pas de regression.

**Performance :** l'index complet coute davantage que D1 optimise (+19,7 % RSS retenu et +12,4 % de temps de chargement); le lookup reste stable. Il reste moins couteux en RSS que la version pre-D1. Aucune enveloppe de production n'existe pour trancher l'acceptabilite du cout absolu.

**Verdict : `R2_D2_REGRESSION_PARTIAL`** — correction contractuelle et tests reussis, mais non-qualification du compromis de ressources face a D1 et absence de nouvelle empreinte exhaustive D2. Le raccordement runtime reste hors perimetre et non autorise par ces resultats.


