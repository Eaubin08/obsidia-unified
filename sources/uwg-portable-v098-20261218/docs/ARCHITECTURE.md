# Architecture technique cible — V0.1

**Statut : spécification, pas inventaire du code existant.**

## Topologie

```mermaid
flowchart TD
    CLI["CLI / SDK / HTTP"] --> E["Entrée canonique"]
    E --> R["Runtime central / Orchestrateur"]
    R --> A["Acquisition autorisée"]
    R --> C["Cognition & synthèse"]
    R --> V["Vérification & revue"]
    R --> G["Graphe universel"]
    R --> M["MemoryGateway natif"]
    A --> C
    C --> V
    V --> G
    G <--> M
```

Le graphe est un modèle relationnel de connaissances. La mémoire native gère la conservation, la récupération, la consolidation, les représentations et l'oubli. Aucun des deux ne remplace automatiquement l'autre.

## Packages cibles

- `runtime/` : moteur, orchestration, cycle de vie, événements, capacités.
- `contracts/` : messages, connaissances, preuves, provenance, erreurs.
- `acquisition/` : registre, sélection, API/HTTP, extraction et tampons temporaires.
- `cognition/` : extraction, analyse, hypothèses, transversalité, contradictions.
- `synthesis/` : plans, synthèses multisources, alignement des preuves, exports.
- `graph/` : nœuds, arêtes, hyperrelations, dimensions, traversée, temporalité, persistance.
- `memory/` : passerelle, adaptateurs natifs, récupération, consolidation, oubli.
- `navigation/` : chemins, utilité constatée, orientation de recherche.
- `verification/` : preuves, corroboration, compatibilité, conflit, promotion locale.
- `domains/` : traductions spécialisées d'un même contrat.
- `models/` : fournisseurs facultatifs et composants déterministes.
- `governance/` : permissions, revue humaine, journal de décisions.
- `integrations/` : SDK, protocole public et API facultative.

## Cycle cible

`REQUEST → RUNTIME → MEMORY_LOOKUP → (ACQUISITION si besoin) → COGNITION → SYNTHESIS → VERIFICATION → GRAPH/MEMORY → RESPONSE`.

Chaque étape transporte un identifiant de requête, un contexte, des références de provenance, des statuts explicites et des erreurs typées.

## Dépendances proposées

Python, Pydantic, HTTPX, extraction HTML/PDF, SQLite pour journal et métadonnées, bibliothèque d'algorithmes de graphe si justifiée, API HTTP facultative et pytest. Sélection et versions à confirmer lors de la construction. Ni Graphiti ni Neo4j ne sont imposés.

## Convergence native

Une nouvelle capacité s'enregistre dans le même registre et accepte les mêmes contrats. L'ajout d'un domaine ne crée ni nouveau runtime ni mémoire parallèle. Les intégrations futures à Brody, KX108 ou OS0–OS4 se font par adaptateurs et contrats, sans les rendre nécessaires au démarrage.


## Fronti?re UWG / Brody

UWG fournit les objets canoniques du monde, leurs identit?s, relations, conditions, provenances et r?visions, ainsi que des primitives enregistr?es de recherche, transformation, m?moire, acquisition et v?rification structurelle. Brody reste responsable des objectifs cognitifs, de la s?lection des dimensions et m?thodes, de la r?orientation, de l?apprentissage et de la composition de r?solution.

Les ex?cuteurs UWG exposent leurs entr?es, pr?conditions, sorties et refus au contrat appelant. Une politique de r?orientation transmise par Brody peut classer les alternatives; UWG n?en certifie pas l?autorit?. Les ex?cutions conservent leurs r?sultats comme candidats sourc?s ou transformations calcul?es et ne deviennent ni une preuve scientifique ni une politique cognitive UWG.
