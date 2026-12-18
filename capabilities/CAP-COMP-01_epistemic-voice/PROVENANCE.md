# CAP-COMP-01 : voix épistémique (composition)

**Statut : `MERGED_IN_LAB`.** Ajoutée par OBSIDIA_UNIFIED. Périmètre **réduit** : seule la voix épistémique est reprise ; le planificateur éditorial (709 lignes), le consommateur E11 et l'exécuteur Qwen restent hors périmètre.

## À quoi elle sert
Elle met en forme une réponse : sources citées avec identifiant, titre et provenance ; **qualification épistémique** séparant faits établis, hypothèses en coexistence et inconnues préservées. Elle consomme les extraits de CAP-MEM-01 et le paquet de CAP-CTX-01.

## Provenance
Source : instantané `x138-fixe-unified-runtime-20261208`. Fichier `brody/composition/true_voice_epistemic.py` copié tel quel (SHA-256 d'origine `e504ac12ea8b850a…`, 16029 octets). N'importe que `re`, `unicodedata`, `datetime`, `typing`. Deux `__init__.py` minimaux ajoutés.

## Tests
`python tools/run_capability_tests.py CAP-COMP-01` : 10 réussis (`STATUS.json`). Aucun test d'origine repris ; ceux-ci sont écrits ici sur des comportements mesurés. Le test « se dire créateur n'accorde aucune autorité » a été éprouvé par défaut injecté (voir résultat dans l'historique du dépôt).

## Propriété de sécurité vérifiée
Se déclarer « créateur d'Obsidia » est **détecté** (`creator_context_detected`) mais **n'accorde aucune autorité** (`creator_authority_granted = False`) ; aucun acte, verdict ni mutation n'est émis.

## Limites mesurées
- L'extrait est lu dans `material`, `excerpt` ou `text` : la clé `text_excerpt` de l'index brut est **ignorée** (la source s'affiche sans extrait). Les extraits de CAP-MEM-01 (`excerpt`) conviennent.
- La qualification affirme des faits « directement vérifiés dans la mémoire native » dès qu'il y a des sources, même si elles ne viennent pas de la mémoire native : **formulation trop assurée**, à corriger côté Brody ou à contrôler à l'affichage.
- Pas encore testée en chaîne réelle MEM-01 → CTX-01 → COMP-01 (labos séparés) : à faire à l'étape d'intégration.
