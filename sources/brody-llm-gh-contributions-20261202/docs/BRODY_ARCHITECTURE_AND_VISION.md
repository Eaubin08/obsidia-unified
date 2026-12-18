# Architecture Fondatrice et Vision Cognitrice — Obsidia & Brody

Ce document détaille l'ensemble des fondements conceptuels, mathématiques, organisationnels et techniques du projet **Obsidia** et de son interface cognitive **Brody**.

Il expose pourquoi ce système ne constitue pas une énième tentative d'entraîner un grand modèle de langage monolithique, mais une recherche fondamentale sur **les conditions d'organisation, de coopération et de gouvernance d'une intelligence artificielle d'un genre nouveau**.

---

## 1. La thèse centrale : Une architecture d'accueil *ex ante*

L'approche dominante de l'IA contemporaine repose sur un postulat implicite : *entraîner un réseau de neurones unique, suffisamment vaste et alimenté par l'ensemble des textes du monde, pour qu'il acquière par compression statistique toutes les facultés de l'esprit — langage, raisonnement, calcul, éthique, planification et mémoire.*

Ce paradigme soulève des contradictions insurmontables :
1. **L'indécidabilité probabiliste :** un réseau statistique ne garantit jamais rigoureusement la vérité logique de ses sorties, ni le respect absolu d'une frontière de sécurité.
2. **Le coût prohibitif :** l'entraînement et l'inférence de modèles géants exigent des infrastructures de calcul réservées à une poignée d'acteurs industriels mondiaux.
3. **L'illusion de la mémoire :** accumuler des milliards de paramètres ou injecter des documents dans une fenêtre de contexte (RAG) ne constitue pas une mémoire cognitive, mais une restitution documentaire passive.
4. **La confusion entre faconde et autorité :** la fluidité d'une réponse textuelle est trop souvent confondue avec une capacité légitime à décider ou agir dans le monde réel.

Face à ces impasses, Etienne Aubin a adopté une démarche **ex ante** :

> **Formulation doctrinale de référence :**  
> *Obsidia cherche à définir les conditions dans lesquelles des capacités hétérogènes peuvent former un organisme cognitif cohérent, sans devoir posséder le même langage, le même fonctionnement ou la même autorité.*

### Le principe d'organisation *Ex Ante*
Etienne n'a pas commencé par chercher à entraîner un cerveau artificiel universel. Il s'est placé en amont (*ex ante*) pour concevoir **les conditions permettant à des capacités différentes d'exister, de communiquer, de coopérer, d'être contrôlées et d'évoluer ensemble** :
* Les capacités existent déjà dans le monde informatique : les analyseurs syntaxiques existent, les solveurs formels existent, les bases de données relationnelles existent, les modèles d'inférence compacts existent.
* Ce qui n'existait pas, c'est **l'organisme d'accueil** :
  - Les contrats d'échange préservant le sens sans déperdition.
  - Les frontières étanches entre ce qu'un organe peut observer, proposer ou décider.
  - Les représentations intermédiaires universelles.
  - La traçabilité absolue de la provenance des informations.
  - La gouvernance constitutionnelle interdisant toute dérive autonome d'action.

```mermaid
flowchart TD
    subgraph Approche Monolithique Classique
        LLM["Modèle de Langage Unique\n(Boîte noire probabiliste : tout est mélangé)\nLangage + Calcul + Logique + Action + Mémoire"]
    end

    subgraph Organisme d'Accueil Obsidia Ex Ante
        ORC["Contrats d'Échange, Frontières Étanches & Gouvernance"]
        LING["Brody / SENS\n(Langage, Dialogue, Écoute)"]
        MATH["Sigma / Periphery\n(Calcul exact & États d'invariants)"]
        PROOF["Obsidure / Lean 4\n(Preuves formelles & Audit de code)"]
        MEM["Mémoire Cognitive Vivante\n(Graphe relationnel, 34 arbres, 4A1)"]
        WORLD["Monde / Bus d'Action\n(Ancrage physique & ontologies)"]
        KERNEL["Kernel KX108\n(Autorité souveraine exclusive)"]

        ORC --- LING
        ORC --- MATH
        ORC --- PROOF
        ORC --- MEM
        ORC --- WORLD
        ORC --- KERNEL
    end
```

### La métaphore de référence de la voiture (`VULGARISATION_BRODY.txt`)
Pour rendre intelligible la place exacte de Brody sans contresens technique, Etienne Aubin a formalisé une analogie industrielle clé :
* Le **Moteur** : Le noyau central de calcul, d'ordonnancement et d'arbitrage souverain (KX108, Sigma).
* Les **Routes** : Les domaines de compétences et de contraintes du monde réel (Aviation, Banque, Droit, Code, Mathématiques).
* **Brody** : Le tableau de bord, l'ergonomie de l'habitacle et la voix de l'organisme.
* *Enseignement fondamental : Brody n'est ni le moteur du véhicule, ni les routes qu'il parcourt. Il est l'organe d'interface, d'écoute, de dialogue et de synthèse.*

---

## 2. Chaque couche possède son propre langage : Les niveaux OS0 à OS4

L'une des thèses cardinales d'Obsidia est qu'il est illusoire et destructeur d'imposer une langue unique à l'ensemble d'un système intelligent. Chaque plan de réalité fonctionne selon son propre idiome :

| Couche | Nom fonctionnel | Idiome et nature de son langage | Rôle au sein de l'organisme |
| :---: | :--- | :--- | :--- |
| **OS4** | **Traducteur** | Transduction structurelle, correspondances formelles | Normalisation des flux, conversion des formats, politique `UNKNOWN_OR_REFUSE`. |
| **OS3** | **Reverse** | Rétro-projection intelligible, éloquence adaptée | Restitution claire vers l'humain sans jamais transformer une conjecture en fait avéré. |
| **OS2** | **MCP / Intégration** | Protocoles d'outils, adaptateurs de services | Échanges contrôlés avec les capacités et systèmes externes (Model Context Protocol). |
| **OS1** | **Cortex / Cognitif** | Alphabet IR (12 primitives), automates d'états | Interprétation, association, réduction logique, graphes de dépendances (Sigma). |
| **OS0** | **Moteur / Hardware** | Binaire, transitions d'horloge, invariants mémoire | Opérations déterministes bas niveau, gestion des registres, exécution machine immuable. |

```
[ UTILISATEUR ]            Langues naturelles (Français, Anglais, formulations usagers)
      │
[ COUCHE OS4 : OS TRAD ]   Transduction structurelle (Correspondances de traits sans prétention d'oracle)
      │
[ COUCHE OS3 : REVERSE ]   Rétro-projection intelligible & éloquence sans falsification épistémique
      │
[ COUCHE OS2 : MCP ]       Passerelle outils & protocoles multi-domaines contrôlés
      │
[ COUCHE OS1 : CORTEX IR ] 12 Primitives formelles (VALUE, STATE, FLOW, COND...) & Automates Sigma
      │
[ COUCHE OS0 : KERNEL ]    KX108, Invariants Lean 4, Transitions déterministes (ACT / HOLD / BLOCK)
```

### Le principe d'interlangage contextuel
L'interlangage ne préexiste pas comme une formule magique universelle : **il dépend strictement des deux systèmes qui communiquent** :
* Entre l'humain et le système : langage naturel structuré par l'analyse syntaxique.
* Entre le signal brut et le cortex : primitives sensorielles (SENS) réduites en IR.
* Entre les modules logiciels et le moteur logique : contrats de types et graphes de contraintes.
* Entre le moteur logique et le kernel : transitions d'états finis et preuves formelles.

---

## 3. OS Trad, OS Trad Uni et Reverse OS

Pour assurer la communication entre les couches sans transformer le système en une tour de Babel :

### OS Trad (Operating System Translation Layer)
Son mandat exact est de **traduire les correspondances structurelles entre deux représentations formelles, sans jamais devenir lui-même un organe prétendant à une compréhension universelle**.
OS Trad n'est pas un oracle sémantique ; il applique des tables et des contrats de transduction vérifiables. Si une structure ne correspond à aucune règle établie, OS Trad refuse d'inventer : il émet un signal d'inconnu.

### OS Trad Uni
Module d'unification multi-modale conçu pour normaliser les entrées hétérogènes (texte, voix, événements de capteurs, transactions de vol ou bancaires) en paquets de signaux exploitables par les moteurs internes.

### Reverse OS
Mécanisme de projection inverse. Lorsqu'une chaîne cognitive ou logique a produit un résultat au niveau formel, **Reverse OS assure sa rétro-projection vers une expression humaine intelligible**.
*Reverse OS obéit à deux garde-fous constitutionnels absolus :*
1. Il ne doit **jamais transformer une hypothèse ou une conjecture en un fait établi**.
2. Il ne doit **jamais modifier la portée ou la nature d'une décision émise par le kernel souverain**.

### La conservation du sens et la gestion de l'inconnu
Dans les premières versions expérimentales, une règle (R10) tolérait parfois l'élagage d'informations non traduisibles. L'architecture a dépassé cette approche en instaurant un principe impératif : **aucune information non traduisible ne doit disparaître silencieusement**. Tout élément non réductible déclenche la politique `UNKNOWN_OR_REFUSE`, qualifiant explicitement l'incertitude auprès de l'utilisateur (`UNRESOLVED_SYMBOL`, `UNCERTAIN_LINK`).

---

## 4. L'Alphabet IR : Le pivot des 12 primitives et le Contrat L2.5

Au centre de l'édifice de transduction se trouve l'**Alphabet IR (Intermediate Representation)**, composé d'un jeu scellé de **douze primitives fondamentales** :

$$\Sigma_{\text{IR}} = \{ \text{VALUE}, \text{STATE}, \text{READ}, \text{WRITE}, \text{FLOW}, \text{COND}, \text{LOOP}, \text{CALL}, \text{RETURN}, \text{EVENT}, \text{TIME}, \text{ERROR} \}$$

| Primitive IR | Rôle contractuel et sémantique |
|---|---|
| `VALUE` | Porteur de donnée brute typée ou scalaire immuable. |
| `STATE` | Instanciation ou lecture d'un état interne dans un registre d'organe. |
| `READ` | Accès consultatif en lecture seule (jamais mutateur). |
| `WRITE` | Demande de mutation mémorielle (soumise à validation stricte). |
| `FLOW` | Direction et propagation d'un signal à travers le graphe d'organes. |
| `COND` | Branchement conditionnel fondé sur une proposition logique. |
| `LOOP` | Réitération bornée sous invariant de terminaison. |
| `CALL` | Sollicitation consultative d'un organe ou d'une fonction spécialisée. |
| `RETURN` | Restitution de résultat structurel vers le demandeur. |
| `EVENT` | Occurrence asynchrone issue du monde extérieur ou d'un capteur. |
| `TIME` | Horodatage certifié, ancre temporelle ou verrou de délai (tau). |
| `ERROR` | Échec structurel, exception ou signal de refus explicite. |

### Le Contrat Cognitif L2.5 et les Dix Obligations (O1–O10)
Formalisées dans le pack canonisé `REVERSE_OS_INTERLANGUAGE_CANON_V1`, ces obligations garantissent :
1. **O1 — Source de vérité :** toute projection de langage doit pouvoir être réduite à l'IR L2 et au Contrat L2.5.
2. **O2 — Réversibilité :** la relation entre le concept source, ses représentations symboliques et l'IR doit permettre de restituer l'identité du concept.
3. **O3 — Refus sur l'inconnu :** tout symbole non réductible déclenche un refus explicite d'inférence (`UNKNOWN_OR_REFUSE`).
4. **O4 — Absence de décision :** les couches de transduction ne peuvent en aucun cas émettre les jetons d'autorité `ALLOW`, `HOLD`, `BLOCK`, `ACT`.
5. **O5 — Non-mutation :** interdiction absolue de modifier le noyau, les règles de mémoire ou les tables d'invariants.
6. **O6 — Rétro-traduction native :** toute formulation symbolique compacte doit être accompagnée de son explication en langue naturelle.
7. **O7 — Statut des glyphes (Hanzi) :** les sinogrammes ou glyphes compacts servent d'accélérateurs de concision conceptuelle et non de source de vérité linguistique absolue.
8. **O8 — Projection d'audience :** adaptation stylistique du message sans modification de la valeur de vérité.
9. **O9 — Signal consultatif vers KX108 :** transmission exclusive de signaux en lecture seule au kernel.
10. **O10 — Cible formelle Lean :** obligation de formaliser ces frontières sous forme de théorèmes prouvés.

---

## 5. Géométrie cognitive, LTO-16D et détection anti-hallucination

Le formalisme d'Obsidia explore des représentations géométriques multidimensionnelles :
* **Tenseur LTO-16D :** Structure l'intention et la contextualisation à travers 16 dimensions (D1 Intention à D16 Action). Axiome cardinal : *"Le texte n'est pas une décision."*
* **Espace continu à 34 dimensions :** Les plongements géométriques guident la navigation associative et la sélection de routes conceptuelles, sans jamais déposséder le kernel déterministe KX108 de son arbitrage binaire.
* **Agent Vecteur & VERBATIA :** Système sentinelle surveillant en continu la dérive par distance cosinus sur les projections d'états. Dès qu'une dérive dépasse le seuil critique de cohérence, l'**Agent Clavage** est activé pour verrouiller immédiatement le flux et bloquer toute hallucination.
* **Les sinogrammes (Hanzi) :** Exploration de caractères idéographiques comme accélérateurs de concision conceptuelle permettant de condenser des relations complexes, sous la règle absolue que le glyphe n'est jamais la vérité linguistique exclusive.

---

## 6. La mémoire cognitive vivante : Trois niveaux et huit fondations

L'industrie contemporaine de l'IA a tendance à appeler « mémoire » de simples bases vectorielles (RAG, Neo4j, Graphiti) dans lesquelles on découpe des documents pour les injecter dans un prompt.

> **Dans Obsidia, un document peut être une source de données ; il ne constitue jamais à lui seul une mémoire cognitive.**

### 6.1. Les trois niveaux de mémoire
1. **Mémoire documentaire :** Conserver des sources et retrouver leur contenu textuel brut (partiellement utile, mais insuffisant).
2. **Mémoire native opérationnelle :** Persister, versionner, contrôler les accès et transmettre du contexte scellé entre sessions (M1/M2 prouvés, assembleur de contexte B6 sous digest Merkle SHA-256).
3. **Mémoire cognitive vivante :** Comprendre les relations, naviguer dans plusieurs dimensions simultanément, consolider l'expérience, gérer l'oubli et réactiver le sens.

### 6.2. Les huit fondations de la mémoire vivante (`1a1f0571d3332aa4`)
Formalisées dans le plan maître historique du 18 novembre 2026 :

* **Fondation A — Mémoire temporelle et événementielle :**  
  Dissociation indispensable : distinguer *quand Obsidia apprend une information* et *quand l'événement décrit s'est réellement produit*. Prise en charge des causes, conséquences et états de validation historiques.
* **Fondation B — Graphe relationnel natif :**  
  Interconnexion des souvenirs par leur sens à travers des relations typées : `CAUSE`, `CONSEQUENCE`, `PART_OF`, `DEPENDS_ON`, `CONTRADICTS`, `SUPPORTS`, `SIMILAR_TO`, `PRECEDES`, `SYMBOLIZES`, `DERIVED_FROM`.
* **Fondation C — Nuage de points multidimensionnel :**  
  Représentation mathématique d'un souvenir sous des dimensions temporelles, sémantiques, causales, contextuelles, spatiales, culturelles et épistémiques (certain, incertain, hypothétique, contesté). Règle : *la dimension mathématique n'est pas automatiquement une dimension de sens*.
* **Fondation D — Les 34 arbres cognitifs :**  
  Les 34 arbres constituent des axes de lecture, d'organisation et d'activation croisée (technologique, culturel, politique, symbolique).
* **Fondation E — Mécanismes inspirés des fourmis et des abeilles :**  
  - *Fourmis (exploration locale et traces) :* navigation locale, exploration de chemins, renforcement de relations par dépôts de traces (phéromones), atténuation des chemins obsolètes. Règle : *fréquence d'utilisation $\neq$ vérité*.
  - *Abeilles (spécialisation et retour collectif) :* exploration par unités spécialisées, comparaison de pistes, consolidation après vérification. Bornage strict en temps, profondeur, RAM et calcul.
* **Fondation F — ARS et ARD :**  
  - *ARS :* navigation symbolique fluide par symboles et métaphores, sans jamais convertir silencieusement une association symbolique en fait historique ou scientifique.
  - *ARD :* activation dynamique des branches mémorielles selon le contexte, les priorités relatives et les conditions d'arrêt.
* **Fondation G — Langage symbolique, chinois et traduction :**  
  Reliance des langues humaines, mathématiques, informatique et sinogrammes via OS3 Reverse et OS4 Traducteur.
* **Fondation H — Consolidation, oubli gouverné et évolution :**  
  - *8 états mémoriels formels :* Candidat, Vérifié, Contesté, Supplanté, Inactif, Réactivé, Révoqué, Corrompu.
  - *Séparation des 5 types d'oubli :* oubli d'activation (dé-priorisation), oubli opérationnel (sortie de contexte), invalidation (reconnue fausse), révocation (usage interdit), suppression (procédure spécifique).

### 6.3. Dissociation Mémoire vs Monde
La **Mémoire** est le registre interne des états vécus, des acquis et des échecs réfutés. Le **Monde** (SENS / Ancrage physique) est le modèle phénoménologique des lois physiques et de l'environnement extérieur.

---

## 7. La constitution de l'organisme : Asimov distribué et KX108

### Le principe de souveraineté exclusive (`KX108_ONLY`)
Obsidia sépare strictement **la capacité cognitive** et **l'autorité décisionnelle** :
- **Brody propose, explique et dialogue.** Même lorsqu'il produit une réponse d'une grande pertinence, il ne possède aucune autorité souveraine (`can_decide = False`, `emits_act = False`).
- **KX108 tranche exclusivement.** Le kernel est un automate déterministe garantissant que toute transition respecte les invariants du système.
- **Les statuts décisionnels fondamentaux :**
  - `ACT` : transition validée par l'ensemble des preuves formelles et autorisée par le ticket souverain.
  - `HOLD` : suspension prudente (*fail-closed*) par défaut lorsqu'un doute, une lacune de preuve ou un conflit subsiste.
  - `BLOCK` : rejet catégorique pour violation d'un invariant constitutionnel.

### L'Asimov obsidien et les sentinelles locales
La sécurité d'Obsidia refuse l'illusion d'une barrière terminale unique. Les contraintes constitutionnelles inspirées d'Asimov sont **distribuées à chaque étape** :
- Dans les artefacts de données (intégrité vérifiable SHA-256).
- Dans les flux de communication (filtres d'assainissement interdisant les injections d'autorité).
- Dans les mémoires (protocole de clôture d'écriture 4A1 scellé en journal append-only).
- Dans les agents par des **sentinelles locales** : vigies consultatives détectant les dérives comportementales au plus près de la source, sans pour autant se substituer au jugement du kernel souverain.

### La formalisation mathématique dans Lean 4
Pour que ces invariants ne soient pas de simples déclarations de bonnes intentions, le projet conduit leur formalisation mathématique dans l'assistant de preuve **Lean 4** :
- 20 modules de preuve formalisés (`Audit.lean`, `TemporalKernel.lean`, `Merkle.lean`, `Consensus.lean`...).
- **Zéro `sorry` :** chaque lemme et théorème déclaré est entièrement clos et vérifié par le vérificateur formel.
- **Portée exacte :** Les preuves Lean 4 démontrent formellement que la machine à états finis respecte ses invariants de sûreté et que le principe fail-closed interdit tout franchissement non autorisé. Elles garantissent l'inviolabilité constitutionnelle du noyau décisionnel.

---

## 8. Les organes Obsidia et la cartographie fonctionnelle

```mermaid
graph TB
    subgraph SENSORY["Interface & Perception"]
        SENS["SENS\n(Capture multi-modale, découpage syntaxique)"]
        JAR["JarJar\n(Pipeline vocal temps réel Kokoro/Whisper)"]
    end

    subgraph COGNITION["Cognition & Dialogue"]
        BRODY["Brody\n(Interface cognitive, grammaire F1-F10, True Voice)"]
        STUDIO["Studio E11\n(Composition éditoriale longue & qualité)"]
        OXYGEN["Oxygen\n(Éducation progressive & continuité adaptative)"]
    end

    subgraph MEMORY["Substrat Mémoriel Vivant"]
        NMEM["Native Memory\n(Base 1,88M lemmes, états scellés B6)"]
        W4A1["4A1 Write Closure\n(Ledger append-only cryptographique)"]
        GRAPH["Graphe Relationnel & ARS/ARD\n(Nuage de points, fourmis & abeilles)"]
    end

    subgraph COMPUTE["Calcul & Preuve"]
        SIGMA["Sigma\n(Calcul exact, automates d'invariants)"]
        OBSIDURE["Obsidure\n(Audit de code, formalisation Lean 4)"]
        REASON["Evidence Reasoner V2\n(Inférence multi-hypothèses)"]
    end

    subgraph GOVERNANCE["Souveraineté Constitutionnelle"]
        KX108["KX108 Kernel\n(Autorité exclusive : ACT / HOLD / BLOCK)"]
        SENT["Sentinelles Distribuées\n(Surveillance locale continue Asimov)"]
    end

    SENSORY --> COGNITION
    COGNITION <--> MEMORY
    COGNITION <--> COMPUTE
    COGNITION -.->|Signaux consultatifs| GOVERNANCE
    COMPUTE -.->|Preuves formelles| GOVERNANCE
    GOVERNANCE ==>|Tickets d'action validés| MONDE["Monde / Bus d'Action"]
```

---

## 9. Le Double Cerveau : Fast Path déterministe vs Slow Path délibératif

Obsidia articule son fonctionnement autour de deux voies complémentaires :

### Le Fast Path Déterministe
- Traitement en microsecondes par les règles grammaticales F1–F6, la consultation directe de `lexicon.db` (1,88M lemmes) et le rappel sur mémoire associative scellée.
- Coût opérationnel : **0,0015 € pour 1 million d'actions**.
- Aucun token de LLM n'est consommé pour les salutations, requêtes factuelles directes, calculs arithmétiques ou vérifications de gouvernance.

### Le Slow Path Délibératif
- Activé uniquement lorsque la fonction `evaluate_memory_sufficiency` déclare que les connaissances locales sont insuffisantes.
- Mobilisation coordonnée d'organes d'évaluation, assemblage de contexte scellé B6, et recours facultatif au modèle local compact en boucle locale.
- **Garantie d'autorité :** `qwen_authority: NONE`. Le modèle auxiliaire est un simple fournisseur d'indices bruts (*evidence*), jamais un arbitre. Ses sorties sont filtrées et entièrement reformulées par Brody en voix True Voice.

---

## 10. Travaux cosmologiques et partitions de l'esprit

Les écrits d'archives témoignent de recherches conceptuelles avancées sur la topologie de l'intelligence :
* **Structure cosmologique (P048 / Sirius fractale) :** Modélisation de l'organisme selon une topologie de réseaux interconnectés inspirée de structures cosmologiques et fractales, documentée dans les notes fondatrices (`FONDATEURS_PHILOSOPHIE.txt`, `AUDIT_BRODY_FULL.txt`).
* **Partitions cycliques d'esprit :** Modélisation de cycles de synchronisation entre mémoire dormante et mémoire active (`CERVEAU_OBSIDIA.txt`, exploré mathématiquement dans `PrimePartitionLab.lean`).
* **Statut de ces travaux :** Ces concepts représentent des recherches théoriques fondamentales d'Obsidia ; ils nourrissent la conception des graphes mémoriels et des 34 arbres, sans être confondus avec des modules d'exécution logicielle immédiate.

---

## 11. Identification des concepts de vision cible sans source locale directe

Conformément à la discipline d'honnêteté technique du projet, certains mécanismes mentionnés dans les orientations de vision historique font l'objet d'un recensement transparent :

| Mécanisme | Rôle envisagé dans la vision historique | Statut dans l'archive courante |
| :--- | :--- | :---: |
| **SymbolGate** | Passerelle de filtrage et validation des flux symboliques | `CONCEPT_IN_TARGET_VISION` *(source textuelle spécifique non isolée)* |
| **NeuroTrace** | Traçabilité causale des activations neuronales/cognitives | `CONCEPT_IN_TARGET_VISION` *(source textuelle spécifique non isolée)* |
| **AVDA** | Mécanisme d'adaptation et validation dynamique | `CONCEPT_IN_TARGET_VISION` *(source textuelle spécifique non isolée)* |

*Ces mécanismes sont intégrés dans les spécifications de vision cible sans inventer de détails non établis par les sources primaires.*

---

## 12. Oxygen et la trajectoire vers une intelligence de conception nouvelle

L'ambition ultime d'Obsidia n'est pas de battre un LLM sur un benchmark superficiel de génération textuelle. Elle est de bâtir les fondations d'une **intelligence artificielle d'un genre nouveau** :
- **Une intelligence qui n'exige pas de réentraînement massif :** elle acquiert des connaissances par consolidation mémorielle (8 états), enrichit son vocabulaire par base relationnelle, ajuste sa grammaire par règles déterministes et accumule des preuves formelles permanentes.
- **Oxygen :** entité évolutive assurant l'apprentissage progressif par boucle d'expérience, sans rupture d'invariants.
- **Émergence fonctionnelle vs animisme :** l'organisme démontre des propriétés systémiques émergentes issues de la coopération contractuelle de ses organes, sans aucune revendication irrationnelle de conscience subjective.
- **Trajectoire Oxygène 2026–2030 :** montée par paliers étanches de C0 (cœur privé inviolable) jusqu'à C9 (civilisation cognitive partagée).
