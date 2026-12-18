"""SQLite graph persistence with append-only event and revision history."""
from __future__ import annotations
from pathlib import Path
import json, sqlite3, threading
from .contracts import to_json

class GraphStore:
    def __init__(self, path: str | Path):
        self.path=str(path)
        if self.path != ":memory:": Path(self.path).parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(self.path,check_same_thread=False); self.db.row_factory=sqlite3.Row
        self._lock=threading.RLock()
        self.db.executescript('''
          PRAGMA journal_mode=WAL;
          CREATE TABLE IF NOT EXISTS nodes(id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
          CREATE INDEX IF NOT EXISTS nodes_kind_updated_idx ON nodes(kind,updated_at DESC);
          CREATE TABLE IF NOT EXISTS edges(id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, spatial_frame TEXT, temporal_start TEXT, temporal_end TEXT, semantic_domain TEXT, symbolic_system TEXT, representation_status TEXT);
          CREATE INDEX IF NOT EXISTS edges_source_idx ON edges(source);
          CREATE INDEX IF NOT EXISTS edges_target_idx ON edges(target);
          CREATE INDEX IF NOT EXISTS edges_source_id_idx ON edges(source,id);
          CREATE INDEX IF NOT EXISTS edges_target_id_idx ON edges(target,id);
          CREATE INDEX IF NOT EXISTS edges_predicate_id_idx ON edges(predicate,id);
          CREATE TABLE IF NOT EXISTS edge_participants(edge_id TEXT NOT NULL, participant_id TEXT NOT NULL, role TEXT, PRIMARY KEY(edge_id,participant_id));
          CREATE INDEX IF NOT EXISTS edge_participant_id_idx ON edge_participants(participant_id);
          CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
          CREATE TABLE IF NOT EXISTS revisions(id TEXT PRIMARY KEY, record_id TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
          CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, status TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
          CREATE TABLE IF NOT EXISTS paths(id TEXT PRIMARY KEY, host TEXT NOT NULL, outcome TEXT NOT NULL, utility REAL NOT NULL, payload TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
          CREATE TABLE IF NOT EXISTS human_reviews(id TEXT PRIMARY KEY, status TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
        '''); self.db.commit()
        edge_columns={row[1] for row in self.db.execute("PRAGMA table_info(edges)")}
        for column in ("spatial_frame","temporal_start","temporal_end","semantic_domain","symbolic_system","representation_status"):
            if column not in edge_columns: self.db.execute(f"ALTER TABLE edges ADD COLUMN {column} TEXT")
        participant_columns={row[1] for row in self.db.execute("PRAGMA table_info(edge_participants)")}
        if "role" not in participant_columns: self.db.execute("ALTER TABLE edge_participants ADD COLUMN role TEXT")
        self.db.execute("CREATE INDEX IF NOT EXISTS edges_temporal_idx ON edges(temporal_start,temporal_end)")
        self.db.execute("CREATE INDEX IF NOT EXISTS edges_domain_idx ON edges(semantic_domain,symbolic_system)")
        self.db.commit()
    def put_node(self, record, kind: str):
        obj=record.model_dump() if hasattr(record,"model_dump") else record
        with self._lock:
            self.db.execute("INSERT INTO nodes(id,kind,payload) VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET kind=excluded.kind,payload=excluded.payload,updated_at=CURRENT_TIMESTAMP",(obj["id"],kind,to_json(obj))); self.db.commit()
        return obj["id"]
    def put_edge(self, relation):
        obj=relation.model_dump() if hasattr(relation,"model_dump") else relation
        spatial=obj.get("spatial",{}); temporal=obj.get("temporal",{}); symbolic=obj.get("symbolic",{}); semantic=obj.get("semantic",{})
        interval=temporal.get("interval",[None,None])
        if not isinstance(interval,(list,tuple)) or len(interval)!=2: interval=[None,None]
        with self._lock:
            self.db.execute("INSERT OR REPLACE INTO edges(id,source,predicate,target,dimensions,payload,spatial_frame,temporal_start,temporal_end,semantic_domain,symbolic_system,representation_status) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",(obj["id"],obj["subject_id"],obj["predicate"],obj["object_id"],to_json(obj.get("dimensions",{})),to_json(obj),spatial.get("frame") or spatial.get("coordinate_frame"),interval[0] or temporal.get("start") or obj.get("valid_from"),interval[1] or temporal.get("end") or obj.get("valid_to"),semantic.get("domain"),symbolic.get("system"),obj.get("epistemic_status","candidate")))
            participants=set(obj.get("participants",[]))|{obj["subject_id"],obj["object_id"]}
            self.db.execute("DELETE FROM edge_participants WHERE edge_id=?",(obj["id"],))
            roles=obj.get("participant_roles",{})
            self.db.executemany("INSERT INTO edge_participants(edge_id,participant_id,role) VALUES(?,?,?)",[(obj["id"],p,roles.get(p)) for p in participants if p])
            self.db.commit()
        return obj["id"]
    def get_relation(self, relation_id):
        row=self.db.execute("SELECT payload FROM edges WHERE id=?",(relation_id,)).fetchone(); return json.loads(row[0]) if row else None
    def edge_page(self, *, cursor=None, limit=100, source_id=None, target_id=None, direction=None,
                  predicate=None, semantic_domain=None, participant_id=None):
        """Keyset-paginate persisted edges using indexed endpoint/predicate filters.

        The cursor is an edge ID, so a caller can continue without loading a fixed
        prefix of the entire graph. ``has_more`` refers only to the exact filter
        set; callers doing bounded graph search must retain their own budget status.
        """
        limit=max(1,min(int(limit),5000)); clauses=[]; values=[]
        if source_id is not None: clauses.append("source=?"); values.append(str(source_id))
        if target_id is not None: clauses.append("target=?"); values.append(str(target_id))
        if direction is not None:
            if not participant_id: raise ValueError("participant_id is required with direction")
            if direction=="out": clauses.append("source=?"); values.append(str(participant_id))
            elif direction=="in": clauses.append("target=?"); values.append(str(participant_id))
            elif direction=="both": clauses.append("(source=? OR target=?)"); values.extend([str(participant_id)]*2)
            else: raise ValueError("direction must be out, in or both")
        if predicate is not None: clauses.append("predicate=?"); values.append(str(predicate))
        if semantic_domain is not None: clauses.append("semantic_domain=?"); values.append(str(semantic_domain))
        if cursor is not None: clauses.append("id>? "); values.append(str(cursor))
        where=(" WHERE "+" AND ".join(clauses)) if clauses else ""
        rows=self.db.execute(f"SELECT id,payload FROM edges{where} ORDER BY id LIMIT ?",(*values,limit+1)).fetchall()
        more=len(rows)>limit; rows=rows[:limit]
        return {"items":[json.loads(row["payload"]) for row in rows],
                "next_cursor":rows[-1]["id"] if more and rows else None,
                "has_more":more,"page_size":limit,"filter_applied":bool(clauses)}
    def count_edges(self, *, source_id=None, target_id=None, predicate=None, semantic_domain=None):
        clauses=[]; values=[]
        for column,value in (("source",source_id),("target",target_id),("predicate",predicate),("semantic_domain",semantic_domain)):
            if value is not None: clauses.append(f"{column}=?"); values.append(str(value))
        where=(" WHERE "+" AND ".join(clauses)) if clauses else ""
        return int(self.db.execute(f"SELECT COUNT(*) FROM edges{where}",values).fetchone()[0])
    def search_relations(self, *, predicate=None, spatial_frame=None, at_time=None, semantic_domain=None, symbolic_system=None, participants=(), dimensions=None, limit=100):
        clauses=[]; values=[]
        for column,value in (("predicate",predicate),("spatial_frame",spatial_frame),("semantic_domain",semantic_domain),("symbolic_system",symbolic_system)):
            if value is not None: clauses.append(f"{column}=?"); values.append(value)
        if at_time is not None:
            clauses.append("(temporal_start IS NULL OR temporal_start<=?) AND (temporal_end IS NULL OR temporal_end>=?)"); values.extend([at_time,at_time])
        if participants:
            marks=','.join('?'*len(participants)); clauses.append(f"id IN (SELECT edge_id FROM edge_participants WHERE participant_id IN ({marks}) GROUP BY edge_id HAVING COUNT(DISTINCT participant_id)=?)"); values.extend([*participants,len(set(participants))])
        sql="SELECT payload,dimensions FROM edges"+(" WHERE "+" AND ".join(clauses) if clauses else "")+" ORDER BY rowid DESC LIMIT ?"; values.append(max(0,min(limit,1000)))
        rows=self.db.execute(sql,values).fetchall(); result=[]
        for row in rows:
            payload=json.loads(row["payload"])
            if dimensions and any(payload.get("dimensions",{}).get(k)!=v for k,v in dimensions.items()): continue
            result.append(payload)
        return result
    def get_node(self, node_id):
        row=self.db.execute("SELECT payload FROM nodes WHERE id=?",(node_id,)).fetchone(); return json.loads(row[0]) if row else None
    def list_nodes(self, kind: str, limit: int=100):
        bounded=max(0,min(int(limit),1000))
        rows=self.db.execute("SELECT payload FROM nodes WHERE kind=? ORDER BY updated_at DESC,rowid DESC LIMIT ?",(kind,bounded)).fetchall()
        return [json.loads(row[0]) for row in rows]
    def node_kind(self,node_id):
        row=self.db.execute("SELECT kind FROM nodes WHERE id=?",(node_id,)).fetchone(); return row[0] if row else None
    def search(self, query: str, limit: int=20, *, kinds=None, domain=None, statuses=None):
        """Bounded lexical retrieval across typed graph records, ranked by match location."""
        query=" ".join(str(query).casefold().split()); limit=max(0,min(int(limit),1000))
        if not query or limit==0: return []
        kind_values=list(dict.fromkeys(str(kind) for kind in (kinds or ()) if kind))
        if kinds is not None and not kind_values: return []
        if kind_values:
            placeholders=",".join("?" for _ in kind_values)
            rows=self.db.execute(f"SELECT kind,payload FROM nodes WHERE kind IN ({placeholders}) ORDER BY updated_at DESC,rowid DESC LIMIT 10000",kind_values).fetchall()
        else:
            rows=self.db.execute("SELECT kind,payload FROM nodes ORDER BY updated_at DESC,rowid DESC LIMIT 10000").fetchall()
        tokens=[token for token in __import__("re").findall(r"[\w\u00c0-\u00ff]+",query) if len(token)>1]
        if not tokens: tokens=[query]
        ranked=[]
        for row in rows:
            kind=row["kind"]
            item=json.loads(row["payload"]); context=item.get("context",{})
            if kind=="memory" and context.get("visibility","active")!="active": continue
            if domain and item.get("domain")!=domain: continue
            if statuses and item.get("epistemic_status") not in statuses: continue
            label=" ".join(str(item.get(key,"")) for key in ("label","title","subject","predicate" )).casefold()
            descriptive=" ".join(str(item.get(key,"")) for key in ("content","definition","object_value","steps","description","domain")).casefold()
            haystack=label+" "+descriptive
            hits=sum(token in haystack for token in tokens)
            if not hits and query not in haystack: continue
            score=hits*2+sum(label.count(token)*3 for token in tokens)+(8 if query in label else 0)+(4 if query in descriptive else 0)
            ranked.append((score,item))
        ranked.sort(key=lambda pair:-pair[0])
        return [item for _,item in ranked[:limit]]
    def search_memory(self, query: str, layer: str | None=None, limit: int=10):
        rows=self.db.execute("SELECT payload FROM nodes WHERE kind='memory' ORDER BY updated_at DESC LIMIT 2000").fetchall()
        tokens=[token for token in query.casefold().split() if len(token)>1]
        ranked=[]
        for row in rows:
            item=json.loads(row[0]); context=item.get("context",{})
            if context.get("visibility","active")!="active": continue
            if layer and context.get("memory_layer")!=layer: continue
            haystack=(item.get("label","")+" "+item.get("content","")+" "+str(item.get("domain",""))).casefold()
            score=sum(1 for token in tokens if token in haystack)
            if score: ranked.append((score,item))
        ranked.sort(key=lambda pair:-pair[0])
        return [{"score":score,"record":item} for score,item in ranked[:max(0,min(limit,100))]]
    def traverse(self, node_id: str, depth: int=1):
        seen={node_id}; frontier={node_id}; result=[]
        for _ in range(max(0,min(depth,8))):
            if not frontier: break
            marks=','.join('?'*len(frontier)); rows=self.db.execute(f"SELECT DISTINCT e.id,e.payload FROM edges e JOIN edge_participants p ON p.edge_id=e.id WHERE p.participant_id IN ({marks})",tuple(frontier)).fetchall()
            frontier=set()
            for row in rows:
                result.append(json.loads(row["payload"]))
                participants=self.db.execute("SELECT participant_id FROM edge_participants WHERE edge_id=?",(row["id"],)).fetchall()
                for participant in participants:
                    candidate=participant[0]
                    if candidate not in seen: seen.add(candidate); frontier.add(candidate)
        return result
    def save_event(self, kind, payload):
        with self._lock: self.db.execute("INSERT INTO events(kind,payload) VALUES(?,?)",(kind,to_json(payload))); self.db.commit()
    def events(self, limit=100): return [dict(row) for row in self.db.execute("SELECT * FROM events ORDER BY seq DESC LIMIT ?",(limit,))]
    def save_revision(self, revision):
        obj=revision.model_dump() if hasattr(revision,"model_dump") else revision
        with self._lock: self.db.execute("INSERT INTO revisions(id,record_id,payload) VALUES(?,?,?)",(obj["id"],obj["record_id"],to_json(obj))); self.db.commit()
    def revisions(self, record_id, limit=100):
        bounded=max(0,min(int(limit),500))
        rows=self.db.execute("SELECT payload FROM revisions WHERE record_id=? ORDER BY created_at ASC LIMIT ?",(record_id,bounded)).fetchall()
        return [json.loads(row[0]) for row in rows]
    def save_job(self, job_id,status,payload):
        with self._lock: self.db.execute("INSERT INTO jobs(id,status,payload) VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET status=excluded.status,payload=excluded.payload,updated_at=CURRENT_TIMESTAMP",(job_id,status,to_json(payload))); self.db.commit()
    def record_path(self, host, outcome, utility, payload):
        import uuid
        with self._lock: self.db.execute("INSERT INTO paths(id,host,outcome,utility,payload) VALUES(?,?,?,?,?)",(str(uuid.uuid4()),host,outcome,utility,to_json(payload))); self.db.commit()
    def rank_paths(self, limit=20, domain=None):
        rows=self.db.execute("SELECT host,outcome,utility,payload FROM paths ORDER BY created_at DESC").fetchall(); grouped={}
        for row in rows:
            payload=json.loads(row["payload"])
            if domain is not None and payload.get("domain","unknown")!=domain: continue
            item=grouped.setdefault(row["host"],{"host":row["host"],"attempts":0,"utility_total":0.0,"successes":0,"domain":domain or payload.get("domain","unknown")})
            item["attempts"]+=1; item["utility_total"]+=float(row["utility"]); item["successes"]+=int(row["outcome"]=="success")
        ranked=[]
        for item in grouped.values(): item["utility"]=item.pop("utility_total")/item["attempts"]; ranked.append(item)
        return sorted(ranked,key=lambda item:(-item["utility"],-item["attempts"]))[:max(0,min(limit,100))]
    def save_review(self,request):
        obj=request.model_dump() if hasattr(request,"model_dump") else request
        with self._lock: self.db.execute("INSERT OR REPLACE INTO human_reviews(id,status,payload,updated_at) VALUES(?,?,?,CURRENT_TIMESTAMP)",(obj["id"],obj["status"],to_json(obj))); self.db.commit()
    def get_review(self,review_id):
        row=self.db.execute("SELECT payload FROM human_reviews WHERE id=?",(review_id,)).fetchone(); return json.loads(row[0]) if row else None
    def close(self): self.db.close()
