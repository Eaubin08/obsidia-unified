# Brody Native Editorial V2 — validation hors réseau

Mode APPLY ; couche CONNECTORS / cognition, langage et éditorial ; risque MEDIUM.
Date : 23 octobre 2026. Autorité : KX108_ONLY. Aucun writer mémoire autorisé.

## Verdicts et portée

| Verdict | Résultat |
|---|---|
| EDITORIAL_V2_COMPOSITION | IMPLEMENTED, appel explicite `compose_native_editorial(brief, version='V2')` |
| NATIVE_AUTHORSHIP_PRESERVED | PASS hors réseau, opérations et réalisation Brody ; aucun modèle appelé |
| EDITORIAL_QUALITY_COMPARISON | AMÉLIORATION PARTIELLE MESURÉE, jugement rédactionnel humain restant |
| FACTUAL_BOUNDARY_PRESERVED | PASS des tests négatifs ; aucune vérification factuelle indépendante nouvelle |
| PROVENANCE_PRESERVED | PASS, proposition → réalisation → phrase, plan et inconnues conservés |
| REGRESSION_RESULTS | 191 PASS / 8 FAIL historiques / 0 ERROR sur les suites après patch |
| STUDIO_V1_BASELINE_UNCHANGED | YES, fichiers Python Studio et 1 535 fichiers déployés vérifiés |

**Aucun GREEN global.** Les huit échecs historiques ont été reproduits avant
le patch (39 PASS / 8 FAIL), puis sur les mêmes tests après le patch
(39 PASS / 8 FAIL), avec les mêmes identifiants d'échec. Ils ne sont pas corrigés
ni masqués par V2. Les deux autres suites donnent **44 PASS V2** et
**108 PASS V1 / public / C275 / contrôles**, sans nouveaux échecs persistants.
Le baseline avant patch n'est pas ajouté une seconde fois au total après patch.

## Modifications ciblées

Deux fichiers existants modifiés :

- `apps/obsidia_api/brody_editorial_composition.py` : `_operations` et
  `_select_and_plan` gardent leurs appels V1 historiques ; V2 réutilise leurs
  opérateurs via `_v2_operations` et `_v2_select_and_plan`. La version V1 reste
  le défaut. Le validateur recalcule la version explicite du même compositeur.
- `apps/obsidia_api/brody_true_voice_adapter.py` : port de réalisation existant
  étendu par `_realize_brody_editorial_v2`. Conjugaison et formes interrogatives
  restent déléguées à `realize_semantic_relation`, sans modifier ce module FR/EN.

Ajouts : `tests/integration_cognition/test_brody_editorial_v2.py` et ce rapport.
Les tests V1 existants sont inchangés, y compris leurs exigences de quatre
paragraphes et de réalisation au conditionnel. Aucun nouveau compositeur
parallèle, parser, corpus, service ou infrastructure n'est créé.

Le plan V2 distingue problème du lecteur, idée principale, explication,
illustration facultative et conclusion. Chaque étape référence ses
propositions et les dépendances antérieures. L'explication prolonge l'idée dans
le même bloc ; l'absence d'une proposition d'exemple supprime réellement cette
étape et modifie le découpage. Le test utilise une ablation contrôlée de candidat,
pas une compréhension démontrée d'une instruction « sans exemple ».

## Réalisation et frontière factuelle

V2 distingue actes et statut de connaissance :

- QUESTION → interrogatif, aucun fait établi.
- ADVICE → impératif, recommandation consultative, pas assertion descriptive.
- ILLUSTRATION → conditionnel, hypothèse explicitement introduite comme exemple.

L'accroche reprend objectif, objet, contrainte budgétaire et projection d'audience
du brief reconnu. Une audience non prise en charge produit zéro candidat ;
aucune provenance d'audience inconnue n'est fabriquée. Le vocabulaire et
l'audience restent bornés aux petites entreprises, à l'IA et au gain de temps.

La réalisation coordonne des conseils de même agent, famille et portée ;
le complément de portée « avant tout usage » est partagé une seule fois sans
supprimer relire ou vérifier. Les transitions sont des opérations rhétoriques
fermées (« Par exemple », « Avant de poursuivre »), sans causalité de bénéfice
ni chiffre inventé. Toute phrase possède ses identifiants de propositions et
de réalisations, ses opérations natives et son empreinte.

Les trois inconnues et le snapshot de préraisonnement sont identiques entre
V1 et V2. C273, C274, C275, B8, le kernel et les corpus ne sont pas modifiés.
HOLD/BLOCK, les contradictions, les concepts essentiels non résolus et
l'indisponibilité lexicale maintiennent le refus. Les textes Qwen, documents
auto-déclarés vérifiés et posts préécrits fournis restent exclus de la rédaction.
`MEMORY_WRITE_HOLD`, `human_review_required=true` et
`publication_permitted=false` restent obligatoires.

## Comparaison mesurée

Le brief est exactement celui du premier essai réel. V1 reproduit octet pour
octet le texte de référence, sans réécriture manuelle. Les deux brouillons
ci-dessous sont lus directement dans les artefacts des tests.

| Mesure descriptive | V1 | V2 |
|---|---:|---:|
| Débuts de phrase répétés, premier token | 3 | 0 |
| Propositions au conditionnel | 6 | 1 |
| Conseils à l'impératif | 0 | 5 |
| Propositions interrogatives | 0 | 1 |
| Modalités distinctes | 1 | 3 |
| Mots, découpage par espaces | 68 | 75 |
| Moyenne de mots par phrase | 11,33 | 12,50 |
| Maximum de mots par phrase | 18 | 20 |
| Inconnues conservées | 3 | 3 |
| Marqueurs `is_world_fact_established=true` | 0 | 0 |

Le dernier compteur lit les flags du réalisateur : ce n'est **pas** une preuve
indépendante de vérité ou d'absence de toute assertion implicite. Les contrôles
de non-promotion et la nature consultative des relations sont testés séparément.
La lisibilité n'est pas objectivement démontrée meilleure : les phrases sont
un peu plus longues. L'accroche explicite l'objectif ; la conclusion demande
une comparaison liée à celui-ci. Leur pertinence et leur force persuasive
restent à juger humainement.

**Limite qualitative importante :** le contenu sémantique reste largement celui
des opérateurs consultatifs V1. La coordination, le plan et les modalités
améliorent l'expression ; ils n'ajoutent pas une argumentation documentaire ou
une compréhension générale du monde. Les compléments lexicaux réutilisés sont
des fragments natifs prédéfinis du domaine. Aucun paragraphe complet, publication
préécrite ou formule marketing sélectionnée en remplacement n'est stocké ;
le système reste néanmoins déterministe et borné. Il ne faut pas confondre
cette amélioration stylistique avec une créativité générale démontrée.

## Contrôles de généralisation et régression

Les contrôles couvrent budget différent, absence de géographie, géographie
différente, sujet essentiel inconnu, domaine non supporté, refus, contradictions,
provenance falsifiée, absence de plan, fait non vérifié, Qwen rédacteur, portées
incorrectes et corpus indisponible. Les formes FR et EN du réalisateur existant
sont testées ; la composition d'un brief anglais V2 n'est pas démontrée.

Le changement budgétaire modifie réellement les relations et le texte. Le
changement Ardennes → Sedan conserve volontairement le brouillon générique et
modifie sa provenance et ses inconnues : aucune adaptation géographique n'est
revendiquée. L'ablation d'un candidat d'exemple modifie le plan et les paragraphes.

Deux échecs intermédiaires ont été conservés dans les artefacts : un compteur
initial de répétitions incluait le verbe et masquait le sujet répété ; sa mesure
a été corrigée, sans changer le critère figé. Une régression V1 transmettait un
nouveau keyword à un port historique ; l'appel V1 initial a été rétabli, sans
modifier son test. Les résultats finaux ci-dessus proviennent des exécutions
réelles après ces corrections.

Les runners refusent réseau, subprocess et écritures hors artefacts ; SQLite
est forcé en lecture seule. V2 : zéro tentative réseau/écriture interdite. Les
tests publics V1 ont rencontré neuf tentatives Graphiti et neuf tentatives
d'écriture hors artefacts, toutes bloquées ; la suite historique en a rencontré
six d'écriture, également bloquées. Les self-pipes Windows d'asyncio sont un
mécanisme de test local, pas des appels HTTP applicatifs. Aucun POST, appel Qwen,
redémarrage, commit, push ou publication effectué pendant cette passe.

## Compatibilité et arrêt

V2 est volontairement **opt-in hors réseau**, pas une activation du responder
public. La frontière publique retourne HOLD pour un snapshot V2 avec
`EDITORIAL_VERSION_NOT_PUBLICLY_BOUND` : elle ne doit pas le présenter sous
un libellé V1. Le déploiement Studio, son manifeste, ses fichiers Python et sa
baseline restent inchangés. Aucune identité de service n'est renouvelée et
aucun essai runtime V2 n'est réalisé.

Une seule prochaine action proposée : **évaluer humainement le brouillon V2
avant toute décision de raccordement public explicite**. Aucun chantier suivant
n'est lancé automatiquement.

## Brouillons générés côte à côte

| V1 — essai réel de référence | V2 — génération native hors réseau |
|---|---|
| Une petite entreprise commencerait par une seule tâche répétitive, avec un budget plafonné. | Est-ce que votre équipe peut gagner du temps avec l’IA sans gros budget ? |
| L’équipe choisirait une tâche chronophage et un résultat facile à relire. L’équipe relirait le brouillon avant tout usage. L’équipe vérifierait chaque information avant tout usage. | Commencez par une seule tâche répétitive, avec un budget plafonné. Choisissez une tâche chronophage et un résultat facile à relire. Relisez le brouillon et vérifiez chaque information avant tout usage. |
| Un premier essai avec l’IA porterait sur un brouillon de réponse à une demande récurrente, sans données privées. | Par exemple, un premier essai avec l’IA porterait sur un brouillon de réponse à une demande récurrente, sans données privées. |
| L’équipe comparerait le temps passé avec et sans assistance avant de poursuivre. | Avant de poursuivre, comparez le temps passé avec et sans assistance. |
