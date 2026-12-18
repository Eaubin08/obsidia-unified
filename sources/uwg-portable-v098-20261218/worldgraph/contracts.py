"""Technology-neutral public data contracts with explicit validation."""
from __future__ import annotations
from dataclasses import asdict, dataclass, field, is_dataclass
from datetime import datetime, timezone
from typing import Any, ClassVar
import json
import uuid

SCHEMA_VERSION = "1.0"

def identifier() -> str:
    return str(uuid.uuid4())

def stable_identifier(namespace: str, *parts: Any) -> str:
    value="|".join(str(part).strip().casefold() for part in parts)
    return str(uuid.uuid5(uuid.uuid5(uuid.NAMESPACE_URL,namespace),value))

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()

class ContractError(ValueError):
    """Invalid public contract payload."""

@dataclass
class Contract:
    schema_version: str = SCHEMA_VERSION
    contract_name: ClassVar[str] = "Contract"

    def __post_init__(self) -> None:
        if self.schema_version != SCHEMA_VERSION:
            raise ContractError(f"Unsupported schema_version {self.schema_version!r}; expected {SCHEMA_VERSION!r}")

    def model_dump(self) -> dict[str, Any]:
        return asdict(self)

    def model_dump_json(self) -> str:
        return json.dumps(self.model_dump(), ensure_ascii=False, sort_keys=True)

@dataclass
class WorldGraphRequest(Contract):
    query: str = ""
    mode: str = "answer"
    source_urls: list[str] = field(default_factory=list)
    source_files: list[str] = field(default_factory=list)
    context: dict[str, Any] = field(default_factory=dict)
    request_id: str = field(default_factory=identifier)
    def __post_init__(self):
        super().__post_init__()
        if not self.query.strip(): raise ContractError("query must not be empty")
        if self.mode not in {"answer", "grounded_answer", "acquire", "search", "synthesize", "understand", "research", "explore", "transfer", "align", "propose_revision", "activate_memory"}: raise ContractError(f"Unsupported mode: {self.mode}")
        if len(self.query)>4000: raise ContractError("query exceeds 4000 characters")
        if not isinstance(self.source_urls,list) or not isinstance(self.source_files,list): raise ContractError("source_urls and source_files must be arrays")
        if len(self.source_urls)+len(self.source_files)>10: raise ContractError("request exceeds ten-source limit")
        if not isinstance(self.context,dict): raise ContractError("context must be an object")

@dataclass
class DynamicExplorationRequest(Contract):
    """Bounded request for graph-guided exploration; acquisition is always explicit."""
    objective: str = ""
    domain: str = "unknown"
    context: dict[str, Any] = field(default_factory=dict)
    start_record_ids: list[str] = field(default_factory=list)
    preferred_source_ids: list[str] = field(default_factory=list)
    preferred_representations: list[str] = field(default_factory=list)
    directions: list[str] = field(default_factory=list)
    allow_acquisition: bool = False
    source_limit: int = 2
    record_limit: int = 50
    operation_budget: int = 64
    max_depth: int = 3
    max_runtime_seconds: int = 45
    def __post_init__(self):
        super().__post_init__()
        if not self.objective.strip(): raise ContractError("dynamic exploration objective is required")
        if self.source_limit < 0 or self.source_limit > 5: raise ContractError("source_limit must be between 0 and 5")
        if self.record_limit < 1 or self.record_limit > 200: raise ContractError("record_limit must be between 1 and 200")
        if self.operation_budget < 1 or self.operation_budget > 10000: raise ContractError("operation_budget must be between 1 and 10000")
        if self.max_depth < 1 or self.max_depth > 100: raise ContractError("max_depth must be between 1 and 100")
        if self.max_runtime_seconds < 1 or self.max_runtime_seconds > 300: raise ContractError("max_runtime_seconds must be between 1 and 300")
        if not isinstance(self.context,dict): raise ContractError("dynamic exploration context must be an object")
        if not isinstance(self.start_record_ids,list): raise ContractError("start_record_ids must be an array")
        if not isinstance(self.preferred_source_ids,list) or len(self.preferred_source_ids)>5 or any(not isinstance(item,str) or not item.strip() for item in self.preferred_source_ids): raise ContractError("preferred_source_ids must contain at most five non-empty source profile IDs")
        if not isinstance(self.preferred_representations,list) or len(self.preferred_representations)>8 or any(not isinstance(item,str) or not item.strip() for item in self.preferred_representations): raise ContractError("preferred_representations must contain at most eight non-empty representation names")
        allowed_directions={"forward","reverse","reciprocal","cross_domain","upscale","alternate_representation"}
        if not isinstance(self.directions,list) or len(self.directions)>6 or any(item not in allowed_directions for item in self.directions): raise ContractError("directions must be a bounded list of registered exploration directions")

@dataclass
class KnowledgeGap(Contract):
    id: str = field(default_factory=identifier)
    exploration_id: str = ""
    objective: str = ""
    gap_type: str = "unknown_information"
    description: str = ""
    required_for: str = ""
    available_record_ids: list[str] = field(default_factory=list)
    candidate_path_ids: list[str] = field(default_factory=list)
    resolution_conditions: list[str] = field(default_factory=list)
    epistemic_status: str = "candidate"
    created_at: str = field(default_factory=utc_now)
    def __post_init__(self):
        super().__post_init__()
        if not self.objective.strip() or not self.description.strip(): raise ContractError("knowledge gap requires objective and description")

@dataclass
class PerspectiveTransformation(Contract):
    id: str = field(default_factory=identifier)
    source_record_id: str = ""
    target_representation: str = ""
    transformation: str = "field_projection"
    field_mapping: dict[str, str] = field(default_factory=dict)
    conditions: list[str] = field(default_factory=list)
    invariants: list[str] = field(default_factory=list)
    differences: list[str] = field(default_factory=list)
    information_lost: list[str] = field(default_factory=list)
    reversible: bool = False
    epistemic_status: str = "candidate"
    provenance_ids: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=utc_now)
    def __post_init__(self):
        super().__post_init__()
        if not self.source_record_id.strip() or not self.target_representation.strip(): raise ContractError("perspective transformation requires source record and target representation")
        if self.transformation not in {"field_projection","human_defined_mapping"}: raise ContractError("unsupported perspective transformation; no implicit mathematical rule is assumed")
        if not isinstance(self.field_mapping,dict): raise ContractError("field_mapping must be an object")

@dataclass
class SourceInterpretationResult(Contract):
    id: str = field(default_factory=identifier)
    source_id: str = ""
    provider: str = ""
    schema_id: str = "uninterpreted"
    status: str = "uninterpreted"
    semantic_record_ids: list[str] = field(default_factory=list)
    technical_field_paths: list[str] = field(default_factory=list)
    unresolved_paths: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    counts: dict[str, int] = field(default_factory=dict)
    created_at: str = field(default_factory=utc_now)
    def __post_init__(self):
        super().__post_init__()
        if not self.source_id.strip(): raise ContractError("source interpretation requires source_id")
        if self.status not in {"interpreted","partially_interpreted","uninterpreted","invalid_structure","FACT_REFERENCE_ONLY"}: raise ContractError("unsupported source interpretation status")

@dataclass
class OriginRecord(Contract):
    id: str = field(default_factory=identifier)
    origin_type: str = "unknown"
    canonical_id: str = ""
    label: str = ""
    source_ids: list[str] = field(default_factory=list)
    dependency_origin_ids: list[str] = field(default_factory=list)
    origin_status: str = "identified"
    context: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        super().__post_init__()
        if not self.canonical_id.strip(): raise ContractError("origin requires canonical_id")
        if self.origin_status not in {"identified","partially_identified","unknown"}: raise ContractError("unsupported origin status")

@dataclass
class IndependenceAssessment(Contract):
    id: str = field(default_factory=identifier)
    record_ids: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list)
    common_origin_ids: list[str] = field(default_factory=list)
    document_independence: str = "unknown"
    data_independence: str = "unknown"
    observation_independence: str = "unknown"
    method_independence: str = "unknown"
    institutional_independence: str = "unknown"
    citation_independence: str = "unknown"
    overall_status: str = "insufficient_information"
    rationale: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=utc_now)
    def __post_init__(self):
        super().__post_init__()
        allowed={"established","common_origin_identified","partial","compatible_not_established","unknown","not_independent"}
        if self.overall_status not in {"insufficient_information","common_origin_identified","partial","independence_not_established","dependency_identified"}: raise ContractError("unsupported independence status")

@dataclass
class AnswerClaim(Contract):
    id: str = field(default_factory=identifier)
    text: str = ""
    record_ids: list[str] = field(default_factory=list)
    evidence_ids: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list)
    epistemic_status: str = "asserted_in_source"
    support_status: str = "insufficient_information"
    context: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        super().__post_init__()
        if not self.text.strip(): raise ContractError("answer claim text is required")
        if self.support_status not in {"supported_in_source","candidate_only","contested","insufficient_information"}: raise ContractError("unsupported answer claim support status")

@dataclass
class GroundedAnswer(Contract):
    id: str = field(default_factory=identifier)
    question: str = ""
    claims: list[dict[str, Any]] = field(default_factory=list)
    answer_status: str = "abstained"
    source_ids: list[str] = field(default_factory=list)
    independence_assessment_id: str = ""
    open_questions: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=utc_now)
    def __post_init__(self):
        super().__post_init__()
        if not self.question.strip(): raise ContractError("grounded answer question is required")
        if self.answer_status not in {"answered_partially","answered_with_source_claims","abstained"}: raise ContractError("unsupported grounded answer status")

@dataclass
class ContentCoverage(Contract):
    """Auditable scope of source text processed by an operation."""
    source_id: str = ""
    accessible_characters: int = 0
    interpreted_characters: int = 0
    section_count: int = 0
    sentence_count: int = 0
    summarized_sentence_count: int = 0
    truncated: bool = False
    coverage_status: str = "unknown"
    retained_raw_content: bool = False
    def __post_init__(self):
        super().__post_init__()
        if not self.source_id.strip(): raise ContractError("content coverage requires source_id")
        if any(value < 0 for value in (self.accessible_characters,self.interpreted_characters,self.section_count,self.sentence_count,self.summarized_sentence_count)): raise ContractError("content coverage counts must be non-negative")
        if self.interpreted_characters > self.accessible_characters: raise ContractError("interpreted characters cannot exceed accessible characters")

@dataclass
class KnowledgeSummary(Contract):
    """Versioned, source-linked UWG summary stored as a typed graph node."""
    id: str = field(default_factory=identifier)
    label: str = ""
    content: str = ""
    domain: str = "unknown"
    epistemic_status: str = "derived_from_source"
    uncertainty: float = 0.5
    provenance_ids: list[str] = field(default_factory=list)
    record_type: str = "knowledge_summary"
    context: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        super().__post_init__()
        if not self.label.strip(): raise ContractError("knowledge summary label is required")
        if not 0 <= self.uncertainty <= 1: raise ContractError("summary uncertainty must be between 0 and 1")
        if not self.provenance_ids: raise ContractError("knowledge summary requires source provenance")
        if not isinstance(self.context,dict): raise ContractError("summary context must be an object")

@dataclass
class LinguisticAnalysis(Contract):
    id: str = field(default_factory=identifier)
    source_id: str = ""
    language: str = "und"
    sentence_count: int = 0
    analyzed_sentence_count: int = 0
    unresolved_sentence_count: int = 0
    proposition_ids: list[str] = field(default_factory=list)
    status: str = "partial"
    limitations: list[str] = field(default_factory=list)
    context: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        super().__post_init__()
        if self.sentence_count < 0 or self.analyzed_sentence_count < 0 or self.unresolved_sentence_count < 0: raise ContractError("analysis counts must be non-negative")
        if self.analyzed_sentence_count + self.unresolved_sentence_count > self.sentence_count: raise ContractError("analysis counts exceed sentence_count")
        if self.status not in {"complete_for_supported_patterns", "partial", "unresolved"}: raise ContractError("unsupported linguistic analysis status")

@dataclass
class SemanticProposition(Contract):
    id: str = field(default_factory=identifier)
    source_id: str = ""
    assertion_id: str = ""
    subject: str = ""
    predicate: str = ""
    object_value: str = ""
    relation_type: str = "descriptive"
    polarity: str = "positive"
    modality: str = "asserted"
    quantifier: str = "unspecified"
    conditions: list[str] = field(default_factory=list)
    qualifiers: dict[str, Any] = field(default_factory=dict)
    temporal: dict[str, Any] = field(default_factory=dict)
    domain: str = "unknown"
    language: str = "und"
    source_locator: str = ""
    source_sentence_sha256: str = ""
    subject_concept_id: str = ""
    object_concept_id: str = ""
    epistemic_status: str = "asserted_in_source"
    uncertainty: float = 0.45
    parse_status: str = "candidate"
    context: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        super().__post_init__()
        if not self.source_id.strip() or not self.subject.strip() or not self.predicate.strip() or not self.object_value.strip(): raise ContractError("semantic proposition requires source, subject, predicate and object")
        if self.polarity not in {"positive", "negative", "unknown"}: raise ContractError("unsupported proposition polarity")
        if self.modality not in {"asserted", "possible", "necessary", "permitted", "conditional", "unknown"}: raise ContractError("unsupported proposition modality")
        if not 0 <= self.uncertainty <= 1: raise ContractError("proposition uncertainty must be between 0 and 1")
        if self.parse_status not in {"candidate", "partially_resolved", "unresolved_scope"}: raise ContractError("unsupported proposition parse status")

@dataclass
class MathematicalExpression(Contract):
    id: str = field(default_factory=identifier)
    source_id: str = ""
    expression: str = ""
    variables: list[str] = field(default_factory=list)
    syntax_tree: dict[str, Any] = field(default_factory=dict)
    assumptions: list[str] = field(default_factory=list)
    domain: str = "unknown"
    source_locator: str = ""
    epistemic_status: str = "asserted_in_source"
    formal_validation: bool = False
    context: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        super().__post_init__()
        if not self.source_id.strip() or not self.expression.strip(): raise ContractError("mathematical expression requires source and expression")
        if self.formal_validation and not self.assumptions: raise ContractError("formal validation requires explicit assumptions")

@dataclass
class ProceduralKnowledge(Contract):
    id: str = field(default_factory=identifier)
    source_id: str = ""
    label: str = ""
    objective: str = ""
    operations: list[dict[str, Any]] = field(default_factory=list)
    preconditions: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    method_status: str = "METHOD_MENTIONED"
    domain: str = "unknown"
    source_locator: str = ""
    epistemic_status: str = "asserted_in_source"
    executable: bool = False
    context: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        super().__post_init__()
        if not self.source_id.strip() or not self.label.strip(): raise ContractError("procedural knowledge requires source and label")
        if self.method_status not in {"METHOD_MENTIONED", "METHOD_DESCRIBED", "METHOD_STRUCTURED", "METHOD_FORMALIZED", "METHOD_EXECUTABLE", "METHOD_EXECUTED", "METHOD_VALIDATED_IN_CONTEXT"}: raise ContractError("unsupported method status")
        if self.executable and self.method_status not in {"METHOD_EXECUTABLE", "METHOD_EXECUTED", "METHOD_VALIDATED_IN_CONTEXT"}: raise ContractError("executable procedure requires executable status")

@dataclass
class EtymologicalKnowledge(Contract):
    id: str = field(default_factory=identifier)
    source_id: str = ""
    term: str = ""
    language: str = "und"
    origin_form: str = ""
    origin_language: str = "und"
    meaning_candidate: str = ""
    evolution: list[dict[str, Any]] = field(default_factory=list)
    etymology_status: str = "proposed"
    source_locator: str = ""
    epistemic_status: str = "asserted_in_source"
    context: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        super().__post_init__()
        if not self.source_id.strip() or not self.term.strip(): raise ContractError("etymology requires source and term")
        if self.etymology_status not in {"attested", "proposed", "lexical_similarity_only", "unresolved"}: raise ContractError("unsupported etymology status")

@dataclass
class WorldGraphResponse(Contract):
    request_id: str = ""
    status: str = "ok"
    answer: str = ""
    records: list[dict[str, Any]] = field(default_factory=list)
    evidence: list[dict[str, Any]] = field(default_factory=list)
    provenance: list[dict[str, Any]] = field(default_factory=list)
    synthesis: dict[str, Any] | None = None
    limitations: list[str] = field(default_factory=list)
    contradictions: list[dict[str, Any]] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)
    graph_changes: list[dict[str, Any]] = field(default_factory=list)
    review_required: bool = False
    journey: dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=utc_now)

@dataclass
class KnowledgeRecord(Contract):
    id: str = field(default_factory=identifier); label: str = ""; domain: str = "unknown"
    content: str = ""; epistemic_status: str = "candidate"; uncertainty: float = 0.5
    provenance_ids: list[str] = field(default_factory=list); context: dict[str, Any] = field(default_factory=dict)
    record_type: str = "claim_candidate"; subject: str = ""; predicate: str = ""
    object_value: Any = None; unit: str = ""; conditions: list[str] = field(default_factory=list)
    valid_time: dict[str, Any] = field(default_factory=dict)
    evidence_ids: list[str] = field(default_factory=list)
    def __post_init__(self):
        super().__post_init__()
        if not 0 <= self.uncertainty <= 1: raise ContractError("uncertainty must be between 0 and 1")

@dataclass
class ConceptRecord(Contract):
    id: str = field(default_factory=identifier); label: str = ""; definition: str = ""
    domain: str = "unknown"; uncertainty: float = 0.6; epistemic_status: str = "candidate"
    context: dict[str, Any] = field(default_factory=dict); provenance_ids: list[str] = field(default_factory=list)
    meaning_scope: str = "unspecified"; conditions: list[str] = field(default_factory=list)
    evidence_ids: list[str] = field(default_factory=list)
    def __post_init__(self):
        super().__post_init__()
        if not self.label.strip(): raise ContractError("concept label is required")
        if not 0 <= self.uncertainty <= 1: raise ContractError("uncertainty must be between 0 and 1")

@dataclass
class MethodRecord(Contract):
    id: str = field(default_factory=identifier); label: str = ""; steps: list[str] = field(default_factory=list)
    preconditions: list[str] = field(default_factory=list); domain: str = "unknown"
    uncertainty: float = 0.7; epistemic_status: str = "candidate"
    context: dict[str, Any] = field(default_factory=dict); provenance_ids: list[str] = field(default_factory=list)
    parameters: dict[str, Any] = field(default_factory=dict); assumptions: list[str] = field(default_factory=list)
    result: str = ""; limitations: list[str] = field(default_factory=list); evidence_ids: list[str] = field(default_factory=list)
    def __post_init__(self):
        super().__post_init__()
        if not self.label.strip(): raise ContractError("method label is required")
        if not 0 <= self.uncertainty <= 1: raise ContractError("uncertainty must be between 0 and 1")

@dataclass
class EntityRecord(Contract):
    id: str = field(default_factory=identifier); label: str = ""; entity_type: str = "unknown"
    domain: str = "unknown"; confidence: float = 0.5; context: dict[str, Any] = field(default_factory=dict)
    provenance_ids: list[str] = field(default_factory=list)
    evidence_ids: list[str] = field(default_factory=list)
    def __post_init__(self):
        super().__post_init__()
        if not 0 <= self.confidence <= 1: raise ContractError("confidence must be between 0 and 1")

@dataclass
class RelationRecord(Contract):
    id: str = field(default_factory=identifier); subject_id: str = ""; predicate: str = "related_to"
    object_id: str = ""; participants: list[str] = field(default_factory=list); participant_roles: dict[str,str] = field(default_factory=dict); dimensions: dict[str, Any] = field(default_factory=dict)
    spatial: dict[str, Any] = field(default_factory=dict); temporal: dict[str, Any] = field(default_factory=dict)
    symbolic: dict[str, Any] = field(default_factory=dict); semantic: dict[str, Any] = field(default_factory=dict)
    compatibility_conditions: list[str] = field(default_factory=list); epistemic_status: str = "candidate"
    context: dict[str, Any] = field(default_factory=dict); uncertainty: float = 0.5
    valid_from: str | None = None; valid_to: str | None = None; provenance_ids: list[str] = field(default_factory=list)
    evidence_ids: list[str] = field(default_factory=list)
    def __post_init__(self):
        super().__post_init__()
        if not 0 <= self.uncertainty <= 1: raise ContractError("uncertainty must be between 0 and 1")
        if self.epistemic_status in {"verified","corroborated"} and not self.evidence_ids: raise ContractError("verified relations require evidence_ids")
        ids=[self.subject_id,self.object_id,*self.participants]
        if any(not isinstance(value,str) or not value.strip() for value in ids): raise ContractError("relation participant IDs must be non-empty strings")
        if len(set(self.participants))!=len(self.participants): raise ContractError("relation participants must be unique")
        if any(key not in set(ids) for key in self.participant_roles): raise ContractError("participant role key must reference a relation participant")
        for axis,value in (("spatial",self.spatial),("temporal",self.temporal),("symbolic",self.symbolic),("semantic",self.semantic)):
            if not isinstance(value,dict): raise ContractError(f"{axis} dimension must be an object")
        coordinates=self.spatial.get("coordinates")
        if coordinates is not None and (not isinstance(coordinates,(list,tuple)) or not all(isinstance(v,(int,float)) for v in coordinates)):
            raise ContractError("spatial.coordinates must contain numeric values")
        interval=self.temporal.get("interval")
        if interval is not None and (not isinstance(interval,(list,tuple)) or len(interval)!=2): raise ContractError("temporal.interval must contain start and end")

@dataclass
class EvidenceRecord(Contract):
    id: str = field(default_factory=identifier); claim_id: str = ""; source_id: str = ""
    excerpt: str = ""; stance: str = "supports"; locator: str = ""; observed_at: str = field(default_factory=utc_now)
    subject: str = ""; predicate: str = ""; object_value: Any = None; unit: str = ""
    period: dict[str, Any] = field(default_factory=dict); context: dict[str, Any] = field(default_factory=dict)
    conditions: list[str] = field(default_factory=list); epistemic_status: str = "asserted_in_source"
    def __post_init__(self):
        super().__post_init__()
        if not self.claim_id or not self.source_id: raise ContractError("evidence claim_id and source_id are required")
        if self.stance not in {"supports","contradicts","confirms","refutes","candidate","observed","asserted_in_source"}: raise ContractError("unsupported evidence stance")

@dataclass
class AssertionRecord(Contract):
    """A structured statement whose source status is distinct from verification."""
    id: str = field(default_factory=identifier); subject: str = ""; predicate: str = ""
    object_value: Any = None; unit: str = ""; period: dict[str, Any] = field(default_factory=dict)
    context: dict[str, Any] = field(default_factory=dict); conditions: list[str] = field(default_factory=list)
    domain: str = "unknown"; epistemic_status: str = "asserted_in_source"; uncertainty: float = 0.5
    provenance_ids: list[str] = field(default_factory=list); evidence_ids: list[str] = field(default_factory=list)
    canonical_subject_candidate: str = ""; source_excerpt: str = ""; location: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        super().__post_init__()
        if not self.subject.strip() or not self.predicate.strip(): raise ContractError("assertion subject and predicate are required")
        if not 0 <= self.uncertainty <= 1: raise ContractError("uncertainty must be between 0 and 1")

@dataclass
class ObservationRecord(Contract):
    id: str = field(default_factory=identifier); source_id: str = ""; modality: str = "text"
    observation_type: str = "source_observation"; attributes: dict[str, Any] = field(default_factory=dict)
    locator: str = ""; epistemic_status: str = "observed"; observed_at: str = field(default_factory=utc_now)
    provenance_ids: list[str] = field(default_factory=list); context: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        super().__post_init__()
        if not self.source_id.strip(): raise ContractError("observation source_id is required")

@dataclass
class ProvenanceRecord(Contract):
    id: str = field(default_factory=identifier); activity: str = ""; agent: str = "worldgraph"
    input_ids: list[str] = field(default_factory=list); output_ids: list[str] = field(default_factory=list)
    source_hash: str = ""; created_at: str = field(default_factory=utc_now); details: dict[str, Any] = field(default_factory=dict)

@dataclass
class SourceRecord(Contract):
    id: str = field(default_factory=identifier); uri: str = ""; media_type: str = "unknown"
    title: str = ""; content_hash: str = ""; allowed: bool = False; retrieved_at: str = field(default_factory=utc_now)
    status: str = "registered"; domain: str = "unknown"; source_type: str = "unknown"
    declared_reliability: str = "unassessed"; metadata: dict[str, Any] = field(default_factory=dict)
    access_conditions: dict[str, Any] = field(default_factory=dict); extraction_status: str = "pending"
    extraction_limits: list[str] = field(default_factory=list); provenance_status: str = "observed_read"
    provider: str = ""; author: str = ""; published_at: str = ""; source_role: str = "unassessed"
    independence_group: str = ""; parent_source_ids: list[str] = field(default_factory=list)
    provenance_uncertainty: float = 0.7
    def __post_init__(self):
        super().__post_init__()
        if self.source_role not in {"primary","secondary","unassessed"}: raise ContractError("source_role must be primary, secondary or unassessed")
        if not 0 <= self.provenance_uncertainty <= 1: raise ContractError("provenance_uncertainty must be between 0 and 1")

@dataclass
class MemoryRequest(Contract):
    query: str = ""; content: str = ""; namespaces: list[str] = field(default_factory=list); limit: int = 10
    mode: str = "recall"; layer: str = "semantic"; domain: str = "unknown"
    provenance_ids: list[str] = field(default_factory=list); record_ids: list[str] = field(default_factory=list); context: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        super().__post_init__()
        if self.mode not in {"recall","remember","consolidate","forget"}: raise ContractError("unsupported memory operation")
        if self.layer not in {"working","episodic","semantic","procedural","navigation"}: raise ContractError("unsupported memory layer")
        if self.limit<0: raise ContractError("memory limit cannot be negative")

@dataclass
class MemoryResult(Contract):
    items: list[dict[str, Any]] = field(default_factory=list); adapter: str = "unconfigured"
    status: str = "unavailable"; provenance: dict[str, Any] = field(default_factory=dict)

@dataclass
class CapabilityDescriptor(Contract):
    name: str = ""; version: str = "1.0"; description: str = ""; status: str = "implemented"
    inputs: list[str] = field(default_factory=list); outputs: list[str] = field(default_factory=list)

@dataclass
class RevisionRecord(Contract):
    id: str = field(default_factory=identifier); record_id: str = ""; previous: dict[str, Any] = field(default_factory=dict)
    revised: dict[str, Any] = field(default_factory=dict); reason: str = ""; actor: str = "human"
    created_at: str = field(default_factory=utc_now)

@dataclass
class ExplorationRecord(Contract):
    id: str = field(default_factory=identifier); objective: str = ""; domain: str = "unknown"
    status: str = "active"; context: dict[str, Any] = field(default_factory=dict)
    start_record_ids: list[str] = field(default_factory=list); path_ids: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list); hypothesis_ids: list[str] = field(default_factory=list)
    outcome_ids: list[str] = field(default_factory=list); obstacle_ids: list[str] = field(default_factory=list)
    directions_explored: list[str] = field(default_factory=list); scale_transitions: list[dict[str, Any]] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list); decision_log: list[dict[str, Any]] = field(default_factory=list); stop_reason: str = ""
    created_at: str = field(default_factory=utc_now); updated_at: str = field(default_factory=utc_now)
    def __post_init__(self):
        super().__post_init__()
        if not self.objective.strip(): raise ContractError("exploration objective is required")
        if self.status not in {"active","paused","blocked","completed","refuted","abandoned"}: raise ContractError("unsupported exploration status")

@dataclass
class ExplorationPath(Contract):
    id: str = field(default_factory=identifier); exploration_id: str = ""; label: str = ""
    direction: str = "forward"; steps: list[str] = field(default_factory=list)
    start_record_ids: list[str] = field(default_factory=list); end_record_ids: list[str] = field(default_factory=list)
    domain: str = "unknown"; scale: str = "unspecified"; status: str = "candidate"
    context: dict[str, Any] = field(default_factory=dict); provenance_ids: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=utc_now)
    def __post_init__(self):
        super().__post_init__()
        if not self.exploration_id.strip(): raise ContractError("exploration path requires exploration_id")

@dataclass
class ExplorationStep(Contract):
    id: str = field(default_factory=identifier); exploration_id: str = ""; path_id: str = ""
    operation: str = "inspect"; direction: str = "forward"; query: str = ""
    from_ids: list[str] = field(default_factory=list); to_ids: list[str] = field(default_factory=list)
    relation_ids: list[str] = field(default_factory=list); source_ids: list[str] = field(default_factory=list)
    hypothesis_ids: list[str] = field(default_factory=list); input_ids: list[str] = field(default_factory=list)
    output_ids: list[str] = field(default_factory=list); depends_on_step_ids: list[str] = field(default_factory=list)
    scale: str = "unspecified"; representation: str = "unspecified"; context: dict[str, Any] = field(default_factory=dict)
    obstacle_ids: list[str] = field(default_factory=list); epistemic_status: str = "candidate"
    created_at: str = field(default_factory=utc_now)
    def __post_init__(self):
        super().__post_init__()
        if not self.exploration_id.strip(): raise ContractError("exploration step requires exploration_id")
        if self.direction not in {"forward","reverse","reciprocal","upscale","downscale","cross_domain","alternate_representation"}: raise ContractError("unsupported exploration direction")

@dataclass
class HypothesisRecord(Contract):
    id: str = field(default_factory=identifier); exploration_id: str = ""; statement: str = ""
    basis_ids: list[str] = field(default_factory=list); source_ids: list[str] = field(default_factory=list)
    status: str = "candidate"; uncertainty: float = 0.7; context: dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=utc_now)
    def __post_init__(self):
        super().__post_init__()
        if not self.statement.strip(): raise ContractError("hypothesis statement is required")
        if self.status not in {"candidate","supported_candidate","contested","refuted_candidate","withdrawn"}: raise ContractError("unsupported hypothesis status")
        if not 0 <= self.uncertainty <= 1: raise ContractError("uncertainty must be between 0 and 1")

@dataclass
class ExplorationObstacle(Contract):
    id: str = field(default_factory=identifier); exploration_id: str = ""; code: str = "unspecified"
    description: str = ""; blocking_ids: list[str] = field(default_factory=list); repeated_count: int = 1
    resolution_options: list[str] = field(default_factory=list); status: str = "open"
    context: dict[str, Any] = field(default_factory=dict); created_at: str = field(default_factory=utc_now)
    def __post_init__(self):
        super().__post_init__()
        if not self.exploration_id.strip(): raise ContractError("obstacle requires exploration_id")
        if self.repeated_count < 1: raise ContractError("repeated_count must be positive")

@dataclass
class ExplorationOutcome(Contract):
    id: str = field(default_factory=identifier); exploration_id: str = ""; step_id: str = ""
    classification: str = "inconclusive"; contribution_types: list[str] = field(default_factory=list)
    new_record_ids: list[str] = field(default_factory=list); reused_record_ids: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list); obstacle_ids: list[str] = field(default_factory=list)
    uncertainty_before: float | None = None; uncertainty_after: float | None = None
    justification: str = ""; provenance_ids: list[str] = field(default_factory=list); novelty_scope: str = "first_linked_to_exploration_trace"
    epistemic_status: str = "candidate"; metric_context: dict[str, Any] = field(default_factory=dict); created_at: str = field(default_factory=utc_now)
    def __post_init__(self):
        super().__post_init__()
        if self.classification not in {"new_information","new_evidence","new_relation","new_interpretation","representation_change","precision_gain","uncertainty_reduced","uncertainty_increased","refutation_candidate","repetition","blocked","inconclusive"}: raise ContractError("unsupported exploration outcome classification")
        if (self.uncertainty_before is None)!=(self.uncertainty_after is None): raise ContractError("uncertainty_before and uncertainty_after must be supplied together")
        if self.uncertainty_before is not None and (not 0<=self.uncertainty_before<=1 or not 0<=self.uncertainty_after<=1): raise ContractError("uncertainty values must be between 0 and 1")
        if self.uncertainty_before is not None and not self.metric_context.get("measure"): raise ContractError("uncertainty comparison requires a contextualized measure name")

@dataclass
class OuroborosTrace(Contract):
    id: str = field(default_factory=identifier); exploration_id: str = ""; path_ids: list[str] = field(default_factory=list)
    step_ids: list[str] = field(default_factory=list); dependency_roots: list[str] = field(default_factory=list)
    outcome_ids: list[str] = field(default_factory=list); obstacle_ids: list[str] = field(default_factory=list); revision_ids: list[str] = field(default_factory=list)
    resume_status: str = "active"; created_at: str = field(default_factory=utc_now)

@dataclass
class AntiOuroborosFinding(Contract):
    id: str = field(default_factory=identifier); exploration_id: str = ""; finding_type: str = "insufficient_evidence"
    classification: str = "candidate"; record_ids: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list); dependency_roots: list[str] = field(default_factory=list)
    repeated_fingerprint: str = ""; explanation: str = ""; recommendations: list[dict[str, Any]] = field(default_factory=list)
    automatic_action: bool = False; created_at: str = field(default_factory=utc_now)

@dataclass
class ExplorationRevision(Contract):
    id: str = field(default_factory=identifier); exploration_id: str = ""; previous_revision_id: str = ""
    reason: str = ""; decision: str = ""; actor: str = "system_candidate"
    affected_record_ids: list[str] = field(default_factory=list); evidence_ids: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=utc_now)

@dataclass
class HumanReviewRequest(Contract):
    id: str = field(default_factory=identifier); question: str = ""; options: list[str] = field(default_factory=list)
    evidence_ids: list[str] = field(default_factory=list); status: str = "pending"; decision: str | None = None
    created_at: str = field(default_factory=utc_now); answered_at: str | None = None
    def __post_init__(self):
        super().__post_init__()
        if self.status not in {"pending","answered","cancelled"}: raise ContractError("invalid human review status")

def decode_contract(contract_type: type[Contract], payload: str | dict[str, Any]) -> Contract:
    try:
        data = json.loads(payload) if isinstance(payload, str) else dict(payload)
        return contract_type(**data)
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        raise ContractError(f"Cannot decode {contract_type.__name__}: {exc}") from exc

def to_json(value: Any) -> str:
    if is_dataclass(value): value = asdict(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
