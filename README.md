# OBSIDIA_UNIFIED

Le point unique où tout Obsidia est rapatrié, pour devenir fonctionnel dans **P1** étape par étape. Vous continuez à travailler dans vos dépôts habituels ; ici on réunit, on teste et on branche.

- `sources/` : instantanés rapatriés (lecture seule, avec manifeste d'empreintes)
- `capabilities/` : la version fonctionnelle de chaque capacité
- `registry/CAPABILITIES.csv` : le suivi des 78 capacités (propriétaire, statut, source, adaptateur P1, tests)
- `tools/` : `import_source.py` (importer un instantané) et `verify_sources.py` (vérifier qu'il n'a pas bougé)
- `POLICY.md` : les règles. À lire en premier.
- `docs/TRAVAIL_A_DISTANCE.md` : comment travailler loin du fixe (Noël), sauvegarder et mettre en privé sur GitHub.
- `tools/status.py` : l'état en une commande. `tools/EXPORT_FIXE_FOR_UNIFIED.ps1` (à lancer sur le fixe) et `tools/import_fixe_sync.py` (sur le portable) : rapatrier ce qui avance sur le fixe.

## Importer une source
```
# depuis un dossier local
python tools/import_source.py --local "C:/Users/User/Desktop/universal-world-graph" --label uwg-local-main

# depuis une branche GitHub (via le produit P1 lancé en local, jeton dans le coffre)
python tools/import_source.py --github obsidia-obsidure --ref reconciliation/fixe-20261202
```
Seuls le code et la documentation (jusqu'à 300 Ko par fichier) sont importés. Les secrets, archives, données et dossiers générés sont écartés.

## Vérifier
```
python tools/verify_sources.py
```
