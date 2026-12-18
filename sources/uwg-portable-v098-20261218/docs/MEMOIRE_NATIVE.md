# Mémoire native — récupération et raccordement

**Statut : composants historiques non inventoriés dans ce dépôt.**

La vision comprend mémoire fractale, nuages de points, représentations multidimensionnelles et symboliques, ARS, mécanismes inspirés des fourmis et abeilles, mémoires de travail/épisodique/sémantique/procédurale, consolidation et oubli.

## Règle de récupération

1. Découvrir en lecture seule les dépôts et composants réellement accessibles.
2. Examiner le code, l'interface, le statut et les dépendances.
3. Identifier la source canonique sans supposer qu'un nom de fichier prouve sa fonctionnalité.
4. Consigner dépôt, chemin, version, empreinte SHA-256, statut et conditions d'usage.
5. Intégrer dans ce runtime via `MemoryGateway` et adaptateurs.
6. Laisser `MISSING_NATIVE_IMPLEMENTATION` pour ce qui reste introuvable.

Aucun code privé ne doit être publié dans ce dépôt tant qu'il est public. Une récupération locale n'autorise pas sa publication.

## Contrat cible

```python
class MemoryGateway(Protocol):
    def store(self, item: KnowledgeRecord) -> MemoryResult: ...
    def retrieve(self, query: MemoryQuery) -> MemoryResult: ...
    def relate(self, relation: RelationRecord) -> MemoryResult: ...
    def consolidate(self, scope: MemoryScope) -> MemoryResult: ...
    def forget(self, target: MemoryTarget) -> MemoryResult: ...
    def revise(self, revision: KnowledgeRevision) -> MemoryResult: ...
```

Signatures indicatives, à adapter aux types réellement disponibles.

Le stockage autonome minimal éventuel doit être explicitement identifié comme **fallback**, jamais présenté comme mémoire fractale historique.

## Provenance

Un `native_manifest` doit permettre de distinguer `DISCOVERED`, `VERIFIED`, `ADAPTED`, `TESTED`, `MISSING`, `BLOCKED`. Ne pas confondre documentaire, graphe et architecture cognitive.
