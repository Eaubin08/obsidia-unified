> Public derivative: personal paths/identifiers redacted; originals and snapshots remain local. Historical validator output directories mentioned below are local reproduction paths. Published evidence and original/public SHA mappings: [publication index](../evidence/p6_public_20261105/README.md).

# Brody — P6 : formes expressives et contraintes

2026-11-05 — APPLY / LANGUAGE (périphérie SIGMA) / MEDIUM / NON_FREEZE.

**P0–P5 PRESERVED — P6_PARTIAL — P7_NOT_STARTED.**

## État initial effectivement vérifié

Clone : `<CLONE>` ; branche
`codex/brody-p5-four-blockers-20261105` ; HEAD
`99a71e55c7505fb51871e139a3c632aa099f15ab`.

Avant toute modification P6, Git signalait trois fichiers modifiés :
`data/linguistic_corpus/DOWNLOAD_MANIFEST.json`, `MANIFEST.json`,
`PRE_REASONING_CORPUS_PIN_V1.json`. Ce WIP a été conservé. Aucun autre fichier
suivi n'a été modifié par P6. Les contextes `.Codex/context/` et
`.Codex/memory/SCRATCH.md` ne sont pas disponibles dans ce clone ; aucune mémoire
n'a été créée pour les remplacer. Les règles fournies et les skills locaux ont
été appliqués. Revue préalable des chemins : aucun chemin protégé connu ciblé ;
inventaire complet PROTECTED_SCOPE absent, sans autorisation d'élargir le périmètre.

Gate P5 réellement exécuté avant le build : **54 PASS / 0 FAIL**.
Le runner contrôle le corpus et ses métadonnées avant les tests : SHA-256 SQLite
`a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`.
La section 11 du rapport P5 est la clôture finale ; les verdicts PARTIAL antérieurs
restent historiques. Référence de compatibilité **15 PASS / 3 FAIL historiques**,
documentée par P5 et non réexécutée ici. Aucune attente historique changée.

## Contrat et composants réutilisés

`project_expressive_structures(frame, dialogue=None, turn_ref=None)` consomme le
frame natif, appelle `project_meaning_modifiers`, et transporte intégralement
`native_meaning`, ses opérateurs, ses contraintes, ses alternatives et sa frontière.
Les statuts P3 et ambiguïtés P4 restent dans cette projection native. Le port de
dialogue P2 reste celui de P5 : aucune nouvelle gestion de contexte ou de citation.

Réutilisation : `UtteranceFrame`, groupes/tokens/analyses morphologiques P1,
`project_communication` et `digest` P3, `decipher_frame` P4 via P5,
`project_meaning_modifiers` P5 et `get_senses_and_synonyms` du corpus existant.
Les contrats de construction P1/P2 et de déchiffrage P4 ont été consultés de façon
ciblée ; aucun mécanisme antérieur n'est reconstruit. Aucun endpoint HTTP ajouté.

Sortie : `BRODY_LANGUAGE_EXPRESSIVE_STRUCTURES_V0` avec lectures
`LITERAL_CANDIDATE`, procédés candidats, preuves textuelles et lexicales,
incertitudes, structures de lignes et provenance par empreintes.
`SUPPORTED_INTERPRETATION` qualifie seulement une relation lexicale attestée ou
une répétition textuelle native ; ce statut n'établit jamais une interprétation
figurée, un fait du monde ou une décision. Une frontière contrôlée par P5 est
transportée : KX108_ONLY, memory_write=false, canonical_write=false,
execution_authorized=false. La sortie est descriptive et non persistante.

## Règles réellement implémentées

- Comparaison : `comme` postposé suivi d'un segment nominal sans verbe sélectionné,
  avec prédicat natif antérieur unique et sujet natif disponible. Ponctuation,
  frontières de phrase/ligne et subordonnée finie bloquent ce petit détecteur.
  Le rattachement n'est pas sélectionné : groupes natifs sujets/objets antérieurs
  présentés comme candidats ; propriété commune non établie. Lectures comparative
  littérale, figurée candidate et rôle/manière restent ouvertes. Aucun courage ou
  autre trait sémantique implicite déduit. Cette règle ne couvre pas tous les
  comparatifs et peut manquer des constructions compatibles.
- Opposition : interface consommant uniquement les antonymes explicites des sens
  lexicaux, avec `source_id` et sens complet. **Le corpus actuel ne renseigne aucun
  antonyme** : aucune opposition positive de production n'est démontrée. Le test
  positif utilise une fixture `TEST_FIXTURE`, exclue des exemples de production.
  Ni oxymore, antithèse ni paradoxe n'est inféré de la seule différence de mots.
- Expressions : recherche exacte de suites contiguës de 2 à 8 tokens natifs,
  sans suppression de ponctuation ni flexion inventée. Sens et sources conservés,
  chevauchements non éliminés ; aucune découpe canonique imposée. Le plafond de huit
  tokens est une limite explicite de couverture, pas une longueur universelle des
  locutions. Une attestation multiword n'établit pas l'idiomaticité. Aucun
  dictionnaire parallèle ; aucune traduction ou définition sélectionnée en sens
  figuré par analyse automatique.
- Poésie formelle : lignes et spans, blancs, mots graphiques et terminaisons
  orthographiques, répétitions exactes de lignes (refrains candidats). Les
  séparateurs Unicode sont pris en compte. Une ligne n'est pas certifiée vers.
- Répétitions : occurrences des tokens natifs normalisés et références P1. P1
  peut réduire les répétitions adjacentes : `Paul Paul Paul.` fournit un seul
  token Paul. Le nombre ne prétend donc pas mesurer les mots du texte brut.
- Composition : `verify_composition(frame, constraints)` contrôle une production
  fournie, sans générateur. `LINE_COUNT` compte exactement les lignes non vides ;
  `TOKEN_REPETITION` vérifie un minimum de tokens normalisés. Contraintes invalides
  rejetées ; contrainte inconnue, métrique, rime, figure ou préservation grammaticale
  retournent UNKNOWN. Un FAIL domine UNKNOWN ; liste vide = UNKNOWN. Aucun PASS
  global obtenu en ignorant une contrainte non contrôlable.

## Exemples vérifiables

Les sorties intégrales sont dans `../evidence/p6_public_20261105/p6_20261105/examples.json` ; les noms
ci-dessous ne remplacent pas les références de groupes/tokens des sorties.

| ENTRÉE | STRUCTURE | PROCÉDÉ | JUSTIFICATION | ALTERNATIVES | INCERTITUDE |
|---|---|---|---|---|---|
| Ses yeux brillent comme des étoiles. | frame P1 + P5, marqueur et segment nominal référencés | comparaison candidate | comme postposé et nom sélectionné | littéral, figuré, rôle/manière | rattachement et propriété commune ouverts |
| Les lanternes brillent comme des soleils. | mêmes règles sur un autre lexique | comparaison candidate | preuve textuelle avec spans | littéral et figuré conservés | aucune identité physique déduite |
| Cet homme est un lion. | lecture littérale P5 conservée | aucun procédé affirmé | pas d'ontologie de types pour prouver l'assimilation figurée | lecture littérale candidate | métaphore et trait courageux non établis |
| Le vent murmure dans les arbres. | unités natives préservées | personnification non classée | pas de relation animacité/comportement attestée | littéral candidat | physique et figure non départagées |
| Je t'ai attendu une éternité. | durée exprimée dans le frame | hyperbole non classée | absence de règle contextuelle probante | littéral candidat | aucune durée mesurée produite |
| Ce n'est pas mauvais. | opérateurs négatifs P5 inchangés | litote non classée | aucune inférence pragmatique imposée | littéral négatif candidat | excellent non déduit |
| Une obscure clarté. | fragment nominal natif | aucun oxymore affirmé | zéro antonyme renseigné dans le corpus | lecture littérale candidate | opposition non attestée localement |
| À condition que Paul parte. | suite exacte native | multiword attesté | thes_fr et freedict_fra_eng, sens complets | composition littérale / idiomaticité ouverte | attestation non assimilée à idiome |
| Boire un verre. | prédication native | métonymie non classée | relation contenant/contenu absente | littéral conservé | aucune boisson inférée |
| Paul part. / Paul part. (deux lignes) | deux lignes égales et tokens référencés | répétition, refrain candidat | identité textuelle exacte des lignes | répétition sans intention poétique | ni mètre ni rime établis |
| Les poules du couvent / Les hommes couvent | deux terminaisons graphiques couvent | aucune rime affirmée | graphie n'établit pas la prononciation | prononciations non disponibles | syllabes, rime et schéma UNRESOLVED |

## Phonétique et métrique : blocage explicite

L'inspection du schéma SQLite ne trouve ni prononciation, ni syllabe, ni convention
métrique. Le listing ciblé des fichiers app/periphery/tools/corpus ne révèle pas
de module nommé phonétique, syllabation ou prosodie ; cela n'est pas une preuve
d'absence dans toutes les archives historiques.

Inventaire reproductible : **3 590 lignes de sens français multiword** et
**0 ligne avec antonymes renseignés**. Les sens et formes ne sont pas une base
phonétique. Le e caduc, les élisions métriques, diérèses et synérèses ne sont pas
résolus ; aucune longueur orthographique n'est convertie en syllabes.
`phonetic_syllables=null`, `orthographic_syllables=null`, `metric_counts=[]`,
`pronunciations=[]`, `rhyme_scheme=null`, `rhymes=[]`, allitérations et assonances
vides avec statut UNRESOLVED. La liste vide n'affirme pas l'absence du phénomène.

Prochain blocage : une ressource phonétique sourcée et un contrat de conventions
de versification sont nécessaires avant de démontrer syllabation, métrique,
rimes et contraintes associées. Relations d'animacité, ontologie, relations
partie/tout, annotation idiomatique et contexte pragmatique manquent également
pour les autres familles. Aucun téléchargement externe autorisé ou réalisé.
La dépendance à un éventuel raccordement cognitif pour la génération est laissée
ouverte ; aucun contrat de générateur autonome établi, aucun P7 engagé.

## Vérification et indépendance

Commande depuis la racine du clone, avec l'environnement Python existant :

```powershell
& .\.venv\Scripts\python.exe -B .\tools\validate_brody_p6_offline.py
```

Résultat final réellement exécuté : **92 PASS / 0 FAIL = 38 P6 + 54 P5**.
Les trois fichiers de tests P5 sont inchangés. Contrôles P6 : nouveaux exemples,
contre-exemples causaux/subordonnés, non-classification des figures non justifiées,
lectures littérales, provenance multiword, négation et autres scopes P5, immutabilité
de quatre frames, Unicode, homographies sans rime présumée, contraintes PASS/FAIL/
UNKNOWN et seuil de répétition.

Trois échecs de développement P6 sont conservés, sans masquer leur origine :

| Passe | Résultat | Cause et correction |
|---|---|---|
| initial_resource_failure.xml | 85 PASS / 1 FAIL | test P6 supposant jour/nuit attesté ; zéro antonyme réel constaté ; remplacement par test d'absence + fixture explicitement synthétique |
| second_provenance_failure.xml | 87 PASS / 1 FAIL | nouveau test supposant une source unique ; les deux sources réelles sont désormais exigées |
| third_native_normalization_failure.xml | 90 PASS / 1 FAIL | nouveau test supposant trois tokens pour une répétition P1 normalisée ; limite explicitée et minimum vérifié sur trois occurrences natives distinctes |
| results.xml | 92 PASS / 0 FAIL | contrat limité couvert |

Ces corrections de nouveaux tests P6 ne changent aucune attente historique P0–P5.
La revue indépendante préalable a approuvé le plan additif ; la revue statique
du code a conduit à conserver les endpoints comparatifs candidats et à corriger
les séparateurs Unicode. Sept groupes de propriétés ont été vérifiés dans un
processus Python indépendant (exit 0) : P5/frame préservés, endpoints sujet/objet,
métaphore non inventée, deux sources lexicales, frontières Unicode sans fausse
rime, répétition native minimale et antonymes non inventés. Gardes indépendantes :
0 réseau, 0 subprocess, 0 écriture, 0 lecture privée, une connexion SQLite readonly.
Une première tentative a été interrompue par l'encodage PowerShell des accents ;
la relance utilise des échappements Unicode. Résultats dans `independent.json` et
sonde indépendante reproductible depuis la racine :

```powershell
Get-Content -Raw .\docs\evidence\p6_public_20261105\p6_20261105\independent_probe.py | & .\.venv\Scripts\python.exe -B -
```

Ces contrôles ne prétendent pas fermer les familles absentes.

Gate hérité P5 : SQLite readonly, contrôle des empreintes DB/métadonnées, réseau,
subprocess et accès aux sessions privées interdits, écritures limitées aux preuves.
`guard.json` final : **0 réseau / 0 subprocess / 0 écriture hors artefacts /
0 lecture de session privée**, deux connexions SQLite readonly. Les imports
applicatifs ont été contrôlés internes au clone (`import_origins.json`).

## Préservation, fichiers et preuves

Ajouts seulement :

- `app/semantic/lattice/expressive_structures.py`.
- `tests/test_language_expressive_structures.py`.
- `tools/validate_brody_p6_offline.py`.
- Le présent rapport et `docs/evidence/p6_20261105/`.

Preuves : XML final et trois XML de développement, `resources.json`, `examples.json`,
`composition.json`, `guard.json`, `import_origins.json`, `verification.json` et
vérification indépendante finale. `verification.json` conserve HEAD, branche,
empreintes sources/tests/WIP, verdict et comparaison native.

`git diff --exit-code HEAD` sur les cinq sources natives contrôlées
(grammaire, primitives, communication, déchiffrage, opérateurs) et les trois
fichiers de tests P5 donne **0**. Les SHA-256 de french_grammar et
meaning_modifiers correspondent également aux empreintes finales publiées dans
P5. L'absence de changement suivi hors des trois manifestes WIP confirme le
caractère additif de P6. Pas de nouvelle campagne globale P0–P4 revendiquée :
préservation des sources et contrats, gate ciblé P5 et contrôles d'immuabilité.

Reproduction depuis le clone : corpus exact restauré selon le rapport de reprise
P5, Python/pytest déjà disponibles, aucun service nécessaire. Le runner P6 utilise
des chemins relatifs à son propre clone. Aucun paquet installé pendant ce build.
Pour retirer ce lot, retirer uniquement ses nouveaux fichiers après revue du
statut ; ne pas reset ni restaurer les trois manifestes WIP.

## Critères de fermeture

| Critère mission | Preuve / limite |
|---|---|
| 1 — structures figuratives sourcées | comparaison de surface seulement ; opposition disponible en interface mais sans données réelles ; couverture insuffisante |
| 2–4 — littéral, absence d'invention, ambiguïté | couverts sur les cas testés ; pas de sélection figurée automatique |
| 5 — locutions documentées | provenance multiword conservée ; distinction positive idiomatique/grammaticale non démontrée |
| 6 — sons / graphies | distinction explicite ; pas d'analyse sonore positive |
| 7 — syllabes et métrique | non démontré, ressource absente |
| 8 — rimes et schémas justifiés | non démontré, ressource absente |
| 9 — contraintes de composition | lignes et répétitions natives contrôlées ; autres contraintes UNKNOWN |
| 10 — P1–P5 | sources et tests inchangés, 54 P5 PASS, frames immuables |
| 11 — reproductibilité | runner hors réseau exécuté sur ce clone avec corpus épinglé |
| 12 — indépendance | revue indépendante ; limites essentielles confirmées, aucune clôture complète |

**Verdict : P0–P5 PRESERVED — P6_PARTIAL — P7_NOT_STARTED.**

STOP après rapport. KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE.
Aucune modification KX108, mémoire canonique, Studio ou composant cognitif ;
aucun POST, redémarrage, commit, push, merge, reset ou téléchargement externe.

## Addendum — Réconciliation P6-A/P6-B du 2026-11-05

La nouvelle passe reprend les fichiers locaux et conserve un checkpoint de seize
fichiers avec SHA-256. Les preuves **92 PASS / 0 FAIL** ci-dessus restent historiques
et inchangées ; elles n'ont pas été réexécutées au démarrage.

L'inventaire ciblé du code d'ingestion et des ressources locales précise le
diagnostic : les huit sources brutes déclarées sont absentes de leur emplacement
prévu, certaines relations OEWN ne sont pas ingérées, et les définitions XMLittré
présentes contiennent **3 575 lignes marquées Fig.**. Ces indications d'usage
peuvent être exposées avec provenance ; elles ne sont pas des classifications
automatiques du texte. Une expression entière identique à un exemple explicitement
marqué peut recevoir un candidat documentaire figuratif, avec lecture littérale
toujours disponible. Aucun trait implicite ni sous-type de figure n'est sélectionné.

Le port phonétique nouveau accepte des annotations de lignes liées au texte exact,
conserve leurs alternatives, compte les syllabes fournies et compare les noyaux/
codas finaux. Ces calculs sont **CONDITIONAL_ON_SUPPLIED_EVIDENCE**, sources
**SUPPLIED_NOT_AUTHENTICATED** ; leurs validations positives utilisent des fixtures
signalées. La rime française et la métrique restent UNRESOLVED, même lorsque les
terminaisons annotées sont égales. Aucune ressource de prononciation n'a été inventée.

Vérification finale après modification : **129 PASS / 0 FAIL**
(37 nouveaux + 38 P6 antérieurs + 54 P5 inchangés). Nouveau runner distinct :
`tools/validate_brody_p6_reconciliation_offline.py`. Aucun résultat historique
n'est remplacé par cette exécution. Gardes réseau, subprocess, écritures hors
artefacts et sessions privées : zéro tentative.

Inventaire SOURCE → DONNÉES → FORMAT → CONTRAT → CONSOMMATEUR → LIMITES,
statuts IMPLEMENTED / TESTED_PASS / TESTED_FAIL / UNRESOLVED / RESOURCE_MISSING /
NOT_TESTED, interfaces manquantes et preuves :
[rapport de réconciliation](BRODY_P6_RESOURCES_AND_CLOSURE_20261105.md).

**P0–P5 PRESERVED — P6-A PARTIAL — P6-B PARTIAL — P6_PARTIAL — P7_NOT_STARTED.**

KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE. STOP après rapport.
