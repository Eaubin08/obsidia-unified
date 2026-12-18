"""Single orchestration runtime; capabilities share one context and store."""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable
import json, queue, threading, time, uuid
from .contracts import CapabilityDescriptor, WorldGraphRequest, WorldGraphResponse, to_json
from .errors import CapabilityError
from .storage import GraphStore

@dataclass
class RuntimeContext:
    store: GraphStore
    request_id: str
    cancelled: threading.Event = field(default_factory=threading.Event)
    metadata: dict[str, Any] = field(default_factory=dict)
    def checkpoint(self):
        if self.cancelled.is_set(): raise InterruptedError("Operation cancelled at checkpoint")

class CapabilityRegistry:
    def __init__(self): self._items: dict[str, tuple[CapabilityDescriptor, Callable]] = {}
    def register(self, descriptor: CapabilityDescriptor, handler: Callable, *, replace: bool = False):
        if descriptor.name in self._items and not replace: raise CapabilityError(f"Capability already registered: {descriptor.name}")
        self._items[descriptor.name] = (descriptor, handler)
    def invoke(self, name: str, context: RuntimeContext, payload: Any):
        entry=self._items.get(name)
        if entry is None: raise CapabilityError(f"Unknown capability: {name}")
        # Preserve handler KeyErrors; only a missing registry entry is an
        # Unknown capability error.
        return entry[1](context,payload)
    def descriptors(self): return [item[0].model_dump() for item in self._items.values()]

class EventDispatcher:
    def __init__(self): self._subscribers: list[Callable[[dict], None]] = []
    def subscribe(self, callback): self._subscribers.append(callback)
    def emit(self, event: dict):
        for callback in tuple(self._subscribers): callback(event)

class TaskScheduler:
    """Small in-process queue; job state is persisted for restart inspection."""
    def __init__(self, store: GraphStore): self.store=store; self._queue=queue.Queue(); self._worker=None
    def submit(self, task: Callable, *args, **kwargs):
        job_id=str(uuid.uuid4()); self.store.save_job(job_id,"queued",{"args":str(args),"kwargs":str(kwargs)})
        self._queue.put((job_id,task,args,kwargs)); return job_id
    def start(self):
        if self._worker and self._worker.is_alive(): return
        self._worker=threading.Thread(target=self._run,daemon=True); self._worker.start()
    def _run(self):
        while True:
            item=self._queue.get()
            if item is None: self._queue.task_done(); return
            job_id,task,args,kwargs=item; self.store.save_job(job_id,"running",{})
            try: result=task(*args,**kwargs); self.store.save_job(job_id,"completed",{"result":str(result)})
            except Exception as exc: self.store.save_job(job_id,"failed",{"error":str(exc)})
            self._queue.task_done()
    def stop(self):
        if self._worker and self._worker.is_alive(): self._queue.put(None); self._worker.join(timeout=3)

class LifecycleManager:
    def __init__(self): self.state="created"
    def start(self): self.state="running"
    def stop(self): self.state="stopped"

class Orchestrator:
    def __init__(self, registry: CapabilityRegistry, events: EventDispatcher): self.registry=registry; self.events=events
    def execute(self, context: RuntimeContext, request: WorldGraphRequest) -> WorldGraphResponse:
        context.checkpoint(); self.events.emit({"type":"request.started","request_id":request.request_id})
        result=self.registry.invoke("world.query",context,request)
        self.events.emit({"type":"request.completed","request_id":request.request_id})
        return result

class RuntimeEngine:
    def __init__(self, database: str | Path | None = None, allowed_hosts: set[str] | None = None, allowed_file_roots: set[str] | None = None, semantic_model_client=None, vision_model_client=None):
        from .canonical_storage import resolve_runtime_db_path
        resolved_db = resolve_runtime_db_path(database, allow_implicit_in_test=False)
        self.store=GraphStore(resolved_db); self.registry=CapabilityRegistry(); self.events=EventDispatcher()
        self.scheduler=TaskScheduler(self.store); self.lifecycle=LifecycleManager()
        from .acquisition import SourceRegistry
        self.source_registry=SourceRegistry()
        for host in allowed_hosts or set(): self.source_registry.register(host)
        for root in allowed_file_roots or set(): self.source_registry.register_file_root(root)
        self.allowed_hosts=self.source_registry.hosts()
        self.allowed_file_roots=self.source_registry.file_roots()
        from .memory import GraphMemoryAdapter
        self.memory=GraphMemoryAdapter(self.store)
        self.semantic_model_client=semantic_model_client
        self.vision_model_client=vision_model_client
        from .capabilities import install_capabilities
        install_capabilities(self)
        # Idempotently seed the sourced V0.9 method/dimension catalog in the
        # same graph so method lookup is useful on first run and after restart.
        self.registry.invoke("doctrine.materialize",RuntimeContext(self.store,"uwg-v0.9-doctrine-bootstrap"),{})
        self.orchestrator=Orchestrator(self.registry,self.events); self.lifecycle.start()
        from .public_api import WorldGraphAPI
        self.public_api=WorldGraphAPI(self)
    def handle(self, request: WorldGraphRequest) -> WorldGraphResponse:
        context=RuntimeContext(self.store,request.request_id,metadata={"allowed_hosts":self.allowed_hosts,"allowed_file_roots":self.allowed_file_roots,"source_registry":self.source_registry,"semantic_model_client":self.semantic_model_client,"vision_model_client":self.vision_model_client})
        try: return self.orchestrator.execute(context,request)
        except Exception as exc:
            self.store.save_event("request.error",{"request_id":request.request_id,"error":str(exc)})
            return WorldGraphResponse(request_id=request.request_id,status="error",answer=str(exc),limitations=["Request failed; inspect persisted event log."])
    def close(self): self.scheduler.stop(); self.lifecycle.stop(); self.store.close()
