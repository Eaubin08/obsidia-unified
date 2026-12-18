# Brody — P6-F : notation phonétique FreeDict

2026-11-06 — LANGUAGE / PHONETICS / P6-A — APPLY — risque MEDIUM — NON_FREEZE.

**P6_F_NOTATION_PARTIAL — PHONETIC_DECODING_PARTIAL — SOUND_COMPARISON_PARTIAL.**

P0–P5 PRESERVED ; P6-A PARTIAL ; P6-B PARTIAL ; P6-C PARTIAL ; P6 OVERALL PARTIAL ; P7_NOT_STARTED.

## 1. Source et base documentaire

La source consommée est l'archive locale vérifiée de l'édition FreeDict `fra-eng` 0.4.1 (date TEI : 2018-08-11), conservée dans l'espace de preuve P6-E. Taille : 2 691 924 octets. SHA-256 attendu et observé :

`de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`

Le manifeste donne la licence GPL v2+ et l'URL source exacte : <https://raw.githubusercontent.com/freedict/fd-dictionaries/master/fra-eng/fra-eng.tei>. Aucun téléchargement n'a été effectué en P6-F.

Le HOWTO officiel FreeDict indique le recours à l'IPA pour le contenu des balises `<pron>` : [FreeDict HOWTO — Writing TEI XML](https://github.com/freedict/fd-dictionaries/wiki/FreeDict-HOWTO-%E2%80%93-Writing-Text-Encoding-Initiative-XML-Files). Les descriptions de symboles utilisées sont vérifiées sur le [tableau officiel IPA 2015](https://www.internationalphoneticassociation.org/IPAcharts/common_files/pdfs/pdfs_IPA_charts_HHD/IPA_chart_HHD_2015.pdf).

Cette documentation établit la convention du projet FreeDict, mais pas la conformité de chaque transcription de cette édition historique : le TEI 0.4.1 ne déclare aucun attribut de notation sur ses 8 293 balises `<pron>` et son en-tête mentionne l'origine MBRODICT. Verdict : **IPA documentée au niveau du projet; conformité de l'édition historique non vérifiée indépendamment**. La valeur de notation reste donc consultative et conditionnelle.

## 2. Inventaire observé

Le comptage porte sur le texte résolu des 8 293 éléments `<pron>` du TEI épinglé, sans compter le balisage XML. Il observe 52 688 points de code, 43 points de code distincts et 7 712 chaînes de prononciation distinctes. Le champ ajouté `raw_pronunciation` est identique au champ P6-E normalisé pour les 8 293 enregistrements (0 différence observée). Aucun tilde combinant mal formé n'a été observé.

Inventaire complet, avec nom Unicode, fréquence, exemples, interprétation et statut : [notation_inventory.json](evidence/p6_f_local_20261105/combined/notation_inventory.json). Les lignes ci-dessous sont le relevé complet des points de code/fréquences/statuts; la signification documentée des symboles segmentaux est leur valeur du tableau IPA officiel indiqué ci-dessus. Les glyphes restent distincts dans les données et les comparaisons.

| Point de code | Occurrences | Statut | Point de code | Occurrences | Statut |
|---|---:|---|---|---:|---|
| U+0280 | 4821 | DOCUMENTED | U+0061 | 4524 | DOCUMENTED |
| U+0069 | 3333 | DOCUMENTED | U+0065 | 2980 | DOCUMENTED |
| U+0303 | 2921 | DOCUMENTED | U+0074 | 2884 | DOCUMENTED |
| U+0073 | 2834 | DOCUMENTED | U+025B | 2577 | DOCUMENTED |
| U+006C | 2385 | DOCUMENTED | U+006B | 2092 | DOCUMENTED |
| U+0254 | 2054 | DOCUMENTED | U+006D | 1688 | DOCUMENTED |
| U+0070 | 1671 | DOCUMENTED | U+0064 | 1631 | DOCUMENTED |
| U+0251 | 1508 | DOCUMENTED | U+006E | 1455 | DOCUMENTED |
| U+006A | 1349 | DOCUMENTED | U+0062 | 1214 | DOCUMENTED |
| U+006F | 1189 | DOCUMENTED | U+0079 | 1005 | DOCUMENTED |
| U+0259 | 947 | DOCUMENTED | U+0066 | 843 | DOCUMENTED |
| U+0076 | 837 | DOCUMENTED | U+0292 | 648 | DOCUMENTED |
| U+0075 | 628 | DOCUMENTED | U+0067 | 585 | DOCUMENTED |
| U+007A | 581 | DOCUMENTED | U+0283 | 459 | DOCUMENTED |
| U+0077 | 439 | DOCUMENTED | U+0153 | 277 | DOCUMENTED |
| U+0265 | 142 | DOCUMENTED | U+00F8 | 135 | DOCUMENTED |
| U+0072 | 17 | DOCUMENTED | U+0272 | 13 | DOCUMENTED |
| U+014B | 5 | DOCUMENTED | U+0028 | 3 | UNDEFINED |
| U+0029 | 3 | UNDEFINED | U+002E | 3 | AMBIGUOUS |
| U+0020 | 2 | AMBIGUOUS | U+025A | 2 | DOCUMENTED |
| U+02C8 | 2 | DOCUMENTED | U+0063 | 1 | DOCUMENTED |
| U+0261 | 1 | DOCUMENTED |  |  |  |

Le U+0303 apparaît immédiatement après une voyelle reconnue dans 2 921 occurrences : `ɑ` 1 484, `ɔ` 901, `ɛ` 512, `œ` 22 et `a` 2. U+02C8 est traité comme marqueur d'accent primaire, conservé séparément des segments. Les parenthèses U+0028/U+0029 restent **UNDEFINED** dans cette édition. Les trois points et les espaces ne reçoivent pas une interprétation de segmentation : leur occurrence réelle est le séparateur/ellipses de `ni ... ni`, donc **AMBIGUOUS**. `g` U+0067 et `ɡ` U+0261, ainsi que `r` et les autres symboles distincts, ne sont jamais remplacés par un glyphe voisin.

Sur les chaînes réelles, 8 289 sont entièrement décodées en séquences de symboles candidates et 4 restent `PARTIAL` à cause de la ponctuation/parenthèses non interprétées. Ce résultat est conditionnel à la convention de projet; il ne confirme pas la fidélité de l'édition historique.

## 3. Contrat et code

Dans [freedict_phonetics.py](../app/semantic/lattice/freedict_phonetics.py), l'extraction P6-E conserve son champ normalisé `pronunciation` et expose désormais le texte TEI exact dans `raw_pronunciation`. Le résultat décodé porte lui aussi le lemme, la langue, le système déclaré, la source/version/date/hash/licence, les références d'entrée/forme/variante/sens. L'inventaire et le décodeur optionnel conservent aussi le système documenté, les symboles/valeurs candidates, diacritiques, indices, marqueurs d'accent, symboles non résolus et statut.

Le décodeur ne donne un résultat `DECODED_CANDIDATE` que si toute la chaîne est analysable sous la convention conditionnelle. Une séquence inconnue ou ambiguë produit `PARTIAL` ou `UNRESOLVED`; les segments connus peuvent être présentés, mais aucune transcription manquante n'est complétée. Le tilde nasal doit être contigu à une seule voyelle documentée. L'accent est conservé hors de la séquence segmentale. Les comparaisons de séquences et de segments terminaux comparent les glyphes exacts; elles sont des **comparaisons de symboles candidats**, jamais une validation de parole ni une rime. Si des variantes donnent des résultats contradictoires, le résumé reste indéterminé et les comparaisons individuelles sont conservées.

Le branchement `--p6-f` de [validate_brody_p6_c_offline.py](../tools/validate_brody_p6_c_offline.py) isole les artefacts dans `docs/evidence/p6_f_local_20261105/` et préserve le comportement par défaut P6-C. Aucun changement n'est apporté au corpus SQLite.

### Exemples observés ou contrôlés

```text
lion → `ljɔ̃` → symboles IPA candidats → TEI vérifié, entrée et variante conservées → alternative littérale non évaluée ici → notation de cette édition non validée indépendamment
liquide → `likid` → dernier symbole candidat `d` → entrée FreeDict vérifiée → comparaison avec lion : terminaison différente → comparaison symbolique, pas une conclusion de rime
entrée sans `<pron>` → aucune séquence → PHONETIC_UNRESOLVED → absence vérifiée dans le TEI → aucune prononciation reconstruite → syllabes et sons inconnus
`aˈ̃` (fixture synthétique) → voyelle, accent, tilde séparé → PARTIAL → le tilde n'est pas adjacent à la voyelle → aucune nasalisation appliquée → séquence complète irrésolue
`g` / `ɡ` (fixtures synthétiques) → deux glyphes conservés → séquences candidates distinctes → symboles sources distincts → aucune égalité de glyphes → équivalence de valeur non utilisée pour l'égalité
```

## 4. Vérifications et intégrité

- Tests ciblés P6-F : **15 PASS / 0 FAIL** (les fixtures synthétiques sont explicitement séparées du test sur le TEI réel).
- Validation consolidée finale via `python tools/validate_brody_p6_c_offline.py --p6-f` : **172 PASS / 0 FAIL**, en 17,65 s. La référence précédente de 157 PASS est dépassée de 15 tests F; elle n'est pas présentée comme une nouvelle exécution indépendante séparée.
- Revue indépendante des corrections de séparation du tilde, d'égalité exacte des glyphes, de variantes contradictoires et de baseline absente : **APPROVE**.
- Corpus source : SHA-256 confirmé égal à la valeur attendue ci-dessus.
- `lexicon.db`, épingle P5 et manifestes d'ingestion : empreintes avant/après identiques dans [critical_integrity.json](evidence/p6_f_local_20261105/combined/critical_integrity.json). Le hash DB reste `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`.
- Le fichier de résultats P6-C précédent reste intact : SHA-256 avant/après `af470e83f70983236594cd9f052f94a975777f88af0d215814f4c470f9e5bbd1`, voir [p6c_evidence_integrity.json](evidence/p6_f_local_20261105/combined/p6c_evidence_integrity.json).
- Garde du validateur : 0 tentative réseau, 0 sous-processus, 0 écriture hors artefacts, 0 lecture de session privée, 14 connexions SQLite en lecture seule — [guard.json](evidence/p6_f_local_20261105/combined/guard.json).
- Résultat JUnit consolidé : [results.xml](evidence/p6_f_local_20261105/combined/results.xml).

Les artefacts P6-F sont locaux. Aucun commit, push, merge ou modification des manifestes n'a été effectué. Les modifications P6-E et le WIP antérieur demeurent présents.

## 5. Limites et dépendances restantes

La convention IPA est documentée au niveau du projet, mais aucune déclaration propre à l'édition historique ni validation audio/source de génération n'est disponible ici. Les sorties sont donc conditionnelles, pas des prononciations établies indépendamment. Les parenthèses demeurent inexpliquées; le cas avec ellipses demeure ambigu. Une chaîne intégralement décodée n'établit ni sa réalisation phonétique ni sa segmentation syllabique.

Le décodeur ne fournit pas de syllabes, de règles de *e* caduc, de diérèse/synérèse, de liaison, de frontières métriques, de schéma de rimes ou de versification française. Le tableau de sons terminaux ne suffit pas à conclure à une rime. Aucune capacité de métrique n'est revendiquée.

**État P6-A : PARTIAL.** Le prochain besoin technique est une attestation spécifique à cette édition (ou à son processus d'export) confirmant la notation des champs `<pron>` et la sémantique des éléments parenthésés; les frontières syllabiques et règles métriques françaises nécessitent ensuite une ressource/contrat distinct démontrable.

Reproduction depuis la racine du clone :

```powershell
pytest -q -p no:cacheprovider --tb=short tests/test_p6_f_phonetic_notation.py
python tools/validate_brody_p6_c_offline.py --p6-f
```

Verdict : `P6_F_NOTATION_PARTIAL`; `PHONETIC_DECODING_PARTIAL`; `SOUND_COMPARISON_PARTIAL`; `P0–P5 PRESERVED`; `P6-A PARTIAL`; `P6-B PARTIAL`; `P6-C PARTIAL`; `P6 OVERALL PARTIAL`; `P7_NOT_STARTED`.
