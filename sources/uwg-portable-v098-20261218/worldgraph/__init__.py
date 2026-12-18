"""Public, versioned interface for the Universal World Graph."""
from .contracts import (AssertionRecord, CapabilityDescriptor, ConceptRecord, EntityRecord, EvidenceRecord,
                        HumanReviewRequest, KnowledgeRecord, MemoryRequest, MemoryResult, MethodRecord,
                        ObservationRecord, ProvenanceRecord, RelationRecord, RevisionRecord, SourceRecord,
                        AntiOuroborosFinding, ExplorationObstacle, ExplorationOutcome, ExplorationPath,
                        ExplorationRecord, ExplorationRevision, ExplorationStep, HypothesisRecord, OuroborosTrace,
                        WorldGraphRequest, WorldGraphResponse)
from .contracts import DynamicExplorationRequest, KnowledgeGap, PerspectiveTransformation
from .contracts import SourceInterpretationResult, OriginRecord, IndependenceAssessment, AnswerClaim, GroundedAnswer
from .contracts import ContentCoverage, KnowledgeSummary
from .contracts import LinguisticAnalysis, SemanticProposition, MathematicalExpression, ProceduralKnowledge, EtymologicalKnowledge
from .runtime import RuntimeEngine
from .public_api import WorldGraphAPI
from .native_memory_contracts import (NativeMemoryRecord, MemoryRepresentation, DimensionDefinition, FractalStructure, FractalLevel, PointCloudRecord, PointCloudProjection, SymbolRecord, SymbolInterpretation, ARSRepresentation, ARDState, ContinuumContext, ContinuumTransition, CognitiveBranch, MethodMemoryRecord, PathMemoryRecord, CollectiveSignal, MemoryRevision, MemoryRetentionDecision, NativeMemoryActivationRecord)
from .native_memory_contracts import MemoryActivationRequest, MemoryActivationTrace

__all__ = ["RuntimeEngine","WorldGraphAPI","WorldGraphRequest","WorldGraphResponse","DynamicExplorationRequest","KnowledgeGap","PerspectiveTransformation","SourceInterpretationResult","OriginRecord","IndependenceAssessment","AnswerClaim","GroundedAnswer","ContentCoverage","KnowledgeSummary","KnowledgeRecord","ConceptRecord","MethodRecord","RelationRecord","EvidenceRecord","ProvenanceRecord","SourceRecord","AssertionRecord","ObservationRecord","EntityRecord","MemoryRequest","MemoryResult","RevisionRecord","HumanReviewRequest","CapabilityDescriptor","ExplorationRecord","ExplorationPath","ExplorationStep","HypothesisRecord","ExplorationObstacle","ExplorationOutcome","OuroborosTrace","AntiOuroborosFinding","ExplorationRevision","NativeMemoryRecord","MemoryRepresentation","DimensionDefinition","FractalStructure","FractalLevel","PointCloudRecord","PointCloudProjection","SymbolRecord","SymbolInterpretation","ARSRepresentation","ARDState","ContinuumContext","ContinuumTransition","CognitiveBranch","MethodMemoryRecord","PathMemoryRecord","CollectiveSignal","MemoryRevision","MemoryRetentionDecision","NativeMemoryActivationRecord","MemoryActivationRequest","MemoryActivationTrace"]
__all__ += ["LinguisticAnalysis","SemanticProposition","MathematicalExpression","ProceduralKnowledge","EtymologicalKnowledge"]
__version__ = "0.17.0"
