# G596-R9 — Obsidure journal action binding fix

## Constat G596-R8

Le G5 World Bus fixé au commit `494d8c1c70e3f998fd292bd98fe9d408edd903f9`
écrit **exactement 4 événements** pour une mission de ce type :

- 2 événements bloqués liés à `action_id` ;
- 2 événements bloqués liés à `action_id + ":projection"`.

Le G592 original refusait à tort les deux événements `:projection`.
Cette version accepte **exclusivement** la mission et sa projection,
exige la répartition 2+2 et vérifie sur les quatre lignes
`blocked is True`, `dry_run_only is True` et une absence de ticket souverain.
Tout autre action ID échoue en `JOURNAL_ACTION_MISMATCH`.

## Installation

Installer la version `obsidure_native_certifier_v1.py` de cette archive
**sur le PC Lenovo (client) et le PC ASUS (serveur)** dans un nouveau
répertoire de Downloads (sans écraser l'installation G592 historique).
Lancer les tests avant utilisation :

```powershell
python -B -m unittest -v test_obsidure_native_certifier_v1.py
```

Le certificat indépendant du serveur est toujours celui de G593 ; ne pas
réexécuter `keygen` et ne pas transférer la clé privée. Le client continue
d'utiliser le répertoire Git G575 à commit fixé, sans modifier ce dépôt.

Lancer le serveur ASUS avec ses paramètres antérieurs (`serve --key-dir ...
--output-dir ... --bind 192.168.1.34 --port 45992`) et le pare-feu temporaire
limité à `192.168.1.18` ; attendre `G592_ASUS_WITNESS_LISTENING` avant
d'exécuter le `client --repo ... --host 192.168.1.34 --port 45992` sur Lenovo.
Le serveur accepte **une** connexion par exécution. Ne pas lancer de sonde
TCP sur ce port pendant l'écoute.

## Limites de confiance

Le serveur ne voit que les preuves et messages reçus par le réseau local.
Le résultat est un **reçu cryptographiquement signé de vérification de
frontière**, pas une attestation indépendante des calculs internes, une
certification monétaire ni une autorisation KX108.

`FREEZE=HOLD` ; `KX108_AUTHORITY=UNCHANGED` ; `MINT=False` ;
`REAL_ACT=False` ; aucune opération Git ou production.
