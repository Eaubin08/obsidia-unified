# Travailler sur OBSIDIA_UNIFIED, y compris loin du fixe (Noël)

Tout ce qu'il faut pour travailler est déjà sur le portable : `OBSIDIA_UNIFIED` est **autonome**. Le fixe n'est utile que pour récupérer ce qui avance là-bas (X138). Ce document dit quoi faire avant de partir, pendant, et au retour.

## 1. Ce qu'il y a sur le portable (et où)
| Quoi | Où |
| --- | --- |
| Le dépôt unifié (sources gelées, registre des 78 capacités, outils) | `C:\Users\User\OBSIDIA_UNIFIED` |
| Le produit P1 (interface, guide, missions) | `C:\Users\User\obsidia-p1-product-engineering` (branche `p1-product-engineering`) |
| Le corpus du guide (documents et dépôts lisibles) | `C:\Users\User\ObsidiaCorpus` |
| Les sauvegardes (bundles Git) | `C:\Users\User\ObsidiaP1Backups` |
| Qwen (guide, questions libres) | Ollama, modèle `qwen2.5:7b-instruct` |

Outils nécessaires (déjà installés) : Git, Python 3.13, Node (interface), Ollama.

## 2. Avant de partir : ne rien laisser derrière
1. **Sur le fixe**, lancer l'export (il commence par afficher un PLAN sans rien écrire) :
   ```
   .\EXPORT_FIXE_FOR_UNIFIED.ps1        (plan)
   .\EXPORT_FIXE_FOR_UNIFIED.ps1 -Go    (export : un dossier sync_AAAAMMJJ_HHMM)
   ```
   Le script est dans `OBSIDIA_UNIFIED\tools\`. Il est en lecture seule : bundles Git, travail non commité, dossiers X138. À relancer **le jour du départ**, puisque X138 avance chaque jour.
2. **Rapporter** le dossier sur le portable (clé USB, cloud, ou disque réseau), puis, dans `OBSIDIA_UNIFIED` :
   ```
   python tools\import_fixe_sync.py "C:\chemin\sync_AAAAMMJJ_HHMM"
   python tools\status.py --verify
   ```
   L'import vérifie d'abord le manifeste (taille et SHA-256 de chaque fichier) et s'arrête si quelque chose est abîmé.
3. **Sauvegarder** les deux dépôts du portable, hors du portable (clé USB ou cloud) :
   ```
   git -C C:\Users\User\OBSIDIA_UNIFIED bundle create D:\unified.bundle --all
   git -C C:\Users\User\obsidia-p1-product-engineering bundle create D:\p1-product.bundle --all
   ```
4. **Facultatif : une copie sur GitHub, en dépôt PRIVÉ** (voir §5). Vous décidez seul.

## 3. Sur place : démarrer en cinq minutes
```
cd C:\Users\User\OBSIDIA_UNIFIED
python tools\status.py                      # où en est-on
python -m pytest tests -q                   # les outils fonctionnent
```
Lancer le produit P1 (interface, guide, missions) :
```
cd C:\Users\User\obsidia-p1-product-engineering\assembly\g1_g2_runtime_v1\apps\p1_governance_console\scripts
.\START_P1_PRODUCT.ps1
```
puis ouvrir `http://localhost:8413/product/`. Le guide répond à vos questions sur les documents (Ollama doit tourner).

## 4. Le travail courant : faire passer une capacité de `sources/` à `capabilities/`
Pour chaque ligne de `registry/CAPABILITIES.csv` :
1. repérer sa source (colonne `source_ref`) ;
2. créer `capabilities/CAP-XXX-NN_nom/` avec `PROVENANCE.md`, le code retenu, `adapter_p1.py`, `tests/` ;
3. faire passer les tests ;
4. passer `unified_status` à `FUNCTIONAL_FOR_P1`.
Les règles sont dans `POLICY.md` : KX108 reste seul décideur, rien ne s'exécute pour de vrai (le noyau répond HOLD), aucun secret, aucun moteur dupliqué.

## 5. Mettre une copie sur GitHub, en privé (décision d'Étienne, jamais automatique)
**Décision d'Étienne du 19/12/2026 : ce dépôt est publié en PUBLIC** sur `Eaubin08/obsidia-unified` (contrôle de secrets fait : aucun trouvé). Une copie privée reste possible si vous voulez garder à part du travail non publiable ; les consignes ci-dessous valent pour cette copie privée.
1. Sur github.com : « New repository », nom `obsidia-unified-prive`, visibilité **Private**, sans README.
2. Puis, dans `OBSIDIA_UNIFIED` :
   ```
   git remote add prive https://github.com/Eaubin08/obsidia-unified-prive.git
   git push -u prive main
   ```
3. **Attention pour le produit P1** : le dépôt `obsidia-p1-product-engineering` a pour `origin` le dépôt PUBLIC `obsidia-convergence`. Ne faites **jamais** `git push` simple. Ajoutez un dépôt privé distinct (`git remote add prive ...`) et poussez seulement vers lui : `git push prive p1-product-engineering`.
Les gros fichiers de plus de 100 Mo sont refusés par GitHub : les instantanés actuels n'en contiennent pas.

## 6. Si X138 avance pendant que vous êtes loin
Deux options : travailler avec ce qui est ici (la version X138 du 18/12 est déjà importée), ou demander à quelqu'un devant le fixe de relancer l'export, puis de vous envoyer le dossier. Au retour, importez-le avec `import_fixe_sync.py` : il ajoute un nouvel instantané daté, sans rien écraser.

## 7. Comparer deux versions d'un fichier
Les fichiers venus du fixe sont en fins de ligne Windows (CRLF), ceux de GitHub en Unix (LF). Pour savoir si un fichier a vraiment changé, comparer **après** normalisation des fins de ligne.
