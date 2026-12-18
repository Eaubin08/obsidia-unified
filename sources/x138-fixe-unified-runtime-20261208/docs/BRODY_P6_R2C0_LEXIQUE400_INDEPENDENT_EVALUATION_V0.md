# Brody P6-R2-C0 - evaluation ciblee de l'adaptateur Lexique 4.00

Date : 2026-11-12  
Mode : evaluation ciblee / non-freeze  
Gouvernance : KX108_ONLY - MEMORY_WRITE_HOLD

## Verdict

**`R2_C0_EVALUATION_PARTIAL`**

Les tests techniques, l'integrite, le parsing, la conservation des candidats et les refus sont reproduits sur la ressource epinglee. La comparaison avec FreeDict mesure uniquement des recouvrements de graphies et de champs. Aucun gold independant admissible n'etablit l'exactitude phonologique ou morphologique. LeXiK est reste isole. Aucune amelioration de comprehension n'est demontree.

## 1. Reprise et integrite

- Branche : `codex/brody-p6-r1-resource-audit-20261106`.
- HEAD initial et final : `56d8232a22a34cbf9d261b5fb4111e8ab3ff467e` (`feat(brody): add isolated Lexique 4.00 adapter R2-B1`).
- Un worktree, a `C:/Users/Aubin/source/obsidia-brody`.
- L'adaptateur, ses tests et le rapport R2-B1 sont dans HEAD. Ce rapport C0 etait absent au depart.
- WIP precedent conserve : trois manifestes modifies et repertoires de preuves/temp non suivis. Un avertissement d'acces refuse sur un sous-dossier `temp` a ete conserve, sans contournement.

| Objet | SHA-256 observe | Resultat |
|---|---|---|
| Lexique `Lexique400.tsv` hors depot | `fe333b4f9e1797f23922d5863cde28635ee13685813af0f9b4b4b9f7d4610a5a` | conforme au contrat R2-B0 |
| `README-Lexique.txt` hors depot | `c235151260e7c26d0115331ed417c943c8f8d10d6844f59b5d7f9b1da6b70a26` | conforme au contrat R2-B0 |
| FreeDict TEI P6-E | `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114` | inchange |
| `lexicon.db` | `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` | inchange |
| `DOWNLOAD_MANIFEST.json` | `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd` | WIP conserve |
| `MANIFEST.json` | `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1` | WIP conserve |
| `PRE_REASONING_CORPUS_PIN_V1.json` | `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76` | WIP conserve |

Aucun producteur, adaptateur R2-B1, contrat, corpus canonique ou preuve precedente n'a ete modifie. Aucun telechargement, commit, push, merge ou test global.

## 2. Reproductibilite technique

Commande executee :

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider tests/test_p6_r2b1_lexique400_adapter.py -q
```

Resultat : **18 passed / 0 failed**, en **5.17 s** (Python 3.13.16, pytest 9.0.3). Cela reproduit la suite ciblee, pas l'exactitude linguistique.

La suite combine :

- **Donnees reelles :** identite/chargement du TSV epingle, recherches `mari`, `marie`, `marie` accentue (`marié`), forme absente et empreinte SQLite avant/apres.
- **Fixtures synthetiques :** Unicode et graphie source, homographes, champ phonologique absent, variantes, largeur/schema invalide, limites de candidats/champs/spans et index synthetique refuse par l'API publique.
- **Frontieres :** fichiers/SHA/tailles absents ou invalides, UTF-8 invalide, absence d'import P1/P6-I/FreeDict/SENS/routes et absence de dependance SQLite.

La suite de 18 tests requiert le staging local pour les cas reels. Avec un chemin de staging absent, le chargeur renvoie `RESOURCE_MISSING`, sans telechargement ni creation de fichier. La suite complete n'est donc pas reproductible dans un clone vierge sans acquisition separee des deux artefacts autorises. Le comportement d'absence est, lui, reproductible.

## 3. Cout de chargement

| Mesure | Valeur | Methode et limite |
|---|---:|---|
| Chargement sans instrumentation | 2.009 s | inclut hash, validation et indexation; cache disque possiblement chaud |
| Chargement avec `tracemalloc` | 7.749 s | instrumentation active; non comparable au temps precedent |
| Allocations Python courantes tracees | 286,071,442 octets | pas le RSS du processus |
| Pic d'allocations Python tracees | 306,570,260 octets | exclut l'interpreteur et les modules charges avant le tracer |

Mesures locales, sans profil materiel complet ni benchmark froid. Le pic Python trace d'environ 306.6 MB est notable pour un raccord runtime. L'adaptateur n'a ni cache partage ni politique de cycle de vie de l'index.

## 4. Comparaison descriptive FreeDict / Lexique

Normalisation des cles : Unicode NFC puis `casefold`; ni retrait des accents ni rapprochement approximatif. Cote FreeDict, l'unite est l'union des `lemma_candidates`; cote Lexique, les formes `1_Mot`. Les unites ne sont pas equivalentes. FreeDict est une ressource operationnelle distincte, pas un gold independant.

| Mesure | Lexique 4.00 | FreeDict local |
|---|---:|---:|
| Lignes/entrees | 189,863 lignes TSV | 8,505 entrees TEI |
| Cles orthographiques distinctes retenues | 170,782 surfaces | 8,249 cles candidates |
| Cles avec prononciation non vide | 170,782 avec `3_Phono_IPA` | 8,039 cles de lemme avec prononciation |
| Syllabation brute presente | 170,782 surfaces avec `25_SyllPhono` et `26_SyllNb` | aucun champ equivalent dans l'extraction |
| Cles communes exactes NFC/casefold | 6,748 | 6,748 |
| Communes avec transcription des deux cotes | 6,677 | 6,677 |
| Au moins une chaine phonologique litteralement identique | 2,830 | 2,830 |
| Communes sans chaine litterale identique | 3,847 | 3,847 |
| Uniquement Lexique / uniquement FreeDict | 164,034 / - | - / 1,501 |

Ces nombres decrivent les champs, pas leur justesse. Aucune equivalence phonologique n'est inferee des divergences, y compris entre symboles proches tels que `ʁ` et `ʀ`.

### Morphologie, analyses multiples et cas sondes

- Lexique contient 65,165 lemmes non vides distincts; 189,861 lignes ont un lemme et `5_Cgram`. FreeDict ne fournit pas le meme champ de categorie : aucune precision morphologique commune n'est mesuree.
- 17,130 surfaces Lexique ont plusieurs lignes/analyse; 719 plusieurs chaines `3_Phono_IPA`; 358 couples surface-lemme ont plusieurs valeurs IPA. Ces multiplicités ne distinguent pas a elles seules variantes de prononciation et analyses/homographes.
- `mari` : un candidat, lemme `mari`, IPA source `maʁi`.
- `Marie` (cle de recherche normalisee `marie`) : deux lignes, lemmes `mari` et `marier`, IPA source `maʁi`; statut ambigu.
- `marié` : trois lignes, analyses ADJ/VER/NOM, IPA source `maʁje`; statut ambigu.
- Forme absente : `UNRESOLVED`. Les candidats et provenances sont conserves; aucune selection silencieuse.

Les 164,034 formes Lexique exclusives indiquent une couverture de cles plus large par rapport a une extraction FreeDict fondee sur des lemmes/candidats. Elles ne signifient pas autant de mots compris en plus.

## 5. Reference independante et contamination

LeXiK a servi aux evaluations P6-V/V2. R2-A/B0 demandent son isolation et signalent qu'il ne peut pas servir de gold independant pour un adaptateur issu de la famille Lexique. Aucun resultat ou donnees LeXiK n'a ete charge, consulte ou recopie en C0.

FreeDict permet une comparaison descriptive, mais ce n'est pas une annotation independante de reference pour l'exactitude de Lexique. Aucun autre jeu de reference independant admissible deja disponible n'a ete etabli dans ce perimetre.

- Exactitude lexicale, phonologique et syllabique : **HOLD**, reference independante absente.
- Comprehension, selection de sens et generalisation : **non evaluees**.
- Gain demontre : **couverture orthographique disponible plus large uniquement**.

Recherche `rg` ciblee dans `app/`, `apps/` et `tools/` : aucune liaison runtime/routes/CLI trouvee hors test. Pas de raccordement SENS/KX108. Les controles d'import du test confirment l'isolation des producteurs; aucune campagne complete de non-regression n'a ete lancee.

## 6. Controle et statuts

| Controle | Statut | Preuve / limite |
|---|---|---|
| Reproduction R2-B1 | `PASS` | 18/18 tests cibles |
| SHA, integrite, schema de la ressource presente | `PASS` | identite R2-B0 et parse des 189,863 lignes |
| Candidats, homographes, refs, provenance | `PASS` sur perimetre teste | lignes distinctes, references source/version/SHA/URL/licence/row |
| Selection automatique | `PASS` | analyses multiples conservees comme ambiguës |
| Conversion phonologique | `HOLD` | transcriptions brutes; aucune conversion Lexique vers IPA decode |
| Absence/alteration/invalide | `PASS` | fail-closed, sans fallback automatique |
| Determinisme | `PASS` sur tests et requetes repetees | pas de comparaison multi-machine |
| Couts pour runtime | `HOLD` | 2.009 s et allocations tracees de 306,570,260 octets en pic; pas de budget produit |
| Reproduction sans staging | `PARTIAL` | `RESOURCE_MISSING`, aucun telechargement; tests de donnees reelles non disponibles |
| Isolation LeXiK | `PASS` | reference non utilisee |
| Non-regression P1/P6-I/SENS/KX108 | `PASS` structurel, non campagne complete | aucun producteur modifie; suite globale non lancee |
| Corpus SQLite et manifestes | `PASS` | empreintes identiques avant/apres |

## 7. Necessite d'un raccordement P6

**Ne pas raccorder au runtime maintenant.** L'adaptateur demontre un lookup deterministe et une couverture descriptive plus large, mais pas l'exactitude morphologique/phonologique. L'index a un cout memoire notable et aucune politique de cycle de vie partagee.

Un futur raccord P6 optionnel exige au minimum :

1. Reference morphologique/phonologique independante de Lexique, de FreeDict operationnel et des donnees de developpement, avec echantillon et protocole fixes avant mesure.
2. Mesures separees de couverture, precision conditionnelle et abstentions, avec denominateurs explicites; aucun score global de comprehension.
3. Budget de memoire/latence et cycle de vie explicites; pas de rechargement non controle.
4. Contrat optionnel preservant candidats, ambiguïtés, divergences et champs sources; aucune priorite intersource ni conversion non demontree.
5. Validation ciblee et controles d'integrite; maintien de l'isolation LeXiK et absence de liaison SENS/KX108.

## Reproduction et limites

Commande ciblee : ` .\.venv\Scripts\python.exe -m pytest -p no:cacheprovider tests/test_p6_r2b1_lexique400_adapter.py -q ` (retirer les espaces autour de la commande). Le succes complet suppose que le staging contienne deja le TSV et le README avec les SHA ci-dessus. Aucun telechargement automatique n'est prevu.

Etat Git final : HEAD et branche inchanges; seul ce rapport est ajoute par C0. Les manifestes modifies et dossiers de preuves/temp non suivis preexistants ont ete preserves. Aucun correctif R2-B1 applique.

`KX108_ONLY - MEMORY_WRITE_HOLD - NON-FREEZE`
