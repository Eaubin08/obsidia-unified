# Final test results V0.13

## Résultats observés

- `python -m compileall -q worldgraph tests`: PASS.
- Tests ciblés V0.13 + exploration V0.12: 23 passed.
- Suite complète `.venv/Scripts/python -m pytest -q`: 128 passed, 1 skipped, 0 failed.
- Tests synthétiques: schémas fournisseurs, attributs et contexte, DOI commun, réponse grounded et abstention, audit legacy non destructif.
- Intégration réseau: GBIF v2, OpenAlex Works et Crossref Works répondent et sont interprétés; réponse grounded GBIF ensuite persistée et relue.
- Europe PMC live: timeout antérieur; non PASS.

Les tests valident ces comportements ciblés, pas une exactitude sémantique générale.
