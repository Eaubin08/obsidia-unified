> Public derivative: personal paths/identifiers redacted; originals and snapshots remain local. Historical validator output directories mentioned below are local reproduction paths. Published evidence and original/public SHA mappings: [publication index](../evidence/p6_public_20261105/README.md).

# Brody — Réconciliation P6-A / P6-B

2026-11-05 — APPLY / LANGUAGE (périphérie SIGMA) / risque MEDIUM.

**P0–P5 PRESERVED — P6-A PARTIAL — P6-B PARTIAL — P6_PARTIAL — P7_NOT_STARTED.**

## 1. Reprise et checkpoint

HEAD effectivement constaté : `99a71e55c7505fb51871e139a3c632aa099f15ab`, branche
`codex/brody-p5-four-blockers-20261105`. Les fichiers P6 locaux de la première
passe étaient présents. Les quinze empreintes référencées dans son
`verification.json` correspondaient aux fichiers présents, y compris les trois
manifestes WIP. Le XML existant contenait **92 tests / 0 échec**.

Cette référence n'a pas été réexécutée avant modification. Un checkpoint conserve
**16 copies vérifiées octet pour octet**, leurs SHA-256 et les comparaisons de
reprise : `LOCAL_ONLY_CHECKPOINT (excluded from publication)` et `snapshot/`.
Il comprend module, tests, runner, rapport et les douze fichiers de preuves P6
antérieurs. Les originaux de `docs/evidence/p6_20261105/` restent inchangés.

WIP concurrent préservé :

| Fichier dans data/linguistic_corpus | SHA-256 conservé |
|---|---|
| DOWNLOAD_MANIFEST.json | ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd |
| MANIFEST.json | acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1 |
| PRE_REASONING_CORPUS_PIN_V1.json | 6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76 |

Les contrats et les échecs historiques P5 de la section 11 sont conservés.
Le verdict historique de compatibilité **15 PASS / 3 FAIL** n'a pas été réécrit
ni présenté comme une nouvelle exécution.

## 2. Inventaire ciblé : ressources et consommateurs réels

Périmètre examiné : code linguistique `app/semantic/lattice`,
`periphery/language`, scripts d'ingestion/téléchargement et ressources de
`data/linguistic_corpus`. Recherche ciblée par noms et motifs, puis petits extraits
des consommateurs. Aucun audit global des fichiers du dépôt.

L'emplacement prévu par les scripts est `_external_sources/lexicon/raw`.
Le répertoire `_external_sources` est absent de ce clone. Les huit fichiers
déclarés dans DOWNLOAD_MANIFEST sont absents de leur destination prévue ; ce
manifeste décrit des acquisitions historiques, pas leur disponibilité actuelle.
Cela **ne prouve pas leur absence dans tout Obsidia**, dans des archives ou sur
un autre ordinateur : ces emplacements restent NOT_TESTED.

| SOURCE | DONNÉES DISPONIBLES | FORMAT | CONTRAT | CONSOMMATEUR | LIMITES |
|---|---|---|---|---|---|
| Morphalou 3.1 | lemmes et flexions réellement en DB | tables lemmas/inflections | forme → analyses morphologiques sourcées | lexical_corpus.lookup_surface_form, grammaire P1 | CSV source absent ; ingestion sélectionne les colonnes grammaticales, aucun port phonétique |
| UniMorph FR/EN | paradigmes et traits morphologiques en DB | inflections | flexion/analyses | lexical_corpus, réalisation native | pas de segmentation sonore ; fichiers TSV bruts absents |
| WordNet exceptions | exceptions morphologiques anglaises en DB | inflections | formes irrégulières | lexical_corpus | pas de réseau sémantique ni phonétique française |
| OEWN 2025 | définitions et membres de synsets anglais en DB | senses, synonyms JSON | sens/synonymes sourcés | get_senses_and_synonyms | ingest_oewn_senses initialise explicitement antonyms=[] ; hyper/hypo/méro/holonymie non transportées par ce contrat ; ZIP brut absent |
| Dicollecte thes_fr | groupes de synonymes et catégories français | senses/synonyms | groupe lexical, pas définition universelle | interfaces lexicales app/periphery | aucune relation antonymique structurée constatée ; dat brut absent |
| XMLittré xmlittre_fr | définitions avec notes Fig./Figurément/Locution et exemples | senses.definition + sense_id/source_id | note documentaire de sens | nouveau lexical_usage_notes P6 | ingestion des quatre premiers éléments de sens, texte aplati, tronqué à 400 caractères ; aucune prononciation structurée ; ZIP brut absent |
| FreeDict fra-eng | traductions/gloses et catégories | senses.definition | glose bilingue | get_senses_and_synonyms ; interface periphery distingue translation_gloss | première traduction/définition extraite ; aucune consommation de pron TEI par l'ingesteur ; TEI brut absent |
| french_grammar._tokenize | élisions/normalisations orthographiques et spans | tokens natifs | analyse grammaticale P1 | P1 puis P6 | aucune transcription ni syllabe métrique déduite de l'apostrophe |
| native_realization._apply_french_elision | contraction orthographique avant initiale reconnue | fonction Python | réalisation grammaticale | realize_semantic_relation | test d'initiale, h inclus ; ne fournit ni h aspiré/muet sourcé, ni liaison, ni e caduc métrique ; non utilisé comme preuve phonétique P6 |
| P1/P3/P4/P5 | groupes, unités, ambiguïtés, niveaux énonciatifs, opérateurs | UtteranceFrame et projections | contraintes et portée natives | project_expressive_structures | aucune reconstruction ni changement d'autorité |
| Première passe P6 | lignes, spans, répétitions, comparaisons candidates | projection P6 | observations descriptives | analyse et contraintes P6 | base conservée ; elle ne constituait pas une base de prononciations |

Références d'implémentation : `scripts/build_linguistic_corpus.py` : Morphalou
vers 191–234, OEWN 396–435, Dicollecte 456+, XMLittré 525–609, FreeDict 657–689 ;
`scripts/download_linguistic_corpora.py:29` et build `:32` pour le chemin brut.
Ces scripts n'ont pas été exécutés pour reconstruire ou télécharger le corpus.

Les requêtes readonly du gate final confirment :

- SQLite inchangé, SHA-256 `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`.
- **3 590 lignes de sens français multiword**, pas 3 590 idiomes établis.
- **3 575 lignes XMLittré contenant Fig.**, pas 3 575 figures reconnues dans des textes.
- **0 ligne avec antonymes renseignés**, dans cette DB et ce contrat d'ingestion.
- Aucun champ structuré de prononciation, phonèmes ou syllabation dans le schéma.
- Aucune ressource locale consommable retrouvée pour hyper/hypo/partie-tout.

Le corpus offre donc plus de preuves d'usage que ne le reflétait la première
passe P6, mais les annonces générales du manifeste ne prouvent pas les capacités
sonores ou les relations non ingérées. `combined/resources.json` conserve schéma,
registre des huit sources, compteurs, disponibilités brutes et empreinte du script
d'ingestion. Les synonymes n'ont pas été transformés en antonymes ou ontologie.

## 3. P6-A : interface et calculs conditionnels

IMPLEMENTED : un port **sans I/O** vers les annotations phonétiques fournies,
intégré à `analyze_verse_form`, `project_expressive_structures` et
`verify_composition`. Il ne constitue ni dictionnaire parallèle, ni transcription
graphème–phonème, ni syllabificateur automatique.

Contrat `BRODY_P6_PHONETIC_EVIDENCE_V1` :

```text
text_sha256 = digest(expression exacte)
sources[] = {id, resource_sha256: 64 hex minuscules, record_ref,
             language: fr, system: IPA,
             kind: DECLARED_RESOURCE | TEST_FIXTURE}
lines[] = {line_ref existant non vide,
           alternatives[] = {id unique dans la ligne, source_ref,
               context: CONNECTED_LINE_PRONUNCIATION,
               unresolved_phenomena: [codes],
               syllables[] = {onset: [phones], nucleus: [phones], coda: [phones]}}}
```

Le digest utilise la fonction native `communication.digest`, pas un hash
implicite d'une version normalisée du texte. Aucun lecteur de fichier externe
n'est ajouté. Le SHA de ressource est **déclaré**, sa syntaxe est vérifiée ; la
source et la segmentation ne sont pas authentifiées par ce port. `system=IPA`
n'est pas un validateur phonologique de chaînes arbitraires.

Les alternatives sont conservées, au maximum 64 par ligne et 128 syllabes par
alternative ; dépassement rejeté, jamais tronqué. Les noyaux doivent être non
vides ; références, listes, IDs, langue, système et contexte sont contrôlés.
Les données vides ou malformées ne produisent aucun PASS par vacuité.

Calculs TESTED_PASS sur **fixtures explicitement TEST_FIXTURE** :

- Nombre de syllabes de chaque segmentation fournie et jeu des comptes possibles.
  C'est un décompte d'annotations, pas une preuve indépendante de syllabification.
- Comparaison de la totalité noyau+coda de la dernière syllabe fournie. Aucun
  suffixe graphique utilisé. Si les variantes donnent des terminaisons différentes,
  le schéma reste ouvert. Aucun produit cartésien de variantes n'est construit.
- Partition des terminaisons (`phonetic_tail_scheme`, labels entiers) seulement si
  chaque ligne non vide a une terminaison unique commune à toutes ses variantes.
- Conservation d'une annotation partielle utile sans compléter les autres lignes.
- Schwa final, même annoté `əː`, ou phénomènes contextuels ouverts empêchent de
  conclure au schéma de terminaisons. Liaison/diérèse/synérèse déclarées ouvertes
  ne sont pas résolues artificiellement.

Tous ces résultats portent **CONDITIONAL_ON_SUPPLIED_EVIDENCE**, avec provenance
du paquet et statut source **SUPPLIED_NOT_AUTHENTICATED**. Les champs de
prononciation établis de l'ancienne projection ne sont pas remplis comme si une
ressource réelle avait été retrouvée. `phonetic_syllable_counts` distingue les
comptes conditionnels de `phonetic_syllables`/syllabes métriques non établis.

Sans annotation fiable : **PHONETIC_UNRESOLVED**. Rime française :
**RHYME_UNRESOLVED**, y compris lorsque deux terminaisons annotées sont égales.
Une égalité de noyau+coda ne prouve pas, à elle seule, l'applicabilité des
conventions prosodiques françaises à une ligne entière. Aucun vers français
n'est déclaré correctement mesuré dans cette passe.

### Contraintes de composition

Les contraintes de lignes et de répétitions natives antérieures sont conservées.
Deux contraintes nouvelles portent seulement sur les annotations :

- `PHONETIC_SYLLABLE_COUNT` : PASS si toutes les alternatives de toutes les lignes
  conviennent ; FAIL si au moins une ligne n'a aucune alternative au compte demandé ;
  UNKNOWN si des alternatives compatibles et incompatibles subsistent ou si la
  couverture est incomplète.
- `PHONETIC_TAIL_SCHEME` : compare une partition symbolique aux terminaisons
  annotées, en exigeant aussi la différence entre deux labels distincts. Ainsi
  des terminaisons égales ne satisfont pas AB. Ambiguïté de terminaison = UNKNOWN.

Un PASS phonétique est conditionnel aux annotations ;
`phonetic_conformity_established=false`. Les contraintes françaises
`METER` et `RHYME_SCHEME` restent **UNKNOWN**, même avec ces annotations.
Cette distinction empêche de présenter un texte comme poétiquement conforme en
substituant un décompte fourni à une vérification métrique manquante.

### Format et couverture encore nécessaires

RESOURCE_MISSING pour une analyse réelle : transcriptions françaises sourcées
reliées aux formes et sens, langue/variante/registre, alternatives, segmentation
phonétique et noyaux, provenance/licence/version/empreinte vérifiée. Il faut
également un contrat contextualisé pour h aspiré/muet, liaisons, e caduc interne
et final, élision, diérèse/synérèse et frontières de vers. Les règles devront
référencer leurs conditions d'application et leurs preuves, sans assimiler compte
phonétique et compte métrique. Le port actuel reçoit des lignes déjà annotées ;
il n'effectue pas l'assemblage contextuel de prononciations de mots isolés.

## 4. P6-B : usage figuratif documentaire retrouvé

IMPLEMENTED et TESTED_PASS sur **corpus réel** :

- `lexical_usage_notes` expose les marques explicites Fig., Figurément et Locution
  de XMLittré, les références natives des tokens, le sens complet et les offsets
  exacts dans la définition conservée.
- Les notes signalent systématiquement les limites de l'ingestion : sens aplati
  pouvant mélanger usages littéraux/figurés, quatre premiers sens seulement,
  troncature à 400 caractères. Aucun marqueur local de dictionnaire n'est promu en
  preuve que la phrase analysée est figurée.
- `documented_usage_candidates` reconnaît une expression **entière exactement
  identique**, à la casse et ponctuation terminale près, à la phrase avant la
  première virgule suivant un simple Fig. Aucun rapprochement approximatif,
  aucune flexion inventée, aucun sous-type métaphore/idiome imposé.
- Les lectures littérales, la négation P5 et les ambiguïtés natives sont préservées.

| ENTRÉE | STRUCTURE | PROCÉDÉ | JUSTIFICATION | ALTERNATIVES | INCERTITUDE |
|---|---|---|---|---|---|
| Avoir un œil d'aigle. | phrase native, spans d'expression et de définition | DOCUMENTED_FIGURATIVE_USAGE_CANDIDATE | littre_1326, xmlittre_fr : Fig. Avoir un œil d'aigle, avoir une grande pénétration. | LITERAL_CANDIDATE et FIGURATIVE_CANDIDATE | usage source documenté ; interprétation du texte non sélectionnée |
| Avoir un petit œil d'aigle. | insertion conservée | aucun candidat documentaire exact | expression différente | lectures natives conservées | aucun rapprochement automatique |
| Paul a un œil d'aigle. | conjugaison native différente | pas de candidat exact | aucun mécanisme d'équivalence ajouté | lecture littérale candidate | limite de couverture explicite |
| Cet homme est un lion. | copule et arguments natifs | aucune métaphore déclarée | note Fig. du sens lion conservée, mais elle ne qualifie pas cette phrase | lecture littérale conservée | courage et identité biologique non inférés |
| Le vent murmure dans les arbres. | unités natives | aucune personnification imposée | la définition réellement présente de murmurer mentionne eaux/vents ; ce contenu ne constitue pas une ontologie d'animacité | littéral compatible conservé | intention expressive non établie |
| À condition que Paul parte. | suite multiword native exacte | attestation lexicale antérieure conservée | thes_fr et freedict_fra_eng | idiomaticité ouverte | source multiple non réduite à une seule |

Les autres familles restent **UNRESOLVED** : métaphore étayée dans un texte
quelconque, personnification, hyperbole, litote, euphémisme, oxymore, antithèse,
métonymie et synecdoque. Les constructions grammaticales ou notes de dictionnaire
ne remplacent ni sélection de sens contextuelle, ni relations animacité/partie-tout,
ni preuves pragmatiques. Aucun antonyme ajouté pour obtenir un résultat positif.
Une locution attestée ou un marqueur Locution n'est pas automatiquement un idiome.

## 5. Tests, preuves et compatibilité

| Passe | Statut | Résultat | Interprétation |
|---|---|---|---|
| Référence précédente | TESTED_PASS historique | 92 / 0 | SHA et XML relus, sans réexécution au démarrage |
| Nouveaux mécanismes initiaux | TESTED_PASS | 33 / 0 | tests ciblés avant durcissement indépendant |
| Nouveaux mécanismes finaux | TESTED_PASS | 37 / 0 | garde des offsets, schwa diacritisé et entrées malformées incluse |
| Gate combiné final | TESTED_PASS | **129 / 0** | 37 nouveaux + 38 P6 antérieurs + 54 P5 inchangés, exécution après modification |
| Nouveaux tests dans cette passe | TESTED_FAIL | aucun échec pytest observé | les rejets FAIL/UNKNOWN attendus sont des assertions PASS |
| Régression globale P0–P4 et compatibilité historique 15/3 | NOT_TESTED dans cette passe | non réexécutée | absence de campagne redondante ; ne pas revendiquer un GREEN global |
| Capacités métriques/rimes françaises réelles | UNRESOLVED / RESOURCE_MISSING | pas de validation positive | fixtures d'interface exclues des affirmations de couverture réelle |

Les 37 contrôles nouveaux distinguent corpus réel et fixtures : provenance des
notes et expression exacte, absence de métaphore imposée, conservation des
alternatives, entrée liée au texte, sources/IDs/contextes invalides rejetés,
segmentation vide et excès de variantes refusés, schwa/liaison ouverts, annotation
partielle, comptes mixtes, contraintes conditionnelles et immuabilité P5.

Les 33 premiers tests sont un résultat intermédiaire conservé dans le présent
journal, pas une preuve finale distincte dont le XML aurait été archivé. Les XML
de `targeted/` et `combined/` correspondent au code final, 37 et 129 contrôles.
Les échecs de développement de la **première passe P6** restent dans leurs preuves
originales ; ils n'ont pas été supprimés ou attribués à cette réconciliation.

Le gate réutilise les gardes P5 : corpus et métadonnées contrôlés, SQLite readonly,
réseau/subprocess/sessions privées interdits, écritures limitées au répertoire
de preuves de la passe. Gardes finales : **0 réseau / 0 subprocess / 0 écriture
hors artefacts / 0 lecture privée**, quatre connexions SQLite readonly.
Les imports applicatifs sont internes au clone.

La revue indépendante a confirmé **huit groupes de propriétés PASS** dans un
processus séparé : partition conditionnelle sans fausse rime, variantes, couverture
partielle, contexte ouvert, schwa diacritisé, entrées malformées, P5 préservé et
usage documentaire réel. Gardes : 0 réseau, 0 subprocess, 0 écriture, 0 lecture
privée ; deux connexions SQLite readonly. Script exact et sortie conservés dans
`independent_probe.py` et `independent.json` à la racine des nouvelles preuves.

Une première sonde indépendante a rencontré un défaut de son propre guard : il
refusait une URI native pourtant readonly. Le nouveau runner héritait de la même
limitation. Son correctif accepte seulement le chemin exact du corpus ou son URI
exacte `?mode=ro`, rejette les autres URI/queries et force toujours query_only.
Le runner historique n'a pas changé. Une **seule réexécution combinée justifiée**
par ce correctif donne de nouveau 129/0 ; le XML précédent est conservé sous
`before_uri_guard.xml`. `combined/cold_path.json` confirme les sondes à froid de
l'URI exacte et de l'analyse native avant collection. Aucune source P6 n'a changé
depuis la vérification ciblée finale 37/0.

Commandes reproductibles, depuis la racine et l'environnement déjà présent :

```powershell
& .\.venv\Scripts\python.exe -B .\tools\validate_brody_p6_reconciliation_offline.py --targeted
& .\.venv\Scripts\python.exe -B .\tools\validate_brody_p6_reconciliation_offline.py
Get-Content -Raw .\docs\evidence\p6_public_20261105\p6_reconciliation_20261105\independent_probe.py | & .\.venv\Scripts\python.exe -B -
```

Le nouveau runner écrit dans `docs/evidence/p6_reconciliation_20261105/targeted`
ou `combined`. Le runner antérieur et ses preuves restent conservés ; ne pas le
relancer pour régénérer silencieusement les sorties historiques.

P1–P5 : aucun fichier source ni test historique modifié. La projection P5, ses
opérateurs et la frontière sont transportés intégralement. `git diff --exit-code
HEAD` sur grammaire, primitives, communication, déchiffrage, opérateurs,
periphery/language, script d'ingestion et tests P5 est nul. Le port phonétique
ne modifie ni frame, ni contraintes grammaticales, ni contexte de dialogue.

## 6. Fichiers et reprise

Modifiés dans cette passe :

- `app/semantic/lattice/expressive_structures.py` : raccordement optionnel et notes d'usage sourcées.
- `docs/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P6_20261105.md` : addendum de réconciliation.

Ajouts :

- `app/semantic/lattice/verse_evidence.py` : validation et calculs conditionnels d'annotations.
- `tests/test_p6_resource_reconciliation.py` : 37 contrôles.
- `tools/validate_brody_p6_reconciliation_offline.py` : runner ciblé/combiné distinct.
- Le présent rapport et `docs/evidence/p6_reconciliation_20261105/`.

La liste de fichiers P6 de la première passe n'est pas un nouveau lot réappliqué :
son module est prolongé ; ses tests, runner et preuves restent intacts. Les SHA
finales et comparaisons au checkpoint figurent dans `final_verification.json`.
Pour une reprise, partir de ce checkpoint et des sources locales actuelles,
jamais de HEAD pour écraser le P6 non commité. Aucun état mémoire n'a été écrit.

## 7. Statuts finaux sans réduction du contrat

| Domaine | IMPLEMENTED | TESTED_PASS | UNRESOLVED / RESOURCE_MISSING / NOT_TESTED |
|---|---|---|---|
| Phonétique | contrat et port d'annotations exactes | gardes et alternatives sur fixtures | ressource française authentifiée absente ; transcription réelle non démontrée |
| Syllabes | décompte des segmentations fournies | variantes conservées | syllabification automatique et orthographique non implémentées |
| Métrique | distinction explicite et UNKNOWN | refus de faux PASS | règles e caduc/élision/diérèse/synérèse non raccordées |
| Rimes | égalité conditionnelle des noyaux/codas fournis | schémas de terminaisons sur fixtures | rime et schéma français établis non démontrés |
| Comparaisons | base P6 conservée | anciens contre-exemples repassés | rattachement précis et propriété commune généralement ouverts |
| Usage figuratif lexical | marques et expression documentaire exacte | corpus réel, offsets et contre-exemples | interprétation contextuelle et sous-type non sélectionnés |
| Oppositions | interface antérieure conservée | absence d'invention vérifiée | antonymes français structurés absents de la DB ; archives brutes manquantes |
| Idiomes et autres figures | provenance lexicale conservée | données multiples préservées | classement positif général non démontré |
| Composition | lignes, répétitions et annotations conditionnelles | PASS/FAIL/UNKNOWN contrôlés | conformité métrique/poétique réelle non établie ; aucun générateur |

La complétion partielle corrige l'inventaire antérieur : **des indications d'usage
figuré existent réellement dans les définitions locales**. Elle ne retrouve pas
de ressource sonore exploitable ni le réseau sémantique non ingéré. La prochaine
dépendance est la disponibilité de ressources sources autorisées, puis leur
contrat de consommation P6 ; aucun téléchargement ni reconstruction du corpus
épinglé n'a été réalisé. Ces dépendances n'ont pas bloqué les améliorations
indépendantes ci-dessus.

**P0–P5 PRESERVED — P6-A PARTIAL — P6-B PARTIAL — P6 OVERALL PARTIAL — P7_NOT_STARTED.**

STOP après rapport — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE.
Aucun KX108/Studio/SENS/mémoire canonique modifié, aucun POST, redémarrage,
commit, push, merge, reset ou téléchargement externe.
