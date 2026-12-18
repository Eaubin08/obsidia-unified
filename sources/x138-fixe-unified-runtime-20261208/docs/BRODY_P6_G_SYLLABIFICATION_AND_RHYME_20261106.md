# Brody — P6-G : syllabification phonétique et finales sonores

2026-11-06 — LANGUAGE / PHONETICS / PROSODY — APPLY — risque MEDIUM — NON_FREEZE.

**P6-G1 PARTIAL — P6-G2 PARTIAL — P6 OVERALL PARTIAL.**

P0–P5 PRESERVED ; P6-A PARTIAL ; P6-B PARTIAL ; P6-C PARTIAL ; P6-E SOURCE VERIFIED ; P6-F PHONETIC DECODING PARTIAL ; P7_NOT_STARTED.

## 1. État initial et préservation

- Branche : `codex/brody-p6-evidence-20261105`.
- HEAD de départ : `17b85f8c1a386542f2b0f9e79d4b6c027c23819a`.
- Résultat P6-F de référence : 172 PASS / 0 FAIL.
- La base SQLite et les trois manifestes WIP ont été empreintés avant le build dans [prebuild_checkpoint.json](evidence/p6_g_local_20261106/prebuild_checkpoint.json). Le checkpoint distingue leurs empreintes des fichiers E/F.
- Le scan des preuves E/F a fingerprinté les fichiers accessibles, mais le système a refusé l’accès à `docs/evidence/p6_f_local_20261105/combined/temp`. Cette restriction est consignée; aucun contournement ou remplacement des preuves F n’a été effectué.
- Le rapport P6-F, son inventaire, ses résultats consolidés et son checkpoint ont les mêmes SHA-256 avant/après la validation G, comme consigné dans [p6f_evidence_integrity.json](evidence/p6_g_local_20261106/combined/p6f_evidence_integrity.json).

## 2. Sources et composants réutilisés

Le module [phonetic_prosody.py](../app/semantic/lattice/phonetic_prosody.py) consomme exclusivement les sorties de [freedict_phonetics.py](../app/semantic/lattice/freedict_phonetics.py) et vérifie leur cohérence en recalculant le décodage P6-F depuis la chaîne brute et la provenance épinglée. Il refuse une identité, une version, une notation ou un payload incohérent. Le fichier TEI et les correspondances lexicales ne sont pas reconstruits.

La structuration attaque/noyau/coda s’appuie sur le traitement de la syllabe et de l’enchaînement dans Fagyal, Kibbee et Jenkins, *French: A Linguistic Introduction*, §§2.4.1.1–2.4.1.2. Cette référence décrit l’enchaînement d’une consonne intervocalique vers l’attaque suivante et expose, pour les groupes consonantiques, le principe d’attaque maximale et la sonorité; les entrées cluster restent candidates faute d’un inventaire d’attaques légales démontré ici. [Présentation Cambridge du livre](https://assets.cambridge.org/052182/1444/frontmatter/0521821444_frontmatter.htm) · [texte du chapitre consulté](https://ndl.ethernet.edu.et/bitstream/123456789/8091/1/152.pdf.pdf).

Les conventions poétiques ne sont pas déduites de cette syllabification. L’Université de Genève distingue notamment le *e* caduc, l’hiatus, synérèse et diérèse dans son exposé de versification; Plénat traite la structure phonologique de la rime française comme un objet distinct de la rime de versification. [Université de Genève — décompte, hiatus et *e* caduc](https://www.unige.ch/lettres/framo/enseignements/methodes/versification/vrintegr.html) · [Plénat, « Remarques sur la structure de la rime en français standard »](https://www.persee.fr/doc/linx_0246-8743_1991_hos_3_1_1178).

`verse_evidence.py` et `expressive_structures.py` restent inchangés par G : ils acceptent déjà des annotations syllabiques fournies et gardent les contraintes de rime/métrique inconnues quand les preuves nécessaires manquent. G n’injecte pas ses candidats dans ces contrats comme des annotations certifiées. L’API G est optionnelle et reçoit un décodage F ou des liaisons explicites vers des fins de ligne; aucune analyse par orthographe seule n’est ajoutée.

## 3. P6-G1 — structures syllabiques candidates

### IMPLEMENTED

- Classe les symboles du registre P6-F comme voyelles, glides candidats (`j`, `ɥ`, `w`) ou consonnes documentées. Tout symbole absent du registre demeure non résolu.
- Propage le texte brut, le statut de notation, les symboles décodés, les accents, les identifiants source/entrée/variante et le statut de confiance conditionnel.
- Expose séparément `vowel_segment_count`, `nucleus_grouping_count_range`, `syllable_count_model_candidates`, `phonetic_syllable_count_candidates` et `metric_syllable_count`.
- Les voyelles adjacentes ouvrent des alternatives de noyau partagé ou de noyaux séparés; elles ne sont pas automatiquement traitées comme une diphtongue ou un hiatus.
- Une seule consonne entre deux voyelles produit une coupure candidate vers l’attaque suivante selon la source citée. Un cluster consonantique expose toutes les positions de coupure possibles, sans sélectionner la séparation. Les clusters initiaux/finals et les glides en attaque, en coda ou entre voyelles laissent leurs alternatives explicites.
- Une syllabification n’est dite `SYLLABIFICATION_SUPPORTED` que lorsque les noyaux et toutes les frontières du cas couvert sont univoques sous le modèle implémenté. Même alors, elle reste conditionnelle à la notation P6-F et ne donne jamais de compte métrique.

### Exemples testés

```text
`bata` (fixture synthétique) → b-a-t-a → noyaux candidats [a, a] → /t/ affecté à l’attaque suivante → `SYLLABIFICATION_SUPPORTED` conditionnel → 2 candidats phonétiques, 0 compte métrique → provenance fixture, pas une prononciation attestée
`aksta` (fixture synthétique) → a-k-s-t-a → 2 noyaux candidats → coupures cluster après 0, 1, 2 ou 3 consonnes → `SYLLABIFICATION_ALTERNATIVES` → aucun compte syllabique retenu → légalité phonotactique du cluster non résolue
`ai` (fixture synthétique) → deux segments vocaliques adjacents → noyaux groupés 1–2 possibles → `SYLLABIFICATION_ALTERNATIVES` → compte métrique nul → diérèse/synérèse non sélectionnées
`aj` (fixture synthétique) → voyelle + glide final → coda ou affiliation nucléaire candidate → noyau final non sélectionné → syllabification non résolue → aucune conversion en rime
`lion` (FreeDict réel) → décodage F `ljɔ̃` → un segment vocalique candidat, groupe initial `lj` → alternatives de légalité/affiliation du groupe → noyau segmental candidat, syllabification complète non certifiée → source, entrée et variante conservées
```

### PARTIAL / UNRESOLVED / NOT_TESTED

Les clusters ne sont pas filtrés par un lexique exhaustif des attaques permises et par une échelle de sonorité complète. Les glides et voyelles adjacentes peuvent modifier les noyaux possibles. Les *e* caducs, liaisons, enchaînements aux frontières de mots, élisions, diérèses/synérèses métriques, variantes dialectales et frontières de vers ne sont pas résolus. Le nombre de noyaux candidats ne se transforme pas en nombre de syllabes métriques.

## 4. P6-G2 — finales sonores et schémas candidats

### IMPLEMENTED

Pour un décodage complet, le module expose le dernier segment, le dernier segment vocalique, le noyau final uniquement quand son étendue est unique, et la séquence exacte depuis la dernière voyelle jusqu’à la fin. Un glide final ou une suite de voyelles adjacentes empêche de sélectionner un noyau final unique lorsque son affiliation reste ouverte.

Les comparaisons sont fondées sur l’identité exacte des symboles et modificateurs : `TERMINAL_SEGMENT_MATCH`, `FINAL_NUCLEUS_MATCH`, `FINAL_SEQUENCE_MATCH`, `NO_MATCH` ou `UNRESOLVED`. Les ensembles de variantes gardent toutes les paires; si leurs résultats divergent, le résumé devient `UNRESOLVED` ou `AMBIGUOUS_VARIANTS`.

Pour des fins de ligne explicitement fournies, le partitionneur peut retourner des **motifs de séquences terminales** tels que AA, ABAB, AABB ou ABBA. Il vérifie les alternatives jusqu’à 256 combinaisons, puis retourne `UNRESOLVED` sans troncature silencieuse. Les liaisons de `line_ref` sont déclaratives et ne sont pas vérifiées contre un texte, ses spans ou son hash. Le statut demeure toujours `RHYME_UNRESOLVED`; `rhyme_scheme_established=false`.

### Exemples testés

```text
`pa` / `ta` (fixtures synthétiques) → finales [a] / [a] → TERMINAL_SEGMENT_MATCH + FINAL_NUCLEUS_MATCH + FINAL_SEQUENCE_MATCH → séquences candidates identiques → `RHYME_UNRESOLVED` → rime poétique non certifiée
`chat` / `chats` (orthographes proches, fixture synthétique) → [ʃa] / [ʃi] → NO_MATCH sur la séquence finale → orthographe ignorée → aucune rime conclue → données synthétiques, pas des prononciations lexicales
`beau` / `mot-fixture` (orthographes différentes, fixture synthétique) → finales candidates identiques [o] → FINAL_SEQUENCE_MATCH → partition sonore candidate → rime poétique non certifiée → source fixture
4 lignes [a, i, a, i] → partition terminale ABAB → `TERMINAL_SEQUENCE_SCHEME_CANDIDATE` → fins/liaisons déclarées, spans non vérifiés → `RHYME_UNRESOLVED` → pas de schéma poétique établi
`lion` / `liquide` (FreeDict réel) → suffixes depuis la dernière voyelle différents → `NO_MATCH` de séquence candidate → SHA et références source conservés → `RHYME_UNRESOLVED` → convention IPA historique toujours conditionnelle
```

### PARTIAL / UNRESOLVED / NOT_TESTED

Le suffixe à partir de la dernière voyelle n’est pas automatiquement la rime phonologique, et encore moins la rime poétique. Les règles françaises de qualité/genre de rime, l’accent prosodique de phrase, le *e* caduc et les conventions classiques ou contemporaines ne sont pas appliqués. Les fins de vers ne sont pas extraites automatiquement du texte et aucun alignement vers/lemme n’est ajouté.

### États de couverture

| Capacité | IMPLEMENTED | TESTED_PASS | PARTIAL | UNRESOLVED | NOT_TESTED |
|---|---|---|---|---|---|
| G1 | Classification segmentale, candidats de noyaux et alternatives de frontières | 23 tests P6-G passent, dont cas P6-F réel | Clusters et affiliation glide gardent des alternatives; notation F conditionnelle | Segmentation sans noyau vocalique, décodage partiel, contextes de hiatus/glide ouverts | Métrique, liaison/enchaînement connecté, *e* caduc et conventions classiques/contemporaines |
| G2 | Final segment/vowel-tail comparisons et partitions terminales de lignes | Cas identiques/différents, variantes, motifs et données réelles testés | Comparaison candidate seulement; liaison des lignes déclarative | Noyau final ambigu, décodage absent/partiel ou variantes incompatibles | Rime poétique française, qualité/genre de rime, prosodie de phrase et certification de schéma |

## 5. Tests et vérification

- Tests ciblés P6-G1/G2 : **23 PASS / 0 FAIL**. Les fixtures synthétiques sont identifiées dans les noms/commentaires et les assertions; deux contrôles utilisent les entrées réelles épinglées `lion` et `liquide`.
- Validation consolidée isolée : `python tools/validate_brody_p6_c_offline.py --p6-g` — **195 PASS / 0 FAIL**, 28,174 s. Elle réexécute les tests P6-E/F, P6-G, P5 requis et les tests expressifs sélectionnés; la référence P6-F antérieure de 172 est donc préservée comme preuve historique, non revendiquée comme résultat de cette exécution.
- Revue indépendante du risque de fausse syllabification/rime : **APPROVE** après correction des rôles de glides, validation des payloads P6-F, séparation des comptes candidats et bornage des variantes.
- Corpus DB, pin et manifestes : empreintes avant/après identiques dans [critical_integrity.json](evidence/p6_g_local_20261106/combined/critical_integrity.json).
- Résultats P6-F antérieurs : trois empreintes avant/après identiques dans [p6f_evidence_integrity.json](evidence/p6_g_local_20261106/combined/p6f_evidence_integrity.json).
- Garde d’exécution : 0 tentative réseau, 0 sous-processus, 0 écriture hors artefacts, 0 accès session privée, 14 connexions SQLite en lecture seule — [guard.json](evidence/p6_g_local_20261106/combined/guard.json).
- Rapport JUnit consolidé : [results.xml](evidence/p6_g_local_20261106/combined/results.xml).
- Aucun service démarré, aucune donnée corpus téléchargée, aucune mémoire écrite, aucun commit/push/merge.

## 6. Verdict

| Capacité | État | Justification |
|---|---|---|
| P6-G1 — noyaux et structures syllabiques | `PARTIAL` | Détection documentée des voyelles/glides, segmentation candidate de cas simples et alternatives explicites; plusieurs clusters/glides/noyaux restent ouverts et aucune métrique française n’est démontrée. |
| P6-G2 — finales sonores et schémas candidats | `PARTIAL` | Comparaisons phonétiques exactes et partitions de séquences terminales testées; aucune rime poétique française certifiée, les liaisons textuelles sont déclaratives. |
| P0–P5 | `PRESERVED` | Tests P5 consolidés passés et empreintes du corpus/manifeste inchangées. |
| P6 global | `PARTIAL` | P6-G fournit des candidats consultatifs, sans fermeture de métrique ou de rime française. |
| P7 | `NOT_STARTED` | Aucun travail P7 ouvert. |

Reproduction :

```powershell
pytest -q -p no:cacheprovider --tb=short tests/test_p6_g_phonetic_prosody.py
python tools/validate_brody_p6_c_offline.py --p6-g
```
