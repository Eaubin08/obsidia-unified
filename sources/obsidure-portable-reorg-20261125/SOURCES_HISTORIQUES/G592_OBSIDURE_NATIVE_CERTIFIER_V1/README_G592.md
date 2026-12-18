# G592 — OBSIDURE NATIVE CERTIFIER V1 (experimental)

Ce paquet contient un **vrai programme exécutable** pour une vérification croisée de mission native entre deux PC Windows.

- ASUS (`DESKTOP-SDOG0EL`) : **observateur distinct** d'Obsidure. Il génère un défi imprévisible, reçoit le résultat et le journal d'une exécution fraîche, vérifie leurs limites, puis produit un **reçu signé Ed25519** avec sa propre clé.
- Lenovo (`DESKTOP-Q5MD7J7`) : exécute une mission **G5 World Bus native en dry-run** et le runtime Obsidure existant, liés au défi de l'ASUS.
- Aucun mint, aucune action physique, aucun ticket KX108, aucune modification des anciennes preuves G485–G590, aucun push.

**Portée réelle :** vérification d'un défi frais, de messages reçus à distance, de la structure et de certaines propriétés du journal et du résultat runtime. Ce prototype **n'atteste pas de manière indépendante les instructions internes ni les actions physiques**. Il ne constitue pas une certification officielle. Le canal TCP de V1 n'authentifie pas cryptographiquement le producteur et **n'est pas chiffré**. Usage uniquement sur un réseau privé contrôlé et avec les données de test non sensibles intégrées.

## 1. Contrôle local des tests, sur ASUS

Extraire `G592_OBSIDURE_NATIVE_CERTIFIER_V1.zip` dans `Downloads` sans remplacer un dossier existant. Puis :

```powershell
$src = Join-Path $env:USERPROFILE 'Downloads\G592_OBSIDURE_NATIVE_CERTIFIER_V1'
Set-Location $src
python -B -m unittest discover -s . -p 'test_*.py' -v
```

Ces tests sont autonomes : ils n'exécutent pas Obsidure et ne créent pas de clé persistante. Ils testent l'acceptation du contrat, 14 cas d'injection/refus et la signature/tamper du reçu.

## 2. Créer la clé propre à l'observateur, sur ASUS uniquement

Cette étape crée une **nouvelle identité d'observation non souveraine** (aucune clé KX108, Obsidure ou fondateur n'est réutilisée). Le fichier de clé privé est chiffré par une phrase secrète que l'utilisateur choisit ; garder ce fichier sur l'ASUS, jamais dans Git.

```powershell
$src = Join-Path $env:USERPROFILE 'Downloads\G592_OBSIDURE_NATIVE_CERTIFIER_V1'
$keys = Join-Path $env:LOCALAPPDATA 'Obsidia\NativeCertifierV1'
python -B (Join-Path $src 'obsidure_native_certifier_v1.py') keygen --key-dir $keys
```

Si les fichiers existent déjà, **HOLD sans écrasement**.

## 3. Exécution fraîche entre les PC

Avant cette étape, placer une **copie identique du paquet** sur le Lenovo et identifier l'adresse IPv4 privée de l'ASUS. Le dépôt Lenovo doit être sur le commit `494d8c1c70e3f998fd292bd98fe9d408edd903f9` avec les sources natives pertinentes intègres. Ne pas ouvrir le port TCP sur Internet. Autoriser temporairement la connexion entrante entre les deux appareils uniquement si le pare-feu Windows la bloque (ne pas le désactiver globalement).

Sur **ASUS**, dans PowerShell n°1 (remplacer `ADRESSE_IP_ASUS` par son IPv4 privée) :

```powershell
$src = Join-Path $env:USERPROFILE 'Downloads\G592_OBSIDURE_NATIVE_CERTIFIER_V1'
$keys = Join-Path $env:LOCALAPPDATA 'Obsidia\NativeCertifierV1'
$out = Join-Path $env:USERPROFILE 'Downloads\G592_NATIVE_WITNESS_REPORTS'
python -B (Join-Path $src 'obsidure_native_certifier_v1.py') serve --key-dir $keys --output-dir $out --bind 'ADRESSE_IP_ASUS' --port 45992
```

Sur **Lenovo**, dans PowerShell n°2 :

```powershell
$src = Join-Path $env:USERPROFILE 'Downloads\G592_OBSIDURE_NATIVE_CERTIFIER_V1'
$repo = Join-Path $env:USERPROFILE '.codex\visualizations\2026\11\kx108_zero_vote_guard_fix'
python -B (Join-Path $src 'obsidure_native_certifier_v1.py') client --repo $repo --host 'ADRESSE_IP_ASUS' --port 45992
```

Ne pas exécuter ces commandes avant de vérifier l'IP, le partage privé du réseau, et la cohérence des sources (le client refuse les mauvais hashes/commits). L'observateur attend un client 120 secondes puis se ferme en HOLD.

Si tous les contrôles passent, **un reçu inédit** est créé dans `Downloads\G592_NATIVE_WITNESS_REPORTS` sur l'ASUS. Les preuves historiques restent intactes.

## 4. Vérifier le certificat local

```powershell
$src = Join-Path $env:USERPROFILE 'Downloads\G592_OBSIDURE_NATIVE_CERTIFIER_V1'
$report = 'CHEMIN_VERS_RECU_G592.json'
python -B (Join-Path $src 'obsidure_native_certifier_v1.py') verify --report $report
```

Le reçu contient la clé publique de l'observateur. Vérifier sa signature ne suffit pas à valider son identité : il faut **conserver ou épingler séparément l'empreinte de la clé publique**. Le reçu ne remplace aucune approbation KX108.

## Jalons

- **G591 :** préflight réel ASUS `PASS` (fourni par l'utilisateur).
- **G592 :** prototype logiciel et tests locaux (ce paquet), **installation ASUS et intégration réelle non encore exécutées**.
- **G593 :** mission fraîche en présence de l'observateur, à réaliser après transfert du paquet et contrôle du réseau.
- **G594 :** identité/clé propre de l'observateur et reçu signé, à réaliser sur ASUS.
- **G595 :** horodatage FreeTSA du reçu fraîchement signé, **non encore développé/exécuté**.

`FREEZE=HOLD` · `KX108_AUTHORITY=UNCHANGED` · `MINT=False` · `REAL_ACT=False` · `PUSH=False`
