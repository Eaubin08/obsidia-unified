# G596-R7 — Correctif de comparaison SHA-256 du client Lenovo

Ce paquet est une **nouvelle copie du certificateur G592**, avec une seule
correction fonctionnelle dans `ensure_repo` : chaque source demeure liée à son
SHA-256 fixe d'origine, mais la comparaison accepte soit les octets bruts,
soit la forme à fins de ligne LF. Aucun SHA attendu ni commit attendu n'a été
modifié. Un fichier différent reste refusé. La vérification `git diff --quiet`
demeure obligatoire.

Cause observée le 23 novembre 2026 sur le Lenovo :

- SHA-256 attendu : `4feb0a346f919497aeefa05bdd11be07c2a10ff52bb650e971fbaa6514aa6b1e`
- SHA-256 brut : identique à l'attendu et au blob Git.
- SHA-256 normalisé LF : `dee9e004631a1966e983e27d4e2a17ef35618273813f638a9b1d3252cad8f346`.
- Source : BOM UTF-8, CRLF, `git diff` = 0.

Le module n'efface pas le BOM. Il ne modifie aucun fichier du dépôt Obsidure.

## Utilisation

1. Extraire ce ZIP dans un **nouveau** dossier
   `Downloads\G596_OBSIDURE_CERTIFIER_PIN_FIX_V1` sur le Lenovo. Ne pas remplacer
   le dossier original `G592_OBSIDURE_NATIVE_CERTIFIER_V1`.
2. Vérifier les SHA-256 du ZIP et du module selon les valeurs de la livraison.
3. Exécuter les 7 tests :

   ```powershell
   python -B -m unittest discover -s "$env:USERPROFILE\Downloads\G596_OBSIDURE_CERTIFIER_PIN_FIX_V1" -p "test_*.py" -v
   ```

4. Pour la mission réseau, appeler **ce nouveau module sur Lenovo seulement** :

   ```powershell
   python -B "$env:USERPROFILE\Downloads\G596_OBSIDURE_CERTIFIER_PIN_FIX_V1\obsidure_native_certifier_v1.py" client --repo "$env:USERPROFILE\.codex\visualizations\2026\11\kx108_zero_vote_guard_fix" --host 192.168.1.34 --port 45992
   ```

Le serveur ASUS G592 existant, sa clé G593, les preuves historiques et les
ports réseau ne changent pas. Ne relancer le client qu'après le message
`G592_ASUS_WITNESS_LISTENING` côté ASUS.

Limite de confiance inchangée : l'ASUS signe uniquement les éléments du défi
et du message reçu ; il n'atteste pas les instructions internes, ne crée pas
de certification officielle, et n'acquiert aucune autorité KX108.

`FREEZE=HOLD` · `MINT=False` · `REAL_ACT=False` · `PUSH=False`
