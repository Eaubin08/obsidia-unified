# Native Memory M3 V3 — politique serveur (candidat)

Le serveur n'active M3 que si `OBSIDIA_M3_SCOPE_POLICY_FILE` contient
un chemin **absolu** vers une politique JSON locale. Sinon, tous les rappels
intersessions restent HOLD.

## Deux modes construits

- `LOCAL_OPERATOR` : exactement un opérateur, requête depuis `127.0.0.1` ou
  `::1`, jeton M3 distinct de la clé globale API.
- `MULTI_PRINCIPAL` : plusieurs identités, chacune possédant un jeton M3,
  ses sessions autorisées et ses sources autorisées.

Les deux modes exigent les en-têtes HTTP :

- `X-Obsidia-M3-Token` : secret aléatoire conservé côté client ; seul son SHA256
  figure dans la politique. Minimum 32 caractères, maximum 512.
- `X-Obsidia-M3-Source-Session` : session source demandée ; elle doit figurer
  dans la liste du principal correspondant. Un `session_id` dans le corps JSON
  ne confère **aucune** autorisation.

## Format de politique

```json
{
  "schema": "OBSIDIA_M3_SCOPE_POLICY_V3",
  "mode": "LOCAL_OPERATOR",
  "workspace_root": "C:\\chemin\\vers\\native-memory-m1",
  "database": "native_memory.sqlite",
  "entries": [
    {
      "principal": "operateur-local",
      "token_sha256": "REMPLACER_PAR_SHA256_HEXA_64_CARACTERES",
      "expires_utc": "2026-12-31T23:59:59Z",
      "sessions": ["session_autorisee"],
      "sources": [
        {"source_id": "note1", "path": "chemin/relatif/note.txt", "evidence": "autorisation-hote"}
      ]
    }
  ]
}
```

Pour `MULTI_PRINCIPAL`, changer `mode` et fournir plusieurs `entries` avec
des jetons différents. Ne jamais mettre les jetons eux-mêmes dans le JSON.
N'activer ni exporter de politique réelle avant validation de sa confidentialité.

Le composant ne génère pas de jetons, n'accorde pas d'autorisations, ne capture
pas de mémoire et ne modifie pas KX108. Il ne fait que vérifier une autorisation
préexistante déclarée explicitement par l'opérateur serveur.

## Limites de preuve

- Le contrôle API global n'est **pas** une identité. La politique M3 ajoute
  son propre secret et son propre périmètre.
- SHA256 assure la cohérence des journaux ; ce n'est pas une preuve
  d'authenticité cryptographique du contenu.
- Une intégration en sandbox et des requêtes FastAPI réelles restent nécessaires.
- Le retour M3 reste consultatif ; l'injection dans la réponse cognitive est
  hors périmètre V3.

`DIRECT_APPLY=NONE` — `KX108_AUTHORITY=UNCHANGED` — `FREEZE=HOLD`
