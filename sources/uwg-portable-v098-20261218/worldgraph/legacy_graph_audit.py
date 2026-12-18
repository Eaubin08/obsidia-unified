"""Non-destructive diagnostics for pre-schema structured acquisitions."""
from __future__ import annotations
from .contracts import CapabilityDescriptor, stable_identifier, utc_now


def install_legacy_graph_audit(engine, registry):
    def audit(ctx, payload):
        limit=max(1,min(int(payload.get("limit",500)),5000))
        selected=set(payload.get("source_ids",[]))
        rows=ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source' ORDER BY updated_at DESC LIMIT ?",(limit,)).fetchall()
        sources=[]
        for row in rows:
            import json
            source=json.loads(row[0])
            if selected and source.get("id") not in selected: continue
            metadata=source.get("metadata",{}) if isinstance(source.get("metadata"),dict) else {}
            if metadata.get("extractor")!="json-path-flatten": continue
            linked=ctx.store.db.execute("SELECT payload FROM edges WHERE source=? AND predicate='SOURCE_FOR'",(source["id"],)).fetchall()
            counts={}
            for edge_row in linked:
                import json as _json
                edge=_json.loads(edge_row[0]); kind=ctx.store.node_kind(edge.get("object_id","")) or "missing"
                counts[kind]=counts.get(kind,0)+1
            sources.append({"source_id":source["id"],"uri":source.get("uri"),"provider":source.get("provider"),"content_hash":source.get("content_hash"),"legacy_leaf_count":metadata.get("leaf_count"),"linked_record_counts":counts,"raw_body_retained":False,"reinterpretation_status":"blocked_raw_payload_unavailable","action":"preserve originals; exclude no records automatically"})
        result={"schema_version":"1.0","id":stable_identifier("uwg.legacy.source.audit",utc_now(),len(sources)),"sources_scanned":len(rows),"legacy_flattened_sources":len(sources),"items":sources,"destructive_changes":0,"created_at":utc_now(),"limitations":["The old acquisition bodies were not retained, so values cannot be faithfully reinterpreted from transport metadata alone.","No global blacklist or automatic deletion/reclassification was applied."]}
        ctx.store.put_node(result,"legacy_graph_audit"); ctx.store.save_event("graph.legacy_source_audit",result)
        return result
    registry.register(CapabilityDescriptor(name="knowledge.audit_legacy_graph",version="0.13",description="Audit old flattened JSON acquisitions without rewriting or deleting source-linked graph nodes",inputs=["source_ids","limit"],outputs=["legacy source diagnostics"]),audit)
