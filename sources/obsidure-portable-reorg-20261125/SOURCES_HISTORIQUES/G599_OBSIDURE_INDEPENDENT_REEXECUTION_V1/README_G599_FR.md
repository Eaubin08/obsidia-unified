# G599–G600 — Vérification par réexécution indépendante Obsidure

## Objectif

Le PC ASUS (`DESKTOP-SDOG0EL`) est déjà un certificateur Ed25519 séparé
du Lenovo. Cette version **ajoute une exécution native indépendante** sur
l'ASUS, depuis un *checkout Git local, distinct et propre*, au même commit
`494d8c1c70e3f998fd292bd98fe9d408edd903f9`.

Le protocole existant G592 reste compatible. Le client Lenovo G596-R9 peut
continuer à être utilisé **sans modification**, avec les mêmes options et le
même port `45992`.

## Chaîne de vérification (candidate-only)

1. ASUS émet une mission fraîche liée à un nonce aléatoire.
2. Lenovo exécute G5 + `ObsidureRuntimeEngine` et retourne son résultat.
3. ASUS contrôle les invariants du reçu et du journal à quatre événements.
4. ASUS lance un **second processus Python** avec son propre checkout épinglé.
5. ASUS compare les champs natifs, ceux du runtime et les événements World Bus.
   Seuls les champs intrinsèquement non déterministes `event_id` et
   `timestamp` sont exclus de la comparaison des événements.
6. ASUS signe Ed25519 un reçu unique contenant **les deux résultats complets**,
   les SHA256, l'identité de la machine, le code source et le code de sortie
   du processus de référence.

Les échecs d'identité, de code, de journal, d'exécution, de comparaison ou
de signature restent `LOCAL_HOLD` sans certificat.

## Prérequis ASUS

- Installer cette archive sur l'ASUS dans un nouveau répertoire de Downloads.
- Garder la clé G593 existante (ne pas exécuter `keygen`).
- Avoir un **checkout distinct propre du dépôt privé** au commit attendu sur
  le disque ASUS. On peut le cloner dans `Downloads/G599_OBSIDURE_ASUS_REFERENCE`.
- Exécuter les tests :

```powershell
Set-Location "$env:USERPROFILE\Downloads\G599_OBSIDURE_INDEPENDENT_REEXECUTION_V1"
python -B -m unittest -q test_obsidure_native_certifier_v1.py
```

- Précontrôle strict sans mission, sans clé, sans listener :

```powershell
$m="$env:USERPROFILE\Downloads\G599_OBSIDURE_INDEPENDENT_REEXECUTION_V1\obsidure_native_certifier_v1.py"
$repo="$env:USERPROFILE\Downloads\G599_OBSIDURE_ASUS_REFERENCE"
python -B $m reference-preflight --repo $repo
```

## Exécution G599 sur l'ASUS

La même règle pare-feu temporaire que G596 doit autoriser **uniquement**
Lenovo `192.168.1.18` vers ASUS `192.168.1.34:45992`, et être retirée
dans un `finally`.

```powershell
$m="$env:USERPROFILE\Downloads\G599_OBSIDURE_INDEPENDENT_REEXECUTION_V1\obsidure_native_certifier_v1.py"
$k="$env:LOCALAPPDATA\Obsidia\NativeCertifierV1"
$o="$env:USERPROFILE\Downloads\G599_INDEPENDENT_WITNESS_REPORTS"
$repo="$env:USERPROFILE\Downloads\G599_OBSIDURE_ASUS_REFERENCE"
python -B $m serve-independent --key-dir $k --output-dir $o --independent-repo $repo --bind 192.168.1.34 --client-ip 192.168.1.18 --port 45992
```

Attendre `G599_ASUS_INDEPENDENT_LISTENING`, puis lancer sur Lenovo **l'ancien
client G596-R9**, déjà validé, en moins de 120 secondes :

```powershell
python -B "$env:USERPROFILE\Downloads\G596_OBSIDURE_CERTIFIER_JOURNAL_FIX_V2\obsidure_native_certifier_v1.py" client --repo "$env:USERPROFILE\.codex\visualizations\2026\11\kx108_zero_vote_guard_fix" --host 192.168.1.34 --port 45992
```

## Vérifier le nouveau certificat sans aucune clé privée

Avec le fichier reçu de l'ASUS :

```powershell
python -B $m verify-independent --report "CHEMIN_DU_RAPPORT.json" --expected-fingerprint 861f5c008ba02fa91af3fc2788d71442656ac7cd1580154211f2a04efa1d6686
```

Le SHA256 public doit être épinglé depuis G593 **hors du rapport signé**.

## Ce que le certificat prouve et ne prouve pas

Prouvé après une mission réussie : ASUS a lancé son propre processus,
avec un clone de référence identifié, obtenu un résultat natif et runtime,
comparé sa sémantique aux données du Lenovo et signé ce constat.

**Non prouvé :** la réalité des instructions *internes* exécutées dans
le processus Lenovo. Le canal TCP n'authentifie pas cryptographiquement
le producteur. Un producteur malveillant pourrait envoyer une réponse
fabriquée qui correspond aux valeurs déterministes attendues. Une preuve
d'exécution interne distante nécessite une source d'observation/enrôlement
qui ne dépend pas seulement des déclarations du producteur (ex. environnement
de mesure matériellement attesté et politique de vérification).

Ces champs restent à `False` :

`remote_internal_execution_independently_observed`,
`independent_execution_attestation`, `production_activated`,
`monetary_value_certified`, `mint_allowed`.

`FREEZE=HOLD` et `KX108_AUTHORITY=UNCHANGED`.
