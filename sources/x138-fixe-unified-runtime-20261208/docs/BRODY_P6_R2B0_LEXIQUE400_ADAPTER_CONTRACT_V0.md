# Brody P6-R2-B0 — contrat d’adaptateur Lexique 4.00 / FreeDict

Date : 2026-11-11
Mode : conception de contrat, producteurs en lecture seule, non-freeze
Dépôt : `Eaubin08/obsidia-x108-proofs`

## Verdict

**`ADAPTER_CONTRACT_READY_WITH_CONDITIONS`**

Le contrat permet un adaptateur optionnel, isolé et conservateur, limité à l’extraction de lignes et à l’exposition de candidats sourcés. Il autorise un futur build sous ce contrat pour l’ingestion et la conservation des chaînes brutes. Toute conversion ou fusion phonologique avec FreeDict demeure conditionnée à la qualification des conventions et des symboles. Le présent document n’implémente, n’active et n’autorise aucune modification des producteurs existants.

## 1. État Git et ressources observées

État initial : branche `codex/brody-p6-r1-resource-audit-20261106`, HEAD `2f7fd63a944d0267271742cf6100447b42ad5c88` (`docs(brody): qualify Lexique 4.00 for P6-R2`). Ce HEAD diffère du HEAD indiqué dans le rapport R2-A, car le rapport a depuis été commité. Le worktree conserve les trois manifestes WIP et plusieurs preuves/temp non suivis; les avertissements d’accès refusé à certains `temp` restent présents. Aucun chemin protégé n’a été modifié durant cette mission.

Le rapport R2-A est suivi dans le HEAD. Le staging hors dépôt `C:\Users\Aubin\AppData\Local\Obsidia\resource_staging\Brody_P6_R2_Lexique400` contient les seuls fichiers acquis : `README-Lexique.txt` (2 294 octets) et `Lexique400.tsv` (33 067 258 octets). Le TSV vérifié a 189 863 lignes de données, 37 colonnes, 170 782 formes distinctes et 65 165 lemmes distincts.

Identité déjà calculée dans R2-A :

- Ressource : Lexique 4.00, `https://www.lexique.org/databases/Lexique400/Lexique400.tsv`
- SHA-256 observé : `fe333b4f9e1797f23922d5863cde28635ee13685813af0f9b4b4b9f7d4610a5a`
- Licence déclarée : CC BY-SA 4.0, avec attribution et ShareAlike pour les adaptations redistribuées.
- FreeDict de comparaison : TEI `fra-eng` 0.4.1, SHA-256 `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`, GPL v2+.

Empreintes des objets protégés toujours conformes à celles consignées dans R1/R2-A : SQLite `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`; `DOWNLOAD_MANIFEST.json` `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd`; `MANIFEST.json` `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1`; `PRE_REASONING_CORPUS_PIN_V1.json` `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76`. LeXiK reste une référence de diagnostic/évaluation et ne doit pas être consommé par cet adaptateur.

## 2. Architecture proposée

```text
P1 frame + P1 token candidates
             │ (liaison optionnelle; ne choisit pas l’analyse)
             ▼
Lexique 4.00 TSV ──► validateur d’identité et de schéma
                           │
                           ▼
                 candidats Lexique sourcés
                           │
FreeDict validé ──► candidats FreeDict séparés
                           │
                           ▼
             comparateur consultatif de preuves
                           │
              accord littéral / désaccord / unresolved
```

L’adaptateur doit être un nouveau fournisseur P6 optionnel appelé explicitement par une orchestration ou un consommateur qui choisit cette ressource. Il ne remplace pas l’API P6-I actuelle : `_validate_extraction` exige le schéma E et l’identité FreeDict, son URL, sa licence, sa version et son SHA (`app/semantic/lattice/lexical_grounding.py:33-45`). `decode_freedict_pronunciation` exige aussi les métadonnées propres au TEI FreeDict (`app/semantic/lattice/freedict_phonetics.py:387-400`). Il ne faut donc ni étiqueter Lexique comme FreeDict, ni injecter ses lignes dans ces fonctions.

P1 continue de produire frames, tokens, spans et analyses candidates via `parse_utterance`; la recherche par forme reste une relation candidate. Le futur fournisseur Lexique peut être appelé avec une frame et renvoyer des alternatives, mais il ne modifie pas P1 et ne marque pas un lemme comme vérifié par simple égalité orthographique. Le passage P1→Lexique est facultatif et peut être activé indépendamment de la source FreeDict.

Les données Lexique `25_SyllPhono`/`26_SyllNb` peuvent être émises comme annotations source Lexique. Elles ne deviennent pas pour autant les sorties de syllabation P6-G, une métrique française, ou une preuve de rime. Toute projection vers P6-G/H requiert un contrat d’entrée distinct; la présente version ne définit pas cette conversion.

## 3. Schémas proposés

Les noms ci-dessous définissent un contrat futur, pas des clés déjà implémentées.

### Entrée

```json
{
  "schema": "BRODY_P6_R2_LEXIQUE400_RESOURCE_V1",
  "resource": {
    "source_id": "lexique_fr_400",
    "version": "4.00",
    "url": "https://www.lexique.org/databases/Lexique400/Lexique400.tsv",
    "filename": "Lexique400.tsv",
    "bytes": 33067258,
    "sha256": "fe333b4f9e1797f23922d5863cde28635ee13685813af0f9b4b4b9f7d4610a5a",
    "documentation": {
      "filename": "README-Lexique.txt",
      "url": "https://www.lexique.org/databases/Lexique400/README-Lexique.txt",
      "bytes": 2294,
      "sha256": "c235151260e7c26d0115331ed417c943c8f8d10d6844f59b5d7f9b1da6b70a26"
    },
    "license": "CC BY-SA 4.0",
    "attribution": "Lexique — Boris New & Christophe Pallier; contributors as credited by the source",
    "integrity_status": "SOURCE_SHA256_VERIFIED"
  },
  "format": {
    "encoding": "UTF-8",
    "delimiter": "TAB",
    "header_sha256": "0b3f728d84e0a5782b6ffc41f8c62cf0f3daf8c680a3bb2de6dc8e6e59a6df3f",
    "row_count": 189863
  }
}
```

Le SHA d’en-tête ci-dessus est calculé sur les champs UTF-8 de l’en-tête joints par tabulations, sans LF final. L’implémentation devra vérifier l’en-tête brut et le nombre de colonnes en plus du SHA global.

Validation fail-closed : n’accepter que le fichier versionné 4.00 et l’empreinte approuvée; vérifier taille exacte, hash avant parsing, UTF-8 strict, en-tête strict de 37 colonnes et largeur 37 de chaque enregistrement, encodage TSV attendu, absence de lignes vides, limites de ressources et cohérence des champs requis. Toute différence de bytes, d’en-tête, de version ou de taille donne `RESOURCE_IDENTITY_BLOCKED`; ne pas télécharger ni substituer 4.10, 3.83 ou un autre export. Pour cette version épinglée, accepter exactement 189 863 lignes de données; longueur maximale observée d’un champ : 55 scalaires Unicode; maximum observé de la somme des valeurs d’une ligne : 292 caractères (hors tabulations). Les maxima de champ observés dans l’ordre des 37 colonnes sont `25,31,31,25,7,27,1,1,53,9,9,9,8,1,2,2,5,5,27,31,2,3,1,2,48,2,48,2,2,55,5,39,3,2,11,12,11`. Toute différence aux tailles, largeurs ou limites bloque la ressource plutôt que de traiter un index partiel. Une nouvelle version exige une nouvelle qualification et un nouveau contrat d’identité. Le futur adaptateur doit aussi limiter les candidats d’un token à 64, le texte à 20 000 caractères et les tokens à 512, aligné sur les plafonds P6-I actuels.

### Sortie candidate

```json
{
  "schema": "BRODY_P6_R2_LEXICAL_PHONOLOGICAL_CANDIDATE_V1",
  "token_ref": "optional:P1-token-id",
  "text_span": "optional:[start,end]",
  "surface_form": "exact source value from 1_Mot",
  "lemma_candidate": "exact source value from 4_Lemme or null",
  "grammatical_candidates": {
    "cgram": "exact source value from 5_Cgram",
    "cgram_ortho": "exact source value from 6_CgramOrtho",
    "genre": "exact source value from 7_Genre or null",
    "nombre": "exact source value from 8_Nombre or null",
    "info_ver": "exact source value from 9_InfoVER or null"
  },
  "phonology": {
    "legacy_raw": "exact 2_Phono value or null",
    "ipa_field_raw": "exact 3_Phono_IPA value or null",
    "notation_status": "FIELD_LABEL_IPA_NOT_FULLY_VALIDATED",
    "decoded_segments": [],
    "unresolved_symbols": [],
    "syllabification_raw": "exact 25_SyllPhono value or null",
    "syllable_count_raw": "exact 26_SyllNb value or null",
    "status": "RAW_ONLY"
  },
  "source_provenance": {
    "source_id": "lexique_fr_400",
    "source_version": "4.00",
    "source_sha256": "pinned file SHA",
    "entry_ref": "row:1-based-data-ordinal",
    "field_refs": ["1_Mot", "3_Phono_IPA"],
    "license": "CC BY-SA 4.0"
  },
  "match_method": "EXACT_SURFACE | P1_LEXICAL_CANDIDATE | NONE",
  "binding_status": "CANDIDATE | AMBIGUOUS | UNRESOLVED",
  "uncertainties": []
}
```

The row ordinal is stable only relative to the exact pinned file and parse contract; it is not a publisher-issued identifier. Keep every source row atomic so that category, lemma, phonology and source provenance are not cross-paired across homographs. Keep raw source strings unchanged. Do not replace null/empty fields by guessed values.

Limits must be configurable but pinned and tested. At minimum: accept only 189 863 rows and 37 columns for this exact resource; cap file bytes at the pinned size; cap decoded field length at the observed maximum plus a documented implementation margin; cap per-token candidates, text size and token count no higher than the existing P6-I bounds unless separately justified. A limit breach returns a typed `BLOCK` without partial trusted output.

## 4. Matrice phonologique et statut des correspondances

| Entrée/source | Donnée observée | Conversion démontrable dans ce contrat | Statut |
|---|---|---|---|
| Lexique `3_Phono_IPA` | chaîne Unicode, champ nommé IPA | conserver les codepoints, accents, diacritiques et ordre tels quels; aucune conversion en chaîne normalisée P6-F définie ici | `RAW_PRESERVED`; interprétation phonologique globale `UNRESOLVED` |
| Lexique `2_Phono` | chaîne de représentation phonologique distincte, ex. `maRi` pour les lignes examinées | aucune table de conversion vers IPA établie par R2-A | `UNRESOLVED` |
| Lexique `25_SyllPhono`, `26_SyllNb`, `27_SyllCV` | segmentation/compte/champs syllabiques renseignés | conserver comme annotation source; aucune conversion en syllabation métrique P6-G/H | `RAW_PRESERVED`; correspondance prosodique `UNRESOLVED` |
| FreeDict `raw_pronunciation` | transcription TEI brute; notation par enregistrement non déclarée pour l’édition vérifiée | P6-F sait décoder certains symboles de sa table et garde les inconnus; sa sortie est candidate et conditionnelle | utiliser uniquement sous le contrat FreeDict existant |
| Valeur Lexique et valeur FreeDict ayant exactement la même chaîne après NFC | égalité littérale des chaînes | peut établir `LITERAL_SEQUENCE_MATCH`; ne prouve pas l’équivalence acoustique ni le statut IPA des deux ressources | `LITERAL_MATCH_ONLY` |
| Valeurs différentes, dont `ʁ` et `ʀ` | graphies Unicode différentes observées | aucune conversion de ces caractères l’un vers l’autre n’est démontrée par R2-A; ne pas translittérer ni normaliser | `SOURCE_DISAGREEMENT_UNRESOLVED` |
| Symbole hors inventaire du décodeur concerné | segment non interprété par ce décodeur | conserver la chaîne et l’offset; ne pas retirer le symbole; bloquer la comparaison phonologique complète | `UNKNOWN_SYMBOL_UNRESOLVED` |

Égalité Unicode NFC est seulement une comparaison de représentation canonique Unicode, pas une normalisation phonétique. Aucune conversion croisée des symboles FreeDict/Lexique n’est déclarée dans cette version de contrat. Si un symbole peut être interprété séparément par une table de référence, cette interprétation doit porter le nom, la version, la source documentaire et le statut du décodeur; elle ne doit pas être propagée à une autre convention sans preuve.

## 5. Alternatives, conflits et abstentions

| Situation | Résultat contractuel |
|---|---|
| Les deux sources fournissent la même forme et la même chaîne | conserver deux preuves séparées; statut `LITERAL_SEQUENCE_MATCH`, sans sélectionner de source ni certifier une prononciation |
| Les chaînes phonétiques diffèrent | garder chaque source, version, raw string et référence; `SOURCE_DISAGREEMENT_UNRESOLVED`; aucune priorité automatique |
| Une source fournit plusieurs lignes/variantes | émettre un candidat par ligne/variante; préserver liaison surface-lemme-catégorie-transcription; `AMBIGUOUS` tant qu’aucun critère contractuel ne résout |
| Une seule source possède la forme | émettre uniquement le candidat de cette source avec sa provenance; signaler l’absence dans l’autre seulement si l’autre ressource est elle-même chargée et vérifiée; sinon `OTHER_SOURCE_NOT_CHECKED`; pas de désaccord ni de vérité corroborée |
| La forme est absente des deux | `UNRESOLVED`; aucune approximation orthographique, génération ou fallback silencieux |
| Correspondance morphologique P1 ambiguë | conserver toutes les liaisons candidates admissibles et les analyses P1; `AMBIGUOUS_BINDING`; ne pas faire de produit cartésien phonologique non lié aux lignes sources |
| Symbole non reconnu, diacritique mal placé ou segmentation douteuse | garder le brut, offsets et segments reconnus; décodage complet `UNRESOLVED` ou `PARTIAL`; ne pas produire un score d’égalité phonologique complète |
| Lemme ou champ phonétique nul | préserver null/absence; `UNRESOLVED` pour la capacité dépendante du champ |

Aucune résolution par premier résultat, fréquence Lexique, fréquence FreeDict, catégorie majoritaire ou nom de source. Ces critères ne figurent pas dans un contrat de décision existant. Le consommateur reste libre de présenter des alternatives ou de s’abstenir; l’adaptateur ne rend pas de verdict sémantique.

## 6. Frontières d’architecture et gouvernance

- Option activée uniquement par configuration/appel explicite; comportement désactivé identique à l’actuel.
- Sorties lexicales et phonologiques descriptives, sourcées et non souveraines.
- Aucun changement P1; pas de candidat Lexique promu en fait grammatical vérifié.
- Aucun changement de schéma, écriture ou migration de `data/linguistic_corpus/lexicon.db`.
- Aucun changement des trois manifestes WIP.
- Aucun raccordement à SENS : le contrat SENS inspecté ne requiert pas P6-I.
- Aucune écriture mémoire, aucun changement KX108, aucune extension d’autorité, aucun démarrage de service.
- FreeDict reste un fournisseur distinct; pas de mutation de ses sorties ni de ses pins.
- LeXiK reste exclu de toute opération runtime. Si une ressource Lexique devient opérationnelle, les références P6-V/V2 de la famille LeXiK ne sont plus indépendantes pour mesurer l’effet de cette ressource.
- Toute sortie redistribuée devra conserver attribution, URL/licence, indications de transformation et obligations CC BY-SA 4.0 applicables; le TSV brut n’est pas inclus par défaut dans le dépôt.

## 7. Plan d’acceptation futur

Les tests ci-dessous sont un plan, pas des tests exécutés. `PASS` signifie que le comportement contractuel est respecté; `HOLD` signifie abstention explicite et traçable; `BLOCK` signifie rejet fail-closed de la ressource ou de l’entrée invalide.

| ID | Entrée | Sortie attendue | Critère |
|---|---|---|---|
| A01 Identité | TSV exact de staging + métadonnées attendues | `SOURCE_SHA256_VERIFIED`, identité Lexique 4.00 | `PASS` si SHA, bytes, URL, nom, version et licence attendue concordent; sinon `BLOCK` |
| A02 Version substituée | export 4.10/3.83 ou SHA différent | aucun candidat accepté | `BLOCK`; aucun fallback |
| A03 Schéma valide | TSV 37 colonnes et lignes conformes | extraction complète, count=189863 | `PASS` si toutes lignes/colonnes sont conservées |
| A04 Schéma altéré | colonne manquante/renommée, largeur incorrecte, en-tête dupliqué | aucun index partiel trusted | `BLOCK` |
| A05 Encodage et accents | exemples réels `mari`, `marie`, `marié`; formes avec caractères composés et combinants si présentes dans la ressource | graphie/source conservées, recherche NFC/casefold traçable, accents non effacés | `PASS` si formes restent distinguables; `HOLD` pour correspondance non exacte |
| A06 Casse et surface | entrée P1 `Marie` avec lignes source `marie` et plusieurs catégories | lignes candidates distinctes; méthode de correspondance indiquée | `PASS`; aucune sélection automatique |
| A07 Homographes/catégories | surface associée à plusieurs lemmes/POS | un candidat par ligne source avec relations intactes | `PASS` si aucune fusion/croisement de champs |
| A08 Variantes IPA Lexique | même surface-lemme avec plusieurs valeurs `3_Phono_IPA` | candidats séparés, chacun avec ordinal/source | `PASS`; si le consommateur exige un choix, `HOLD` |
| A09 Champs absents | lemme ou champ phonétique vide | candidat partiel, champ null, statut `UNRESOLVED` correspondant | `PASS` si absence explicite; ne jamais synthétiser |
| A10 Provenance de bout en bout | candidate Lexique via P1 → projection consultative | `source_id`, version, SHA, ligne, champs, méthode et incertitude propagés | `PASS` si l’identité ne peut être remplacée par celle de FreeDict |
| A11 Accord littéral intersource | forme commune avec séquences NFC identiques | deux preuves séparées + `LITERAL_SEQUENCE_MATCH` | `PASS` si aucune certification de prononciation n’est ajoutée |
| A12 Divergence intersource | forme commune avec chaîne Lexique différente de chaîne FreeDict | deux bruts conservés + `SOURCE_DISAGREEMENT_UNRESOLVED` | `PASS` si aucun gagnant n’est choisi; toute normalisation non documentée = `BLOCK` |
| A13 Symbole inconnu | séquence comportant un symbole non couvert par le décodeur Lexique proposé | brut conservé, offsets/symbole inconnus, décodage complet unresolved | `HOLD`; pas de segmentation ou rime complète |
| A14 Correspondance P1 ambiguë | plusieurs analyses/lemmes P1 compatibles | plusieurs bindings ou `AMBIGUOUS_BINDING` | `PASS`; toute sélection silencieuse = `BLOCK` |
| A15 Ressource absente | forme présente seulement chez FreeDict ou seulement chez Lexique | candidat unique portant sa source; absence adverse visible | `PASS`; pas de fusion ni corroboration inventée |
| A16 Protection canonique | exécution complète du futur adaptateur | empreintes DB/manifests avant=après; aucune connexion d’écriture | `PASS` si identiques; sinon `BLOCK` |
| A17 Non-régression P1/P6 | mêmes entrées avant/après, option Lexique désactivée | mêmes sorties P1/P6 préexistantes | `PASS` si équivalence; sinon `BLOCK` |
| A18 Isolation évaluation | inspecter imports/configuration des références LeXiK | aucune dépendance LeXiK au chemin runtime; split documenté | `PASS`; fuite vers runtime ou réutilisation comme référence indépendante = `BLOCK` |
| A19 Frontière SENS/KX108 | comparaison des contrats et recherche d’écriture | aucun changement/interface nouvelle SENS/KX108 | `PASS` si inchangés; toute mutation = `BLOCK` |
| A20 Limites et tailles | fichier trop grand, trop de lignes/champs excessifs, structure malformée | sortie typée et sans index partiel fiable | `BLOCK`; diagnostic local sans divulgation de données |

Le futur build devra ajouter des tests synthétiques identifiés comme tels, des cas réels tirés du TSV local autorisé et des contre-exemples. Les tests ne devront pas inscrire les lignes de corpus sous licence dans des fixtures redistribuées. Un retest de capacité devra utiliser une nouvelle référence indépendante, sélectionnée avant l’observation des résultats; LeXiK et FreeDict ne peuvent pas servir de gold indépendant à eux-mêmes.

## 8. Points ouverts

1. Documenter une grammaire ou un inventaire complet des symboles et marqueurs de `3_Phono_IPA`, y compris règles de segmentation, diacritiques, séparateurs et variantes.
2. Identifier la convention de `2_Phono` et les limites des champs syllabiques `25–27`.
3. Établir si les variantes répétées reflètent variation de prononciation, analyses/homographes ou les deux, sans les fusionner.
4. Choisir un identifiant stable de ligne d’extraction; dans la version épinglée, utiliser ordinal + SHA du fichier tant qu’aucun ID source n’est établi.
5. Définir si le premier build doit produire uniquement des enregistrements `RAW_ONLY` ou inclure un décodeur Lexique propre. Aucun pont vers le décodeur P6-F n’est accepté par défaut.
6. Définir l’attribution visible et le mode de distribution des éventuels dérivés CC BY-SA 4.0.
7. Préparer un protocole indépendant de mesure de couverture/exactitude si un gain fonctionnel est revendiqué.

## 9. Décision d’autorisation

**Autorisation bornée :** le futur build d’un adaptateur optionnel de lecture/validation Lexique 4.00 peut commencer conformément aux schémas et tests ci-dessus. La première version doit préserver les valeurs phonétiques et syllabiques brutes, transporter l’identité et les alternatives et signaler `UNRESOLVED` dès qu’une conversion n’est pas établie. Elle peut rapporter des égalités littérales intersource, jamais une équivalence phonologique ou une priorité.

**HOLD obligatoire dans ce contrat :** toute conversion Lexique→P6-F, toute fusion Lexique/FreeDict, sélection de variante, génération de rime/métrique à partir des champs Lexique, changement runtime P1, modification SQLite/manifests, raccordement SENS ou usage opérationnel de LeXiK. Chacun exige un contrat/une autorisation et des preuves propres.

La validation future doit échouer sans effet de bord en cas de SHA/version/schema mismatch. L’implémentation n’est pas commencée ici; aucun test d’acceptation n’a été exécuté.

`KX108_ONLY — MEMORY_WRITE_HOLD — NON-FREEZE`
