# Brody P6-R2-E0 — gate de ressources runtime Lexique 4.00

**Mode :** FORENSIC / RUNTIME PROFILING / READ_ONLY PRODUCERS / NON-FREEZE  
**Gouvernance :** KX108_ONLY — MEMORY_WRITE_HOLD — FAIL-CLOSED  
**Verdict :** `R2_E0_RESOURCE_GATE_PARTIAL`  
**Portée :** qualification de ressources seulement; aucun raccordement Lexique au runtime.

## 1. Etat Git et publication D2

- HEAD observé : `d03501ce7faf5c1ea2c13fa6c3559e7984a5c7b9`.
- Branche : `codex/brody-p6-r1-resource-audit-20261106`.
- D2 est effectivement commité dans `d03501ce` avec le message `fix(brody): preserve full Lexique 4.00 source rows R2-D2`.
- La référence distante `origin/codex/brody-p6-r1-resource-audit-20261106` renvoie exactement le même SHA complet `d03501ce7faf5c1ea2c13fa6c3559e7984a5c7b9`; publication vérifiée par `git ls-remote`.
- L'ancien HEAD `e16cddc8cd9e7349cdf909639c10e82644854e92` est le parent D1 historique, pas le HEAD courant.
- WIP initial/final inchangé pendant cette mission : les trois manifestes linguistiques sont modifiés localement; cinq répertoires `docs/evidence/**/temp/` sont non suivis. Aucun n'a été modifié, nettoyé ou déplacé. Git continue de signaler l'accès refusé sur `docs/evidence/p6_c_20261105/combined/temp/`; pas de contournement.
- Aucun producteur, manifeste, corpus, fichier de preuve ou service n'a été modifié. Seul ce rapport est créé.

Les rapports R2-B0/B1/C1/D1/D2 ont été vérifiés pour les contrats, limites et mesures. D2 reste `R2_D2_REGRESSION_PARTIAL`; ses tests ne constituent pas un budget runtime.

## 2. Runtime Brody réellement identifiable

### Déploiement décrit par le dépôt

Le chemin de déploiement concret est le service Docker Compose `obsidia-api` :

- [Dockerfile](../Dockerfile) installe `requirements.txt`, fixe le répertoire `/app`, annonce Python `3.12-slim`, et démarre `python -m uvicorn apps.obsidia_api.main:app --host 0.0.0.0 --port 8000` (pas d'option `--workers`).
- [docker-compose.yml](../docker-compose.yml) définit un seul service `obsidia-api`, port 8000, redémarrage `unless-stopped`, contrôle de santé et variables d'authentification/rate limit. Aucun `mem_limit`, `cpus`, `deploy.replicas` ou `depends_on` n'est déclaré.
- `apps/obsidia_api/main.py:134-173` importe et inclut les routeurs API, dont `routes.brody`; l'application FastAPI est une API plus large que le seul sous-système linguistique.
- `apps/obsidia_api/routes/brody.py:1082` montre un chargement local de `sens_state_entries` dans un chemin de requête conditionnel. Cela ne prouve pas que P1 ou ce chemin est chargé pendant tout démarrage.
- Les recherches statiques dans `apps/obsidia_api` ne trouvent aucune référence à `lexique400_adapter`, `analyze_text_with_lexical_grounding` ou aux API E/F/G de prononciation/prosodie. Le P6-I P1→FreeDict et le fournisseur Lexique isolé ne sont donc pas raccordés à cette API par les appels visibles.

### Ce qui est et n'est pas démontré

| Question | Preuve disponible | Conclusion |
|---|---|---|
| Processus hébergeant Brody | Commande Docker `uvicorn ...apps.obsidia_api.main:app` | Runtime de déploiement documenté; aucun processus observé en cours |
| Modules P1/P6 réellement chargés | Imports statiques et appels localisés, mais aucun processus Brody actif | Modules chargés à l'exécution : `NOT_MEASURED` |
| Dépendances nécessaires au démarrage | `requirements.txt`, Dockerfile et import des routeurs dans `main.py` | Dépendances déclarées; graphe exact de mémoire importée non profilé |
| Nombre de workers | Aucun `--workers` dans la commande; aucun réglage Compose de réplication | Configuration documentée pour un processus Uvicorn par conteneur par défaut; aucune preuve de déploiement réel ou de réplication externe |
| Durée de vie | Conteneur `restart: unless-stopped` | Durée longue visée par la configuration; aucun conteneur actif observé |
| Index Lexique partagé/recréé | Aucun appel/runtime Lexique | Non applicable actuellement; comportement futur non choisi |

`docker compose ps` n'a pas pu résoudre la configuration car `OBSIDIA_API_KEY` obligatoire n'est pas présente dans l'environnement; aucune clé n'a été lue ou créée. `docker ps` n'a retourné aucun conteneur en cours. Aucun listener local sur 8000, 8001 ou 3001 n'a été observé. Le venv du clone est Python 3.13.16 x64 et n'a pas Uvicorn installé; il n'est pas le conteneur Python 3.12 déclaré. Aucun import d'application ni appel de route n'a été lancé pour obtenir une mesure.

## 3. Machine et processus observés

Mesure ponctuelle passive de la machine Windows :

| Mesure | Valeur observée |
|---|---:|
| Windows | Windows 10 Professionnel, version 10.0.19045, build 19045 |
| CPU | Intel Core i5-10400, 6 coeurs / 12 processeurs logiques, fréquence max déclarée 2 904 MHz |
| RAM physique installée | 17 086 099 456 octets (environ 15,9 GiB) |
| RAM physique libre au prélèvement | 5 921 640 KiB = 6 063 759 360 octets (environ 5,65 GiB) |
| Mémoire virtuelle libre / totale | 21 219 812 KiB / 38 648 772 KiB |
| Pagefile `C:\pagefile.sys` | 21 448 MB alloués; utilisation actuelle 1 025 MB; maximum observé 19 301 MB |
| Limite mémoire Docker Desktop observée par `docker info` | 8 280 354 816 octets; 12 CPU logiques visibles par le daemon |

Le Compose ne définit pas de limite mémoire par conteneur. La mémoire du daemon/VM Docker est une limite environnementale supérieure observée, pas une réserve libre; la mémoire disponible dans la VM Docker n'a pas été mesurée car aucun conteneur n'y tourne.

Processus locaux pertinents au profil concurrent, identifiés par chemin et ligne de commande :

| Processus | Image / commande | Working set observé |
|---|---|---:|
| Hermes gateway | `C:\Users\Aubin\AppData\Local\hermes\tools\python-3.14.9+20261021-win32-x64\python.exe -m hermes_cli.main gateway run` | 227 196 928 B |
| Ollama serveur | `C:\Users\Aubin\AppData\Local\Programs\Ollama\ollama.exe serve` | 8 962 048 B |
| Ollama UI | `C:\Users\Aubin\AppData\Local\Programs\Ollama\ollama app.exe` | 45 694 976 B |

Leur somme arithmétique est 281 853 952 B de working set de processus; elle peut compter des pages partagées plusieurs fois et n'est pas assimilée à une consommation physique privée. D'autres processus système/outils étaient présents; la RAM libre système ci-dessus est la meilleure observation agrégée au moment du relevé. Aucun processus `apps.obsidia_api.main`, Uvicorn Brody ou container Brody n'a été trouvé. Aucun processus n'a été arrêté ou modifié.

## 4. Baselines et méthode

### A — Machine seule

La machine n'a pas été vidée de ses autres charges : un profil « machine sans autres processus » est `NOT_MEASURED`, puisque le faire exigerait d'arrêter des applications. Le relevé RAM libre/processus est une observation de la machine réelle au moment du contrôle, avec les concurrents déjà actifs.

### B — Runtime Brody existant

`NOT_MEASURED` : aucun processus ni conteneur Brody actif. Le runtime API n'a pas été démarré. La mémoire de base FastAPI/Brody, le pic de démarrage et la consommation des dépendances ne sont donc pas connus.

### C — Adaptateur Lexique isolé

Mesures D2 conservées, car code et corpus épinglé correspondent au commit publié et aucune modification de producteur n'a eu lieu depuis. D2 les avait prises dans trois processus Python frais du venv local, avec cache de fichiers probablement chaud, RSS obtenu avec `GetProcessMemoryInfo`, démarrage du compteur après imports, puis chargement/GC. L'environnement mesuré est Python 3.13.16 x64 Windows, pas le Python 3.12 Linux du Dockerfile.

| Indicateur D2 | Résultat médian / compte |
|---|---:|
| RSS initial après imports | environ 24,0 MB |
| RSS retenu après indexation/GC | environ 286,5 MB |
| Surcoût RSS retenu mesuré | 262 520 832 B (environ 250,3 MiB) |
| Pic RSS médian | 288 632 832 B (environ 275,4 MiB) |
| Chargement complet (hash, validation, parsing, index) | 2,3500 s |
| Lookup, 1 000 clés x 5 lots | médiane des processus 21,77 µs/lookup |
| Index | 189 863 lignes, 170 782 clés de surface |
| SHA TSV / README | `fe333b4f9e1797f23922d5863cde28635ee13685813af0f9b4b4b9f7d4610a5a` / `c235151260e7c26d0115331ed417c943c8f8d10d6844f59b5d7f9b1da6b70a26` |

D1 avait mesuré 219 303 936 B de RSS incrémental et 2,0912 s de chargement pour l'index projeté; D2 corrige la conservation complète exigée par A03 et monte à 262 520 832 B. Ces différences ne sont pas un profilage comparatif du serveur Brody.

### D — Projection par nombre de copies

Si l'index était privé dans chaque worker, la multiplication brute du delta D2 donnerait 262,5 MB pour 1 copie, 525,0 MB pour 2 et 1 050,1 MB pour 4. C'est une **projection hypothétique** à partir d'un seul processus expérimental, pas un total runtime mesuré. RSS comprend des pages partagées; mémoire privée par worker/PSS, fragmentation et pages du TSV partagées n'ont pas été isolées. Si un index est recréé à chaque requête, le coût de chargement seul est autour de 2,35 s par appel et n'est pas acceptable comme stratégie sur la base des mesures, sans même tenir compte de la contention.

## 5. Profils d'utilisation

| Profil | RAM disponible / baseline | Surcoût Lexique | Latence | Risque | Preuve / état |
|---|---|---|---|---|---|
| 1 — Brody seul | RAM hôte libre observée 6,06 GB; baseline API inconnue | D2 isolé 262,5 MB delta RSS, non privé | index 2,35 s; lookup 21,77 µs | impossible de calculer le headroom total sans baseline et limite approuvée | API non active; `NOT_MEASURED` |
| 2 — Brody avec dépendances déclarées | VM Docker 8,28 GB total; libre VM inconnue; pas de conteneur | un index hypothétique par worker | D2 local seulement | mémoire de démarrage et duplications non observées; Compose ne limite pas la mémoire du service | `docker compose ps` bloqué par la variable API absente; `NOT_MEASURED` |
| 3 — Brody + outils concurrents présents | hôte libre 6,06 GB; Hermes/Ollama visibles, Brody absent | scénario brut 262,5 MB/copie; 525 MB/2 copies | mêmes mesures isolées, aucune latence concurrente | pression dépendante des modèles/processus réellement actifs; aucun modèle Ollama chargé n'est inféré de la seule présence du serveur | snapshot passif; runtime concurrent `NOT_MEASURED` |

Aucun risque de pagination additionnel causé par Lexique n'a été mesuré. Le système a un pagefile utilisé; cela seul ne prouve pas une pagination active. Une charge multi-worker ou une baisse de RAM disponible pourrait provoquer de la pression, mais ce cas reste hypothétique.

## 6. Matrice du budget

| Profil | RAM libre de référence | Baseline Brody | Surcoût candidat | Marge | Latence/indexation | Risque | Preuve |
|---|---:|---|---:|---|---|---|---|
| 1 processus local | 6,06 GB hôte observés | inconnue | +262,5 MB RSS delta | non calculable | 2,35 s / 21,77 µs | budget non défini | adaptateur isolé uniquement |
| 1 conteneur Docker | VM: 8,28 GB total; libre inconnue | inconnue | hypothèse +262,5 MB delta | non calculable | non mesurée dans Python 3.12/Linux | `mem_limit` absent | pas de conteneur actif |
| 2 workers | référence runtime inconnue | inconnue | projection brute +525 MB | non calculable | chargement possiblement simultané | duplications et contention | aucune mesure multi-worker |
| 4 workers | référence runtime inconnue | inconnue | projection brute +1 050 MB | non calculable | chargement possiblement simultané | risque plus élevé si index par processus | aucune mesure multi-worker |

**Budget opérationnel : `BUDGET_NOT_APPROVED`.** Aucun SLO ou plafond mémoire/latence du produit n'a été trouvé dans le runtime Compose/Docker ou les contrats consultés. Les chiffres D2 sont des coûts mesurés pour calibration; ils ne deviennent pas des limites acceptables par défaut. Aucun plafond numérique n'est donc approuvé pour RSS privé, temps de chargement ou latence. La disponibilité hôte ponctuelle ne suffit pas pour fixer un seuil de production.

Conditions de garde proposées, non implémentées et non approuvées : adapter désactivé par défaut tant que le budget n'est pas décidé; un seul index réutilisable par processus, jamais reconstruit par requête; refuser le chargement si fichier absent, SHA/version/schema invalides ou réserve mémoire décidée non respectée; ne pas produire de candidats partiels. Pour plusieurs workers, intégrer uniquement après mesure multi-processus/VM et plafond de copies approuvé.

## 7. Options d'architecture — sans implémentation

| Option | Mémoire attendue | CPU/latence | Complexité et provenance | Concurrence/écriture | Appréciation R2-E0 |
|---|---|---|---|---|---|
| Index mémoire actuel | environ +262,5 MB RSS par processus de mesure | 2,35 s chargement initial; lookup ~21,77 µs | simple; chaque sortie garde source/version/SHA/ordinal | duplication par processus; aucune écriture persistante | fonctionnellement mesuré, budget non accepté |
| Chargement paresseux | zéro coût avant première demande, puis coût proche de l'index actuel | première demande prend le chargement complet; synchronisation nécessaire | provenance inchangée | appels simultanés peuvent provoquer plusieurs constructions si verrou absent | réduit le démarrage à froid, pas la mémoire en usage |
| Service lexical partagé | une copie potentielle pour plusieurs clients | IPC ajoute latence; démarrage/service à superviser | nouvelle frontière protocolaire et disponibilité; provenance doit transiter | réduit duplication si un seul service; nécessite réseau/IPC et nouvelle surface d'exploitation | à évaluer seulement si multi-worker est requis |
| Index compact persistant isolé | potentiellement inférieur au Python objet; non mesuré | génération + I/O/mmap, lookup à mesurer | nouveau format versionné et empreinte secondaire à maintenir | écriture/migration/corruption à gouverner; interdit dans cette passe | aucune base/cache persistent ne doit être créée sans décision distincte |
| Recherche ciblée sans index complet | mémoire résidente probablement moindre | lecture/scan répétés d'un TSV de 33 MB; latence non mesurée et potentiellement élevée | chaque résultat doit conserver ordinal et SHA | faible duplication d'index, mais E/S concurrentes | option de recherche exploratoire, pas qualifiée |

Les options restent consultatives. Le contrat P6/KX108 n'est pas modifié; aucune option n'accorde d'autorité sémantique à Lexique.

## 8. HOLD et décision

HOLD maintenus :

- Baseline et pic mémoire du processus Brody réellement déployé : non observés.
- Profil Python 3.12 Linux du conteneur : non mesuré; le venv disponible est Python 3.13 Windows et n'a pas Uvicorn.
- RAM libre réelle dans la VM Docker : non relevée; aucun service n'y fonctionne.
- Nombre de processus/replicas réellement déployés : non établi au-delà de la configuration déclarée.
- PSS/USS et mémoire privée de l'index : non mesurés.
- Budget produit explicite : absent; `BUDGET_NOT_APPROVED`.
- Exactitude phonétique et références indépendantes : hors de ce gate et toujours distinctes du coût mémoire.

**Prochaine décision technique unique :** définir et approuver un budget d'exploitation mesurable (plafonds d'indexation/RSS par copie, temps de chargement, latence lookup, headroom minimal et nombre maximal de workers) pour le profil de déploiement retenu. Tant que cette décision n'existe pas, garder l'adaptateur isolé et non raccordé.

**Verdict final : `R2_E0_RESOURCE_GATE_PARTIAL`** — runtime de déploiement documenté et ressources machine observées, D2 publié et mesures isolées disponibles; les profils Brody actifs et le budget d'exploitation restent non mesurés/non approuvés. Ce verdict ne valide pas la qualité phonétique.
