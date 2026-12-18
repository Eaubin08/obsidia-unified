# CAP-CTX-01 : paquet de contexte borné (point de branchement vers X138)

**Statut : `MERGED_IN_LAB`.** Code repris, 12 tests réussis dans un laboratoire fabriqué uniquement à partir de ce dossier. Pas encore `FUNCTIONAL_FOR_P1` : l'affichage et la validation par Étienne restent à faire.
**Capacité ajoutée par OBSIDIA_UNIFIED** : elle n'existe pas dans la cartographie du 24/11 (78 capacités). Elle correspond à la mission « BRODY · Contexte (brody/context) ».

## Pourquoi elle compte
Un paquet de contexte est ce que Brody transmet à une réponse : un état explicite, **borné** (tailles limitées), **déterministe**, qui n'écarte jamais un état inconnu ou en erreur, et qui déclare sa frontière. C'est le contrat par lequel sens, cognition et linguistique (X138) se brancheront sans toucher à ce code.

## Provenance (copies fidèles)
Source : instantané `x138-fixe-unified-runtime-20261208` (paquet X138 du fixe, 08/12/2026).

| Fichier | Empreinte d'origine (SHA-256) | Octets |
| --- | --- | --- |
| `brody/__init__.py` | `c93efefc5ea03bad…` | 92 |
| `brody/context/contracts.py` | `65333233e529d668…` | 8384 |
| `brody/context/capabilities.py` | `864a8583bb8d28fd…` | 1493 |
| `brody/context/instructions.py` | `03f9ae3834ec8780…` | 3438 |
| `brody/context/registry.py` | `a0f784805e2fe9c8…` | 1388 |
| `brody/context/projection.py` | `9583c7221cd90723…` | 5599 |
| `brody/context/context_assembly.py` | `e5e27dcadd2d56f3…` | 7237 |

## Modification apportée (une seule)
`brody/context/__init__.py` est **allégé** : l'original importe aussi `sens_adapter`, `memory_adapter`, `rights_matrix` et `session_followup`. Ces adaptateurs restent hors de cette capacité. En conséquence, `load_capability_matrix()` (qui dépend de `rights_matrix`) n'est pas utilisable ici : la matrice est **passée en paramètre** à `assemble_context`.

## Tests
`python tools/run_capability_tests.py CAP-CTX-01` : **12 réussis, 0 échec** (`STATUS.json`).
- **Aucun test d'origine n'existe** pour ce cœur : les 9 tests de `tests/test_context_core.py` sont écrits ici, chacun sur une garantie que le code annonce (échec fermé, bornes, déterminisme, états inconnus jamais écartés, divulgation différente de permission, aucune surface d'écriture ou de réseau).
- **Les tests ont été éprouvés par défauts injectés** dans une copie jetable : retirer la borne de la requête, accepter les doublons, ou faire passer la divulgation pour une permission est chaque fois repéré par le test prévu, et par lui seul.
- 3 tests de l'adaptateur P1 (`adapter_p1.py`) : refus motivés sans exception, aucune autorité, aucune surface d'écriture.

## Limites
Ce cœur n'a pas été exercé avec de vrais états venant de sens, cognition ou linguistique : c'est le travail du branchement X138. Les modules voisins (`context_packet_v2`, ponts cognitifs, matrice de droits) ne sont pas repris.
