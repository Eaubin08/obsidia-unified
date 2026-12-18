# Règles de ce dépôt

Ce dépôt est **local et privé**. Il rassemble le travail d'Obsidia pour le rendre fonctionnel dans P1, étape par étape.

## Ce qui ne change jamais
- `KX108_ONLY=TRUE` : le noyau KX108 est la seule autorité. Ce dépôt ne décide rien.
- `KX108_AUTHORITY=UNCHANGED` : les sources du noyau entrent en **lecture seule**, gelées. Elles ne se modifient que sur ordre explicite d'Étienne.
- `SIGMA_AUTHORITY=CONSULTATIVE_ONLY`, `CONSTITUTION_MUTATION=FALSE`, `NO_CLIENT_REAL_EFFECT=TRUE`, `FREEZE/RELEASE/VOIE_B=HOLD`.
- **Aucun push**, aucune fusion dans un autre dépôt, aucun changement de visibilité sans accord explicite d'Étienne. Ce dépôt ne va jamais dans `obsidia-convergence` (public).
- **Aucun moteur dupliqué** : une capacité a un seul propriétaire dans `capabilities/`.
- **Aucun secret** : jetons, clés, fichiers OAuth n'entrent jamais ici.

## Les deux zones
| Zone | Contenu | Qui y écrit |
| --- | --- | --- |
| `sources/` | Instantanés rapatriés, un dossier par source, avec `MANIFEST.json` (provenance et SHA-256 de chaque fichier). | Uniquement `tools/import_source.py`. Jamais à la main. |
| `capabilities/` | La version fonctionnelle pour P1 de chaque capacité : testée, avec son adaptateur et son contrat. | Étienne et ses assistants, capacité par capacité. |

`python tools/verify_sources.py` doit toujours répondre « aucune dérive » : un fichier de `sources/` modifié à la main est une anomalie.

## Quand une capacité passe de `sources/` à `capabilities/`
1. Elle est importée par provenance (manifeste à l'appui).
2. Son propriétaire unique est fixé (`registry/CAPABILITIES.csv`).
3. Elle a des tests qui passent.
4. Elle est branchée à P1 par un contrat (adaptateur), jamais en contournant KX108.
5. La ligne du registre passe à `UNIFIED_STATUS=FUNCTIONAL_FOR_P1`.

## Reprise après un travail en amont
Si une source change dans le dépôt d'origine, on réimporte un nouvel instantané (nouveau dossier daté). Le registre garde l'empreinte d'origine de chaque capacité : un écart signale « l'amont a changé », sans jamais écraser `capabilities/`.

## Comparer des sources : fins de ligne
Les paquets venus d'une machine Windows sont en CRLF, ceux de GitHub en LF. Deux fichiers au contenu identique ont alors des empreintes différentes. Avant de conclure qu'un fichier a changé, **comparer après normalisation des fins de ligne** (CRLF vers LF). Le manifeste garde l'empreinte des octets exacts.
