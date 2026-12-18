# Brody P6 — information preservation & representation trace V0

Date : 2026-11-11

Repository : `Eaubin08/obsidia-x108-proofs`

Clone : `C:\Users\Aubin\source\obsidia-brody`

Mode : forensic / diagnostic, producteurs en lecture seule.

## 1. État Git et limites d’inspection

État relevé au début de la passe :

- Branche : `codex/brody-p6-r1-resource-audit-20261106`.
- HEAD : `d026594f05d2343e2c7e708bf8eec8b6a1959d78` — correspond au commit de référence fourni.
- Les branches historiques P6-Evidence, H, I, Stabilization, V et V2 sont présentes localement.
- Le rapport P6 V0.1 et le rapport R1 sont présents. Aucun fichier `BRODY_INFORMATION_PRESERVATION_REPRESENTATION_TRACE_V0.md` antérieur n’a été trouvé; le nouveau rapport ne remplace donc aucun rapport de traçabilité existant.
- Trois manifestes déjà modifiés : `data/linguistic_corpus/DOWNLOAD_MANIFEST.json`, `MANIFEST.json`, `PRE_REASONING_CORPUS_PIN_V1.json`.
- Des dossiers de preuves, dont des dossiers `combined/temp` et `consolidated/temp`, apparaissent comme WIP non suivis. Git a signalé des accès refusés à certains sous-dossiers `temp`. Ils n’ont été ni nettoyés, ni lus par contournement, ni déplacés.

Les seules exécutions fonctionnelles de cette passe ont été des appels ciblés aux fonctions existantes sur six chaînes textuelles (`mari`, `Marie`, `marié` et trois contextes courts), avec l’archive FreeDict locale déjà vérifiée. Aucun test de suite n’a été relancé. Aucune écriture n’a été faite dans les données canoniques, les manifestes ou les preuves historiques. L’absence de signal audio original pour `lait / café` est une limite de l’entrée, pas un résultat d’analyse.

Le chemin de rapport demandé était disponible. Cette création de rapport est l’unique ajout de cette passe.

## 2. Question d’enquête

Question appliquée : **la distinction est-elle présente dans l’entrée, conservée dans les représentations intermédiaires, transformée, perdue ou sélectionnée sans justification ?**

Les observations ne permettent pas d’attribuer à l’avance un échec à la phonétique, au lexique, à la grammaire ou à SENS. Pour les trois formes principales, le texte différencie effectivement les formes; P1 et le sidecar FreeDict fournissent des analyses/entrées; le grounding P6-I conserve des branches lexicales ambiguës. Le premier écart structurel observé est à la frontière de consommation : le chemin SENS observé appelle P1 directement et ne consomme pas le paquet P6-I. Le fait que cette liaison soit absente ne prouve pas, à lui seul, qu’elle était contractuellement requise ou que SENS a produit une interprétation erronée.

## 3. Chemin réel et statut des liaisons

### 3.1 Tableau source → transformation → consommateur

| Liaison | Code observable | Statut | Résultat / limite |
|---|---|---|---|
| Texte brut → tokenisation P1 | `french_grammar._tokenize` (`app/semantic/lattice/french_grammar.py:180`), appelé par `parse_utterance` (`:2875`) | Liaison réelle | Les tokens portent `raw`, `normalized`, spans et analyses. La forme brute conserve la casse; `normalized` est en minuscules (`t.low`). |
| P1 → structure grammaticale | `parse_utterance` (`french_grammar.py:2875`; objets token autour de `:5261`; alternatives syntaxiques autour de `:5862`) | Liaison réelle | Produit `selected_nature`, `nature_analyses`, alternatives et une structure de proposition. Les alternatives syntaxiques ont un champ `semantic_resolution=False`; l’analyse morphologique n’est pas une preuve de sens lexical. |
| P1 → grounding P6-I | `_p1_words`, `_morphology`, `ground_p1_tokens` (`app/semantic/lattice/lexical_grounding.py:98, 125, 155`) | Liaison réelle, consultative | Le code lit les formes brutes, normalisées, toutes les `nature_analyses` et les `morphological_alternatives`. Il fait des recherches `casefold`, garde les candidats/entrées, et ne choisit ni POS, ni sens, ni prononciation. |
| TEI FreeDict → extraction P6-E | `extract_freedict_pronunciations` (`app/semantic/lattice/freedict_phonetics.py:134`) | Liaison réelle sur source vérifiée | Vérifie l’identité, le SHA, la taille et le TEI; fournit formes, entrées, références et transcriptions brutes. Données locales de preuve : `docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei`; SHA historique vérifié `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`. |
| Extraction P6-E → recherche par forme | `lookup_freedict_pronunciations` et `lookup_freedict_lexical_forms` (`freedict_phonetics.py:282, 292`) | Liaison réelle | Recherche sur les entrées extraites; plusieurs entrées et variantes peuvent rester distinctes. La ressource épinglée est FreeDict `fra-eng` 0.4.1. |
| P6-E → P6-F | `decode_freedict_pronunciation` (`freedict_phonetics.py:387`), appelé par le pipeline P6-I (`lexical_grounding.py:282+`) | Liaison réelle | Décode une transcription candidate en gardant la provenance et les incertitudes. La notation historique FreeDict n’est pas entièrement déclarée par la source; aucun contrôle acoustique n’est fait. |
| P6-F → P6-G | `analyze_freedict_syllabification` et `analyze_freedict_final_sounds` (`app/semantic/lattice/phonetic_prosody.py:101, 235`) | Liaison réelle | Produit noyaux/frontières candidates et finales candidates; les statuts restent conditionnels. Cela ne prouve pas une syllabation métrique ou une rime. |
| P6-G → H1/H2 | `build_french_versification_evidence` (`app/semantic/lattice/french_versification.py:583`), appelé dans `analyze_text_with_lexical_grounding` (`lexical_grounding.py:282`) | Liaison disponible et appelée dans le pipeline P6-I | La chaîne renvoie les statuts métriques/rimaires candidats ou non résolus, sans certification automatique. |
| P6-H → projection expressive H3 | `project_expressive_structures` (`app/semantic/lattice/expressive_structures.py:86`), appelé par `lexical_grounding.py:340` | Liaison réelle dans le pipeline P6-I | Projection consultative. Le module conserve un candidat littéral, les alternatives et les incertitudes; il ne choisit pas automatiquement une interprétation figurée. |
| Texte → SENS | `sens_state_entries` (`app/harness/state_explicit/sens_adapter.py:44`) appelle `parse_utterance`, `governable_summary` et `semantic_closure`; une branche conditionnelle de l’API Brody l’appelle à `apps/obsidia_api/routes/brody.py:1082-1085` | Liaison réelle, conditionnelle | SENS reçoit une frame P1 et en sérialise les champs, incertitudes et statut de clôture. Dans ce chemin observé, aucun appel à `analyze_text_with_lexical_grounding`, aucune entrée P6-E/F/G/H n’est injectée. |
| P6-I → SENS | Recherche ciblée des appels dans `app/`, `apps/`, `tests/`, `tools/` | **Liaison absente du runtime SENS observé** | `analyze_text_with_lexical_grounding` est appelé par son propre module, les outils d’évaluation/diagnostic et les tests; aucun consommateur SENS/API de ce paquet n’a été trouvé dans le périmètre recherché. Cela ne démontre pas que la liaison est nécessaire ni ne constitue à lui seul un défaut fonctionnel. |

Le pipeline fonctionnel P6-I est donc disponible : `texte → P1 → grounding FreeDict → décodage → prosodie → candidats métriques/rimaires → projection H3`. Il n’est pas démontré que cette sortie soit ensuite consommée par SENS. Le chemin SENS constaté est distinct : `texte → P1 → résumé/semantic_closure → StateEntry`.

## 4. Cas `mari / Marie / marié`

### 4.1 Résumé des observations reproduites

| Entrée / contexte | P1 observable | Grounding et prononciations FreeDict | P6-F/G/H et interprétation |
|---|---|---|---|
| `mari` | `raw=mari`, `normalized=mari`, span `[0,4]`, nature sélectionnée `NOUN`, analyse `noun:mari`. | Correspondance de surface exacte et candidat morphologique `mari`; TEI `entry:005166`, variante `entry:005166/form:1/pron:1`, brut `maʀi`; un seul candidat de prononciation dans l’exécution. | P6-G retourne `SYLLABIFICATION_SUPPORTED` et des finales candidates, conditionnels au décodage de la notation source. H1/H2 isolés renvoient des statuts candidats, qui ne constituent pas une évaluation de vers. H3 ne produit aucun procédé figuratif. |
| `Marie` (isolé) | `raw=Marie`, `normalized=marie`, span `[0,5]`; P1 sélectionne `VERB`, avec analyses `noun:marie` et `verb:marier`, alternative `marier`. | `AMBIGUOUS_BINDING`: entrée proper name/lemme `Marie`, variante `entry:000528/...`, brut `maʀi`; et candidat flexionnel de `marier`, `entry:005169/...`, brut `maʀje`. Les deux variantes restent visibles. | Deux analyses de prononciation décodées; une syllabation est soutenue et l’autre conserve des alternatives. Aucune sortie ne choisit l’identité de Marie ou le sens verbal. H3 ne sélectionne pas d’interprétation. |
| `marié` (isolé) | `raw=marié`, `normalized=marié`, span `[0,5]`; P1 sélectionne `VERB`, mais expose aussi `adj:marié`, `noun:marié`, `verb:marier` et `other:marier`, avec alternative morphologique `marier`. | `AMBIGUOUS_BINDING`: candidat `marier` via forme fléchie (`entry:005169`) et deux entrées `marié` (`entry:005172`, `entry:005173`); les transcriptions listées sont `maʀje`. Les trois références de source restent séparées, pas fusionnées. | Trois décodages candidats; P6-G conserve `SYLLABIFICATION_ALTERNATIVES` pour les branches observées. H1/H2 restent candidats/non résolus selon le texte. Pas de sélection sémantique finale. |
| `Marie est mariée.` | P1 sélectionne `NOUN` pour `Marie` dans ce contexte, mais conserve l’analyse verbale `marier`; le token `mariée` est sélectionné `VERB` avec analyses adjective, nominale et verbale. | P6-I conserve les candidats de `Marie` et plusieurs références pour `mariée`; la différence de contexte ne réduit pas les branches lexicales au seul sens attendu d’une lecture particulière. `est` est lui aussi ambigu dans le grounding. | P6-I renvoie `METRIC_UNRESOLVED` et `RHYME_UNRESOLVED` pour la phrase; projection H3 sans procédé sélectionné. Le statut SENS est `KNOWN` dans l’adaptateur testé, mais ce statut décrit la clôture de la frame et n’est pas une preuve que le sens lexical ou la lecture de « mariée » est désambiguïsé. |
| `Il est marié.` | P1 sélectionne un prédicat `marier` pour `marié`, tout en conservant ses analyses `adj/noun/verb/other`; `est` reste morphologiquement alternatif. | P6-I maintient trois branches lexicales/prononciatives pour `marié`, ainsi que des branches pour `est`. | La métrique et la rime sont non résolues; aucun sens lexical final ou jugement sur l’état marital ne doit être inféré du seul statut de frame. |
| `Mon mari est arrivé.` | P1 sélectionne `mari` comme nom; `est` garde des analyses en conflit; `arrivé` garde plusieurs catégories/candidats, et la frame expose le prédicat `arriver`. | P6-I rattache `mari` à FreeDict; les tokens fonctionnels/ambigus ont plusieurs candidats ou états incertains. | La sortie P6 est consultative. Aucun résultat ne montre que P6 modifie la frame SENS. |

### 4.2 Où la distinction est conservée ou transformée

1. **Entrée brute** : `mari`, `Marie` et `marié` sont distincts. Pour `Marie`, la majuscule est présente dans `raw`.
2. **Normalisation P1** : les formes sont conservées dans `raw`; `normalized` passe `Marie` à `marie`. Ainsi, la casse ne peut plus distinguer les entrées dans la recherche normalisée, mais elle reste disponible dans le token brut.
3. **Candidats P1** : les catégories et lemmes sont fournis, parfois avec alternatives. Les champs `verified_fact` sont faux dans les exemples; les alternatives ne constituent pas un lemme attesté final. P1 peut sélectionner une nature syntaxique contextuelle tout en gardant d’autres analyses.
4. **Grounding P6-I** : `_morphology` lit les lignes de `nature_analyses` et `morphological_alternatives`, puis `ground_p1_tokens` utilise `casefold` sur la forme brute, normalisée et les lemmes candidats. Il conserve `selected_nature` dans la sortie mais ne s’en sert pas pour élaguer les analyses. La politique explicite du module est de ne choisir ni POS, ni entrée, ni sens, ni prononciation. Pour `Marie` et `marié`, plusieurs références sont donc conservées.
5. **Prononciation** : les formes attestées différencient au moins la branche `Marie`/`mari` (`maʀi`) et la branche verbale `marier` (`maʀje`). Il s’agit de transcriptions écrites de la source, non d’une vérification acoustique ou de la preuve que le contexte exige l’une des branches.
6. **SENS** : le chemin SENS appelle le parseur P1 indépendamment. Les exemples produisent des unités/candidats et un statut de clôture, mais le code du consommateur ne reçoit pas le grounding P6-I. Il n’existe donc pas, dans ce chemin, de décision finale qui combine les prononciations et les structures P6.

**Premier écart démontré :** le paquet lexical/phonétique P6-I est optionnel et n’est pas transmis au consommateur SENS observé. Dans le pipeline P6-I lui-même, le premier non-classement est l’`AMBIGUOUS_BINDING` créé par la multiplicité des analyses/entrées; ce comportement conserve l’incertitude au lieu de sélectionner arbitrairement. Les preuves ne qualifient pas cette abstention de défaut.

## 5. Cas vocal `lait / café`

Aucun signal acoustique original ni transcription de provenance n’est fourni pour cette reprise. Les anciennes mentions de différences d’intonation/prononciation ne permettent pas de reconstruire l’onde, de comparer les phonèmes, d’identifier un point de perte ou d’attribuer le problème à l’ASR, au texte ou au module audio.

- `AUDIO_SOURCE_UNAVAILABLE`
- `ACOUSTIC_DIFFERENCE_UNVERIFIED`
- `LOSS_ORIGIN_UNDETERMINED`

La chaîne écrite FreeDict et ses transcriptions ne sont pas des substituts au signal original. Aucun enregistrement, transcription supplémentaire, corpus vocal ou test ASR n’a été créé ou demandé.

## 6. Registre des informations et classification

| Élément | Statut | Catégorie applicable | Preuve / limite |
|---|---|---|---|
| Formes `mari`, `Marie`, `marié` dans l’entrée | Préservées dans `raw` et les spans | aucune perte démontrée | Appels reproductibles P1 et P6-I ci-dessus. |
| Casse de `Marie` | Préservée dans le token brut; abaissée dans `normalized` et `casefold` de lookup | transformation connue, pas erreur démontrée | `french_grammar.py:180`; `lexical_grounding.py` docstring/fonction `ground_p1_tokens` (`:155`). |
| Analyses morphologiques multiples | Préservées par P1 puis propagées dans grounding | `AMBIGUITY_COLLAPSE` non observé | P6-I retourne `AMBIGUOUS_BINDING` et des entrées distinctes. |
| Exactitude du classement grammatical de `Marie/marié` dans tout contexte | `UNDETERMINED` | `UNDETERMINED` | Petit échantillon de phrases, pas de benchmark dédié à ces formes; pas de vérification experte indépendante. |
| Prononciations FreeDict des entrées présentes | Présentes et sourcées dans le sidecar | aucune absence de ressource pour les branches examinées | Références d’entrée/variante et transcriptions réelles ci-dessus; la notation reste conditionnelle. |
| Sélection contextuelle d’une entrée/sens par P6-I | Non effectuée | comportement explicitement non sélectionneur; pas de `SEMANTIC_INTERPRETATION_ERROR` prouvé | `lexical_grounding.py:155` et génération de statut ambigu. |
| P6-I vers SENS/API | Non trouvée dans le chemin runtime inspecté | liaison absente; `UNDETERMINED` quant au défaut | SENS appelle `parse_utterance`; les outils/tests P6-I appellent le pipeline; contrat d’injection dans SENS non démontré. |
| Différence acoustique `lait/café` | Non vérifiable | `UNDETERMINED` | Source audio manquante; trois statuts de HOLD conservés. |
| Couverture lexicale générale | Partielle | `LEXICAL_RESOURCE_MISSING` pour formes non couvertes, mais pas cause des trois entrées déjà trouvées | FreeDict n’est pas exhaustif; l’échantillon V2 établit 19/250 de correspondances exactes, métrique qui ne mesure pas toutes les correspondances morphologiques. |
| Phonétique des transcriptions observées | Candidate, conditionnelle | `UNDETERMINED` pour justesse audio/source absolue | Une transcription de dictionnaire est lisible par P6-F, mais source IPA/convention et accent ne sont pas validés acoustiquement ici. |

Aucune preuve ne justifie les catégories `MORPHOLOGICAL_ANALYSIS_ERROR`, `PHONETIC_REPRESENTATION_ERROR`, `TRANSCRIPTION_INFORMATION_LOSS`, `SEMANTIC_INTERPRETATION_ERROR` ou `CONSUMER_INTEGRATION_ERROR` comme défaut avéré. Le constat d’une liaison P6-I→SENS absente est descriptif; faute de contrat qui la requiert, il reste `UNDETERMINED` s’il s’agit d’un défaut.

## 7. Lexique 4.00 — réévaluation de R2

R1 classait Lexique 4.00 `READY_WITH_CONDITIONS` comme candidat de couverture et d’enrichissement morpho-phonologique. Le rapport R1 indique environ 190 000 formes et décrit le corpus comme contenant formes, lemmes et informations phonologiques; l’archive n’a pas été téléchargée ni inspectée dans cette mission.

Pour le cas `mari / Marie / marié` :

- **Information manquante aujourd’hui :** aucune entrée FreeDict n’est manquante pour ces formes examinées. Ce qui reste non sélectionné est le lien contextuel entre analyse syntaxique, candidat lexical/forme, variante de prononciation et éventuel sens.
- **Ce que Lexique 4.00 pourrait apporter :** plus de formes françaises et une ressource de représentations phonologiques/morphologiques, à confirmer sur l’archive exacte, ses champs et sa licence.
- **Exploitation par la stack actuelle :** pas directement. Le grounding P6-I valide strictement l’identité/version/SHA FreeDict et n’a pas de sélecteur multi-ressource. Un adaptateur distinct, une priorité explicite, une gestion des conflits et la conservation de la provenance seraient nécessaires. Aucun de ces mécanismes n’est démontré pour Lexique 4.
- **Est-ce que davantage de couverture résout le constat présent ?** Non pour les trois formes observées : elles sont déjà retrouvées. Une ressource plus grande pourrait réduire certaines absences sur d’autres formes, mais ne résout pas la conservation des ambiguïtés ni l’absence de passage P6-I→SENS.
- **Preuve nécessaire avant acquisition/intégration :** archive/version exacte, licence et droits de transformation/redistribution, SHA/format/champs; mesure ciblée des formes absentes de FreeDict; correspondance démontrée entre ses champs et le contrat de grounding; protocole de résolution des conflits; référence indépendante préservée hors chemin opérationnel.

**Décision pour cette mission :** ne pas acquérir ni intégrer Lexique 4.00 sur la seule base du cas triadique. `READY_WITH_CONDITIONS` reste une qualification de candidat pour améliorer la couverture générale, pas une correction démontrée du premier écart localisé. LeXiK demeure une référence d’évaluation séparée et hors opérationnel.

## 8. HOLD conservés

- `AUDIO_SOURCE_UNAVAILABLE`, `ACOUSTIC_DIFFERENCE_UNVERIFIED`, `LOSS_ORIGIN_UNDETERMINED` pour `lait / café`.
- Compréhension audio et traitement acoustique : non évalués; aucun test ni chemin acoustique fiable n’est établi par cette mission.
- Prononciation source : transcription écrite candidate, pas confirmation acoustique.
- Désambiguïsation des sens `Marie/marié` : non démontrée; alternatives conservées.
- Rimes/métrique : les statuts retournés sur des chaînes courtes sont candidats/non résolus, pas une mesure de qualité de vers.
- Utilisation runtime d’une ressource autre que FreeDict dans le pipeline P6-I : non démontrée.
- Utilisation des sorties P6 par le chemin SENS observé : absente; nécessité contractuelle indéterminée.
- Lexique 4.00 : non disponible/intégré dans ce clone et non qualifié pour cette correction.

## 9. Conclusion

### CE QUI FONCTIONNE

**Preuve :** P1 préserve les formes brutes/spans et expose catégories et analyses candidates. L’extraction FreeDict locale vérifie la source. Pour les exemples, P6-I retrouve `mari`, `Marie`, `marié`, récupère des prononciations référencées et transporte les variantes; il marque les cas multiples `AMBIGUOUS_BINDING`. P6-G/H3 renvoie des statuts consultatifs et aucune interprétation figurée sélectionnée.

**Hypothèse :** ces capacités peuvent aider d’autres textes contenant des formes couvertes par FreeDict; l’échantillon demandé ne démontre pas cette généralisation.

**Absence de preuve :** pas de preuve acoustique ni de validation indépendante de la désambiguïsation finale.

### CE QUI SE PERD OU RESTE INDÉTERMINÉ

**Preuve :** `Marie` est abaissé en `marie` dans `normalized` et le lookup est `casefold`; la casse brute reste néanmoins accessible. Le chemin SENS observé n’injecte pas P6-I. L’audio `lait/café` est absent.

**Hypothèse :** tenir compte de la sélection syntaxique P1 ou injecter les candidats P6 dans SENS pourrait être utile; aucune preuve ne montre encore quelle règle de priorité serait correcte.

**Absence de preuve :** on ne sait pas si le sens final voulu est perdu dans un consommateur ultérieur, car ce consommateur n’est pas dans le chemin P6-I testé; aucune cause de perte acoustique n’est attribuable.

### CE QUI DOIT ÊTRE CORRIGÉ

**Preuve :** aucun défaut producteur général ou sélection arbitraire n’a été reproduit. P6-I conserve les branches concurrentes.

**Hypothèse :** un raccord futur pourrait être souhaitable si un contrat fonctionnel exige que SENS voie les preuves P6.

**Absence de preuve :** aucun changement de code n’est autorisé ou justifié par cette trace seule. Il faut d’abord décider si et comment SENS doit consommer un résultat lexical/phonétique consultatif.

### CE QUI RESTE EN HOLD

**Preuve :** source audio manquante; aucune liaison runtime P6-I→SENS observée; ambiguïtés lexicales et métriques restent visibles.

**Hypothèse :** un corpus audio légalement qualifié ou une ressource lexicale plus large pourrait répondre à d’autres questions, mais pas au cas local sans protocole d’intégration et de référence.

**Absence de preuve :** compréhension acoustique, interprétation de sens définitive, exactitude de la prononciation par écoute, maîtrise générale des rimes et généralisation ne sont pas démontrées.

### PROCHAINE DÉCISION TECHNIQUE UNIQUE

Décider si le contrat SENS doit consommer, à titre consultatif et sans autorité de sélection, les candidats/provenances du pipeline P6-I. Cette décision est prioritaire sur l’acquisition de Lexique 4.00 pour le cas observé : les trois formes possèdent déjà des entrées, alors que le chemin P6-I→SENS n’est pas présent dans le runtime inspecté. Aucun raccordement ne doit commencer avant cette validation.
