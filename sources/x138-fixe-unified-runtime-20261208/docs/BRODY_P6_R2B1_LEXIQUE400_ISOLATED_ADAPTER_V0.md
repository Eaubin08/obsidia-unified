# Brody P6-R2-B1 — adaptateur Lexique 4.00 isolé

Date : 2026-11-11
Mode : build isolé / vérification ciblée / non-freeze
Gouvernance : KX108_ONLY — MEMORY_WRITE_HOLD — NON-FREEZE

## Résultat

**`R2_B1_ISOLATED_PASS`** — l’adaptateur et son jeu de tests ciblé sont implémentés. La ressource est validée avant parsing; les candidats restent indépendants des candidats FreeDict; les transcriptions et syllabations Lexique sont conservées en `RAW_ONLY`, sans conversion phonétique. L’adaptateur n’est appelé par aucun runtime, route, CLI, P1, P6-I ou SENS.

## 1. État de reprise et ressources

Branche : `codex/brody-p6-r1-resource-audit-20261106`. HEAD initial/final : `7cd138d99ebc46beffe0963f4251269443781ba8` (`docs(brody): define Lexique 4.00 adapter contract R2-B0`). Un seul worktree est observé. Les rapports R2-A et R2-B0 ont été lus en entier avant le build; leur état Git indique qu’ils sont suivis dans le HEAD courant. Le dossier `.Codex/context/` annoncé par l’index AGENTS.md n’existe pas dans ce clone; la mission et l’AGENTS.md fourni ont donc servi de règles locales applicables.

Ressource autorisée, toujours hors dépôt :

`C:\Users\Aubin\AppData\Local\Obsidia\resource_staging\Brody_P6_R2_Lexique400`

| Fichier | Taille requise/observée | SHA-256 attendu/observé | Vérification |
|---|---:|---|---|
| `Lexique400.tsv` | 33 067 258 octets | `fe333b4f9e1797f23922d5863cde28635ee13685813af0f9b4b4b9f7d4610a5a` | identique au pin R2-B0 avant parsing |
| `README-Lexique.txt` | 2 294 octets | `c235151260e7c26d0115331ed417c943c8f8d10d6844f59b5d7f9b1da6b70a26` | identique au pin R2-B0 avant lecture d’identité/licence |

FreeDict reste au SHA P6-E `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`; aucun module FreeDict n’a été modifié. LeXiK n’est pas importé ni consommé.

## 2. Fichiers créés

- `app/semantic/lattice/lexique400_adapter.py` — nouveau lecteur/index isolé, fournisseur de candidats et validation fail-closed.
- `tests/test_p6_r2b1_lexique400_adapter.py` — tests d’acceptation ciblés, fixtures synthétiques identifiées par leurs helpers/tests, plus cas issus du TSV vérifié.
- `docs/BRODY_P6_R2B1_LEXIQUE400_ISOLATED_ADAPTER_V0.md` — présent rapport.

| Fichier | SHA-256 |
|---|---|
| `app/semantic/lattice/lexique400_adapter.py` | `f63e5edbadc08b5841b3e8aaf09969992a7fc97ffbec429cb6cefe43952f53dd` |
| `tests/test_p6_r2b1_lexique400_adapter.py` | `c4cd9ee7fbcda68ce0d788544d8ec2e7cedeccddcff9ea3fbf9cc0d836ec0f21` |

Aucun fichier existant n’a été modifié. En particulier, `french_grammar.py`, `lexical_grounding.py`, `freedict_phonetics.py`, P1, P6-I, SENS/B6/B7, routes, CLI, manifestes et données canoniques ne font pas partie des changements.

## 3. Fonctionnement du module

`load_lexique400(tsv_path, readme_path)` vérifie, dans cet ordre, présence, taille et SHA-256 des deux fichiers, lit le README en UTF-8 strict et contrôle ses mentions de version/licence, puis valide le TSV complet. Le parsing exige l’en-tête de 37 champs et son SHA convenu, 189 863 lignes, la largeur de chaque ligne, les champs de surface/catégorie requis, les longueurs maximales par colonne et l’absence de doublons de ligne complète. Les ressources ne sont ni téléchargées ni copiées.

Le résultat est un index en mémoire, immuable pour ses lignes, ses groupes et ses métadonnées. Le lookup public n’accepte qu’un index créé par le chargeur vérifié; un index synthétique ou construit autrement donne `RESOURCE_INDEX_UNVERIFIED`. Les valeurs de surface et de champ sont conservées dans leur graphie source. La clé de recherche est Unicode NFC + `casefold`, sans retrait d’accents ni approximation. Chaque ligne a un `entry_ref`/`variant_ref` ordinal stable dans le TSV épinglé, associé à son SHA.

`lookup_lexique400(index, surface_form, token_ref=None, text_span=None, p1_lemma_candidates=())` renvoie toutes les lignes correspondant à la forme normalisée :

- aucune ligne : `UNRESOLVED`, `match_method=NONE`, `NO_EXACT_SURFACE_MATCH`;
- une ligne : `CANDIDATE`;
- plusieurs lignes : `AMBIGUOUS`, avec chaque entrée conservée.

Un candidat P1 ne supprime aucune ligne. Si son lemme correspond exactement au lemme de la ligne, `P1_LEXICAL_CANDIDATE` est ajouté aux méthodes et l’incertitude `P1_LEMMAS_REMAIN_CANDIDATES` est conservée. Cela ne certifie ni lemme final ni sens.

La sortie porte graphie, lemme candidat, catégories, informations morphologiques, chaînes phonologiques/syllabiques brutes, schéma, source ID, version, URL, SHA, licence, attribution, champ d’origine, ordinal, token/span, méthode et incertitudes. Les champs vides sont présentés comme `null` dans les vues sémantiques tout en restant vides dans `source_fields`, qui préserve les valeurs brutes. Aucun décodage n’est effectué : `decoded_segments=[]`, `decoding_performed=false`, `notation_status=FIELD_LABEL_IPA_NOT_FULLY_VALIDATED`, `status=RAW_ONLY`.

Le module n’importe ni FreeDict, ni P6-I, ni sqlite3, SENS ou les routes. La validation P6-I et le décodeur FreeDict restent indépendants et inchangés. Il n’existe aucun arbitrage, fusion ou priorité intersource.

## 4. Exemples vérifiés

Les exemples ci-dessous proviennent du fichier local vérifié; ils n’ont pas été copiés dans des fixtures de données.

| Requête | Résultat | Candidats conservés |
|---|---|---|
| `mari` | `CANDIDATE` | 1 ligne, lemme `mari`, NOM; IPA brut `maʁi` |
| `Marie` | `AMBIGUOUS` | 2 lignes de surface `marie`: lemmes `mari`/NOM et `marier`/VER; IPA brut `maʁi` |
| `marié` | `AMBIGUOUS` | 3 lignes; lemmes/catégories ADJ, VER et NOM; IPA brut `maʁje` |
| forme absente | `UNRESOLVED` | aucune ligne fabriquée; `NO_EXACT_SURFACE_MATCH` |

Les transcriptions ci-dessus restent des valeurs du champ source `3_Phono_IPA`, non des sorties de P6-F ou des prononciations vérifiées acoustiquement.

## 5. Tests exécutés

Commande finale :

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider tests/test_p6_r2b1_lexique400_adapter.py -q
```

Résultat final : **18 passed / 0 failed**, en 5,21 secondes. Le fichier ciblé couvre : intégrité et présence de ressource, SHA/taille incorrects, encodage UTF-8 invalide, en-tête/largeur de schéma, Unicode NFC/casse sans perte de graphie, index non vérifié refusé par l’API publique, homographes, champs phonologiques manquants, champs et provenance exacts, variantes et déterminisme, `mari / Marie / marié`, absence de forme, limites d’entrée/candidats/longueur, absence de dépendance runtime/DB et empreinte SQLite avant/après lookup.

Deux exécutions intermédiaires durant l’écriture des tests ont échoué sur le harnais, pas sur une décision du producteur : le premier test recherchait le mot `SENS` dans un commentaire de module, puis un appel synthétique a utilisé par erreur l’API publique qui rejette justement les index non vérifiés. Le test a été corrigé pour vérifier les imports, séparer le cœur de test interne et confirmer le rejet public; l’exécution finale est verte. Le premier appel pytest a aussi signalé que le cache préexistant n’était pas accessible; les exécutions finales utilisent `-p no:cacheprovider` et n’écrivent pas ce cache.

Aucune suite P5/P6 consolidée n’a été lancée : seuls un nouveau module isolé et son fichier de tests ont été ajoutés; P1/P6-I et leurs contrats n’ont pas changé. Aucun autre test n’est revendiqué.

## 6. Protections et état final

Empreintes après le test :

| Objet protégé | SHA-256 après vérification |
|---|---|
| `data/linguistic_corpus/lexicon.db` | `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` |
| `DOWNLOAD_MANIFEST.json` | `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd` |
| `MANIFEST.json` | `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1` |
| `PRE_REASONING_CORPUS_PIN_V1.json` | `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76` |
| FreeDict TEI P6-E | `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114` |

HEAD final : `7cd138d99ebc46beffe0963f4251269443781ba8`; branche inchangée. WIP initial des trois manifestes et des preuves/temp préexistantes conservé. Les seuls nouveaux chemins de cette mission sont le module, son test et ce rapport. Aucun TSV n’a été copié dans le dépôt. Aucun commit, push, merge, changement de service, raccordement runtime ou écriture mémoire.

## Limites

- Les sorties phonologiques sont brutes et consultatives; les notations ne sont pas décodées ni rapprochées de FreeDict.
- La lookup porte sur une forme de surface NFC/casefold; les candidats P1 annotent des lignes de surface mais ne déclenchent pas une recherche large sur tout un lemme.
- L’identifiant de ligne est un ordinal reproductible seulement pour le SHA/ordre TSV épinglé, pas un identifiant éditeur.
- Licence et attribution sont transportées; aucune redistribution du TSV ou de dérivés n’est incluse.
- Tests réalisés uniquement sur le fichier ciblé, pas de validation consolidée globale.

`KX108_ONLY — MEMORY_WRITE_HOLD — NON-FREEZE`
