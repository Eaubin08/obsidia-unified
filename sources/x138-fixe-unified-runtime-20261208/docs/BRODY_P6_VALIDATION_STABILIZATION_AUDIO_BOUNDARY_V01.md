# Brody P6 — validation, stabilisation phonétique et frontière audio V0.1

Date de consolidation : 2026-11-07

Périmètre : P1, BLF, P6-A/B/C/E/F/G/H/I, ressources linguistiques, frontière audio.

Mode : audit ciblé en lecture seule des producteurs; aucun correctif producteur appliqué.

## Verdict exécutif

- Les améliorations démontrées sont une meilleure **couverture de candidats morphologiques P1** sur les échantillons évalués, l'ajout de provenance lexicale et de traitements phonétiques/prosodiques consultatifs, ainsi qu'une conservation explicite des variantes et des abstentions.
- Les résultats 19/250, 240/250 et 249/250 ne sont pas trois mesures équivalentes. Le 19/250 mesure les correspondances de surface exactes FreeDict; le 249/250 mesure la présence d'au moins un candidat P1 concordant sur un autre échantillon; le 240/250 n'a pas été retrouvé dans les artefacts ciblés et reste non réconcilié.
- Aucun défaut général d'exécution P1/P6 des règles phonétiques ou syllabiques n'a été démontré dans l'analyse P6-V2. Les différences phonétiques restent compatibles avec des divergences de sources, d'éditions ou de conventions; plusieurs abstentions prosodiques sont justifiées par des entrées non comparables ou des frontières concurrentes.
- FreeDict reste une ressource opérationnelle à couverture limitée. Lexique 4.00, malgré sa couverture annoncée d'environ 190 000 formes, n'a pas été retrouvé localement, aucun chargeur n'a été établi et sa contribution à P1/P6 ou aux évaluations n'est pas mesurée.
- Les rimes et la métrique ne sont que des analyses candidates, sans validation indépendante adaptée démontrant une maîtrise générale.
- `AUDIO_COMPREHENSION = HOLD_NOT_DEMONSTRATED`; la prosodie acoustique est également en HOLD. Aucun enregistrement, corpus audio ni modèle acoustique n'a été téléchargé ou testé dans cette mission.
- P0–P5 : aucune modification producteur dans cette mission; les trois manifestes WIP sont restés modifiés et préservés. Aucun test n'a été relancé, aucun commit/push/merge/reset n'a été effectué.

## 1. État de reprise et préservation

État observé : branche `codex/brody-p6-r1-resource-audit-20261106`, HEAD `65d824a4f7dd4677a0686807a5a0b2e1a57e6e82`. Le worktree contenait déjà des changements non commis : les trois manifestes de corpus, de nombreuses preuves P6 non suivies et des preuves antérieures. Ils n'ont pas été modifiés par cette passe. Les sous-répertoires `temp` des preuves H, I et stabilization renvoient `Permission denied`; ils n'ont pas été contournés.

Les rapports P6-V/V2, les résumés publics et les manifestes de sources ont été utilisés comme preuves historiques. Les références détaillées LeXiK et les traces par forme sont locales et sous licence; elles ne sont ni recopiées dans ce rapport ni publiées ici.

Les SHA critiques documentés dans le registre V2 sont : base SQLite `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`; TEI FreeDict `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`; manifestes enregistrés alors : download `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd`, corpus `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1`, pin `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76`. Ces empreintes sont celles des preuves historiques, pas une nouvelle vérification cryptographique dans cette passe. Les manifestes locaux étaient déjà modifiés au démarrage; leurs empreintes courantes ne sont donc pas assimilées à ces valeurs historiques.

## 2. Chronologie des capacités et des vérifications

Les comptes PASS ci-dessous mesurent des campagnes de tests techniques successives. Ils ne mesurent ni la compréhension ni la maîtrise linguistique et les campagnes ne sont pas toutes directement comparables.

| Étape | Résultat technique historique | Capacité / portée attestée | Limite |
|---|---:|---|---|
| P5 préalable | 54 PASS / 0 FAIL | référence de tests P5 | pas une mesure P6 |
| P6 initial | 92 PASS / 0 FAIL | 38 contrôles P6 ajoutés aux 54 P5; structures expressives descriptives, lignes, répétitions, comparaisons candidates, provenance | couverture expressive bornée |
| P6-C | 129 PASS / 0 FAIL | contrôles de récupération/ingestion ciblés | sources d'origine et pertes non toutes réparées |
| P6-D | 144 PASS / 0 FAIL | préservation et récupération des sources | ressources phonétiques encore à décoder |
| P6-E | 157 PASS / 0 FAIL | extraction FreeDict vérifiée | dictionnaire bilingue à couverture limitée; pas de métrique |
| P6-F | 172 PASS / 0 FAIL | décodage phonétique partiel | notation source partiellement résolue; aucune vérification acoustique |
| P6-G | 195 PASS / 0 FAIL | noyaux, structures syllabiques et finales candidates | ne certifie pas rimes poétiques ni métrique générale |
| P6-H | 214 PASS / 0 FAIL | candidats métriques, rimes/strophes et projection expressive intégrée | fermeture bornée, règles françaises et références incomplètes |
| P6-I | 228 PASS / 0 FAIL | grounding lexical P1→FreeDict optionnel, traçable et ambiguïtés conservées | n'établit pas un lemme certain dans tous les cas |
| P6-V2 | 96 tests ciblés PASS / 0 FAIL | retest de l'évaluateur, diagnostics et reproductibilité | pas une nouvelle validation consolidée 228; aucun producteur changé |

Le rapport de stabilization P6-S mentionne 195 PASS / 0 FAIL sur son périmètre antérieur à H/I. Ce chiffre ne remplace donc pas 214/228. La référence 228 de P6-V/V2 est historique et n'a pas été exécutée de nouveau pour ce rapport.

## 3. Réconciliation des scores linguistiques

### 3.1 Échantillons et dénominateurs

| Résultat | Ce qui a été mesuré | Interprétation correcte |
|---|---|---|
| 19/250 | correspondance exacte de surface avec FreeDict dans l'échantillon V et l'échantillon confirmatoire V2 | couverture du dictionnaire épinglé sur ces formes, pas couverture morphologique générale |
| 240/250 | aucune occurrence retrouvée dans les rapports et artefacts P6-V/V2 ciblés ni dans la chronologie consultée | score sans provenance retrouvée; ne pas le comparer ni le revendiquer |
| 245/250 | formes ayant au moins un candidat P1 concordant dans l'échantillon diagnostic V2 | présence d'un candidat, non sélection ni certification du lemme |
| 311/318 | lignes/candidats morphologiques concordants dans l'échantillon diagnostic | précision sur les candidats émis; cinq formes sans candidat concordant, et alternatives conservées |
| 249/250 | formes de l'échantillon confirmatoire V2 ayant au moins un candidat P1 concordant | couverture de candidat selon la référence LeXiK, pas exactitude de l'analyse finale |
| 315/323 | candidats concordants dans ce même échantillon confirmatoire | 97,52 % de concordance parmi les candidats évalués; huit candidats non concordants |

L'échantillon confirmatoire V2 a été construit sur une fenêtre SHA-256 de 250 formes à l'offset 500, après filtres de provenance et de confiance; il est sans chevauchement avec les ensembles diagnostique et préliminaire consignés. Il s'agit cependant du même corpus LeXiK et de la même famille de sources, donc d'une réplication d'échantillonnage, pas d'une réplication par corpus indépendant.

### 3.2 Phonétique et syllabation

| Mesure | Résultat historique | Production, exactitude et abstention |
|---|---:|---|
| P6-F, V initial | 10/20 séquences exactes | 20 comparables; exactitude stricte 50 %; le dénominateur dépend des enregistrements prononcés comparables |
| P6-F, V2 confirmatoire | 10/19 strictes; 11/19 avec équivalences documentées `g↔ɡ` et NFC | 52,63 % strict; 57,89 % selon le comparateur secondaire. Sortie du producteur inchangée; les deux évaluations n'ont pas le même dénominateur |
| P6-G, V initial | 5 frontières émises, 5/5 concordantes; 15 abstentions sur 20 | output rate 25 %; correctness on output 100 %; qualité/justification des abstentions évaluée qualitativement dans V2 diagnostic |
| P6-G, V2 confirmatoire | 6 frontières émises, 6/6 concordantes; 13 abstentions sur 19 | output rate 31,6 %; correctness on output 100 %. Les 13 abstentions de cet échantillon confirmatoire n'ont pas toutes une classification publique individuelle; ne pas les qualifier toutes de justifiées |
| Finales sonores, V2 | 10/10 émissions concordantes; 9/19 abstentions | comparaison de finales seulement, pas rime poétique |

Les sorties correctes conditionnelles ne compensent pas la faible couverture. Les abstentions sont un indicateur distinct : dans le diagnostic V2, 10 des 15 refus venaient de séquences phonétiques non comparables et 5 de frontières syllabiques concurrentes; aucun défaut général de précondition ou d'ordre de règle n'a été reproduit. Cela étaye ces 15 refus diagnostiques, sans prouver chaque abstention du retest confirmatoire.

Les différences observées incluent `ʀ/ʁ`, `o/ɔ`, `e/ɛ` et `g/ɡ`. Certaines sont des différences entre transcriptions ou conventions; l'équivalence `g/ɡ` a été utilisée comme vue de comparaison documentée, pas comme réécriture du producteur. Aucun résultat ne permet de déclarer automatiquement FreeDict ou LeXiK supérieur pour chaque forme.

## 4. Ce que P1 apporte réellement

P1, via `parse_utterance` (`app/semantic/lattice/french_grammar.py`), analyse le texte et expose des tokens et des candidats morphologiques/grammaticaux. P6-I, via `ground_p1_tokens` et `analyze_text_with_lexical_grounding` (`app/semantic/lattice/lexical_grounding.py`), utilise les formes et candidats disponibles pour rechercher des entrées FreeDict, conserver plusieurs associations et transporter les références et incertitudes.

P1 apporte donc une **structure de candidats et des indices morphologiques** qui permettent davantage de correspondances lexicales que la seule recherche exacte de surface. Il ne prouve pas à lui seul quel candidat est le bon sens ou le lemme final. Les résultats 245/250 et 249/250 sont des intersections avec les lemmes de référence, pas une désambiguïsation sémantique complète.

Ressources effectivement attestées par les manifests V/V2 :

- **FreeDict fra-eng TEI 0.4.1 (2018-08-11)** : entrée opérationnelle E/F/I; 2 691 924 octets, SHA-256 ci-dessus; 8 505 entrées, 8 293 prononciations, 8 205 lemmes distincts prononcés, 212 entrées sans prononciation. Licence déclarée dans l'en-tête : GPL v2+. C'est la source de prononciations du pipeline, pas le gold phonétique.
- **LeXiK 1.0 / base 1.2.4 (octobre 2026)** : référence locale d'évaluation seulement; CC BY-SA 4.0; seules les lignes confiance A, avec au moins deux sources de provenance et filtres déclarés, sont retenues. Les fichiers de formes et provenance sont vérifiés par SHA dans le manifeste V. LeXiK n'est pas une ressource opérationnelle Brody et ses données brutes/résultats par forme restent séparés.
- **Corpus canonique SQLite** : P1 utilise l'infrastructure lexicale/morphologique du dépôt; les travaux R1 documentent des tables Morphalou et UniMorph présentes. Les preuves V/V2 ne permettent pas d'attribuer une fraction du score P1 à chaque table sans une ablation d'exécution appariée. Aucun chargeur/runtime Lexique 4 n'a été identifié.
- **Lexique 4.00** : documentation officielle indique environ 190 000 formes et une licence CC BY-SA 4.0, mais les fichiers ne sont pas sur disque; aucun chargeur opérationnel, consommation runtime/test ou gain mesuré n'a été retrouvé. Les mentions historiques « 180 000–190 000 » ne démontrent donc pas que Brody a exploité cette ressource.
- Aucun corpus audio ou modèle acoustique n'a été consommé dans les évaluations V/V2.

L'ablation V A/B est explicitement descriptive : la configuration A sans ressources n'a pas été exécutée comme un pipeline apparié; la configuration B utilisait P1 et FreeDict à travers E/F/G/I; aucune configuration C d'autres ressources n'était disponible par l'API. Il n'est donc pas possible de chiffrer causalement la contribution isolée de chaque composant.

## 5. Pourquoi les analyses phonétiques ou syllabiques divergent

1. **Couverture de source** : la mesure stricte FreeDict renvoie seulement 19 surfaces sur 250. Les formes absentes, formes fléchies non attestées ou prononciations absentes n'arrivent pas toutes au décodage; cette limitation n'est pas une erreur de règle.
2. **Convention et variation de transcription** : les divergences phonétiques ne se réduisent pas à un bug. Les éditions, notations et variantes des sources diffèrent; pour l'édition FreeDict concernée la convention historique reste partiellement documentée. Les symboles ambigus ne doivent pas être normalisés au-delà des correspondances justifiées.
3. **Sélection morphologique** : P1 peut conserver des alternatives; P6-I ne doit pas en choisir une arbitrairement. Les correspondances de candidats ne sont pas des associations sémantiques certaines.
4. **Frontières syllabiques** : les séquences phonétiques et les groupes consonantiques/glides peuvent autoriser plusieurs segmentations. P6-G conserve des alternatives et s'abstient si la frontière n'est pas démontrée. Le retest ne montre pas que chaque abstention est justifiée, mais les diagnostics V2 n'ont pas reproduit une erreur générale de règle.

La correction démontrée dans V2 concerne le **sélecteur d'échantillon de l'évaluateur** (filtrage déterministe tenant compte de la provenance) et une métrique comparative séparant les équivalences `g/ɡ`/NFC; aucun producteur linguistique P1–P6 n'a été modifié. Pas de correction producteur supplémentaire justifiée par cette passe.

## 6. Rimes et versification

P6-G compare des structures de finales phonétiques lorsqu'une transcription décodée est disponible. P6-H fournit des candidats métriques/rimaires, des alternatives et une projection expressive consultative. Les interfaces ne certifient pas généralement qu'une paire constitue une rime française, qu'elle est pauvre/suffisante/riche, ou qu'un vers respecte un mètre classique. E caduc, diérèse/synérèse, accentuation, liaison et convention de versification ne sont pas tous résolus au niveau requis pour une classification générale.

P6-V n'a pas trouvé de corpus de scansions/rimes indépendant et redistribuable suffisamment établi pour scorer ces capacités. Le protocole marque la métrique et la rime poétique `NOT_EVALUABLE`; les finales sonores ne sont pas comptées comme rimes. **RHYME_MASTERY = HOLD_NOT_DEMONSTRATED.** Toute validation future doit distinguer chaîne orthographique, finale phonologique, rime phonologique et convention de rime poétique.

## 7. Ressources externes audio — inventaire uniquement

Aucune de ces ressources n'a été téléchargée, intégrée, testée acoustiquement ou utilisée pour modifier Brody. Les volumes sont ceux des fiches officielles consultées et peuvent changer entre versions. Un format ASR avec transcription orthographique n'est pas une annotation IPA ni une référence acoustique phonémique.

| Source | Licence / volume / format annoncés | Capacité potentielle | Compatibilité Brody et limites |
|---|---|---|---|
| [Mozilla Common Voice Scripted Speech 26.0 — français](https://commonvoice.mozilla.org/fr/datasets) | Fiche : CC0-1.0, fr, ASR, MP3, 28,51 GB. Les conditions Common Voice précisent les garanties et responsabilités des contributeurs; vérifier la fiche et les termes de la version avant tout usage commercial. | Audio de parole lue et métadonnées de transcription pour une future étude ASR. | Inventaire seulement; pas de phonèmes, syllabes ou rimes annotés. Volume important; ne démontre aucune capacité Brody actuelle. |
| [Common Voice Spontaneous Speech 4.0 — français](https://commonvoice.mozilla.org/fr/datasets) | Fiche consultée : CC0-1.0, fr, ASR, MP3, 42,30 MB. | Petit candidat de diversité de parole spontanée avec texte associé. | Transcription orthographique, pas gold IPA ni compréhension native; vérifier la version actuelle et ses termes avant usage. La fiche consultée ne doit pas être confondue avec les versions plus récentes apparaissant sur le site. |
| [Audiocite.net / OpenSLR SLR139](https://openslr.org/139/) | 6 682 h, 28 485 fichiers, 130 locuteurs selon la fiche; MP3/JSON, plusieurs archives d'environ plusieurs Go. Licence dépend de chaque fichier : CC BY, BY-SA, BY-ND, BY-NC ou combinaisons. | Grande parole française lue, séparations train/dev/test annoncées. | Aucune licence globale exploitable; tri individuel requis, certaines restrictions incompatibles avec usage commercial ou transformation. Pas d'alignement phonémique prouvé par la fiche. À ne pas sélectionner sans filtre légal par élément. |
| [JV_TDM / ELRA-S0379](https://catalog.elra.info/en-us/repository/browse/ELRA-S0379/) | 37 chapitres de Jules Verne, un locuteur; 78 876 mots; environ 6 h 41 d'audio source. TextGrid avec tiers phonème, syllabe, transcription, POS, pauses et annotations prosodiques. La fiche indique que l'audio est séparément accessible sous CC BY-NC-SA; conditions d'accès/redistribution des annotations doivent être vérifiées auprès du catalogue ELRA avant décision. | Potentiel de recherche très ciblé sur alignement, syllabes et prosodie, avec un seul locuteur. | Dépendance de licence et biais fort d'un locuteur/texte; les annotations et l'audio ne doivent pas être assimilés à une validation indépendante générale. Pas de téléchargement dans cette passe. |
| [ACSYNT — documentation ORTOLANG](https://repository.ortolang.fr/api/content/sldr000832/v1/%C2%A7preview/ACSYNT_documentation.pdf), [politique de licences ORTOLANG](https://www.ortolang.fr/fr/aide/licences/) | Corpus oral français avec environ 124 017 mots, 23 locuteurs, WAV 22 kHz/16 bit mono et TextGrid/TXT d'alignement orthographique selon la documentation. Licence exacte d'accès/redistribution pour la ressource et ses fichiers : non établie dans l'audit documentaire disponible. | Données de parole et alignement orthographique; utile à un futur protocole si droits et annotations sont confirmés. | `LICENSE_UNKNOWN`; aucune annotation IPA garantie. Le document et l'accès doivent être vérifiés avant toute réutilisation; aucune intégration. |

Sources publiques supplémentaires étudiées comme pistes en P6-V (non téléchargées/non utilisées) : Metrique en Ligne, sans licence de redistribution vérifiée pour l'export identifié; Oupoco, sous-ensemble aux droits mixtes non clarifié; MetaNet français, conditions de redistribution des données non établies. Elles ne sont pas des références de rimes ou de langage figuré qualifiées pour ce rapport.

Cette liste est un inventaire de sources existantes, pas une demande de collecte. Elle ne déclenche aucune action sur l'audio.

## 8. Frontière texte / son et registre HOLD

| Capacité | Statut | Preuve et limite |
|---|---|---|
| A — Texte→IPA | `PARTIALLY_DEMONSTRATED` | P6-E/F récupère et décode des prononciations écrites FreeDict; couverture basse sur l'échantillon, convention partiellement non résolue, sans validation acoustique. C'est en partie lookup de dictionnaire, pas conversion générale graphème→phonème. |
| B — IPA→référence | `PARTIALLY_DEMONSTRATED` | comparaisons à LeXiK sur formes à sources admissibles; 10/19 strictes et 11/19 avec équivalences documentées dans le retest. LeXiK est consensus multi-source, pas jugement humain absolu. |
| C — Audio→phonèmes | `HOLD_NOT_DEMONSTRATED` | Aucun chemin natif Brody établi, aucun test de signal, aucun alignement acoustique exécuté. |
| D — Audio→langage | `HOLD_NOT_DEMONSTRATED` | Une route optionnelle `/v1/speech/transcribe` délègue à `speech_backend.transcribe`, mais aucun backend configuré/fonctionnel n'est démontré par les éléments inspectés. Ne pas appeler la route. Une interface de transcription externe ne serait pas preuve d'une compréhension acoustique native. |
| E — Audio→prosodie | `HOLD_NOT_DEMONSTRATED` | Aucun traitement acoustique de rythme/intonation/pause démontré dans la stack Brody examinée. |
| Shazam Cognitif / `spectral_hash` | `NOT_AUDIO_EVIDENCE` | Le composant étudié reçoit des vecteurs/charge textuelle; le `spectral_hash.py` consulté tokenise du texte et calcule des caractéristiques textuelles (longueurs, ponctuation, compteurs et hash), pas un spectre de signal sonore. Tests de contexte seul : pas de décision/acte. |
| True Voice adapter observé | `NOT_AUDIO_EVIDENCE` | Adaptateur textuel/conversationnel; son nom ne prouve pas synthèse ni reconnaissance vocale. Aucune synthèse vocale réelle n'a été démontrée. |

Ainsi, synthèse, reconnaissance et compréhension sonore restent des capacités distinctes. Aucune compétence audio native ne peut être inférée de transcriptions IPA écrites ou de la présence d'une route configurable.

## 9. Matrice de capacité consolidée

| Domaine | Statut | Ce qui est établi | Preuve manquante / limite |
|---|---|---|---|
| Morphologie P1 | `PARTIALLY_DEMONSTRATED` | candidats morphologiques évalués, avec 249/250 formes ayant au moins un candidat concordant dans le retest confirmatoire | exactitude des décisions finales, couverture représentative et ablation des tables canoniques |
| Lexical grounding P6-I | `PARTIALLY_DEMONSTRATED` | lookup optionnel, provenance, alternatives et ambiguïtés conservées | couverture plus large, ressources supplémentaires qualifiées et mesure contrôlée de contribution |
| Prononciations P6-E | `PARTIALLY_DEMONSTRATED` | extraction sourcée FreeDict | complétude et diversité de la prononciation française |
| Décodage P6-F | `PARTIALLY_DEMONSTRATED` | décodage candidat et conservation du brut/incertain | convention intégrale et référence phonétique indépendante plus forte |
| Syllabation P6-G | `PARTIALLY_DEMONSTRATED` | sorties émises bien concordantes sur petits sous-échantillons; abstentions visibles | couverture, frontières indépendantes et justification publique de chaque refus |
| Métrique P6-H1 | `IMPLEMENTED_NOT_VALIDATED` | sorties candidates et alternatives | corpus indépendant de vers avec convention documentée |
| Rimes P6-G/H2 | `IMPLEMENTED_NOT_VALIDATED` | comparaisons de finales et candidats structurés | gold indépendant pour rime, richesse, genre et schéma strophique |
| Figures / projection H3 | `PARTIALLY_DEMONSTRATED` | détection/projection descriptive limitée | interprétation figurative contextuelle indépendante; familles sémantiques non couvertes restent non implémentées |
| Audio compréhension | `HOLD_NOT_DEMONSTRATED` | interfaces/periphery limitées inventoriées | entrée acoustique reproductible, backend démontré, protocole indépendant et validation audio distincte — hors mission actuelle |
| Prosodie acoustique | `HOLD_NOT_DEMONSTRATED` | aucune capacité active établie | signal, annotations et protocole, à traiter dans une mission future seulement |
| Généralisation linguistique | `HOLD_NOT_DEMONSTRATED` | retest disjoint au niveau des formes dans le même corpus LeXiK | corpus réellement indépendant, formes/constructions hors distribution et test fixé avant résultat |

## 10. Réponses aux questions de mission

1. **Capacités acquises :** extraction de prononciations sourcées, décodage phonétique candidat, prosodie syllabique et finales candidates, structures expressives limitées, grounding P1→FreeDict avec provenance/alternatives et projection P6 consultative.
2. **Couverture vs exactitude :** 19/250 est couverture de surface FreeDict; 249/250 est couverture de candidats P1 concordants, non exacte reconnaissance finale. 10/19 et 11/19 mesurent exactitude conditionnelle du décodage sous deux critères. Six sur six frontières émises justes signifient une précision conditionnelle haute à faible output rate, avec 13 abstentions.
3. **Rôle P1 :** apporte analyses, tokens, spans et candidats morphologiques qui nourrissent le lookup. Il ne transforme pas le candidat lexical en certitude sémantique.
4. **Ressources testées :** FreeDict comme entrée opérationnelle; LeXiK 1.0 comme référence locale évaluatrice, jamais comme source opérationnelle; infrastructure canonique Morphalou/UniMorph existe mais sa contribution aux scores n'a pas été isolée; Lexique 4 n'était pas chargé.
5. **Causes des échecs :** couverture FreeDict, variantes/conventions entre transcriptions et ambiguïtés de segmentation; aucun défaut général de règle démontré.
6. **Abstentions :** les 15 refus diagnostiques V2 s'expliquent par 10 séquences non comparables et 5 frontières concurrentes. Les 13 abstentions confirmatoires restent non classées individuellement; elles ne sont pas automatiquement des succès.
7. **Ressources à réutiliser :** Lexique 4.00 pour couverture morphologique/lexicale après récupération et contrat de licence; Morphalou/UniMorph déjà présents en canonique; pour futur inventaire acoustique, Common Voice (CC0 selon fiche), JV_TDM (droits à vérifier) ou ACSYNT (licence non vérifiée), tandis qu'Audiocite exige filtrage par fichier.
8. **Rimes :** comparaison structurée de finales écrites/phonétiques candidates seulement; aucune maîtrise générale ou certification acoustique démontrée.
9. **Composants sonores trouvés :** route de transcription configurable avec backend non démontré, traitements Shazam/spectral à nature textuelle dans le périmètre observé, adaptateur True Voice textuel. Aucun ASR natif, synthèse vocale opérationnelle ni analyse prosodique acoustique n'est établi.
10. **Preuves acoustiques manquantes :** backend et version configurés, protocole de référence audio légalement réutilisable, mesure reproductible audio→phonèmes/transcription, contrôles indépendants et preuve de traitement du signal. Cette mission ne les lance pas.
11. **Preuves de généralisation manquantes :** un corpus hors LeXiK/FreeDict, échantillon pré-enregistré non exposé au développement, formes/constructions nouvelles, sorties et abstentions évaluées séparément.
12. **Corrections :** aucune correction producteur n'est justifiée maintenant. Le correctif de sélection d'échantillon V2 est un correctif d'évaluation déjà acquis. L'intégration d'une ressource lexicalement plus large requiert une décision séparée; audio et généralisation restent HOLD.

## 11. Vérifications de cette passe et carte de reprise

- Consultation ciblée des rapports P6-V, P6-V2 et des protocoles/manifests de référence; pas de nouvel audit P0–P5.
- Vérification de l'état Git : R1, HEAD `65d824a4f7dd4677a0686807a5a0b2e1a57e6e82`; changements WIP détectés et préservés.
- Consultation documentaire externe des fiches Common Voice, OpenSLR SLR139, ELRA JV_TDM et documentation/politique ORTOLANG ACSYNT; aucune archive téléchargée.
- Aucun test relancé : aucun producteur n'a changé et les scores historiques sont rapportés comme historiques, non comme nouvelle validation.
- Aucune écriture canonique, aucun lancement de service/audio, aucun commit, push, merge ou reset.
- Rapport ajouté localement : `docs/BRODY_P6_VALIDATION_STABILIZATION_AUDIO_BOUNDARY_V01.md`.

### Prochaine décision technique unique

Décider si une passe séparée peut **récupérer et inspecter Lexique 4.00** à partir de sa source officielle et vérifier licence, empreinte, champs et compatibilité avec P1 avant toute intégration. C'est la piste écrite ayant le meilleur potentiel de couverture déjà documenté; elle ne doit pas être confondue avec une contribution déjà mesurée. Le chantier audio reste en HOLD.

## Verdict final

`WRITTEN_PHONETICS_ACTIVE — PARTIALLY_DEMONSTRATED`

`EXTERNAL_AUDIO_RESOURCES = INVENTORY_ONLY`

`AUDIO_COMPREHENSION = HOLD_NOT_DEMONSTRATED`

`RHYME_MASTERY = HOLD_NOT_DEMONSTRATED`

`LINGUISTIC_GENERALIZATION = HOLD_NOT_DEMONSTRATED`

`P0–P5 PRESERVED (aucune modification producteur dans cette passe)`

`P6 OVERALL PARTIAL`
`P7_NOT_STARTED`

**AVANT, BRODY…** disposait d'analyses grammaticales et de candidats morphologiques, sans chaîne P6 complète de prononciation sourcée à prosodie consultative.

**MAINTENANT, BRODY…** peut relier certaines analyses P1 à FreeDict, décoder des prononciations écrites et produire des candidats syllabiques, métriques, rimaires et expressifs en conservant leurs sources et leurs incertitudes.

**RESTE À FAIRE / HOLD…** mesurer la couverture avec des ressources lexicales supplémentaires qualifiées, valider la phonétique et les frontières métriques/rimaires avec des références indépendantes adaptées, et garder compréhension audio et généralisation en HOLD faute de preuve.
