# Familles de capacités — matrice de référence

| Famille | Rôle | État au 1er décembre 2026 |
| --- | --- | --- |
| Runtime | Entrée canonique, orchestration, registre | SPECIFIED |
| Contrats | Messages et modèles partagés | SPECIFIED |
| Acquisition | API, HTTP, documents, images, lecture autorisée | SPECIFIED |
| Cognition | Entités, concepts, méthodes, contexte | SPECIFIED |
| Synthèse | Représentations, multisource et transversale | SPECIFIED |
| Graphe | Nœuds, relations, hyperrelations, persistance | SPECIFIED |
| Mémoire native | Récupération et adaptateurs | DISCOVERY_REQUIRED |
| Navigation | Chemins et utilité constatée | SPECIFIED |
| Vérification | Preuves, contradiction, compatibilité | SPECIFIED |
| Révision | Versions, correction, oubli | SPECIFIED |
| Gouvernance locale | Permission, revue humaine, journal | SPECIFIED |
| Intégrations | CLI, SDK Python, HTTP facultatif | SPECIFIED |

Ce tableau indique uniquement le **périmètre de conception**. Aucun `IMPLEMENTED` ni `TESTED_PASS` ne doit être déduit de la présence d'un document.

## Scénarios de recette

- Livre accessible : concepts, méthodes, synthèse sourcée.
- Histoire : objet archéologique, chronologie, provenance.
- Image : propriétés et relations spatiales.
- Mathématiques : méthode et hypothèses.
- Physique : compatibilité d'un transfert entre domaines.
- Conflits : affirmation contestée et preuves divergentes.
- Mémoire : stockage, récupération et révision.
- Navigation : évolution de l'utilité des chemins.
- Autonomie : démarrage sans Obsidia.
- Contrats : cohérence CLI, SDK et API.

La campagne globale doit être exécutée après la passe de construction. Les erreurs, blocages et composants natifs manquants doivent être exposés sans PASS simulé.
