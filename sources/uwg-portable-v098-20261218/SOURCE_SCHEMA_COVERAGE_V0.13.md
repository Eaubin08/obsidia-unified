# Source schema coverage V0.13

| Schéma | État | Opérations exercées | Limite |
|---|---|---|---|
| Wikidata entity search/claims | TESTED_PASS synthétique | Identifiants Q/P, alias/labels, rang, qualificateurs, références attribuées | Pas de vérification indépendante des statements |
| GBIF species match v1/v2 | TESTED_PASS synthétique et live v2 | Taxon candidat, rang/statut, observation de match et origine | Ne représente pas les occurrences ou l'écologie |
| OpenAlex works | TESTED_PASS synthétique et live | Travaux, DOI, auteurs et métadonnées | Ne représente pas les résultats scientifiques |
| Crossref works | TESTED_PASS synthétique et live | DOI, titres, références bibliographiques | Citation ≠ confirmation |
| NASA EONET | TESTED_PASS synthétique | Événement, catégorie, géométrie/date | Cause non inférée |
| NCBI ESearch | TESTED_PASS synthétique | Identifiants de résultat et chemins de champs transport | Aucun appel live dans cette passe |
| Europe PMC | PARTIAL | Schéma et abstract fixture | Appel live a time-out |
| JSON-LD générique | TESTED_PASS synthétique | Nœuds et arêtes non résolues, sans déréférencement de @context | Sémantique des prédicats à mapper |
| JSON/XML/CSV inconnu | PARTIAL | Parsing transport disponible, aucune promotion domaine automatique | Nécessite un schéma enregistré |

Les champs bruts transitent en mémoire de requête; le pipeline conserve des représentations typées et métadonnées, pas le corps externe brut.
