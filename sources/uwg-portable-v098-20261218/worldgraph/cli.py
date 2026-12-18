from __future__ import annotations
import argparse, json, os
from .contracts import WorldGraphRequest
from .runtime import RuntimeEngine

def main(argv=None):
    parser=argparse.ArgumentParser(prog="worldgraph"); sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("status")
    ask=sub.add_parser("ask"); ask.add_argument("query"); ask.add_argument("--url",action="append",default=[]); ask.add_argument("--file",action="append",default=[]); ask.add_argument("--mode",default="answer",choices=["answer","grounded_answer","acquire","search","synthesize","understand","research","explore","transfer","align","propose_revision","activate_memory"]); ask.add_argument("--domain",default="unknown"); ask.add_argument("--level",default=None,choices=["S1","S2","S3"]); ask.add_argument("--target-context",default="{}",help="JSON object for --mode transfer"); ask.add_argument("--context-json",default="{}",help="Additional mode context as a JSON object")
    epistemic=sub.add_parser("epistemic",help="Assess provenance, independence, or source corroboration")
    epistemic.add_argument("operation",choices=["independence","corroborate","semantic-repetition","audit-legacy"]); epistemic.add_argument("payload",help="JSON object for the selected operation")
    serve=sub.add_parser("serve",help="Start the optional loopback JSON API")
    serve.add_argument("--enable-http",action="store_true",help="Explicitly enable the optional HTTP listener")
    serve.add_argument("--host",default="127.0.0.1"); serve.add_argument("--port",type=int,default=8765)
    doctrine=sub.add_parser("doctrine",help="Inspect or load the sourced V0.9 method and question catalog")
    doctrine_sub=doctrine.add_subparsers(dest="doctrine_action",required=True)
    doctrine_sub.add_parser("dimensions")
    methods=doctrine_sub.add_parser("methods"); methods.add_argument("query",nargs="?",default=""); methods.add_argument("--domain",default=""); methods.add_argument("--limit",type=int,default=20)
    doctrine_sub.add_parser("load")
    native=sub.add_parser("native-memory",help="Use typed native-memory records stored in the shared graph")
    native.add_argument("operation",choices=["record","get","list","project","neighbors","clusters","compare_fractal","validate_fractal_hierarchy","continuum_transition","compare_continuum","signal","signal_rank","reactivate","validate_fractal_links","project_ars_ard_candidates","project_swarm_signals"])
    native.add_argument("payload",help="JSON object for the selected operation")
    memory=sub.add_parser("memory",help="Activate or inspect cross-memory representations through the central runtime")
    memory.add_argument("operation",choices=["activate","retrieve","cross_retrieve","reason","synthesize","fractal_traverse","pointcloud_query","symbolic_query","context_reactivate","continuum_resume","method_retrieve","path_retrieve","compare","revise","provenance","memzum_assess","memzum_navigate","session_reload_pack","session_reload_verify"])
    memory.add_argument("payload",help="JSON object for the selected cross-memory operation")
    summaries=sub.add_parser("summaries",help="Retrieve UWG-generated source-linked summaries")
    summaries.add_argument("query",nargs="?",default="")
    summaries.add_argument("--limit",type=int,default=20)
    semantics=sub.add_parser("semantics",help="Analyze text or compose source-linked propositions in the shared graph")
    semantics.add_argument("operation",choices=["analyze","compose","realize"])
    semantics.add_argument("payload",help="JSON object for the selected operation")
    learning=sub.add_parser("semantic-learning",help="Run semantic learning and allowlisted native method operations")
    learning.add_argument("operation",choices=["interpret","learn","compose","transform","pointcloud","execute","execute_v017","method_registry","method_select","method_compose","method_record_experience","method_procedure_retrieve","method_procedure_replay","method_experience_intent_retrieve","method_experience_triage","learn_compositional","acquire_for_gap","weather_pointcloud","etymology","openstax_section"])
    learning.add_argument("payload",help="JSON object for the selected operation")
    dynamic=sub.add_parser("dynamic-explore",help="Discover or run a bounded autonomous exploration through the canonical runtime")
    dynamic.add_argument("action",choices=["discover","plan","run","progress","reorient","resume","perspective"])
    dynamic.add_argument("payload",help="JSON object; run requires allow_acquisition=true to fetch selected allowlisted sources")
    opened=sub.add_parser("open-paths",help="Expand persisted graph relations into bounded exploration paths")
    opened.add_argument("exploration_id"); opened.add_argument("--starts",default="[]",help="JSON array of graph record IDs")
    opened.add_argument("--budget",type=int,default=64); opened.add_argument("--depth",type=int,default=3)
    campaign=sub.add_parser("scientific-campaign",help="Create, run, resume, or inspect a persistent campaign through UWG's canonical runtime")
    campaign.add_argument("action",choices=["create","run","resume","status","resume_dependencies","attach_local_file","reconcile"]); campaign.add_argument("payload",help="JSON object for the campaign action")
    patrimony=sub.add_parser("patrimony",help="Classify intellectual, experiential, methodological and operational graph records")
    patrimony.add_argument("action",choices=["metrics","classify","query"]); patrimony.add_argument("payload",nargs="?",default="{}",help="JSON object; node_id required for classify, query for query")
    structural=sub.add_parser("structural",help="Characterize concepts, extract/compare structures, transform them, or answer from grounded internal records")
    structural.add_argument("action",choices=["characterize","extract","from_propositions","invariants","compare","compare_subgraphs","discover","transform","parse_math","summary_structure","summary_transversal","answer"]); structural.add_argument("payload",help="JSON object for the selected structural operation")
    vertical=sub.add_parser("vertical-cognition",help="Run content segmentation and G1/G2/G3 transitions in the canonical graph")
    vertical.add_argument("action",choices=["segment_mixed","g1_to_g2","g2_to_g3","characterize","explain","answer","execute_math"]); vertical.add_argument("payload",help="JSON object for the selected operation")
    args=parser.parse_args(argv); hosts=set(filter(None,os.getenv("WORLDGRAPH_ALLOWED_HOSTS","").split(","))); roots=set(filter(None,os.getenv("WORLDGRAPH_ALLOWED_FILE_ROOTS","").split(";")))
    model_client=None
    if os.getenv("WORLDGRAPH_LLM_ENABLED","0").strip().casefold() in {"1","true","yes"}:
        from .local_model import OllamaClient
        model_client=OllamaClient(os.getenv("WORLDGRAPH_LLM_MODEL","qwen2.5-coder:3b"),os.getenv("WORLDGRAPH_OLLAMA_URL","http://127.0.0.1:11434"))
    vision_client=None
    if os.getenv("WORLDGRAPH_VISION_ENABLED","0").strip().casefold() in {"1","true","yes"}:
        from .vision import OllamaVisionClient
        vision_client=OllamaVisionClient(os.getenv("WORLDGRAPH_VISION_MODEL","qwen2.5vl:3b"),os.getenv("WORLDGRAPH_OLLAMA_URL","http://127.0.0.1:11434"))
    from .canonical_storage import resolve_cli_db_path
    engine=RuntimeEngine(resolve_cli_db_path(),hosts,roots,model_client,vision_client)
    try:
        if args.command=="status": result={"runtime":engine.lifecycle.state,"version":__import__("worldgraph").__version__,"capabilities":engine.registry.descriptors(),"storage":"sqlite","http_api":"disabled"}
        elif args.command=="summaries": result=engine.public_api.retrieve_summaries(args.query,args.limit)
        elif args.command=="scientific-campaign":
            try: payload=json.loads(args.payload)
            except json.JSONDecodeError as exc: parser.error(f"campaign payload must be valid JSON: {exc}")
            if not isinstance(payload,dict): parser.error("campaign payload must be a JSON object")
            result=engine.public_api.scientific_campaign(args.action,**payload)
        elif args.command=="patrimony":
            try: payload=json.loads(args.payload)
            except json.JSONDecodeError as exc: parser.error(f"patrimony payload must be valid JSON: {exc}")
            if not isinstance(payload,dict): parser.error("patrimony payload must be a JSON object")
            if args.action=="query":
                from .generic_exploitation_v097 import query_patrimony_by_content_v097
                result=query_patrimony_by_content_v097(None,str(payload.get("query","")),limit=int(payload.get("limit",8)),persist_receipt=False,conn=engine.store.db)
            else:
                result=engine.public_api.patrimony(args.action,**payload)
        elif args.command=="structural":
            try: payload=json.loads(args.payload)
            except json.JSONDecodeError as exc: parser.error(f"structural payload must be valid JSON: {exc}")
            if not isinstance(payload,dict): parser.error("structural payload must be a JSON object")
            result=engine.public_api.structural(args.action,**payload)
        elif args.command=="vertical-cognition":
            try: payload=json.loads(args.payload)
            except json.JSONDecodeError as exc: parser.error(f"vertical cognition payload must be valid JSON: {exc}")
            if not isinstance(payload,dict): parser.error("vertical cognition payload must be a JSON object")
            result=engine.public_api.vertical_cognition(args.action,**payload)
        elif args.command=="semantics":
            try: payload=json.loads(args.payload)
            except json.JSONDecodeError as exc: parser.error(f"semantic payload must be valid JSON: {exc}")
            if not isinstance(payload,dict): parser.error("semantic payload must be a JSON object")
            if args.operation=="analyze": result=engine.public_api.analyze_language(payload.get("text",""),payload.get("domain","unknown"),payload.get("source_id",""))
            elif args.operation=="compose": result=engine.public_api.compose_semantics(payload["source_id"],payload["text"],**{k:v for k,v in payload.items() if k not in {"source_id","text"}})
            else: result=engine.public_api.realize_proposition(payload["proposition_id"])
        elif args.command=="semantic-learning":
            try: payload=json.loads(args.payload)
            except json.JSONDecodeError as exc: parser.error(f"semantic learning payload must be valid JSON: {exc}")
            if not isinstance(payload,dict): parser.error("semantic learning payload must be a JSON object")
            result=engine.public_api.semantic_learning(args.operation,**payload)
        elif args.command=="doctrine":
            if args.doctrine_action=="dimensions": result=engine.public_api.doctrinal_dimensions()
            elif args.doctrine_action=="methods": result=engine.public_api.doctrinal_methods(query=args.query,domain=args.domain,limit=args.limit)
            else: result=engine.public_api.load_doctrine_catalog()
        elif args.command=="open-paths":
            try: starts=json.loads(args.starts)
            except json.JSONDecodeError as exc: parser.error(f"--starts must be a JSON array: {exc}")
            if not isinstance(starts,list): parser.error("--starts must be a JSON array")
            result=engine.public_api.open_exploration_paths(args.exploration_id,start_record_ids=starts,operation_budget=args.budget,max_depth=args.depth)
        elif args.command=="native-memory":
            try: payload=json.loads(args.payload)
            except json.JSONDecodeError as exc: parser.error(f"payload must be valid JSON: {exc}")
            if not isinstance(payload,dict): parser.error("payload must be a JSON object")
            result=engine.public_api.native_memory(args.operation,**payload)
        elif args.command=="memory":
            try: payload=json.loads(args.payload)
            except json.JSONDecodeError as exc: parser.error(f"memory payload must be valid JSON: {exc}")
            if not isinstance(payload,dict): parser.error("memory payload must be a JSON object")
            if args.operation=="activate":
                result=engine.public_api.activate_memory(WorldGraphRequest(query=payload.pop("question",payload.pop("query","")),mode="activate_memory",context=payload)).model_dump()
            else:
                result=engine.public_api.memory_activation_action(args.operation,**payload)
        elif args.command=="dynamic-explore":
            try: payload=json.loads(args.payload)
            except json.JSONDecodeError as exc: parser.error(f"dynamic exploration payload must be valid JSON: {exc}")
            if not isinstance(payload,dict): parser.error("dynamic exploration payload must be a JSON object")
            objective=str(payload.pop("objective",payload.get("question","")))
            result=engine.public_api.dynamic_exploration(args.action,objective,**payload).model_dump()
        elif args.command=="epistemic":
            try: payload=json.loads(args.payload)
            except json.JSONDecodeError as exc: parser.error(f"epistemic payload must be valid JSON: {exc}")
            if not isinstance(payload,dict): parser.error("epistemic payload must be a JSON object")
            result=engine.public_api.epistemic_action(args.operation,**payload)
        elif args.command=="serve":
            if not args.enable_http: parser.error("HTTP is disabled; pass --enable-http to start the loopback API explicitly")
            from .http_api import serve as serve_http
            serve_http(engine,args.host,args.port,enabled=True)
            return 0
        else:
            context={"domain":args.domain}
            if args.level: context["level"]=args.level
            try: extra=json.loads(args.context_json)
            except json.JSONDecodeError as exc: parser.error(f"--context-json must be valid JSON: {exc}")
            if not isinstance(extra,dict): parser.error("--context-json must be a JSON object")
            context.update(extra)
            if args.mode=="transfer":
                try: context["target_context"]=json.loads(args.target_context)
                except json.JSONDecodeError as exc: parser.error(f"--target-context must be valid JSON: {exc}")
            result=engine.handle(WorldGraphRequest(query=args.query,mode=args.mode,source_urls=args.url,source_files=args.file,context=context)).model_dump()
        print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
    finally: engine.close()

if __name__=="__main__": raise SystemExit(main())
