# Contrats canoniques proposés — worldgraph.v1

**Cible de spécification, à matérialiser dans `contracts/` et `schemas/`.**

## Requête

```json
{
  "contract_version": "worldgraph.v1",
  "request_id": "uuid",
  "operation": "understand",
  "subject": "datation archéologique",
  "domain": "history",
  "options": {
    "external_read": true,
    "sources": "allowlisted",
    "cross_domain": true,
    "persist_knowledge": true,
    "human_review": "on_block"
  }
}
```

## Réponse

```json
{
  "contract_version": "worldgraph.v1",
  "request_id": "uuid",
  "status": "completed",
  "result": {
    "knowledge": [],
    "concepts": [],
    "methods": [],
    "relations": [],
    "contradictions": [],
    "open_questions": []
  },
  "evidence": [],
  "provenance": [],
  "graph_changes": [],
  "memory_changes": [],
  "review_required": false,
  "errors": []
}
```

## Objets partagés

`WorldGraphRequest`, `WorldGraphResponse`, `KnowledgeRecord`, `ConceptRecord`, `MethodRecord`, `RelationRecord`, `EvidenceRecord`, `ProvenanceRecord`, `SourceRecord`, `MemoryQuery`, `MemoryResult`, `KnowledgeRevision`, `CapabilityDescriptor`, `HumanReviewRequest`.

Un enregistrement doit porter : `id`, `kind`, `domain`, `meaning`, `conditions`, `evidence_refs`, `epistemic_status`, `valid_time`, `recorded_at`, `revision`, `representation_refs`.

## Statuts épistémiques

`OBSERVED`, `INFERRED`, `HYPOTHESIS`, `CONTESTED`, `CORROBORATED`, `VERIFIED`, `FORMALLY_PROVEN`, `REFUTED`.

Ils ne constituent pas une échelle linéaire de score. Une proposition n'est jamais promue en fait par une simple similitude.

## Interfaces publiques cibles

`submit_request`, `research`, `understand`, `explore`, `synthesize`, `query_graph`, `retrieve_concepts`, `retrieve_methods`, `retrieve_evidence`, `retrieve_provenance`, `memory_status`, `capability_registry`.

Toute modification incompatible requiert un nouveau numéro de contrat et une politique de migration.
