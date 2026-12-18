# Reprise sur le PC fixe — fondation linguistique Brody P5

## Ce qui est sauvegardé

Dépôt : `Eaubin08/obsidia-x108-proofs`.
Branche de livraison : `codex/brody-p5-four-blockers-20261105`.
Base déjà publiée : `92c1e13d4b7aa973aa3fb9b570aebf48c4822acc`.
Correctif : deux sources, un fichier de 18 contrastes, rapport et outillage portable. P0–P4 conservés, P5_CLOSED_WITH_EVIDENCE sur le périmètre descriptif couvert ; P6/P7 non ouverts, NON_FREEZE.

C'est le projet producteur de développement. Studio, sa copie servie, ses 1 537 empreintes, les services, les secrets et les mémoires privées ne sont ni modifiés ni copiés par ce lot. Le WIP sans rapport est exclu de la livraison. Un clone ne restaure pas ces données locales et ne doit pas prétendre relancer toute la stack.

## 1. Cloner dans un dossier neuf

Installer Git, Python 3.13 et Codex sur le PC fixe si nécessaire. Dans PowerShell :

```powershell
New-Item -ItemType Directory -Path "$env:USERPROFILE\source" -Force | Out-Null
Set-Location "$env:USERPROFILE\source"
git clone --single-branch --branch codex/brody-p5-four-blockers-20261105 https://github.com/Eaubin08/obsidia-x108-proofs.git obsidia-brody
Set-Location .\obsidia-brody
git status --short
git rev-parse HEAD
```

Utiliser l'authentification GitHub habituelle si le dépôt la demande. Ne jamais mettre un jeton dans l'URL ou un fichier du projet. Ne pas utiliser ces commandes dans un ancien dossier contenant du travail non sauvegardé.

## 2. Restaurer le corpus exact, séparément de Git

Le corpus SQLite lexical est ignoré par Git et dépasse la limite normale des fichiers GitHub. Les sources Python ne suffisent pas. L'archive de reprise a été créée depuis le corpus déjà épinglé, sans reconstruction ni modification de la base.

À copier de cet ordinateur vers le PC fixe, par exemple par clé USB :

`C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p5_blockers_20261105\brody-lexical-corpus-a9583d24.zip`

Taille : 135 836 265 octets. SHA-256 de l'archive :
`4f82144ef2c6a9c1444667344366b135dc085219cee1ba7cc0c5e51a1d4ecda8`.

Le manifeste portable est aussi versionné dans `docs/evidence/p5_four_blockers_20261105/CORPUS_PORTABLE_MANIFEST.json`.

Depuis la racine du clone, adapter seulement le chemin de l'archive copiée :

```powershell
$corpusArchive = 'E:\brody-lexical-corpus-a9583d24.zip'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $corpusArchive).Hash.ToLower() -ne '4f82144ef2c6a9c1444667344366b135dc085219cee1ba7cc0c5e51a1d4ecda8') { throw 'Archive corpus non conforme' }
Expand-Archive -LiteralPath $corpusArchive -DestinationPath . -Force
if ((Get-FileHash -Algorithm SHA256 -LiteralPath '.\data\linguistic_corpus\lexicon.db').Hash.ToLower() -ne 'a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd') { throw 'Corpus non conforme' }
```

Le pin, le manifeste, le rapport d'ingestion et le manifeste de téléchargement conservent la provenance des ressources linguistiques. Aucun ledger, compte, clé, session privée ou mémoire canonique n'est dans l'archive. Il ne s'agit pas d'une nouvelle autorité cognitive. Ne pas reconstruire puis repinner silencieusement une base différente. En l'absence de l'archive, HOLD pour les vérifications qui exigent ce corpus.

## 3. Environnement minimal et validation hors réseau

La préparation de pytest peut nécessiter Internet ; le gate suivant interdit le réseau pendant les tests et n'appelle aucun service. Aucun environnement complet de la stack n'est nécessaire pour ce gate :

```powershell
py -3.13 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install pytest==9.0.3
& .\.venv\Scripts\python.exe -B .\tools\validate_brody_p5_offline.py
```

Attendu : **54 PASS / 0 FAIL** (32 historiques P5 + 4 acceptations inchangées + 18 contrastes).
Résultats locaux : `.local_verify_p5/results.xml` et `.local_verify_p5/guard.json`, ignorés par Git. Le gate refuse le corpus différent, interdit les écritures hors de ses artefacts, le réseau, les subprocess et les sessions privées ; SQLite est readonly.

La référence de compatibilité reste **15 PASS / 3 FAIL historiques**, sans changement de verdict. Ce n'est pas un GREEN global. Ne pas relancer les grandes régressions sans motif ; leurs résultats historiques restent dans le rapport P5.

## 4. Reprendre dans Codex

Ouvrir le dossier `obsidia-brody` depuis Codex sur le PC fixe. Lire `AGENTS.md`, puis fournir :

> Reprends depuis docs/REPRISE_PC_FIXE_P5_20261105.md et docs/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P5_20261105.md. Vérifie HEAD, git status, les SHA de docs/evidence/p5_four_blockers_20261105/FINAL_VERIFICATION.json et le corpus épinglé. Ne refais pas les audits précédents et ne réexécute pas les tests déjà validés sans dérive. P0–P4 préservés ; P5 fermé sur le périmètre descriptif couvert, NON_FREEZE. Conserver les trois FAIL H16 et les historiques larges. P6/P7 non autorisés. Aucun service, POST, écriture mémoire canonique ou transfert Studio. Attendre le prochain lot explicite.

Les chemins historiques des rapports désignent l'ancien PC. La racine du code et les chemins du runner portable sont calculés depuis le clone ; ne pas recréer artificiellement `C:\Users\User`.

## 5. Retour arrière

Aucune branche du producteur actif n'a été changée pour publier. Le correctif est sur une branche dédiée ; le défaut ne bascule pas sur cette branche. Pour examiner l'état antérieur sur le PC fixe, ouvrir un autre clone à la base indiquée ; ne pas reset un dossier contenant du WIP. Aucun service à arrêter et aucune migration à annuler. L'archive lexicale reste une copie de lecture ; aucune promotion de connaissance.

## Preuve de portabilité effectivement exécutée

Le gate ci-dessus a été exécuté depuis un clone de livraison distinct avec Python `-I -B` : **54 PASS / 0 FAIL**, corpus décompressé et vérifié, imports applicatifs internes au clone, gardes à zéro pour réseau, subprocess, session privée et écritures hors artefacts pendant les tests. Cette preuve valide la reprise hors réseau de P5, pas un déploiement complet des services.
