# Brody P6-H — versification et intégration expressive

Date : 2026-11-06
Branche de travail : `codex/brody-p6-h-versification-20261106`
HEAD de départ : `004565de2961821e2737fd37142cf23567f322f2`

## Verdict

- `P6-H1 PARTIAL` — comptages métriques candidats calculés sous règles classiques explicites; notation FreeDict, alignement du *e* intérieur, liaisons, enchaînements et césure ne sont pas suffisamment établis.
- `P6-H2 PARTIAL` — finales phonétiques et schémas candidats comparés; qualité de rime et certification poétique restent non résolues.
- `P6-H3 CLOSED_WITH_EVIDENCE` — fermeture bornée au raccordement consultatif depuis un frame P1 et des associations token→lemme déclarées manuellement, sur des entrées FreeDict réellement extraites. Elle ne couvre pas l’alignement automatique du texte, ni l’interprétation figurative.
- `P6-A PARTIAL`; `P6-B PARTIAL`; `P6 OVERALL PARTIAL`.
- `P0–P5 PRESERVED`; `P7_NOT_STARTED`.

## État initial et préservation

Le worktree avait HEAD `004565de2961821e2737fd37142cf23567f322f2` sur la branche de stabilisation P6-S. La branche H dédiée a été créée à partir de ce HEAD. Le checkpoint initial est conservé dans `docs/evidence/p6_h_20261106/prebuild_checkpoint.json`.

Les trois manifestes WIP sont restés présents et inchangés pendant la validation. Empreintes SHA-256 observées avant et après :

| Ressource protégée | SHA-256 observé après validation | Résultat |
|---|---|---|
| `data/linguistic_corpus/lexicon.db` | `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` | inchangé depuis le checkpoint initial |
| `data/linguistic_corpus/DOWNLOAD_MANIFEST.json` | `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd` | inchangé |
| `data/linguistic_corpus/MANIFEST.json` | `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1` | inchangé |
| `data/linguistic_corpus/PRE_REASONING_CORPUS_PIN_V1.json` | `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76` | inchangé |

Le chemin `docs/evidence/p6_f_local_20261105/combined/temp` est resté inaccessible. Aucune permission n’a été contournée. Le validateur H écrit dans `docs/evidence/p6_h_20261106/consolidated/`; les preuves P6-S, P6-G et P6-F antérieures n’ont pas été écrasées.

## Architecture et changements

Le nouveau module `app/semantic/lattice/french_versification.py` réutilise P6-E/F/G et requiert une association explicite entre les tokens P1 et les lemmes/prononciations FreeDict. Il recalcule les objets P6-G à partir de leur provenance avant de les accepter.

H1 produit des comptes métriques candidats sous la convention classique déclarée. Il conserve les branches de diérèse/synérèse, les alternatives de traitement à la frontière de *h*, et marque le résultat non résolu si une variante ne peut pas être comptée. Il n’aligne pas par conjecture les *e* orthographiques intérieurs; liaison, enchaînement, accentuation et césure restent non résolus. Une ligne de douze syllabes n’est pas certifiée comme alexandrin.

H2 compare les séquences phonétiques terminales de P6-G, conserve chaque variante et signale les finales non résolues. Les égalités de suffixe ne produisent qu’une rime candidate. La qualité est toujours `RHYME_QUALITY_UNRESOLVED`; seul le nombre de symboles du suffixe candidat partagé est donné. Les schémas de strophes sont candidats et deviennent non résolus si une branche de finale l’est aussi.

H3 ajoute les résultats facultativement à la projection de vers P6 existante. Avant projection, le consommateur reconstruit les sorties H1/H2 à partir des bindings et du frame P1 puis exige l’égalité exacte du paquet. Les projections par défaut restent inchangées et aucun procédé figuratif n’est inféré de la prosodie.

Fichiers de code/test/validation modifiés :

- `app/semantic/lattice/french_versification.py` — nouveau.
- `app/semantic/lattice/verse_evidence.py` — ajout de l’adaptateur H3 et validation par recalcul.
- `app/semantic/lattice/expressive_structures.py` — argument facultatif H3; chemin par défaut préservé.
- `tests/test_p6_h_versification.py` — tests H1/H2/H3, données réelles et fixtures synthétiques explicitement distinguées.
- `tools/validate_brody_p6_c_offline.py` — cible `--p6-h` isolée vers le répertoire de preuves H.

## Exemples vérifiés

- `Adonis` → binding manuel sur le token P1 → prononciation FreeDict `adoni` → compte P6-G candidat `[3]` → `METRIC_CANDIDATE`, conditionnel à la notation et au binding déclarés.
- `Adonis` / `ami` → prononciations FreeDict réelles `adoni` / `ami` → finale candidate `[i]` commune → `RHYME_CANDIDATE`, qualité non résolue et aucun certificat de rime poétique.
- `Adonis` avec variante synthétique `adoni#` → compte `[3]` conservé pour la variante décodable, branche inconnue rapportée → ligne `METRIC_UNRESOLVED`.
- `Adonis` / `ami` avec une variante synthétique `ami#` → finale valable conservée en candidate, variante inconnue visible → paire et schéma `RHYME_UNRESOLVED`.
- Paquet H3 dont les deux copies du compte sont falsifiées à `[999]`, ou dont le drapeau de certification est forcé à `true` → rejet `P6_INVALID_PHONETIC_EVIDENCE` après recalcul.

Les chaînes portant `fixture:*` sont des fixtures de test et non des affirmations lexicales françaises.

## Vérification

1. Tests H ciblés : **19 PASS / 0 FAIL**.
2. Compatibilité ciblée P6-E/F/G/H, structures expressives et contrats P5 : **162 PASS / 0 FAIL**. Ce total recouvre les tests H et n’est pas additionné aux autres résultats.
3. Validation consolidée unique `python tools/validate_brody_p6_c_offline.py --p6-h` : **214 PASS / 0 FAIL**, code retour 0. Référence avant H : **195 PASS / 0 FAIL**.
4. Revue indépendante post-correctif : **APPROVE**; aucune autre défaillance relevée dans le périmètre ciblé.
5. Empreintes DB/manifeste : identiques au checkpoint initial, voir tableau ci-dessus.

La sortie JUnit brute reste dans le répertoire local consolidé, non destinée à la publication. Une synthèse expurgée figure dans `docs/evidence/p6_h_20261106/consolidated/summary.json`; le SHA-256 du XML brut est `7a7829735cbe422818437c09c1d7e350ac37035c70daa47bda98faf0bc634fab`.

## Limites et dépendances

- La notation phonétique FreeDict demeure historiquement non validée comme IPA; les résultats sonores restent conditionnels.
- Les prononciations sont reliées aux tokens par bindings explicites, sans alignement automatique du texte vers les lemmes.
- La métrique contemporaine, l’alignement lexical du *e* caduc intérieur, les liaisons, l’enchaînement, l’accentuation et les césures ne sont pas établis.
- La qualité suffisante/riche/pauvre, les règles complètes de rimes féminines/masculines et la certification d’un schéma poétique ne sont pas implémentées.
- Le pipeline H ne sélectionne ni ne prouve une interprétation figurative; P6-B demeure partiel.

## Publication et reprise

La branche H dédiée est la seule branche visée par la publication. La réponse de mission consigne le SHA distant vérifié après le contrôle final des blobs stagés. Aucun merge, changement de `main`, modification de corpus, reset, nettoyage ou action P7 n’a été effectué.

Reproduction :

```powershell
python -m pytest -q -p no:cacheprovider --tb=short tests/test_p6_h_versification.py
python -m pytest -q -p no:cacheprovider --tb=short tests/test_p6_e_freedict_phonetics.py tests/test_p6_f_phonetic_notation.py tests/test_p6_g_phonetic_prosody.py tests/test_p6_h_versification.py tests/test_language_expressive_structures.py tests/test_language_meaning_modifiers.py tests/test_p5_required_capabilities.py tests/test_p5_four_blockers_diff.py
python tools/validate_brody_p6_c_offline.py --p6-h
```

Le premier résultat de lancement de la validation consolidée depuis le sandbox a été refusé par Windows avant démarrage de Python; la même commande exécutée avec l’autorisation d’escalade a terminé avec 214 PASS / 0 FAIL.
