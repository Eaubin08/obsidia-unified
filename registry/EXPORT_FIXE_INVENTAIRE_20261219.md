# Inventaire de l'export du fixe poussé sur GitHub (état final du 19/12/2026)

**Source :** branche `main` du dépôt `Eaubin08/obsidia-unified` (export poussé depuis le fixe ; **push terminé** : dernier lot = « Lot 54 », 19/12/2026 à 17 h 00 UTC, même contenu à la revérification). Inventaire fait par l'API GitHub (noms et tailles) : **aucun fichier n'a été téléchargé ni ouvert**. Les rattachements ci-dessous sont des **hypothèses d'après les noms**, à confirmer à l'import.

**Taille : 628 fichiers, 6,5 Go**, 5 vagues. Majoritairement des archives Git (`.bundle`, 177), des archives `.zip` (94), des correctifs `.patch` (79) et des archives découpées (`.part000…`, 13+).

| Vague | Fichiers | Taille | Contenu |
| --- | --- | --- | --- |
| `fixe_C_20261218` | 181 | 2,1 Go | sauvegarde du 18/12 (celle déjà vérifiée : 78/78 empreintes) |
| `fixe_C_20261218b` | 22 | 0,2 Go | paquets X138 |
| `fixe_C_sync_20261218_2013_PARTIEL` | 225 | 2,7 Go | worktrees (1,9 Go), bundles, X138 |
| `fixe_G_sync_20261219_0639_PARTIEL` | 117 | 1,0 Go | worktrees, bundles |
| `fixe_export_20261219_PARTIEL` | 83 | 0,7 Go | worktrees (Brody World physique), bundle brody-image-evidence |

## Ensembles de la vague `fixe_C_20261218` et capacités visées (hypothèses)
| Ensemble | Taille | Capacités probablement concernées |
| --- | --- | --- |
| `_HEAD_BUNDLES` (36 dépôts) | 1,1 Go | tous les dépôts du fixe : pointes de branches |
| `OBSIDIA_CAPABILITY_FORGE` | 272 Mo | Builder (BLD-01 à 04), EXT-01 |
| `obsidia-studio-recovery-v1` | 216 Mo | Studio (STU-01 à 03) |
| `IMAGE_CONVERGENCE_V1` | 157 Mo | Brody World (BW-01, BW-02) |
| `obsidia-x108-proofs` | 144 Mo | socle KX108 : comparaison épine A / fixe |
| `openmontage-native` | 125 Mo | Studio vidéo (STU-02) |
| `G599_OBSIDURE_ASUS_REFERENCE` | 90 Mo | Obsidure (fusion à trois voies) |
| `brody-image-memory-r0-sandbox` | 36 Mo | BW-04 (mémoire visuelle) |
| `Jarvis-iron-obsidia-` | 3 Mo | JRV-01 |
| `monde-obsidia`, `monde-obsidia-git`, `monde` | 4 Mo | MON-01 à 03 |
| `brody-wp*`, `obsidia-brody-f10*`, `*_CONVERGENCE_V1` | < 5 Mo chacun | worktrees Brody World et convergences |

## Points d'attention
- **Le dépôt est PUBLIC** : ces 6,5 Go (historiques Git complets de 36 dépôts, dont le noyau) sont lisibles par tout le monde. Contrôle de secrets **non fait** sur cet export.
- **Poids :** GitHub déconseille les dépôts de plusieurs gigaoctets ; le cloner télécharge tout. Je ne l'ai pas cloné.
- **Import prévu :** par ensemble, via `tools/import_source.py --git` sur les bundles, sans extraire d'archive non fiable en dehors d'un dossier neuf.
