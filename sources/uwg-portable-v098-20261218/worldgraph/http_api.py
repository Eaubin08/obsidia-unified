"""Optional loopback-only JSON HTTP facade; never enabled implicitly."""
from __future__ import annotations
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from .contracts import WorldGraphRequest

def create_server(engine, host="127.0.0.1", port=8765, *, enabled=False):
    if not enabled: raise RuntimeError("HTTP API is disabled; pass enabled=True explicitly")
    if host not in {"127.0.0.1","::1","localhost"}: raise ValueError("HTTP API may bind only to loopback")
    class Handler(BaseHTTPRequestHandler):
        def _json(self, status, value):
            body=json.dumps(value,ensure_ascii=False).encode()
            self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
        def _body(self):
            length=int(self.headers.get("Content-Length","0"))
            if length<=0 or length>1_000_000: raise ValueError("Invalid request body size")
            return json.loads(self.rfile.read(length))
        def do_GET(self):
            from urllib.parse import urlparse,parse_qs
            parsed=urlparse(self.path)
            query=parse_qs(parsed.query)
            try:
                if parsed.path=="/v1/records":
                    result=engine.public_api.records(query.get("kind",["knowledge"])[0],int(query.get("limit",[100])[0]))
                elif parsed.path=="/v1/explorations":
                    result=engine.public_api.exploration_action("list",query=query.get("query",[""])[0],status=query.get("status",[None])[0],domain=query.get("domain",[None])[0],limit=int(query.get("limit",[100])[0]))
                elif parsed.path=="/v1/doctrine/dimensions":
                    result=engine.public_api.doctrinal_dimensions()
                elif parsed.path=="/v1/doctrine/methods":
                    result=engine.public_api.doctrinal_methods(query=query.get("query",[""])[0],domain=query.get("domain",[""])[0],limit=int(query.get("limit",[20])[0]))
                elif parsed.path=="/v1/assertions/revisions":
                    record_id=query.get("record_id",[None])[0]
                    if not record_id: raise ValueError("record_id is required")
                    result=engine.public_api.revision_history(record_id,int(query.get("limit",[100])[0]))
                elif parsed.path=="/v1/native-memory/records":
                    result=engine.public_api.native_memory("list",kind=query.get("kind",["MemoryRepresentation"])[0],limit=int(query.get("limit",[100])[0]))
                elif parsed.path=="/v1/scientific-campaign/status":
                    result=engine.public_api.scientific_campaign("status",campaign_id=query.get("campaign_id",[""])[0])
                elif parsed.path=="/v1/patrimony/metrics":
                    result=engine.public_api.patrimony("metrics")
                else:
                    self.send_error(404); return
                self._json(200,result)
            except Exception as exc: self.send_error(400,str(exc))
        def do_POST(self):
            try:
                payload=self._body()
                if self.path=="/v1/semantics/analyze":
                    result=engine.public_api.analyze_language(payload.get("text",""),payload.get("domain","unknown"),payload.get("source_id",""))
                    self._json(200,result); return
                if self.path=="/v1/semantics/compose":
                    result=engine.public_api.compose_semantics(payload["source_id"],payload["text"],**{k:v for k,v in payload.items() if k not in {"source_id","text"}})
                    self._json(200,result); return
                if self.path=="/v1/semantics/realize":
                    result=engine.public_api.realize_proposition(payload["proposition_id"])
                    self._json(200,result); return
                if self.path=="/v1/semantic-learning":
                    result=engine.public_api.semantic_learning(payload.pop("operation","interpret"),**payload)
                    self._json(200,result); return
                if self.path.startswith("/v1/scientific-campaign/"):
                    action=self.path.rsplit("/",1)[-1]
                    result=engine.public_api.scientific_campaign(action,**payload)
                    self._json(200,result); return
                if self.path.startswith("/v1/structural/"):
                    action=self.path.rsplit("/",1)[-1].replace("-","_")
                    result=engine.public_api.structural(action,**payload)
                    self._json(200,result); return
                if self.path.startswith("/v1/cognition/"):
                    action=self.path.rsplit("/",1)[-1].replace("-","_")
                    result=engine.public_api.vertical_cognition(action,**payload)
                    self._json(200,result); return
                if self.path=="/v1/patrimony/classify":
                    result=engine.public_api.patrimony("classify",node_id=payload.get("node_id",""))
                    self._json(200,result); return
                if self.path=="/v1/patrimony/query":
                    from .generic_exploitation_v097 import query_patrimony_by_content_v097
                    result=query_patrimony_by_content_v097(None,str(payload.get("query","")),limit=int(payload.get("limit",8)),persist_receipt=False,conn=engine.store.db)
                    self._json(200,result); return
                if self.path=="/v1/summaries/compose":
                    result=engine.registry.invoke("summary.compose",engine.public_api._context("http-summary-compose"),payload)
                    self._json(200,result); return
                if self.path.startswith("/v1/exploration/dynamic/"):
                    action=self.path.rsplit("/",1)[-1].replace("-","_")
                    objective=str(payload.pop("objective",payload.get("question","")))
                    result=engine.public_api.dynamic_exploration(action,objective,**payload)
                    self._json(200,result.model_dump()); return
                if self.path.startswith("/v1/explorations/"):
                    raw=self.path.rsplit("/",1)[-1].replace("-","_")
                    result=engine.public_api.exploration_action(raw,**payload)
                    self._json(200,result); return
                if self.path.startswith("/v1/memory/") and self.path!="/v1/memory/activate":
                    action=self.path.rsplit("/",1)[-1].replace("-","_")
                    result=engine.public_api.memory_activation_action(action,**payload)
                    self._json(200,result); return
                if self.path=="/v1/summaries/retrieve":
                    result=engine.public_api.retrieve_summaries(payload.get("query",""),payload.get("limit",20))
                    self._json(200,result); return
                if self.path=="/v1/summaries/enrich":
                    result=engine.public_api.enrich_summaries(payload["summary_ids"],**{k:v for k,v in payload.items() if k!="summary_ids"})
                    self._json(200,result); return
                if self.path=="/v1/query": result=engine.public_api.submit(WorldGraphRequest(**payload)).model_dump()
                elif self.path=="/v1/memory/activate": result=engine.public_api.activate_memory(WorldGraphRequest(query=payload["question"],mode="activate_memory",context=payload)).model_dump()
                elif self.path=="/v1/search": result=engine.public_api.search(payload["query"],payload.get("limit",20))
                elif self.path=="/v1/traverse": result=engine.public_api.traverse(payload["node_id"],payload.get("depth",1))
                elif self.path=="/v1/relations/search": result=engine.public_api.search_relations(**payload)
                elif self.path=="/v1/assertions/compare": result=engine.public_api.compare_assertions(payload.get("left"),payload.get("right"),payload.get("left_id",""),payload.get("right_id",""))
                elif self.path=="/v1/assertions/confront-sources": result=engine.public_api.confront_sources(payload["assertion_ids"])
                elif self.path=="/v1/epistemic/independence": result=engine.public_api.assess_independence(**payload)
                elif self.path=="/v1/epistemic/corroborate": result=engine.public_api.corroborate(payload["assertion_ids"])
                elif self.path=="/v1/epistemic/semantic-repetition": result=engine.public_api.epistemic_action("semantic-repetition",**payload)
                elif self.path=="/v1/answers/grounded": result=engine.public_api.grounded_answer(payload["question"],**{k:v for k,v in payload.items() if k!="question"}).model_dump()
                elif self.path=="/v1/assertions/align": result=engine.public_api.align_assertions(payload["left_id"],payload["right_id"])
                elif self.path=="/v1/concepts/align": result=engine.public_api.align_concepts(payload["left_id"],payload["right_id"])
                elif self.path=="/v1/assertions/propose-revision": result=engine.public_api.propose_revision(payload["record_id"],payload["changes"],payload["reason"],payload["evidence_ids"],payload.get("actor","human"))
                elif self.path=="/v1/methods/evaluate-transfer": result=engine.public_api.evaluate_method_transfer(payload["query"],payload["target_context"],payload.get("limit",5))
                elif self.path=="/v1/assertions": result=engine.public_api.add_assertion(payload)
                elif self.path=="/v1/exploration/propose": result=engine.public_api.propose_search(**payload)
                elif self.path=="/v1/exploration/record": result=engine.public_api.record_exploration(**payload)
                elif self.path=="/v1/exploration/transversal": result=engine.public_api.transversal()
                elif self.path=="/v1/doctrine/materialize": result=engine.public_api.load_doctrine_catalog()
                elif self.path=="/v1/exploration/open-paths": result=engine.public_api.open_exploration_paths(payload["exploration_id"],**{k:v for k,v in payload.items() if k!="exploration_id"})
                elif self.path=="/v1/doctrine/methods": result=engine.public_api.doctrinal_methods(**payload)
                elif self.path=="/v1/concepts/compare": result=engine.public_api.compare_concepts(payload["left_id"],payload["right_id"])
                elif self.path=="/v1/sources/select": result=engine.public_api.select_sources(payload["query"],payload.get("domain"))
                elif self.path=="/v1/synthesize": result=engine.public_api.synthesize(payload["records"],payload.get("level","S1"))
                elif self.path=="/v1/native-memory": result=engine.public_api.native_memory(payload.pop("operation","record"),**payload)
                elif self.path=="/v1/review":
                    from .contracts import HumanReviewRequest
                    result=engine.public_api.request_review(HumanReviewRequest(**payload))
                elif self.path=="/v1/review/respond": result=engine.public_api.respond_review(payload["id"],payload["decision"],payload.get("note",""))
                else: self.send_error(404); return
                self._json(200,result)
            except Exception as exc: self.send_error(400,str(exc))
        def log_message(self, fmt, *args): return
    return ThreadingHTTPServer((host,port),Handler)

def serve(engine, host="127.0.0.1", port=8765, *, enabled=False):
    server=create_server(engine,host,port,enabled=enabled)
    server.serve_forever()
