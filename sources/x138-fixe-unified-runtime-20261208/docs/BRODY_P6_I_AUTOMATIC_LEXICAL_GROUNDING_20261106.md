# Brody P6-I — ancrage lexical automatique et intégration phonétique

Date : 2026-11-06
Branche : `codex/brody-p6-i-lexical-grounding-20261106`
HEAD de base : `52cc519cc99c88cec5bae85508216af48a4f0cf5`

## Verdict

- `P6-I GROUNDING: CLOSED_WITH_EVIDENCE`, borné aux candidats exacts par casse Unicode, aux candidats morphologiques P1 et aux formes françaises de l’édition FreeDict épinglée.
- `P6-I END_TO_END: CLOSED_WITH_EVIDENCE`, borné à l’extraction source vérifiée et aux sorties candidates/consultatives P6-E/F/G/H/H3.
- `P6-E/F/G/H REGRESSION: NONE OBSERVED` dans la validation ciblée et consolidée.
- `P0–P5 PRESERVED`.
- `P6 OVERALL PARTIAL`; les limites P6-A/B/C/H antérieures restent applicables.
- `P7_NOT_STARTED`.

Cette fermeture ne signifie pas que tous les mots français sont reconnus. Elle ne produit ni désambiguïsation sémantique ni lemme vérifié lorsque P1 ne fournit pas une attestation lexicale dédiée.

## État initial et protection

La reprise a été faite sur `52cc519cc99c88cec5bae85508216af48a4f0cf5`, commit P6-H publié. La branche I a été créée sans reset, clean ni stash. Le checkpoint initial est `docs/evidence/p6_i_20261106/prebuild_checkpoint.json`.

Le WIP concurrent des trois manifestes est resté dans le worktree et hors index. Les empreintes avant/après sont identiques :

| Fichier protégé | SHA-256 |
|---|---|
| `data/linguistic_corpus/lexicon.db` | `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` |
| `data/linguistic_corpus/DOWNLOAD_MANIFEST.json` | `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd` |
| `data/linguistic_corpus/MANIFEST.json` | `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1` |
| `data/linguistic_corpus/PRE_REASONING_CORPUS_PIN_V1.json` | `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76` |

Le rapport, le checkpoint, la synthèse et le résultat P6-H sont également restés inchangés pendant la validation P6-I. Le résultat détaillé est dans `docs/evidence/p6_i_20261106/consolidated/p6h_evidence_integrity.json`. Le TEI brut et les manifestes n’ont pas été ajoutés à la publication.

## Forensic P1

Les tokens réellement émis par `parse_utterance` contiennent `id`, `raw`, `normalized`, `span`, `nature_candidates`, `nature_analyses`, `selected_nature`, `lexical_status`, `semantic_status` et `morphological_alternatives`.

Les lignes de `nature_analyses` observées portent `verified_fact=False`. `morphological_alternatives` est parfois vide alors que `nature_analyses` contient plusieurs analyses. P6-I conserve les deux formes de preuve candidate, avec leurs sources et traits, sans déduire un lemme certifié. Aucun contrat P1 d’attestation vérifiée d’un lemme n’existe dans le périmètre observé; `VERIFIED_LEMMA_MATCH` n’est donc pas émis.

`raw` et `normalized` restent distincts. `EXACT_SURFACE_MATCH` exige l’égalité complète de la graphie brute après `casefold()`. Un rapprochement uniquement par la forme normalisée est classé `NORMALIZED_FORM_CANDIDATE`; il ne devient pas une correspondance exacte. Les analyses P1 produisent `MORPHOLOGICAL_ALTERNATIVE` uniquement comme candidat.

## Contrat et ressources

`app/semantic/lattice/lexical_grounding.py` expose `ground_p1_tokens(frame, extraction)` et `analyze_text_with_lexical_grounding(text, extraction, ...)`.

Chaque token conserve son ID et son span P1, sa forme brute et normalisée, ses candidats de lemmes, les méthodes de rapprochement, les preuves morphologiques, les entrées/forms/sens FreeDict, les variantes de prononciation, les références source et ses incertitudes. Les entrées homographes et les variantes restent séparées.

L’extraction FreeDict réelle est la source `freedict_fra_eng`, version TEI `0.4.1`, licence GPL v2+, SHA-256 `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`. La source fournit **8 505 formes**, **8 293 enregistrements de prononciation** et **212 formes sans prononciation utilisable**. L’extension ajoute `lexical_forms` et `lookup_freedict_lexical_forms`; la liste historique `records` et le lookup de prononciations gardent leur contrat. Une prononciation associée à plusieurs graphies TEI n’est pas attribuée à l’une d’elles.

Exemples observés dans les données réelles :

- `Adonis` → deux formes FreeDict distinctes `Adonis` / `adonis` après comparaison insensible à la casse → `AMBIGUOUS_BINDING`; les variantes restent visibles et aucune entrée n’est choisie.
- `aime` → candidat morphologique P1 `aimer` → `MORPHOLOGICAL_ALTERNATIVE`, jamais `VERIFIED_LEMMA_MATCH`.
- `qxqzxv` → aucune forme exacte ou morphologique trouvée → `UNRESOLVED_BINDING`.
- `bungalow` → forme TEI réelle sans prononciation utilisable → candidat lexical conservé, P6-H marqué incomplet pour ce token.

## Chaîne de bout en bout

Le parcours réel est :

```text
texte → parse_utterance/P1 → candidats lexicaux P6-I
      → FreeDict P6-E → décodage P6-F → structures P6-G
      → candidats métriques/rimes P6-H → projection P6-H3
```

Les candidats P6-I servent à créer des bindings portant `AUTOMATIC_P6_I_CANDIDATE`; les bindings manuels conservent `MANUALLY_DECLARED_TOKEN_TO_LEMMA`. Aucun des deux ne reçoit d’autorité souveraine. H revalide les sorties P6-G, les références source et la cohérence de la méthode de rapprochement avec le token P1. Le H3 existant recalcule son paquet avant projection.

Quand un token possède une branche lexicale sans prononciation ou une association prononciation/lemme non justifiée, P6-G conserve les candidats phonétiques disponibles mais P6-I retire toutes les branches de ce token du calcul H. H reçoit donc une couverture incomplète et retourne `METRIC_UNRESOLVED`; l’incertitude n’est pas cachée par une autre branche prononcée.

## Tests et preuves

- Tests P6-I ciblés : **14 PASS / 0 FAIL**.
- Compatibilité ciblée P6-E/F/G/H/I et P5 : **176 PASS / 0 FAIL** (suite chevauchante).
- Validation consolidée unique `python tools/validate_brody_p6_c_offline.py --p6-i` : **228 PASS / 0 FAIL**, code retour 0; référence P6-H : **214 PASS / 0 FAIL**.
- Revue indépendante du correctif : **APPROVE**.
- Garde de validation : 0 tentative réseau, 0 subprocess, 0 écriture hors dossier de preuves, 0 accès de session privée; 14 connexions SQLite en lecture seule.
- `critical_integrity.json`, `p6f_evidence_integrity.json` et `p6h_evidence_integrity.json` indiquent les empreintes avant/après identiques.
- Le SHA-256 du JUnit local brut est `ab50264f7da04f775d3ea4a878cbf47f161ebad34f03764125e7f86fe05e22a8`. Il est exclu de la publication; la synthèse expurgée est `docs/evidence/p6_i_20261106/consolidated/summary.json`.

## Limites restantes

- Les analyses morphologiques P1 n’attestent pas un lemme vérifié. Les correspondances de surface et morphologiques restent des candidats.
- Une égalité après `casefold()` peut produire des collisions d’entrées; elles restent `AMBIGUOUS_BINDING`.
- `UNRESOLVED_BINDING` signifie « aucune entrée correspondante dans l’extraction P6-E vérifiée »; ce statut ne prouve pas l’absence du mot dans toutes les ressources linguistiques d’Obsidia.
- La notation FreeDict historique reste non vérifiée comme IPA. Phonétique, syllabes, métrique et rimes restent conditionnelles selon P6-F/G/H.
- L’extraction réelle est conservée localement et n’est pas dans la branche publiée. Les tests d’intégration utilisant le TEI nécessitent donc le fichier local vérifié indiqué dans le manifeste; le code de production reçoit l’objet d’extraction en paramètre et ne télécharge rien.
- P6-B/C et les capacités phonétiques/métriques non démontrées restent PARTIAL; aucune interprétation figurative n’est créée par le raccord.

## Fichiers modifiés

- `app/semantic/lattice/lexical_grounding.py` — nouvel adaptateur et pipeline consultatif.
- `app/semantic/lattice/freedict_phonetics.py` — index additif de formes TEI, y compris sans prononciation.
- `app/semantic/lattice/french_versification.py` — bindings automatiques candidats distincts des bindings manuels et vérification de cohérence P1.
- `tools/validate_brody_p6_c_offline.py` — sélecteur `--p6-i`, preuves sous `docs/evidence/p6_i_20261106/` et contrôle d’intégrité P6-H.
- `tests/test_p6_i_lexical_grounding.py` — tests réels FreeDict, fixtures clairement identifiées, ambiguïtés, absence phonétique et falsifications.
- Ce rapport et les preuves publiques expurgées.

## Reproduction

```powershell
python -m pytest -q -p no:cacheprovider --tb=short tests/test_p6_i_lexical_grounding.py
python -m pytest -q -p no:cacheprovider --tb=short tests/test_p6_e_freedict_phonetics.py tests/test_p6_f_phonetic_notation.py tests/test_p6_g_phonetic_prosody.py tests/test_p6_h_versification.py tests/test_p6_i_lexical_grounding.py tests/test_language_expressive_structures.py tests/test_language_meaning_modifiers.py tests/test_p5_required_capabilities.py tests/test_p5_four_blockers_diff.py
python tools/validate_brody_p6_c_offline.py --p6-i
```

La validation nécessite le TEI FreeDict épinglé, déjà vérifié localement à l’empreinte ci-dessus. Elle écrit ses artefacts uniquement dans `docs/evidence/p6_i_20261106/consolidated/` et contrôle l’intégrité des preuves H.
