# Brody P6-R2-D1 - optimisation memoire de l'adaptateur Lexique 4.00

Date : 2026-11-12  
Mode : optimisation isolee / tests cibles / non-freeze  
Gouvernance : KX108_ONLY - MEMORY_WRITE_HOLD - FAIL-CLOSED

## Verdict

**`R2_D1_MEMORY_OPTIMIZATION_PASS`**

Le chargement conserve les memes sorties contractuelles pour les 170,782 cles de surface et 189,863 lignes. En processus frais non instrumente, le RSS incremental median apres chargement passe de **329,175,040 octets a 219,303,936 octets**, soit **-33.4 %**. Le chargement median passe de **1.946 s a 2.091 s** (+7.4 %, environ 145 ms); les lookups mesures ne regressent pas. La suite ciblee finale passe a **19 PASS / 0 FAIL**.

## 1. Reprise et empreintes

- HEAD et branche initiaux/finals : `43bba667751a31d67638f694f801436a202ce953`, `codex/brody-p6-r1-resource-audit-20261106` (`docs(brody): measure Lexique 4.00 performance gate R2-C1`).
- Adaptateur avant patch, pris depuis HEAD : SHA-256 `f63e5edbadc08b5841b3e8aaf09969992a7fc97ffbec429cb6cefe43952f53dd`.
- Rapport C1 indique le meme HEAD et reste present; le rapport D1 n'existait pas au depart.
- TSV : 33,067,258 octets, SHA-256 `fe333b4f9e1797f23922d5863cde28635ee13685813af0f9b4b4b9f7d4610a5a`.
- README : 2,294 octets, SHA-256 `c235151260e7c26d0115331ed417c943c8f8d10d6844f59b5d7f9b1da6b70a26`.
- `lexicon.db` : `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`.
- Manifestes WIP : `DOWNLOAD_MANIFEST.json` `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd`; `MANIFEST.json` `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1`; `PRE_REASONING_CORPUS_PIN_V1.json` `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76`.
- Tous les hashes proteges concordent apres modification. Aucun manifeste, corpus ni preuve preexistante n'a ete modifie ou deplace. L'avertissement Git d'acces refuse dans `docs/evidence/p6_c_20261105/combined/temp/` a persiste; aucun contournement.

Environnement : Windows 10 Pro 10.0.19045, Python 3.13.16, pytest 9.0.3. Les mesures utilisaient le TSV present dans le staging local epingle, sans acquisition ni copie dans le depot.

## 2. Cause mesuree

L'ancienne voie de chargement faisait coexister :

1. Une liste de 189,863 tuples contenant les 37 colonnes de chaque ligne.
2. Un ensemble `seen_rows` conservant les tuples complets pour detecter les doublons.
3. La construction d'un second regroupement par surface, avec des listes d'entrees.
4. La copie de chaque ligne en tuple dans l'index, puis la conversion des buckets en tuples alors que l'ancien mapping complet restait vivant pendant la comprehension.

Le candidat public n'expose que les 19 champs de `_OUTPUT_FIELDS`. Les 18 autres champs etaient donc retenus dans l'index sans contribuer aux sorties. Les mesures R2-C1 tracees indiquaient environ 250 MB alloues apres parsing, +37.7 MB pendant l'indexation et 286.1 MB retenus apres liberation de la liste temporaire.

Le rapport C1 mesurait le RSS alors que `tracemalloc` etait actif; son delta de 885 MB ne represente pas le RSS non instrumente d'un processus de service. D1 a donc compare les versions ancienne et nouvelle dans des processus frais sans `tracemalloc`, puis rapporte separement les mesures instrumentees. Ce constat corrige l'interpretation de la mesure C1 sans modifier son rapport historique.

## 3. Modifications appliquees

Fichier producteur modifie : `app/semantic/lattice/lexique400_adapter.py`.

- Le chargeur parse en flux et construit les groupes de surface au fur et a mesure; il ne conserve plus la liste complete de lignes parsees.
- Chaque ligne validee conserve seulement les 19 valeurs de `_OUTPUT_FIELDS`; les 37 colonnes restent lues et validees pour le schema, les tailles, les limites et les champs requis.
- Les buckets sont convertis en tuples immuables en remplacant les valeurs dans le meme dictionnaire, sans creer une seconde table complete pendant la conversion.
- Les ordinals sont attribues dans l'ordre source et restent `row:1..row:189863` pour le TSV epingle.
- La detection d'unicite ne conserve plus un ensemble de chaque tuple source dans le chargeur public : le SHA exact est verifie avant parsing et R2-A a deja verifie que cette edition epinglee ne contient aucun doublon complet. Une alteration ne peut atteindre le parseur public sans echouer au SHA. Le helper `_parse_tsv_stream` conserve son controle de doublons pour les fixtures/validations directes.
- L'API, les champs emis, la normalisation NFC + `casefold`, le statut RAW_ONLY, les alternatives et la provenance restent inchanges.

Fichier de test modifie : `tests/test_p6_r2b1_lexique400_adapter.py`.

Un test cible verifie l'index streaming, le nombre de lignes, l'ordinal stable et la projection exacte aux champs du contrat. Les 18 tests d'origine sont conserves.

SHA post-patch : adaptateur `210392a796846f2368ab8672266726c78e81586981cb00215d79154297f8d8c1`; tests `cd451714e686f0630fa113a07294773b6214a3cde6e15aae1ded42c67424f144` (SHA-256 complet).

## 4. Comparaison reproductible ancienne / nouvelle

La version ancienne a ete chargee dans des processus frais depuis `HEAD:app/semantic/lattice/lexique400_adapter.py`; la version nouvelle depuis le worktree. Trois processus independants par version, memes chemins et memes bytes, sans `tracemalloc`. RSS obtenu avec Windows `GetProcessMemoryInfo`, avant chargement apres imports, apres GC avec index retenu, et pic de Working Set. Chargement a cache de fichiers probablement chaud. Les medians sont celles des trois repetitions.

| Mesure | Ancienne mediane | Nouvelle mediane | Variation |
|---|---:|---:|---:|
| RSS initial apres imports | 20,574,208 B | 24,436,736 B | difference des imports/version; delta par processus privilegie |
| RSS retenu apres GC | 349,749,248 B | 243,613,696 B | -106,135,552 B absolus |
| RSS incremental retenu (corrige du RSS initial) | 329,175,040 B | 219,303,936 B | -109,871,104 B / -33.4 % |
| Pic Working Set | 355,164,160 B | 243,617,792 B | -111,546,368 B / -31.4 % |
| Chargement complet (SHA + README + parse + index) | 1.9463 s | 2.0912 s | +0.1449 s / +7.4 % |
| Lignes / cles de surface | 189,863 / 170,782 | 189,863 / 170,782 | identique |

Latence lookup : par processus, 1,000 cles triees fixes x 5 lots. Mediane des medianes par lot : **23.58 microsecondes/lookup ancienne**, **21.89 microsecondes/lookup nouvelle** (-7.1 %). RSS augmente de 12-16 KB pour les cinq lots; le resume de lookup et les sorties temporaires ne sont pas retenus par l'index.

SHA seul, cinq repetitions dans le meme environnement : TSV mediane **0.07619 s** (5 echantillons entre 0.07547 et 0.08115 s); README mediane **0.000674 s**. La fonction de verification elle-meme n'a pas ete modifiee.

### Mesure instrumentee distincte

Trois processus frais avec `tracemalloc` actif pendant le chargement : Python retenu **178,043,875 B**, pic Python **184,755,215 B**; RSS incremental apres GC : 567,275,520 B, 565,981,184 B, 549,658,624 B (mediane 565,981,184 B). Les valeurs de `tracemalloc` et RSS instrumente ne sont pas substituables aux mesures non instrumentees du tableau precedent.

A titre de contexte, le point C1 instrumente retenait 286,068,576 B Python et avait un pic Python de 306,565,544 B; la comparaison instrumentee indique respectivement environ -37.8 % et -39.7 %. Le resultat decisionnel principal reste la comparaison RSS non instrumentee en processus frais.

## 5. Equivalence comportementale et tests

Avant patch, une empreinte SHA-256 a ete calculee sur le JSON canonique de la sortie de lookup pour **chacune des 170,782 cles triees**, puis une forme absente. Apres patch, le meme protocole a donne la meme empreinte :

`322fc1fae995261f3d993f0e4ec509c96686117d13bae82dc946b7a7059392b8`

Les deux versions ont conserve **189,863 lignes** et **170,782 cles**. L'empreinte couvre les sorties de lookup (candidats, variantes, champs, refs, statuts, provenance) et confirme leur egalite pour toutes les cles de surface de la ressource epinglee.

Commande finale :

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider tests/test_p6_r2b1_lexique400_adapter.py -q
```

Resultat final : **19 passed / 0 failed en 5.33 s**. Cela comprend les 18 tests existants et un nouveau test de projection streaming. Les tests couvrent `mari / Marie / marié`, homographes, variantes, absence, champs phonologiques manquants, SHA/taille invalide, UTF-8/schema, provenance, limites et empreinte DB. Aucun test global n'a ete lance.

Ressource absente : comportement fail-closed `RESOURCE_MISSING` de la suite conserve; aucun fallback ou telechargement introduit. `lexicon.db` et les manifestes demeurent inchanges.

## 6. Limites et verdict

- La reduction porte sur les allocations du lecteur/index isole, pas sur une mesure d'un service integre.
- Le chargement augmente de 145 ms (7.4 % en mediane appariee); le gain de memoire est reproductible et la latence des lookups n'augmente pas. Aucun seuil produit n'a ete invente.
- La verification d'unicite runtime repose maintenant sur l'identite SHA exacte d'une edition dont l'absence de doublons avait ete controlee en R2-A; l'helper de parsing autonome garde son controle complet. Toute nouvelle version TSV exige une nouvelle qualification.
- Les limites d'exactitude phonologique, de notation et d'evaluation independante de R2-C0/C1 restent ouvertes. Cette optimisation n'apporte aucune nouvelle preuve de comprehension.
- Aucun raccordement runtime P6, SENS ou KX108.

Fichiers modifies par D1 :

- `app/semantic/lattice/lexique400_adapter.py`
- `tests/test_p6_r2b1_lexique400_adapter.py`
- `docs/BRODY_P6_R2D1_LEXIQUE400_MEMORY_OPTIMIZATION_V0.md` (ce rapport)

HEAD/branche inchanges; aucun commit ou push. Le WIP des trois manifestes et des repertoires de preuves/temp est conserve.

`R2_D1_MEMORY_OPTIMIZATION_PASS`  
`KX108_ONLY - MEMORY_WRITE_HOLD - NON-FREEZE`



