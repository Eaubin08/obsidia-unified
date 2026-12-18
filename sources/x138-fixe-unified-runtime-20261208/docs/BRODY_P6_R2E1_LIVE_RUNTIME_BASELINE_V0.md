# Brody P6-R2-E1 — baseline runtime et gate de ressources

**Mode :** INSPECT / SAFE_SMOKE / MEASURE / NON-FREEZE  
**Gouvernance :** KX108_ONLY — MEMORY_WRITE_HOLD — FAIL-CLOSED  
**Verdict :** `R2_E1_RUNTIME_START_BLOCKED`  
**Etat runtime :** `RUNTIME_START_BLOCKED`

## 1. Reprise et état Git

- HEAD réel au contrôle : `db3604d4b5b67505299836e1954dbe65417bff60`.
- Branche : `codex/brody-p6-r1-resource-audit-20261106`.
- HEAD de D2/E0 (`d03501ce...`) est historique; le HEAD courant est le commit du rapport E0 : `docs(brody): qualify Lexique runtime resource gate R2-E0`.
- Le HEAD local et la branche distante correspondent : `git ls-remote origin refs/heads/codex/brody-p6-r1-resource-audit-20261106` retourne `db3604d4b5b67505299836e1954dbe65417bff60`.
- WIP présent au départ et préservé : trois manifestes linguistiques modifiés et cinq dossiers de preuves temporaires non suivis. Aucun n'a été écrit, déplacé ou nettoyé.
- Aucun changement de code, téléchargement, commit ou push dans cette mission. Le seul fichier créé est ce rapport.

## 2. Vérification d'autorisation et décision de démarrage

Le profil Docker Compose du dépôt lance l'API avec `APP_ENV` par défaut à `prod`; `docker-compose.yml` exige `OBSIDIA_API_KEY` avant de résoudre la configuration. Contrôles réalisés sans lire ni afficher la valeur du secret :

- variable d'environnement `OBSIDIA_API_KEY` présente : **non**;
- fichier local `.env` présent : **non**;
- `docker compose ps` avait déjà échoué au gate d'interpolation avec le message de variable obligatoire absente lors du contrôle E0;
- Uvicorn n'est pas installé dans le `.venv` du clone;
- aucun test d'API avec TestClient, aucun mode `dev`, aucune route métier et aucun démarrage de conteneur n'ont été tentés.

La commande Dockerfile est une configuration de production et le profil de test autorisé avec les identifiants requis n'est pas disponible. La règle E1 demande alors de ne pas démarrer le service. Résultat : **`RUNTIME_START_BLOCKED`**. Aucune valeur de clé ou autre secret n'est reproduit dans ce rapport.

## 3. Runtime défini et état effectivement observé

Le dépôt décrit un service `obsidia-api` démarré par `python -m uvicorn apps.obsidia_api.main:app --host 0.0.0.0 --port 8000` dans une image `python:3.12-slim`. Compose ne précise pas `--workers`, ne fixe pas de limite mémoire CPU du conteneur, et définit un seul service. Cela décrit un déploiement, mais ne prouve pas le nombre de workers ou de replicas d'un environnement de production.

Contrôles passifs :

- aucun processus Brody/Uvicorn/API correspondant à `apps.obsidia_api.main:app` n'a été trouvé;
- aucun listener local sur les ports 8000, 8001 ou 3001;
- `docker ps` montre un conteneur sans lien Brody : image `carlesfernandez/docker-gnsssdr:latest`, nom Docker `funny_curran`, état actif, démarré à `2026-11-12T00:34:27Z`, sans port publié, aucune limite mémoire de conteneur configurée;
- `docker stats --no-stream` a donné pour ce conteneur, à l'instant du relevé, **24,94 MiB** de mémoire sur la limite du daemon de **7,712 GiB**, **0,32 %**, CPU **47,69 %**. Ce point instantané est un concurrent observé, pas une dépendance Brody; le conteneur n'a pas été touché.

Le dépôt montre que `apps.obsidia_api.main` importe ses routeurs, dont Brody (`main.py:134-173`). Il ne prouve pas quels modules sont chargés dans un processus réel, puisqu'il n'y en avait pas. La recherche statique dans `apps/obsidia_api` ne trouve pas de raccord à `lexique400_adapter` ni au pipeline `analyze_text_with_lexical_grounding`. Les chemins P1/SENS restent distincts des capacités P6 isolées. Les modules chargés en mémoire, le nombre de workers réels et la durée de démarrage sont donc `NOT_MEASURED`.

## 4. Ressources machine — relevé passif E1

| Mesure | Valeur observée |
|---|---:|
| OS | Windows 10 Professionnel, 10.0.19045, build 19045 |
| CPU | Intel Core i5-10400, 6 coeurs / 12 processeurs logiques |
| RAM physique installée/visible | 17 086 099 456 octets |
| RAM physique libre au relevé E1 | 4 190 674 944 octets (environ 3,90 GiB) |
| Mémoire virtuelle libre / totale | 19 545 358 336 / 39 576 342 528 octets |
| Pagefile | `C:\pagefile.sys`, 21 448 MB alloués, 1 073 MB utilisés, pic 19 301 MB |
| Limite mémoire présentée par Docker Desktop | 8 280 354 816 octets (7,712 GiB), 12 CPU logiques |
| Python du `.venv` local | CPython 3.13.16, x64; Uvicorn absent |
| Python du Dockerfile | image déclarée `python:3.12-slim`; image runtime non démarrée/mesurée |

Ces valeurs sont des instantanés de la machine, pas une baseline isolée de Brody. L'usage du pagefile n'établit pas à lui seul qu'une pagination active ou un ralentissement mémoire se produit.

## 5. Baseline Brody et comparaison Lexique

| Mesure demandée | Résultat E1 |
|---|---|
| RSS initial/retained et pic du runtime Brody | `NOT_MEASURED` — aucun processus Brody lancé |
| Durée de démarrage / composants chargés | `NOT_MEASURED` — profil de démarrage non exécuté |
| Nombre de workers | `NOT_MEASURED` — aucune instance active; seul le fichier de démarrage est inspecté |
| Ressources disponibles pendant un runtime Brody | `NOT_MEASURED` — seul l'état machine/hôte a été relevé |
| Points d'entrée linguistiques sans action externe | non appelés; aucune route n'a été déclenchée |
| Adaptateur Lexique dans les mêmes conditions runtime | `NOT_MEASURED` — le profil autorisé ne peut pas démarrer |

Référence isolée réutilisée du rapport R2-E0/D2, sans la présenter comme une nouvelle mesure : RSS incrémental retenu **262 520 832 B** (environ 250,3 MiB), pic RSS médian **288 632 832 B**, chargement **2,3500 s**, lookup médian **21,77 µs** sous Windows/Python 3.13.16. D2 avait utilisé le TSV et le README épinglés, hashes inchangés. Ces chiffres ne sont pas transposés comme RSS privé ou coût exact du conteneur Linux/Python 3.12.

Projection conditionnelle si chaque worker construisait son propre index :

| Copies d'index | Projection brute du delta RSS mesuré | Part de la RAM physique libre E1 | Part de la mémoire totale Docker |
|---:|---:|---:|---:|
| 1 | 262,5 MB | 6,3 % | 3,2 % |
| 2 | 525,0 MB | 12,5 % | 6,3 % |
| 4 | 1 050,1 MB | 25,1 % | 12,7 % |

Il s'agit d'une multiplication hypothétique, non d'une mesure multi-worker : RSS peut inclure des pages partagées et aucune mesure PSS/USS ou mémoire privée par worker n'a été prise. Elle exclut la baseline FastAPI, les dépendances, les autres conteneurs et les pics simultanés de chargement. Un chargement paresseux réduirait le coût avant la première demande, mais reporterait environ 2,35 s de chargement et pourrait provoquer une construction concurrente si aucun verrou n'existe. Aucun essai n'a été lancé.

## 6. Budget et décision

Le relevé matériel seul ne permet pas de fixer une enveloppe d'exploitation : le runtime Brody et sa baseline sont absents, la mémoire libre dans la VM Docker n'est pas mesurée, le nombre réel de replicas est inconnu, et aucun SLO produit n'approuve de plafond. Donc : **`BUDGET_NOT_APPROVED`**.

Aucun seuil numérique nouveau n'est proposé comme acceptable. Les données utiles à une décision sont le coût isolé D2, la RAM hôte libre ponctuelle E1, la limite totale Docker, et les projections conditionnelles ci-dessus. Le budget ne peut être fixé qu'après la mise à disposition d'un environnement de test autorisé, avec la configuration d'authentification conservée hors du dépôt et sans divulgation de secret.

**Prochaine décision technique unique :** rendre disponible un profil de test explicitement autorisé, avec la clé API fournie par le mécanisme sécurisé de l'environnement (jamais dans le dépôt ou le rapport), puis autoriser une nouvelle mesure passive/safe-smoke de ce profil. Jusque-là, garder Lexique isolé et non raccordé.

## 7. Verdict

**`R2_E1_RUNTIME_START_BLOCKED`** — le gate d'authentification échoue faute de variable requise et de `.env`; aucun runtime Brody n'a été démarré ou mesuré. Les ressources hôte, le conteneur étranger actif et le coût Lexique isolé sont documentés séparément. Ce résultat n'est ni un PASS de baseline runtime, ni une approbation du budget, ni une validation phonétique.
