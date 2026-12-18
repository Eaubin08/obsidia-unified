# BRODY — Carte de reprise P1 elliptique → P3 — 2026-11-04

**CHECKPOINT / REPORT / STOP — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE.**

**P3_CLOSURE_PENDING : aucune fermeture P3 déclarée par ce checkpoint.**

## 1. Objectif et vision

Construire la compréhension structurelle du langage humain : P1 organise mots, groupes et fonctions ; P2 organise phrases et dialogue ; P3 distingue émetteur, expéditeur, récepteur, destinataire, locuteur, narrateur, personnes mentionnées/citées et perspectives. Une interprétation sourcée n’est ni une identité vérifiée ni une autorisation d’action.

Le mandat courant autorise le complément P1 des fragments elliptiques et contrastes (« à Nadia, pas à Paul »), puis leur consommation par P3 avec P2, sans inventer prédicat, préposition ou sujet absent. Ne pas reconstruire cognition, grammaire ou pipeline conversationnel. P4–P7 non autorisés. Studio, kernel et mémoire canonique restent hors écriture.

## 2. État sauvegardé

- Horodatage UTC du checkpoint : `2026-11-04T21:21:55.072935+00:00`.
- Producteur : `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`.
- Branche observée : `feat/jarvis-advanced-obsidia-integration-v0`.
- HEAD observé : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa` ; le code effectif comprend le WIP, pas HEAD seul.
- Aucun reset/revert/checkout/merge/nettoyage/commit/push.
- Les commandes de tests déjà lancées se sont terminées ; leurs sessions ont été seulement consultées. Aucun test relancé pour ce checkpoint. Aucun processus de test de ce run encore en attente après collecte.
- Statut Git complet et worktrees : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\CHECKPOINT_STATE.json`.
- Aucun correctif supplémentaire prêt non appliqué : **PREPARED_NOT_APPLIED = NONE**. Les fichiers `*_prepared.py` présents correspondent aux sources déjà appliquées ; ne pas les recopier aveuglément.

## 3. Fichiers APPLIED et sauvegardes

| Fichier | État | SHA-256 |
|---|---|---|
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\french_grammar.py` | APPLIED | `a4638154e4fc55d28079854601bc8b08bcafcea20440e0ab90d51de93d6c1d32` |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\app\semantic\lattice\communication.py` | APPLIED | `3c35aac56b0701c5a46ec50b572208b57e19051d0f59432828b22173c07faa08` |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\apps\obsidia_api\brody_user_expression_calibration.py` | APPLIED | `0f45232e433d2ed96d033d24765affab652b80619439a7055e63935b6b0a055e` |
| `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\tests\test_p1_ellipsis_p3_correction.py` | APPLIED | `9e4921325b1297c96d887db0e22704324de98555ef183cd40f4c2067d711449d` |

Sauvegarde ciblée des quatre fichiers appliqués : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\checkpoint_applied`. Originaux avant lot : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\before`. Empreintes détaillées : `CHECKPOINT_STATE.json`. Les autres WIP n’ont pas été nettoyés ni restaurés.

Ce checkpoint est le seul nouveau document producteur de cette étape STOP : `docs/BRODY_P1_P3_CHECKPOINT_REPRISE_20261104.md`. L’addendum final du rapport P3 n’a pas encore été écrit.

## 4. Modifications déjà appliquées

### P1 — french_grammar.py

- `_structural_language_projection()` : projection de segments nominaux/prépositionnels correctement bornés, réutilisant `_oblique_members()` et `_np_from()` avec consommation complète.
- Champs `nominal_fragments` et `constituent_contrasts` : groupes proposés/rejetés, négation de constituant, séparateurs, spans, liens vers un hôte natif unique ou `None` pour ellipse.
- `_oblique_members()`, `_np_from()` et les unités canoniques ne sont pas réécrits. Aucun prédicat ajouté à un fragment nominal/prépositionnel.
- Lecture partitive `de + NP` conservée en alternative NP/PP non sélectionnée ; pas de préposition implicite insérée. `missing`/fermeture canoniques conservés.

### P2 — interface pure, sans reconstruction

- `_organize_session_dialogue()` reste le wrapper de signature existante.
- `_organize_p2_structure()` expose le corps P2 existant sans le routage final vers P3, pour réutilisation depuis les appels directs `organize_communication(rows,{})` des acceptations.
- Le corps AST du noyau déplacé a été confirmé identique par la revue indépendante. Attention : un premier audit comparait au wrapper et produisait un faux écart ; l’artefact FIRST reste conservé.

### P3 — communication.py

- `organize_communication()` réutilise les structures P2 ou appelle leur cœur pur, sans inventer des relations de dialogue.
- `_communication_intent_unit()`, `_is_reflexive_address()`, `_declared_speaker()`, `_record_native_role_correction()` ajoutés.
- Admission : contraste grammatical P1, groupes exacts, chemin P2 admissible à chaque étape, acteur déclaré et contexte concordants, cible antérieure unique dans son slot candidat.
- `target_scope_ref=act:u1` et `original_claim` conservés ; rejeté/proposé pointent leurs groupes/tokens/spans/tours/empreintes. État et versions préfixes immuables, contradictions de corrections conservées.
- Correspondance par signature complète des tokens, pas seulement nom tête. Pas de choix de la dernière cible ou correction.
- `role_status=GRAMMATICAL_CANDIDATES`, `role_resolution=false`, `possible_roles=[ADDRESSEE,UNRESOLVED_OBLIQUE]`, `referent_ids=[]`. Le rattachement de source ne certifie ni destinataire réel ni identité.
- Métadonnées conflictuelles d’émetteur, perspectives différentes, chemin traversant un contexte étranger, thème `de X`, acteur autre ou citation : refus/incertitude conservés.

## 5. Preuves réellement disponibles

| Suite existante | État | PASS | FAIL | ERROR | XML/log |
|---|---|---:|---:|---:|---|
| new_differential | TESTED_PASS | 31 | 0 | 0 | `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\target_final.xml` |
| natural_acceptance | TESTED_PASS | 2 | 0 | 0 | `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\acceptance_final.xml` |
| historical_local | TESTED_PASS | 296 | 0 | 0 | `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\structural_final.xml` |
| grammar | TESTED_FAIL | 250 | 20 | 0 | `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\grammar_scope.xml` |
| sens_b6_b7 | TESTED_FAIL | 203 | 5 | 0 | `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\sens.xml` |
| extended | TESTED_FAIL | 502 | 51 | 0 | `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\batch_0.xml, C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\batch_1.xml, C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\batch_2.xml, C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\batch_3.xml, C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\batch_4.xml, C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\batch_5.xml, C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\batch_6.xml, C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\batch_7.xml` |
| prepared_differential | TESTED_PASS | 31 | 0 | 0 | `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\prepared.xml` |
| prepared_acceptance | TESTED_PASS | 2 | 0 | 0 | `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\acceptance_prepared.xml` |
| prepared_p2_p3_compatibility | TESTED_PASS | 112 | 0 | 0 | `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\prepared_compat.xml` |

Les suites se recouvrent : ne pas additionner ces nombres en total unique. Les exit codes 1 des suites avec FAIL ne sont pas une interruption. Les comparaisons mécaniques par identifiants/verdicts déjà disponibles sont enregistrées dans `CHECKPOINT_STATE.json`; aucune investigation causale nouvelle n’a été lancée.

- historical_local : 0 verdict(s) changé(s), 0 cas manquant(s), 0 nouveau(x) cas ; voir JSON pour les identifiants, sans requalifier les FAIL.
- grammar : 0 verdict(s) changé(s), 0 cas manquant(s), 0 nouveau(x) cas ; voir JSON pour les identifiants, sans requalifier les FAIL.
- sens_b6_b7 : 0 verdict(s) changé(s), 0 cas manquant(s), 0 nouveau(x) cas ; voir JSON pour les identifiants, sans requalifier les FAIL.
- extended : 0 verdict(s) changé(s), 0 cas manquant(s), 0 nouveau(x) cas ; voir JSON pour les identifiants, sans requalifier les FAIL.

**TESTED_PASS** : sources appliquées, 31 différentiels et deux acceptations immuables ; préparé 31 + 2, compatibilité P2/P3 112 ; haches appliquées conformes aux haches relues. Les attentes des acceptations et des anciens tests n’ont pas été modifiées. Le nouveau helper de fixture a reçu le champ obligatoire `declarations=[]` pour respecter le schéma public ; ses assertions n’ont pas été relâchées.

**TESTED_FAIL connu** : contrôle indépendant 48 PASS / 2 FAIL. Les deux échecs touchent « Le dossier bleu, pas la facture », où `FACTURER` était déjà présent avant/après. Ne pas les effacer ni les déclarer hors périmètre sans justification lors de la décision finale.

**TESTED_PASS indépendant** : corrections inédites Émile→Luc et secrétaire→comptable, barrières de contexte, conflits/préfixes, rôle candidat dans « à voix haute », 16/16 frames canoniques inchangés hors `structural_analysis`, noyau AST P2 identique après séparation du routage. L’avis de revue favorable à une fermeture bornée est conditionnel ; il ne remplace pas le verdict final parent.

### État des champs canoniques

- `à Nadia, pas à Paul` : TESTED_PASS — inchangé
- `Nadia, pas Paul` : TESTED_PASS — inchangé
- `avec Luc, pas avec Julien` : TESTED_PASS — inchangé
- `de la réponse, pas de la question` : TESTED_PASS — inchangé
- `Je parle à Nadia, pas à Paul.` : TESTED_PASS — inchangé
- `Je m’adresse à Nadia, pas à Paul.` : TESTED_PASS — inchangé
- `Je parle à Paul.` : TESTED_PASS — inchangé
- `Je parle de Nadia, pas de Paul.` : TESTED_PASS — inchangé
- `à Nadia et Paul` : TESTED_PASS — inchangé
- `Les clients comprennent mieux les réponses.` : TESTED_PASS — inchangé
- `Marie explique à Paul que Julien est parti.` : TESTED_PASS — inchangé
- `Paul dit : « Je parle. »` : TESTED_PASS — inchangé
- `Je ne parle pas à Paul.` : TESTED_PASS — inchangé
- `à Nadia, pas Paul` : TESTED_PASS — inchangé
- `La réponse, pas la question` : TESTED_PASS — inchangé
- `Le grand chien noir dort.` : TESTED_PASS — inchangé

## 6. Artefacts absolus à conserver

Racine : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104`.

- `before.json` : état initial Git/WIP, sources contrôlées, Studio et manifeste.
- `before/` : sources avant lot ; `checkpoint_applied/` : copies ciblées de l’état appliqué.
- `french_grammar_prepared.py`, `communication_prepared.py`, `calibration_prepared.py` : **APPLIED**, pas de nouveau patch à rejouer.
- `french_grammar.py.PROPOSED.diff`, `communication.py.PROPOSED.diff`, `brody_user_expression_calibration.py.PROPOSED.diff`.
- `test_p3_natural_recipient_acceptance.py` : copie immuable des deux acceptations en échec initialement.
- `target_red.xml/log`, `acceptance_before.xml/log`, résultats préparés et source appliquée ci-dessus.
- `before_FRAMES.json`, `after_FRAMES.json` : captures canoniques/structurelles.
- `foundation_runner.py`, `runner.py`, `batch_regression.py`, `prepared_runner.py`, `audit_snapshot.py` : environnements existants, gardes hors réseau, écritures confinées aux artefacts.
- `ACQUISITION_TEST_PIN.json`, `ACQUIRED_OBSERVATION.json`, `ACQUIRED_TRACE.json`, `capture.xml`, `V1_REAL_BASELINE.txt` : fixtures requises, ne pas recréer l’environnement.

Artefacts indépendants effectivement trouvés :

- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\FIRST_INDEPENDENT_ELLIPSIS_REVIEW.json`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\FIRST_INDEPENDENT_ELLIPSIS_REVIEW.log`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\FIRST_independent_ellipsis_review.py`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\INDEPENDENT_ELLIPSIS_REVIEW.json`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\INDEPENDENT_ELLIPSIS_REVIEW.log`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\INDEPENDENT_FINAL_CONTRACT_REVIEW.md`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\INDEPENDENT_FRAGMENT_HOMOGRAPH_BEFORE.json`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\P1_FRAGMENT_DISCOVERY.json`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\P1_FRAGMENT_DISCOVERY.log`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\independent_ellipsis_review.py`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\independent_ellipsis_review_guard.json`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\p1_fragment_discovery.py`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\p1_fragment_discovery_guard.json`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\review_fixes.py`
- `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104\review_fixes2.py`

## 7. PENDING / NOT_TESTED — avant toute fermeture

1. **PENDING** : vérifier les sources/WIP après tests sur l’ensemble du périmètre contrôlé ; aucune commande de snapshot global `after` n’a été lancée pour cette étape finale.
2. **NOT_TESTED dans le lot courant** : recontrôle final des 1 537 fichiers du déploiement Studio. Studio n’a reçu aucune écriture de ce run ; le dernier contrôle complet appartient au lot précédent. Ne pas présenter ce dernier chiffre historique comme une vérification finale actuelle.
3. **PENDING** : examiner les éventuels écarts mécaniques de résultats dans le JSON et les deux FAIL indépendants préexistants ; qualifier leur lien au contrat P1/P3 sans changer les attentes.
4. **PENDING** : consolider la matrice des dix critères P3 avec la revue indépendante et les résultats finaux.
5. **NOT_TESTED / NON ÉCRIT** : aucun addendum de clôture au rapport `docs/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P3_FULL_CLOSURE_20261104.md` ; préserver son historique et compléter seulement après validation.
6. **PENDING** : verdict final P3_CLOSED_WITH_EVIDENCE ou P3_PARTIAL. **Aucune clôture déclarée maintenant.**

## 8. Commandes exactes de reprise — prochain agent

Ne pas demander à l’utilisateur de reconstruire ou lancer l’environnement. Commencer par lire cette carte et les logs existants. Aucun test à relancer si sources et XML sont inchangés.

```powershell
$repo = 'C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0'
$proof = 'C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_ellipsis_p3_20261104'
$python = 'C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe'
Get-Content -LiteralPath (Join-Path $repo 'docs/BRODY_P1_P3_CHECKPOINT_REPRISE_20261104.md')
Get-Content -LiteralPath (Join-Path $proof 'CHECKPOINT_STATE.json')
git --no-optional-locks -C $repo status --short
Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $repo 'app/semantic/lattice/french_grammar.py'), (Join-Path $repo 'app/semantic/lattice/communication.py'), (Join-Path $repo 'apps/obsidia_api/brody_user_expression_calibration.py'), (Join-Path $repo 'tests/test_p1_ellipsis_p3_correction.py')
if (-not (Test-Path -LiteralPath (Join-Path $proof 'after.json'))) { & $python -B (Join-Path $proof 'audit_snapshot.py') after } else { Get-Content -LiteralPath (Join-Path $proof 'after.json') }
```

**Première commande de validation encore manquante :** le snapshot `audit_snapshot.py after`, conditionné à l’absence de `after.json`, après comparaison des quatre empreintes sauvegardées. Ce script refuse d’écraser une preuve existante. Il ne relance aucun test.

Pour le recontrôle des 1 537 empreintes, réutiliser la liste `files` et les SHA-256 de `C:/Users/User/obsidia-studio/data/experiments/e11_lot1/passe10e2/EXPORT_MANIFEST.json` sur `C:/Users/User/obsidia-studio/data/experiments/e11_lot1/passe10e2/producer_cbad0125/source`. Ne pas recopier le producteur ni réécrire ce manifeste. Les anciens scripts `verify.py` des lots précédents ciblent leurs anciens dossiers ; ne pas les exécuter tels quels en prétendant valider ce lot. Aucun script de vérification finale dédié n’a encore été préparé ici.

Commandes déjà exécutées — **référence seulement, NE PAS RELANCER en l’état** :

```powershell
& $python -B (Join-Path $proof "runner.py") target_final
& $python -B (Join-Path $proof "runner.py") acceptance_final
& $python -B (Join-Path $proof "runner.py") structural_final
& $python -B (Join-Path $proof "foundation_runner.py") grammar_scope
& $python -B (Join-Path $proof "foundation_runner.py") sens
# Régression étendue déjà exécutée : batch_regression.py 0 à 7, XML batch_0.xml à batch_7.xml.
```

## 9. Ordre de priorité et arrêt

1. Lire `CHECKPOINT_STATE.json`, la revue indépendante finale et les XML déjà produits ; ne pas refaire les audits.
2. Contrôler les empreintes actuelles contre les sauvegardes, puis le snapshot final et Studio.
3. Traiter uniquement un écart démontré ; si nouvelle modification nécessaire, conserver les preuves existantes et ne rejouer que les suites affectées.
4. Décider explicitement le statut des deux échecs indépendants au regard du contrat borné ; aucun « hors périmètre » automatique.
5. Compléter le rapport P3 avec les preuves et le verdict justifié ; ne pas ouvrir P4.

**STOP utilisateur respecté : aucune nouvelle analyse ni campagne de tests après demande de checkpoint ; seules collecte des résultats terminés, sauvegardes ciblées et carte de reprise effectuées.**

**KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE — Studio non modifié — aucun POST/redémarrage/commit/push/merge/reset.**
