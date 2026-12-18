"""Versioned public facade for future consumers; avoids internal module imports."""
from __future__ import annotations
from typing import Any
from .contracts import HumanReviewRequest, MemoryRequest, WorldGraphRequest
from .runtime import RuntimeContext

API_VERSION="1.0"

class WorldGraphAPI:
    version=API_VERSION
    def __init__(self, engine): self._engine=engine
    def _context(self,request_id):
        return RuntimeContext(self._engine.store,request_id,metadata={"allowed_hosts":self._engine.allowed_hosts,"allowed_file_roots":self._engine.allowed_file_roots,"source_registry":self._engine.source_registry,"semantic_model_client":self._engine.semantic_model_client})
    def submit(self, request: WorldGraphRequest): return self._engine.handle(request)
    def assess_independence(self, **payload): return self._engine.registry.invoke("epistemic.assess_independence",self._context("public-epistemic-independence"),payload)
    def corroborate(self, assertion_ids: list[str]): return self._engine.registry.invoke("epistemic.corroborate",self._context("public-epistemic-corroboration"),{"assertion_ids":assertion_ids})
    def grounded_answer(self, question: str, **options): return self.submit(WorldGraphRequest(query=question,mode="grounded_answer",context={"grounded_answer":options}))
    def epistemic_action(self, action: str, **payload):
        capabilities={"independence":"epistemic.assess_independence","corroborate":"epistemic.corroborate","semantic-repetition":"anti_ouroboros.semantic_repetition","audit-legacy":"knowledge.audit_legacy_graph"}
        capability=capabilities.get(action)
        if capability is None: raise ValueError(f"Unsupported epistemic action: {action}")
        return self._engine.registry.invoke(capability,self._context("public-epistemic-"+action),payload)
    def research(self, request: WorldGraphRequest): return self.submit(request)
    def understand(self, request: WorldGraphRequest): return self.submit(request)
    def explore(self, request: WorldGraphRequest): return self.submit(request)
    def search(self, query: str, limit: int=20):
        return self._engine.registry.invoke("graph.search",self._context("public-search"),{"query":query,"limit":limit})
    def retrieve_concepts(self, query: str, limit: int=20, domain=None):
        return self._engine.registry.invoke("graph.search",self._context("public-concepts"),{"query":query,"limit":limit,"kinds":["concept"],"domain":domain})
    def retrieve_methods(self, query: str, limit: int=20, domain=None):
        return self._engine.registry.invoke("graph.search",self._context("public-methods"),{"query":query,"limit":limit,"kinds":["method"],"domain":domain})
    def retrieve_evidence(self, query: str, limit: int=20):
        return self._engine.registry.invoke("graph.search",self._context("public-evidence"),{"query":query,"limit":limit,"kinds":["evidence"]})
    def retrieve_provenance(self, query: str, limit: int=20):
        return self._engine.registry.invoke("graph.search",self._context("public-provenance"),{"query":query,"limit":limit,"kinds":["provenance"]})
    def capability_registry(self): return self._engine.registry.descriptors()
    def memory_status(self): return {"adapter":self._engine.memory.__class__.__name__,"backend":"shared_graph","independent_store":False,"native_obsidia_adapter":"blocked_unconfigured"}
    def traverse(self, node_id: str, depth: int=1):
        return self._engine.registry.invoke("graph.traverse",self._context("public-traverse"),{"node_id":node_id,"depth":depth})
    def records(self, kind: str, limit: int=100):
        return self._engine.registry.invoke("graph.records",self._context("public-records"),{"kind":kind,"limit":limit})
    def search_relations(self, **filters): return self._engine.registry.invoke("graph.relations.search",self._context("public-relation-search"),filters)
    def synthesize(self, records: list[dict[str,Any]], level="S1"):
        return self._engine.registry.invoke("synthesis.build",self._context("public-synthesis"),{"records":records,"level":level})
    def retrieve_summaries(self, query: str="", limit: int=20):
        return self._engine.registry.invoke("summary.retrieve",self._context("public-summary-retrieve"),{"query":query,"limit":limit})
    def enrich_summaries(self, summary_ids: list[str], **options):
        return self._engine.registry.invoke("summary.enrich",self._context("public-summary-enrich"),{"summary_ids":summary_ids,**options})
    def comprehend_source(self, source_id: str, text: str, **options):
        return self._engine.registry.invoke("content.comprehend",self._context("public-content-comprehend"),{"source_id":source_id,"text":text,**options})
    def analyze_language(self, text: str, domain: str="unknown", source_id: str=""):
        return self._engine.registry.invoke("language.analyze",self._context("public-language-analysis"),{"text":text,"domain":domain,"source_id":source_id})
    def execute_method(self, operation: str, **payload):
        return self._engine.registry.invoke("method.execute",self._context("public-method-execute"),{"operation":operation,**payload})
    def native_methods(self):
        return self._engine.registry.invoke("method.registry",self._context("public-method-registry"),{})
    def acquire_weather_pointcloud(self, **payload):
        return self._engine.registry.invoke("acquisition.weather_pointcloud",self._context("public-weather-acquisition"),payload)
    def compose_semantics(self, source_id: str, text: str, **options):
        return self._engine.registry.invoke("semantics.compose",self._context("public-semantic-composition"),{"source_id":source_id,"text":text,**options})
    def realize_proposition(self, proposition_id: str):
        return self._engine.registry.invoke("semantics.realize",self._context("public-semantic-realization"),{"proposition_id":proposition_id})
    def semantic_learning(self, action: str, **payload):
        capabilities={"interpret":"semantics.interpret_with_memory","learn":"language.learn_structure","compose":"knowledge.compose","transform":"knowledge.transform","pointcloud":"memory.construct_pointcloud","execute":"method.execute_native","execute_v017":"method.execute","method_registry":"method.registry","method_select":"method.select","method_compose":"method.compose","method_record_experience":"method.record_experience","method_procedure_retrieve":"method.procedure.retrieve","method_procedure_replay":"method.procedure.replay","method_experience_intent_retrieve":"method.experience.intent_retrieve","method_experience_triage":"method.experience.triage","learn_compositional":"language.learn_compositional_structure","acquire_for_gap":"exploration.acquire_for_gap","weather_pointcloud":"acquisition.weather_pointcloud","etymology":"etymology.acquire","openstax_section":"content.acquire_openstax_section"}
        capability=capabilities.get(action)
        if capability is None: raise ValueError(f"Unsupported semantic learning action: {action}")
        return self._engine.registry.invoke(capability,self._context("public-semantic-learning-"+action),payload)
    def compare_assertions(self, left=None, right=None, left_id="", right_id=""):
        return self._engine.registry.invoke("verification.compare_assertions",self._context("public-assertion-comparison"),{"left":left,"right":right,"left_id":left_id,"right_id":right_id})
    def align_assertions(self,left_id: str,right_id: str):
        return self._engine.registry.invoke("semantic.align_assertions",self._context("public-semantic-alignment"),{"left_id":left_id,"right_id":right_id})
    def align_concepts(self,left_id: str,right_id: str):
        return self._engine.registry.invoke("semantic.align_concepts",self._context("public-concept-alignment"),{"left_id":left_id,"right_id":right_id})
    def propose_revision(self,record_id: str,changes: dict,reason: str,evidence_ids: list[str],actor="human"):
        return self._engine.registry.invoke("verification.propose_revision",self._context("public-revision-proposal"),{"record_id":record_id,"changes":changes,"reason":reason,"evidence_ids":evidence_ids,"actor":actor})
    def revision_history(self,record_id: str,limit=100):
        return self._engine.registry.invoke("graph.revision_history",self._context("public-revision-history"),{"record_id":record_id,"limit":limit})
    def confront_sources(self, assertion_ids: list[str]):
        return self._engine.registry.invoke("verification.confront_sources",self._context("public-source-confrontation"),{"assertion_ids":assertion_ids})
    def evaluate_method_transfer(self, query: str, target_context: dict[str,Any], limit: int=5):
        return self._engine.registry.invoke("methods.select_transfer",self._context("public-method-transfer"),{"query":query,"target_context":target_context,"limit":limit})
    def add_assertion(self, assertion: dict[str,Any]):
        return self._engine.registry.invoke("assertion.add",self._context("public-assertion-add"),assertion)
    def record_exploration(self, **path): return self._engine.registry.invoke("exploration.record",self._context("public-exploration-record"),path)
    def propose_search(self, **query): return self._engine.registry.invoke("exploration.propose",self._context("public-exploration-proposal"),query)
    def transversal(self): return self._engine.registry.invoke("exploration.transversal",self._context("public-transversal"),{})
    def exploration_action(self, action: str, **payload):
        capabilities={"start":"ouroboros.start","step":"ouroboros.step","dependencies":"ouroboros.dependencies","reciprocal":"exploration.reciprocal","fractal":"exploration.fractal","analyze":"anti_ouroboros.analyze","evaluate":"ouroboros.evaluate","reorient":"anti_ouroboros.reorient","request_orientation":"ouroboros.request_orientation","resume":"ouroboros.resume","stop":"ouroboros.stop","trace":"ouroboros.trace","list":"ouroboros.list","hypothesis":"ouroboros.hypothesis","obstacle":"ouroboros.obstacle","obstacles":"ouroboros.obstacles.search","lineage":"provenance.lineage","open_paths":"exploration.open_paths"}
        if action not in capabilities: raise ValueError(f"Unsupported exploration action: {action}")
        return self._engine.registry.invoke(capabilities[action],self._context("public-exploration-"+action),payload)
    def start_exploration(self, objective: str, **options): return self.exploration_action("start",objective=objective,**options)
    def open_exploration_paths(self, exploration_id: str, **options): return self.exploration_action("open_paths",exploration_id=exploration_id,**options)
    def doctrinal_dimensions(self): return self._engine.registry.invoke("doctrine.dimensions",self._context("public-doctrine-dimensions"),{})
    def doctrinal_methods(self, **query): return self._engine.registry.invoke("doctrine.methods.search",self._context("public-doctrine-method-search"),query)
    def load_doctrine_catalog(self): return self._engine.registry.invoke("doctrine.materialize",self._context("public-doctrine-materialize"),{})
    def record_exploration_step(self, exploration_id: str, **step): return self.exploration_action("step",exploration_id=exploration_id,**step)
    def reciprocal_exploration(self, exploration_id: str, relation_id: str, **options): return self.exploration_action("reciprocal",exploration_id=exploration_id,relation_id=relation_id,**options)
    def compare_exploration_scales(self, exploration_id: str, **comparison): return self.exploration_action("fractal",exploration_id=exploration_id,**comparison)
    def exploration_trace(self, exploration_id: str): return self.exploration_action("trace",exploration_id=exploration_id)
    def analyze_exploration(self, exploration_id: str, **options): return self.exploration_action("analyze",exploration_id=exploration_id,**options)
    def evaluate_exploration(self, exploration_id: str): return self.exploration_action("evaluate",exploration_id=exploration_id)
    def reorient_exploration(self, exploration_id: str, **options): return self.exploration_action("reorient",exploration_id=exploration_id,**options)
    def resume_exploration(self, exploration_id: str, **options): return self.exploration_action("resume",exploration_id=exploration_id,**options)
    def compare_concepts(self, left_id: str, right_id: str): return self._engine.registry.invoke("concepts.compare",self._context("public-concept-comparison"),{"left_id":left_id,"right_id":right_id})
    def select_sources(self, query: str, domain: str | None=None): return self._engine.registry.invoke("sources.select",self._context("public-source-selection"),{"query":query,"domain":domain})
    def scientific_campaign(self, action: str, **payload):
        capability={"create":"scientific_campaign.create","run":"scientific_campaign.run","resume":"scientific_campaign.resume","status":"scientific_campaign.status","attach_local_file":"scientific_campaign.attach_local_file","reconcile":"scientific_campaign.reconcile","resume_dependencies":"scientific_campaign.resume_dependencies"}.get(action)
        if capability is None: raise ValueError(f"Unsupported scientific campaign action: {action}")
        return self._engine.registry.invoke(capability,self._context("public-scientific-campaign-"+action),payload)
    def patrimony(self, action="metrics", **payload):
        capability={"metrics":"patrimony.metrics","classify":"patrimony.classify"}.get(action)
        if capability is None: raise ValueError(f"Unsupported patrimony action: {action}")
        return self._engine.registry.invoke(capability,self._context("public-patrimony-"+action),payload)
    def structural(self, action: str, **payload):
        capabilities={"characterize":"concept.characterize","extract":"structure.extract","from_propositions":"structure.from_propositions","invariants":"structure.identify_invariants","compare":"structure.compare","compare_subgraphs":"structure.compare_subgraphs","discover":"structure.find_correspondence","transform":"structure.transform","parse_math":"mathematics.interpret_explicit","summary_structure":"summary.compose_structure","summary_transversal":"summary.compose_transversal","answer":"knowledge.answer_structural"}
        capability=capabilities.get(action)
        if capability is None: raise ValueError(f"Unsupported structural action: {action}")
        return self._engine.registry.invoke(capability,self._context("public-structural-"+action),payload)
    def vertical_cognition(self, action: str, **payload):
        capabilities={"segment_mixed":"content.segment_mixed","g1_to_g2":"semantic.g1_to_g2","g2_to_g3":"semantic.g2_to_g3","characterize":"concept.characterize_from_evidence","classify_relation":"semantic.relation.classify_v027","meaning_flow":"semantic.meaning_flow.from_proposition","temporal_flow_path":"semantic.meaning_flow.temporal_path","validate_causal_level":"semantic.causal_level.validate","learn_relations":"semantic.relation.learn_structures_v027","reconstruct":"semantic.proposition.reconstruct_v027","decompose":"semantic.proposition.decompose_v027","explain":"summary.explain_g3","build_path":"reasoning.explanatory_path.build","solve":"reasoning.problem.solve","memory_types":"memory.type_registry.v027","answer":"knowledge.answer_composed","execute_math":"method.execute_from_math_segment"}
        capability=capabilities.get(action)
        if capability is None: raise ValueError(f"Unsupported vertical cognition action: {action}")
        return self._engine.registry.invoke(capability,self._context("public-v027-"+action),payload)
    def request_review(self, request: HumanReviewRequest):
        return self._engine.registry.invoke("human.review",self._context("public-review"),request.model_dump())
    def respond_review(self, review_id: str, decision: str, note: str=""):
        return self._engine.registry.invoke("human.review.respond",self._context("public-review-response"),{"id":review_id,"decision":decision,"note":note})
    def recall_memory(self, request: MemoryRequest):
        return self._engine.memory.recall(request)
    def remember(self, request: MemoryRequest): return self._engine.memory.remember(request)
    def forget_memory(self, request: MemoryRequest): return self._engine.memory.forget(request)
    def native_memory(self, operation="record", **payload):
        capability={"record":"native_memory.record","get":"native_memory.get","list":"native_memory.list","project":"native_memory.project","neighbors":"native_memory.neighbors","compare_points":"native_memory.compare_points","clusters":"native_memory.clusters","compare_fractal":"native_memory.compare_fractal","validate_fractal_hierarchy":"native_memory.validate_fractal_hierarchy","continuum_transition":"native_memory.continuum_transition","compare_continuum":"native_memory.compare_continuum","signal":"native_memory.signal","signal_rank":"native_memory.signal_rank","reactivate":"native_memory.reactivate","validate_fractal_links":"memory.validate_fractal_links","project_ars_ard_candidates":"memory.project_ars_ard_candidates","project_swarm_signals":"memory.project_swarm_signals"}.get(operation)
        if capability is None: raise ValueError(f"Unsupported native memory operation: {operation}")
        return self._engine.registry.invoke(capability,self._context("public-native-memory-"+operation),payload)
    def activate_memory(self, request: WorldGraphRequest):
        if request.mode!="activate_memory": raise ValueError("activate_memory requires WorldGraphRequest(mode='activate_memory')")
        return self.submit(request)
    def dynamic_exploration(self, action: str, objective: str="", **payload):
        data={"action":action,**payload}
        if objective: data.setdefault("objective",objective)
        domain=str(data.get("domain","unknown"))
        query=objective or str(data.get("question") or f"Dynamic exploration {action}")
        return self.submit(WorldGraphRequest(query=query,mode="explore",context={"domain":domain,"dynamic_exploration":data}))
    def cross_memory_retrieve(self, **request): return self._engine.registry.invoke("memory.cross_retrieve",self._context("public-memory-retrieve"),request)
    def cross_memory_reason(self, **retrieval): return self._engine.registry.invoke("memory.cross_reason",self._context("public-memory-reason"),retrieval)
    def synthesize_memories(self, **payload): return self._engine.registry.invoke("memory.synthesize",self._context("public-memory-synthesis"),payload)
    def memory_activation_action(self, action: str, **payload):
        allowed={"retrieve":"memory.retrieve","cross_retrieve":"memory.cross_retrieve","reason":"memory.cross_reason","synthesize":"memory.synthesize","fractal_traverse":"memory.fractal_traverse","pointcloud_query":"memory.pointcloud_query","symbolic_query":"memory.symbolic_query","context_reactivate":"memory.context_reactivate","continuum_resume":"memory.continuum_resume","method_retrieve":"memory.method_retrieve","path_retrieve":"memory.path_retrieve","compare":"memory.compare","revise":"memory.revise","provenance":"memory.provenance","memzum_assess":"memory.memzum_assess","memzum_navigate":"memory.memzum_navigate","session_reload_pack":"memory.session_reload_pack","session_reload_verify":"memory.session_reload_verify"}
        capability=allowed.get(action)
        if capability is None: raise ValueError(f"Unsupported memory activation action: {action}")
        return self._engine.registry.invoke(capability,self._context("public-memory-"+action),payload)
