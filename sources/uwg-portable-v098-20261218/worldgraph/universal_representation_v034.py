"""V0.34 operators for multimodal, multiscale, spatial, temporal and scientific data.

Every operator performs bounded work on explicit records or inherited graph records.
Perception is never implied: image primitives marked `supplied` remain consumer-supplied.
"""
from __future__ import annotations

import hashlib
import json
import math
import statistics
from datetime import datetime
from typing import Any

from .contracts import CapabilityDescriptor, stable_identifier, utc_now


def _j(v): return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)
def _hash(v): return hashlib.sha256(_j(v).encode()).hexdigest()
def _items(p, key="items", limit=5000):
    value=p.get(key, [])
    if not isinstance(value, list) or len(value)>limit: raise ValueError(f"{key} must be a list of at most {limit} items")
    return value
def _field_value(record,path):
    value=record
    for part in str(path).split("."):
        value=value.get(part) if isinstance(value,dict) else None
    return value
def _num(v):
    if isinstance(v, bool) or not isinstance(v, (int,float)) or not math.isfinite(float(v)): raise ValueError("finite numeric values required")
    return float(v)
def _point(v, dims=None):
    if isinstance(v, dict):
        coords=v.get("coordinates",v.get("coords"))
        crs=v.get("reference_system",v.get("crs"))
        unit=v.get("unit")
    else: coords=v; crs=None; unit=None
    if not isinstance(coords,(list,tuple)) or not coords: raise ValueError("point coordinates are required")
    vals=[_num(x) for x in coords]
    if dims is not None and len(vals)!=dims: raise ValueError("coordinate dimensions differ")
    return vals,crs,unit
def _interval(v):
    if not isinstance(v,dict): raise ValueError("interval object required")
    start=v.get("start"); end=v.get("end")
    def key(x):
        if x is None: return None
        if isinstance(x,(int,float)): return float(x)
        try: return float(x)
        except (TypeError,ValueError): pass
        try: return datetime.fromisoformat(str(x).replace("Z","+00:00")).timestamp()
        except Exception as exc: raise ValueError(f"unsupported or ambiguous time bound: {x}") from exc
    a,b=key(start),key(end)
    if a is not None and b is not None and a>b:
        if v.get("direction")=="descending" or str(v.get("scale","")).casefold() in {"ma","ka","ga","years_before_present"}:
            return b,a
        raise ValueError("interval start exceeds end; declare descending time scale when applicable")
    return a,b
def _time_scalar(value):
    if isinstance(value,(int,float)): return float(value)
    try: return float(value)
    except (TypeError,ValueError):
        try: return datetime.fromisoformat(str(value).replace("Z","+00:00")).timestamp()
        except Exception: return str(value)
def _persist(ctx, kind, value, namespace):
    item=dict(value); item.setdefault("id", stable_identifier(namespace,_hash(item))); item.setdefault("created_at",utc_now())
    ctx.store.put_node(item,kind); return item
def _edge_rows(ctx, rid):
    return [json.loads(r[0]) for r in ctx.store.db.execute("SELECT payload FROM edges WHERE source=? OR target=? ORDER BY rowid LIMIT 500",(rid,rid)).fetchall()]


SPECS=[]
def _add(f,key,description,inputs,outputs):
    SPECS.append((f,key,f"{key}_v034",description,inputs,outputs))

# F04: measured image primitives and explicit consumer-provided detections.
for key,desc in [
 ("image.inspect","Decode supplied image bytes locally and report format, dimensions and bands."),
 ("image.color_histogram","Compute a bounded color histogram from supplied image bytes."),
 ("image.region.bounds","Compute an enclosing region from supplied pixel/point coordinates."),
 ("image.region.area","Compute pixel area or coordinate polygon area with the declared coordinate plane."),
 ("image.region.centroid","Compute the centroid of consumer-supplied planar coordinates."),
 ("image.contour.measure","Measure a supplied contour perimeter and signed planar area."),
 ("image.shape.descriptor","Compute deterministic extent, centroid and aspect descriptors from supplied points."),
 ("image.texture.summary","Compute local grayscale contrast summaries from supplied image bytes."),
 ("image.spatial.relate","Classify containment/intersection of axis-aligned regions."),
 ("diagram.connections.build","Build directed/undirected adjacency from supplied diagram links."),
 ("diagram.components.connected","Find connected components in a supplied diagram graph."),
 ("table.structure.profile","Profile table headers, row widths, missing cells and column types."),
 ("table.column.statistics","Compute numeric summaries for one explicitly selected table column."),
 ("table.rows.filter","Filter table rows by an explicit comparison predicate."),
 ("chart.axes.validate","Validate supplied chart axes, units and scale declarations."),
 ("chart.series.statistics","Compute summaries and gaps over a supplied quantitative series."),
 ("chart.series.align","Align multiple series on declared shared x coordinates."),
 ("sequence.order","Order supplied observations by an explicit time field; retain unknown times."),
 ("sequence.correspond","Match observations by shared stable identifiers across frames."),
 ("trajectory.measure","Compute path length, duration and segment speeds with compatible units."),
 ("trajectory.resample","Linearly resample a monotonic numeric trajectory at requested times."),
 ("motion.state_changes","Derive observed coordinate changes between successive supplied observations."),
 ("rhythm.periods","Compute durations and inter-onset intervals from supplied event times."),
 ("modality.link","Create an explicit cross-modal link with source modality and provenance fields."),
 ("identity.uncertainty","Summarize supplied competing identity candidates without selecting a winner."),
 ("image.mask.components","Extract connected components from a supplied binary mask."),
 ("representation.field.provenance","Separate locally extracted fields from consumer-supplied fields in a representation."),
]: _add("F04",key,desc,"records or bytes, bounded parameters","computed representation with provenance/limits")

# F08: transforms operate on representation values; reconstruction reports lost fields.
for key,desc in [
 ("transform.select_fields","Project records to selected fields and report omitted field names."),
 ("transform.aggregate","Aggregate records by declared keys and compatible numeric measures."),
 ("transform.decompose","Decompose records into typed field/value components."),
 ("transform.coordinate_affine","Apply a supplied affine matrix to coordinates after validating shape."),
 ("transform.scale","Scale numeric coordinates about an explicit origin and factor."),
 ("transform.rotate_2d","Rotate planar coordinates by a supplied angle in a declared unit."),
 ("transform.change_reference","Apply an explicitly supplied coordinate offset between named references."),
 ("transform.granularity.bucket","Bucket numeric values using caller-declared edges; preserve edge policy."),
 ("transform.compare","Compare before/after records by identifier and field-level differences."),
 ("transform.invariants","Measure explicitly requested invariant fields across two representations."),
 ("transform.loss.assess","Report fields and record identities lost by a representation transform."),
 ("transform.reconstruct.fields","Reconstruct only fields retained in transformed records; list unavailable values."),
 ("transform.compose","Execute a bounded sequence of supported field, scale and affine transformations."),
 ("transform.project.pca","Compute deterministic PCA projection for complete numeric matrices using local linear algebra."),
 ("transform.aggregate.spatial","Aggregate points to caller-declared grid cells in one coordinate reference."),
 ("transform.aggregate.temporal","Aggregate timestamped records into caller-declared fixed-width bins."),
 ("transform.decompose.graph","Decompose supplied graph edges into adjacency, nodes and degree profile."),
 ("transform.reconstruct.graph","Reconstruct graph edges from an adjacency representation with explicit edge direction."),
 ("transform.orientation.change","Change a 2D coordinate frame by supplied origin and orientation."),
]: _add("F08",key,desc,"representation plus explicit transform parameters","transformed representation, retained/lost fields and execution trace")

# F09: multiscale structures, not a second memory engine.
for key,desc in [
 ("scale.parents","Find parent records for selected members in a supplied hierarchy."),
 ("scale.children","Find direct or bounded descendant records for selected parents."),
 ("scale.memberships","Index multiple valid parent memberships without collapsing identity."),
 ("scale.expand.local","Expand one hierarchy neighborhood around selected records."),
 ("scale.reduce.local","Reduce a hierarchy neighborhood to selected ancestors and boundary links."),
 ("scale.zoom.concept","Navigate concept hierarchy to a requested depth."),
 ("scale.zoom.scientific","Group scientific records by declared model/phenomenon levels."),
 ("scale.zoom.temporal","Aggregate temporal records at a declared interval width."),
 ("scale.zoom.spatial","Aggregate points into a declared spatial grid without assigning semantics."),
 ("scale.compare","Compare measures and membership structure across two hierarchy levels."),
 ("scale.recurrence","Identify repeated exact substructures by canonical structural hash."),
 ("scale.assemble","Assemble a parent record from referenced child records; report missing children."),
 ("scale.invariants","Compare caller-selected properties across scale levels."),
 ("scale.dependencies","Find dependencies crossing selected hierarchy branches."),
 ("scale.navigate","Return a bounded path between hierarchy nodes through declared parent links."),
]: _add("F09",key,desc,"hierarchy records and selected identifiers","multiscale result with membership provenance")

# F10: metrics require explicit compatible dimensions; Tree34 stays a separate taxonomy.
for key,desc in [
 ("cloud.axes.declare","Validate axes with dimension type, unit, reference and missing-value policy."),
 ("cloud.dimension.qualify","Qualify observed values against declared categorical or numeric dimensions."),
 ("cloud.coordinates.compatible","Check coordinate vector compatibility without coercive assumptions."),
 ("cloud.project","Project records to selected declared cloud dimensions."),
 ("cloud.normalize","Normalize numeric dimensions with an explicit method and observed bounds."),
 ("cloud.neighbors","Find nearest records only with an explicit compatible metric and axis set."),
 ("cloud.differences","Compute fieldwise differences for compatible cloud points."),
 ("cloud.profiles.compare","Compare dimension profiles with missingness reported per axis."),
 ("cloud.density.grid","Count records in caller-declared cells without inferred bandwidth."),
 ("cloud.cluster.radius","Build connected radius groups using an explicitly supplied radius and metric."),
 ("cloud.outliers.iqr","Flag numeric IQR outliers and expose quartiles and axis units."),
 ("cloud.compare","Compare two clouds on shared axis definitions and compatible coordinates."),
 ("cloud.coordinates.transform","Apply explicit axis-wise affine conversions with dimensional checks."),
 ("cloud.memberships","Record multiple categorical memberships independently of physical coordinates."),
 ("cloud.projections.relate","Relate two projections through their retained source identifiers."),
 ("cloud.tree34.link","Validate supplied Tree34 identifiers and preserve category/version without weights."),
 ("cloud.dimensions15.link","Link representation attributes to the exact 15 historical exploration dimensions."),
 ("cloud.axis.distance","Compute a distance for a declared numerical axis and compatible unit only."),
]: _add("F10",key,desc,"points, declared axes and explicit metric/policy","qualified projection/comparison with unknowns retained")

# F11: interval algebra; temporal succession is never promoted to causality.
for key,desc in [
 ("timeline.interval.compare","Compare two bounded or partially bounded intervals."),
 ("timeline.interval.overlap","Compute overlap relation and duration when bounds share a reference."),
 ("timeline.contemporaneous","Find records whose declared intervals overlap a query interval."),
 ("timeline.successors","Order events by explicit dates while preserving uncertainty and unknown bounds."),
 ("timeline.hierarchy","Validate temporal containment hierarchy and report violations."),
 ("timeline.navigate","Navigate events and periods by interval relation without causal claims."),
 ("timeline.parallel","Compare parallel timelines using a shared declared time reference."),
 ("timeline.state.reconstruct","Reconstruct a historical state from sourced valid-time assertions."),
 ("timeline.entity.evolution","Summarize sourced state changes for an entity over time."),
 ("timeline.concept.evolution","Compare sourced concept definitions across dated records."),
 ("timeline.knowledge.evolution","Compare versions of knowledge records by explicit valid time."),
 ("timeline.project","Project records to declared temporal buckets and preserve source IDs."),
 ("timeline.multiscale.compare","Compare intervals and event counts at two declared temporal scales."),
 ("timeline.period.members","Find periods containing or overlapping an event interval."),
 ("timeline.observation.roles","Separate phenomenon, observation, record and acquisition times."),
 ("timeline.causal.guard","Reject causal conclusion inferred solely from temporal succession."),
 ("timeline.trajectory.project","Convert time-stamped observed points into temporal records while retaining spatial values and uncertainty."),
]: _add("F11",key,desc,"events/periods with explicit time roles and reference","temporal relations with uncertainty and non-causality limits")

# F12: conservative Euclidean geometry; no implicit CRS conversion/geodesic claims.
for key,desc in [
 ("space.coordinate.validate","Validate finite coordinates against a named reference system and unit."),
 ("space.distance","Compute Euclidean distance only in a shared declared planar reference and unit."),
 ("space.orientation","Compute planar bearing/orientation for points in one coordinate reference."),
 ("space.extent","Compute axis-aligned spatial extent and missing-coordinate counts."),
 ("space.contains","Test point containment in a supplied axis-aligned extent."),
 ("space.intersection","Compute intersection of two extents with reference compatibility checks."),
 ("space.neighbors","Find spatial neighbors within a caller-declared compatible radius."),
 ("space.aggregate","Aggregate point records into caller-declared grid cells."),
 ("space.project.affine","Apply a declared affine transform to planar coordinates."),
 ("space.spacetime.relate","Relate spatially compatible observations whose time intervals overlap."),
 ("space.territories.compare","Compare territory extents and report intersection and union measures."),
]: _add("F12",key,desc,"spatial records with CRS, units, temporal reference when applicable","spatial result with compatible reference and uncertainty status")

# F13/F15 methodological and scientific operators.
for key,desc in [
 ("method.requirements.check","Check a method's declared prerequisites against available inputs and instruments."),
 ("method.compatibility.compare","Compare method inputs/outputs, conditions and domain restrictions."),
 ("method.compose.execute","Execute a bounded sequence of registered pure operators with typed handoff."),
 ("method.results.reuse","Resolve prior method outputs by method/input hash and declared freshness."),
 ("method.dependencies.order","Resolve a method dependency graph and report executable topological order or cycles."),
 ("science.units.compatible","Check physical dimension compatibility and convert units using Pint when installed."),
 ("science.interval.calculate","Evaluate bounded arithmetic on numeric intervals with outward bound ordering."),
 ("science.statistics.describe","Compute descriptive statistics with explicit sample count and missing-value policy."),
 ("science.interpolate.linear","Linearly interpolate within known numeric observations; refuse extrapolation by default."),
 ("science.models.compare","Compare observed and predicted values with residuals and declared units."),
 ("science.residuals.analyze","Summarize signed residuals, absolute errors and missing pairs."),
 ("science.sensitivity.finite_difference","Estimate local parameter sensitivity from supplied model evaluations and step size."),
 ("science.symbolic.transform","Apply a whitelisted symbolic transformation using SymPy without evaluating source code."),
]: _add("F13" if key.startswith("method") else "F15",key,desc,"method/model/values and explicit prerequisites or units","executed result, validation and limitations")

assert len(SPECS)==120, f"expected 120 operations, got {len(SPECS)}"


def _run(key,ctx,p,registry):
    # F04: bytes are decoded locally; regions/objects are consumer-supplied unless marked extracted here.
    if key=="image.inspect" or key=="image.color_histogram" or key=="image.texture.summary":
        import io
        from PIL import Image, ImageStat
        raw=p.get("image_bytes")
        if not isinstance(raw,(bytes,bytearray)): raise ValueError("image_bytes must be supplied bytes; paths are not opened")
        image=Image.open(io.BytesIO(raw)); image.load()
        out={"status":"EXTRACTED","format":image.format,"mode":image.mode,"width":image.width,"height":image.height,"bands":list(image.getbands()),"extraction":"Pillow local decode; no object recognition"}
        if key=="image.color_histogram": out.update({"histogram":image.convert("RGB").histogram(),"channels":"RGB","bins_per_channel":256})
        if key=="image.texture.summary":
            gray=image.convert("L"); stat=ImageStat.Stat(gray); out.update({"mean":stat.mean[0],"stddev":stat.stddev[0],"texture_method":"global grayscale dispersion; not semantic texture classification"})
        return out
    if key=="image.mask.components":
        mask=_items(p,"mask",2_000_000); h=len(mask); w=len(mask[0]) if h else 0
        if any(not isinstance(row,list) or len(row)!=w for row in mask): raise ValueError("mask must be rectangular")
        active={(x,y) for y,row in enumerate(mask) for x,v in enumerate(row) if bool(v)}; comps=[]
        while active:
            stack=[active.pop()]; cells=[]
            while stack:
                x,y=stack.pop(); cells.append((x,y))
                for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if q in active: active.remove(q); stack.append(q)
            xs=[q[0] for q in cells]; ys=[q[1] for q in cells]
            comps.append({"area_pixels":len(cells),"bounds":[min(xs),min(ys),max(xs)+1,max(ys)+1],"centroid_pixel":[sum(xs)/len(xs),sum(ys)/len(ys)]})
        return {"components":comps,"connectivity":4,"source":"consumer-supplied binary mask","image_semantics":"not inferred"}
    if key.startswith("image.") or key.startswith("diagram.") or key.startswith("table.") or key.startswith("chart.") or key.startswith("sequence.") or key.startswith("trajectory.") or key.startswith("motion.") or key.startswith("rhythm.") or key.startswith("modality.") or key.startswith("identity.") or key.startswith("representation.field."):
        items=_items(p)
        if key in {"image.region.bounds","image.region.area","image.region.centroid","image.contour.measure","image.shape.descriptor","image.spatial.relate","diagram.components.validate","diagram.connections.build","diagram.components.connected","table.structure.profile","table.column.statistics","table.rows.filter","chart.axes.validate","chart.series.statistics","chart.series.align","sequence.order","sequence.correspond","trajectory.measure","trajectory.resample","motion.state_changes","rhythm.periods","modality.link","identity.uncertainty","representation.field.provenance"}:
            if key=="image.region.bounds":
                pts=[_point(x)[0] for x in items]; d=len(pts[0]) if pts else 2
                if any(len(x)!=d for x in pts): raise ValueError("mixed coordinate dimensions")
                return {"bounds":[[min(x[i] for x in pts),max(x[i] for x in pts)] for i in range(d)],"point_count":len(pts),"provenance":"consumer-supplied coordinates"}
            if key=="image.region.area":
                if p.get("polygon"):
                    pts=[_point(x)[0] for x in p["polygon"]]
                    if len(pts)<3 or any(len(x)!=2 for x in pts): raise ValueError("planar polygon requires 3+ 2D points")
                    area=abs(sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))/2)
                else: area=sum(bool(x) for row in _items(p,"mask",2_000_000) for x in row)
                return {"area":area,"unit":p.get("area_unit","pixel^2" if not p.get("polygon") else "coordinate_unit^2"),"basis":"supplied polygon or binary mask"}
            if key=="image.region.centroid":
                pts=[_point(x)[0] for x in items]
                if not pts or any(len(x)!=2 for x in pts): raise ValueError("2D coordinates required")
                return {"centroid":[statistics.mean(x[0] for x in pts),statistics.mean(x[1] for x in pts)],"point_count":len(pts),"source":"consumer-supplied coordinates"}
            if key=="image.contour.measure":
                pts=[_point(x)[0] for x in items]
                if len(pts)<2 or any(len(x)!=2 for x in pts): raise ValueError("contour requires 2D points")
                closed=bool(p.get("closed",True)); segs=list(zip(pts,pts[1:]+([pts[0]] if closed else [])))
                perimeter=sum(math.dist(a,b) for a,b in segs); area=sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))/2 if closed else None
                return {"perimeter":perimeter,"signed_area":area,"closed":closed,"unit":p.get("unit")}
            if key=="image.shape.descriptor":
                pts=[_point(x)[0] for x in items]
                if not pts or any(len(x)!=2 for x in pts): raise ValueError("2D point set required")
                xs=[x[0] for x in pts]; ys=[x[1] for x in pts]; return {"centroid":[statistics.mean(xs),statistics.mean(ys)],"extent":[max(xs)-min(xs),max(ys)-min(ys)],"point_count":len(pts),"aspect_ratio":(max(xs)-min(xs))/(max(ys)-min(ys)) if max(ys)>min(ys) else None,"semantic_shape":"not classified"}
            if key=="image.spatial.relate":
                a=p.get("left"); b=p.get("right")
                if not isinstance(a,list) or not isinstance(b,list) or len(a)!=4 or len(b)!=4: raise ValueError("left/right bounds [xmin,ymin,xmax,ymax] required")
                inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
                return {"intersects":inter>0,"intersection_area":inter,"left_contains_right":a[0]<=b[0] and a[1]<=b[1] and a[2]>=b[2] and a[3]>=b[3],"coordinate_reference":p.get("reference_system")}
            if key=="diagram.components.validate":
                ids=[x.get("id") for x in items if isinstance(x,dict)]; return {"valid":len(ids)==len(items) and len(ids)==len(set(ids)),"component_count":len(items),"duplicate_ids":sorted({i for i in ids if ids.count(i)>1}),"extraction":"components supplied by consumer"}
            if key=="diagram.connections.build" or key=="diagram.components.connected":
                graph={str(x.get("id")):set() for x in _items(p,"components") if isinstance(x,dict) and x.get("id") is not None}
                for e in items:
                    a=str(e.get("source")); b=str(e.get("target"))
                    if a not in graph or b not in graph: raise ValueError("diagram edge endpoint missing")
                    graph[a].add(b)
                    if not p.get("directed",False): graph[b].add(a)
                if key=="diagram.connections.build": return {"adjacency":{k:sorted(v) for k,v in graph.items()},"directed":bool(p.get("directed",False))}
                comps=[]; unseen=set(graph)
                while unseen:
                    stack=[unseen.pop()]; c=[]
                    while stack:
                        n=stack.pop(); c.append(n)
                        for z in graph[n]&unseen: unseen.remove(z); stack.append(z)
                    comps.append(sorted(c))
                return {"components":comps,"directed":bool(p.get("directed",False)),"basis":"supplied links"}
            if key=="table.structure.profile":
                headers=p.get("headers",[]); rows=items
                if not isinstance(headers,list): raise ValueError("headers list required")
                profile=[]
                for i,h in enumerate(headers):
                    vals=[r[i] if isinstance(r,list) and i<len(r) else (r.get(h) if isinstance(r,dict) else None) for r in rows]
                    present=[v for v in vals if v not in (None,"")]; profile.append({"name":h,"count":len(vals),"missing":len(vals)-len(present),"observed_types":sorted({type(v).__name__ for v in present})})
                return {"rows":len(rows),"columns":profile}
            if key=="table.column.statistics":
                col=p.get("column"); vals=[r.get(col) if isinstance(r,dict) else (r[col] if isinstance(r,list) and isinstance(col,int) and col<len(r) else None) for r in items]; nums=[_num(v) for v in vals if v is not None]
                return _stats(nums,missing=len(vals)-len(nums),unit=p.get("unit"))
            if key=="table.rows.filter":
                field=p.get("field"); op=p.get("operator","eq"); target=p.get("value")
                tests={"eq":lambda a:a==target,"ne":lambda a:a!=target,"gt":lambda a:a is not None and a>target,"ge":lambda a:a is not None and a>=target,"lt":lambda a:a is not None and a<target,"le":lambda a:a is not None and a<=target,"contains":lambda a:target in a if isinstance(a,(str,list,tuple,set)) else False}
                if op not in tests: raise ValueError("unsupported explicit filter operator")
                out=[r for r in items if isinstance(r,dict) and tests.get(op)(r.get(field))]; return {"rows":out,"matched":len(out),"operator":op}
            if key=="chart.axes.validate":
                axes=_items(p,"axes",20); ids=[a.get("id") for a in axes]; return {"valid":len(ids)==len(set(ids)) and all(a.get("unit") is not None and a.get("scale") in {"linear","log","categorical","time"} for a in axes),"axes":axes,"unit_conversion":"not performed"}
            if key=="chart.series.statistics": return {"series":[{"id":s.get("id"),**_stats([_num(x) for x in s.get("y",[]) if x is not None],missing=sum(x is None for x in s.get("y",[])),unit=s.get("unit"))} for s in items]}
            if key=="chart.series.align":
                keys=sorted(set().union(*(set(s.get("x",[])) for s in items))); return {"x":keys,"series":[{"id":s.get("id"),"y_by_x":dict(zip(s.get("x",[]),s.get("y",[]))),"aligned_y":[dict(zip(s.get("x",[]),s.get("y",[]))).get(x) for x in keys]} for s in items]}
            if key=="sequence.order":
                field=p.get("time_field","time"); known=[x for x in items if x.get(field) is not None]; unknown=[x for x in items if x.get(field) is None]; return {"ordered":sorted(known,key=lambda x:x[field]),"unknown_time":unknown,"time_field":field}
            if key=="sequence.correspond":
                frames=_items(p,"frames",1000); by=[{x.get("id"):x for x in f if isinstance(x,dict) and x.get("id") is not None} for f in frames]; ids=sorted(set.intersection(*(set(x) for x in by))) if by else []; return {"tracks":[{"id":i,"observations":[x[i] for x in by]} for i in ids],"unmatched_counts":[len(set(x)-set(ids)) for x in by],"matching":"stable identifier only; no visual tracking"}
            if key=="trajectory.measure":
                pts=sorted(items,key=lambda x:x.get("time",0)); coords=[_point(x)[0] for x in pts]
                if coords and any(len(x)!=len(coords[0]) for x in coords): raise ValueError("coordinate dimensions differ")
                refs={(x.get("reference_system",x.get("crs")),x.get("unit")) for x in pts}
                if len(refs)>1: raise ValueError("trajectory observations must share coordinate reference and unit")
                lengths=[math.dist(a,b) for a,b in zip(coords,coords[1:])]; duration=(pts[-1]["time"]-pts[0]["time"]) if len(pts)>1 else 0
                return {"path_length":sum(lengths),"segment_lengths":lengths,"duration":duration,"mean_speed":sum(lengths)/duration if duration>0 else None,"distance_unit":pts[0].get("unit") if pts else None,"time_unit":p.get("time_unit"),"speed_unit":f"{pts[0].get('unit')}/{p.get('time_unit')}" if pts and p.get("time_unit") else None,"reference_system":pts[0].get("reference_system",pts[0].get("crs")) if pts else None,"endpoint_uncertainties":[x.get("uncertainty") for x in pts],"uncertainty_propagated":False,"causality":"not inferred"}
            if key=="trajectory.resample":
                pts=sorted(items,key=lambda x:x["time"]); times=sorted(_num(x) for x in p.get("times",[])); out=[]
                for t in times:
                    if not pts or t<pts[0]["time"] or t>pts[-1]["time"]: out.append({"time":t,"status":"OUT_OF_RANGE"}); continue
                    for a,b in zip(pts,pts[1:]):
                        if a["time"]<=t<=b["time"]:
                            ratio=(t-a["time"])/(b["time"]-a["time"]) if b["time"]!=a["time"] else 0; ca=_point(a)[0]; cb=_point(b)[0]; out.append({"time":t,"coordinates":[x+(y-x)*ratio for x,y in zip(ca,cb)],"interpolation":"linear","endpoint_uncertainties":[a.get("uncertainty"),b.get("uncertainty")],"uncertainty_propagated":False}); break
                return {"samples":out,"extrapolation":False}
            if key=="motion.state_changes":
                pts=sorted(items,key=lambda x:x.get("time",0)); return {"changes":[{"from":a.get("id"),"to":b.get("id"),"delta":[y-x for x,y in zip(_point(a)[0],_point(b)[0])],"time_delta":b.get("time")-a.get("time") if a.get("time") is not None and b.get("time") is not None else None,"observation_status":"derived from supplied observations"} for a,b in zip(pts,pts[1:])]}
            if key=="rhythm.periods":
                ts=sorted(_num(x) for x in items); return {"durations":[b-a for a,b in zip(ts,ts[1:])],"mean_interval":statistics.mean([b-a for a,b in zip(ts,ts[1:])]) if len(ts)>1 else None,"unit":p.get("unit"),"rhythm_classification":"not inferred"}
            if key=="modality.link": return {"link":{"source_id":p.get("source_id"),"target_id":p.get("target_id"),"source_modality":p.get("source_modality"),"target_modality":p.get("target_modality"),"relation":p.get("relation","associated_with"),"epistemic_status":"consumer_asserted","provenance":p.get("provenance"),"uncertainty":p.get("uncertainty")},"semantic_equivalence":False}
            if key=="identity.uncertainty": return {"candidates":items,"selected":None,"status":"UNRESOLVED","basis":"consumer-supplied candidates","uncertainty_preserved":True}
            if key=="representation.field.provenance":
                rec=p.get("record",{}); origins=p.get("field_origins",{}); return {"fields":[{"field":k,"origin":origins.get(k,"consumer_supplied"),"value":v} for k,v in rec.items()],"extracted_fields":[k for k in rec if origins.get(k)=="runtime_extracted"],"consumer_supplied_fields":[k for k in rec if origins.get(k,"consumer_supplied")=="consumer_supplied"]}
        raise ValueError(f"unsupported F04 operation {key}")
    if key.startswith("transform."):
        rows=_items(p,"records")
        if key=="transform.select_fields":
            fields=p.get("fields",[]); out=[{k:v for k,v in r.items() if k in fields} for r in rows]; return {"records":out,"retained_fields":fields,"omitted_fields":sorted(set().union(*(r.keys() for r in rows))-set(fields)) if rows else []}
        if key=="transform.aggregate" or key in {"transform.aggregate.spatial","transform.aggregate.temporal"}:
            by=p.get("group_by",[]); field=p.get("value_field"); groups={}
            for r in rows:
                group=tuple(r.get(k) for k in by)
                if key.endswith("spatial"): group=group+tuple(math.floor(_num(c)/_num(p["cell_size"])) for c in r["coordinates"])
                if key.endswith("temporal"): group=group+(math.floor(_num(r[p.get("time_field","time")])/_num(p["bin_width"])),)
                groups.setdefault(group,[]).append(r.get(field))
            return {"groups":[{"key":list(k),"count":len(v),"sum":sum(_num(x) for x in v if x is not None),"mean":statistics.mean([_num(x) for x in v if x is not None]) if any(x is not None for x in v) else None} for k,v in groups.items()],"aggregation":"declared grouping only"}
        if key=="transform.decompose" or key=="transform.decompose.graph":
            if key.endswith("graph"):
                items=_items(p,"items")
                nodes=sorted(set(x for e in items for x in (e.get("source"),e.get("target")))); adj={n:[] for n in nodes}
                for e in items: adj[e["source"]].append(e["target"])
                return {"nodes":nodes,"adjacency":adj,"degree":{"in_out_record_count":len(items)}}
            return {"components":[{"record_id":r.get("id"),"field":k,"value":v,"value_type":type(v).__name__} for r in rows for k,v in r.items()]}
        if key in {"transform.coordinate_affine","transform.change_reference","transform.orientation.change","transform.scale","transform.rotate_2d"}:
            pts=[_point(r.get("coordinates",r))[0] for r in rows]; out=[]
            for pt in pts:
                if key=="transform.scale":
                    origin=[_num(x) for x in p.get("origin",[0]*len(pt))]; factor=_num(p.get("factor")); q=[o+(x-o)*factor for x,o in zip(pt,origin)]
                elif key=="transform.rotate_2d":
                    if len(pt)!=2: raise ValueError("2D coordinates required")
                    ang=_num(p.get("angle")); ang=math.radians(ang) if p.get("angle_unit","radian")=="degree" else ang; c=math.cos(ang); s=math.sin(ang); ox,oy=p.get("origin",[0,0]); x,y=pt[0]-ox,pt[1]-oy; q=[ox+c*x-s*y,oy+s*x+c*y]
                elif key=="transform.orientation.change":
                    ang=_num(p.get("angle_radians")); ox,oy=p.get("origin",[0,0]); x,y=pt[0]-ox,pt[1]-oy; q=[ox+math.cos(ang)*x-math.sin(ang)*y,oy+math.sin(ang)*x+math.cos(ang)*y]
                elif key=="transform.change_reference":
                    offset=[_num(x) for x in p.get("offset",[0]*len(pt))]
                    if len(offset)!=len(pt): raise ValueError("offset dimension mismatch")
                    q=[x+d for x,d in zip(pt,offset)]
                else:
                    m=p.get("matrix"); b=p.get("offset",[0]*len(pt))
                    if not isinstance(m,list) or len(m)!=len(pt) or any(len(r)!=len(pt) for r in m) or len(b)!=len(pt): raise ValueError("square affine matrix and offset must match coordinate dimension")
                    q=[sum(_num(a)*x for a,x in zip(row,pt))+_num(bi) for row,bi in zip(m,b)]
                out.append(q)
            target_ref=p.get("target_reference",p.get("reference_system")); source_ref=p.get("source_reference",p.get("reference_system"))
            transformed=[{"id":r.get("id"),"coordinates":q,"reference_system":target_ref,"unit":r.get("unit"),"uncertainty":r.get("uncertainty"),"source_record_id":r.get("id"),"transform":key} for r,q in zip(rows,out)]
            return {"coordinates":out,"records":transformed,"reference_system":target_ref,"transform":key,"source_reference":source_ref,"inverse_established":key=="transform.scale" and p.get("factor")!=0,"source_snapshot_returned":False,"uncertainty_preserved":True}
        if key=="transform.granularity.bucket":
            xfield=p.get("field"); edges=sorted(_num(x) for x in p.get("edges",[])); buckets=[]
            for r in rows:
                x=_num(r[xfield]); i=next((i for i,(a,b) in enumerate(zip(edges,edges[1:])) if a<=x<b),None); buckets.append({"id":r.get("id"),"value":x,"bucket":i,"outside":i is None})
            return {"records":buckets,"edges":edges,"upper_edge_inclusive":False}
        if key=="transform.compare": return _compare_records(p.get("before",[]),p.get("after",[]))
        if key=="transform.invariants":
            a=p.get("before",[]); b=p.get("after",[]); common={x.get("id"):x for x in a if x.get("id") is not None}; other={x.get("id"):x for x in b if x.get("id") is not None}; fields=p.get("fields",[]); return {"invariants":[{"id":i,"field":f,"preserved":common[i].get(f)==other[i].get(f),"before":common[i].get(f),"after":other[i].get(f)} for i in sorted(common.keys()&other.keys()) for f in fields],"unmatched_before":sorted(common.keys()-other.keys()),"unmatched_after":sorted(other.keys()-common.keys())}
        if key=="transform.loss.assess":
            before=p.get("before",[]); after=p.get("after",[]); return _compare_records(before,after)
        if key=="transform.reconstruct.fields":
            available=set().union(*(r.keys() for r in rows)) if rows else set(); wanted=p.get("requested_fields",[]); return {"records":rows,"available_fields":sorted(available),"unavailable_fields":sorted(set(wanted)-available),"reconstruction":"from transformed representation only","original_snapshot_fallback":False}
        if key=="transform.reconstruct.graph":
            adj=p.get("adjacency",{}); directed=bool(p.get("directed",True)); edges=[]
            for source,targets in adj.items():
                for target in targets:
                    if directed or str(source)<=str(target): edges.append({"source":source,"target":target})
            return {"edges":edges,"directed":directed,"reconstructed_from_adjacency":True}
        if key=="transform.compose":
            current=rows; trace=[]
            for step in _items(p,"steps",30):
                op=step.get("operation"); params=step.get("parameters",{})
                if op not in {"transform.select_fields_v034","transform.scale_v034","transform.rotate_2d_v034","transform.coordinate_affine_v034","transform.granularity.bucket_v034"}: raise ValueError(f"unsupported transform composition step: {op}")
                sub={**params,"records":current}; current=_run(op.rsplit("_v034",1)[0],ctx,sub,registry); current=current.get("records",current.get("coordinates",[])); trace.append({"operation":op,"output_count":len(current) if isinstance(current,list) else None})
            return {"records":current,"execution_trace":trace,"executed":True}
        if key=="transform.project.pca":
            import numpy as np
            fields=p.get("fields",[]); matrix=[[ _num(r[f]) for f in fields] for r in rows]
            if len(matrix)<2 or not fields: raise ValueError("at least two complete records and one field required")
            arr=np.asarray(matrix,dtype=float); mean=arr.mean(axis=0); centered=arr-mean; _,_,vt=np.linalg.svd(centered,full_matrices=False); n=min(int(p.get("components",2)),vt.shape[0]); projected=centered@vt[:n].T
            return {"record_ids":[r.get("id") for r in rows],"coordinates":projected.tolist(),"source_fields":fields,"components":n,"method":"centered SVD; no semantic meaning assigned"}
        raise ValueError(f"unsupported F08 operation {key}")
    if key.startswith("scale."):
        tree=_items(p,"nodes",5000)
        if not tree and p.get("ids"):
            for rid in p.get("ids",[]):
                value=ctx.store.get_node(str(rid)); kind=ctx.store.node_kind(str(rid))
                if value is not None: tree.append({"id":str(rid),"kind":kind,"payload":value.get("payload"),"parents":value.get("parent_ids",[]),"referenced_ids":value.get("referenced_ids",[])})
        native_levels=[x for x in tree if x.get("kind")=="FractalStructure" and isinstance(x.get("payload"),dict) and isinstance(x["payload"].get("levels"),list)]
        by={str(x.get("id")):x for x in tree if isinstance(x,dict) and x.get("id") is not None}; parents={i:set(x.get("parents",[])) for i,x in by.items()}; children={i:set() for i in by}
        for i,ps in parents.items():
            for parent in ps:
                if parent in children: children[parent].add(i)
        start=[str(x) for x in p.get("ids",[])]; depth=int(p.get("depth",1)); depth=max(0,min(depth,50))
        if key=="scale.parents": return {"memberships":[{"id":i,"parents":sorted(parents.get(i,set()))} for i in start]}
        if key=="scale.children":
            found=set(start); frontier=set(start)
            for _ in range(depth): frontier=set().union(*(children.get(i,set()) for i in frontier)) if frontier else set(); found|=frontier
            return {"ids":sorted(found-set(start) if p.get("descendants_only") else found),"depth":depth}
        if key=="scale.memberships": return {"memberships":[{"id":i,"parents":sorted(parents.get(i,set()))} for i in by],"multiple_membership_ids":sorted(i for i,ps in parents.items() if len(ps)>1),"identity_collapsed":False}
        if key in {"scale.expand.local","scale.reduce.local","scale.zoom.concept","scale.zoom.scientific","scale.zoom.temporal","scale.zoom.spatial"}:
            if native_levels and not any(parents.values()):
                return {"status":"NATIVE_MULTISCALE_PAYLOAD_EXPOSED","structures":[{"id":x["id"],"levels":x["payload"]["levels"],"references_preserved":x["payload"].get("transformations_preserve_source"),"invariants_claimed":x["payload"].get("fractal_invariance_established"),"hierarchy_links_invented":False} for x in native_levels],"navigation_blocked_reason":"persisted FractalStructure payload has levels but no explicit parent-child edge map"}
            direction="children" if key in {"scale.expand.local","scale.zoom.concept","scale.zoom.scientific","scale.zoom.temporal","scale.zoom.spatial"} else "parents"; found=set(start); frontier=set(start)
            for _ in range(depth or 1): frontier=set().union(*((children if direction=="children" else parents).get(i,set()) for i in frontier)) if frontier else set(); found|=frontier
            return {"ids":sorted(found),"direction":direction,"scale_kind":key.split(".")[-1],"depth":depth,"method":"declared hierarchy links"}
        if key=="scale.compare":
            a=set(map(str,p.get("left_ids",[]))); b=set(map(str,p.get("right_ids",[]))); return {"left_count":len(a),"right_count":len(b),"shared":sorted(a&b),"left_only":sorted(a-b),"right_only":sorted(b-a),"properties":_compare_records(p.get("left_records",[]),p.get("right_records",[]))}
        if key=="scale.recurrence":
            groups={}
            for i,n in by.items():
                structure=n.get("payload",n.get("structure"))
                if structure is None: continue
                groups.setdefault(_hash({"kind":n.get("kind"),"structure":structure}),[]).append(i)
            return {"recurrent_structures":[v for v in groups.values() if len(v)>1],"unassessed_ids":sorted(set(by)-{i for v in groups.values() for i in v}),"identity_asserted":False,"criterion":"exact canonical content hash; records without structure were excluded"}
        if key=="scale.assemble":
            missing=[i for i in start if i not in by]; selected=[by[i] for i in start if i in by]; return {"assembly":{"id":p.get("parent_id"),"children":selected},"missing_child_ids":missing,"reconstruction_from_children":True}
        if key=="scale.invariants": return {"invariants":_run("transform.invariants",ctx,{"before":p.get("before",[]),"after":p.get("after",[]),"fields":p.get("fields",[])},registry)["invariants"]}
        if key=="scale.dependencies":
            left=set(map(str,p.get("left_ids",[]))); right=set(map(str,p.get("right_ids",[]))); return {"cross_branch_edges":[e for i in left for e in _edge_rows(ctx,i) if str(e.get("target")) in right or str(e.get("object_id")) in right]}
        if key=="scale.navigate":
            graph={i:set(children[i])|set(parents[i]) for i in by}; q=[(x,[x]) for x in start[:1]]; seen=set(start[:1]); target=str(p.get("target_id")); path=None
            while q:
                n,pa=q.pop(0)
                if n==target: path=pa; break
                for z in graph.get(n,set())-seen: seen.add(z); q.append((z,pa+[z]))
            return {"path":path,"found":path is not None,"search":"bounded hierarchy BFS"}
    if key.startswith("cloud."):
        pts=_items(p,"points"); axes=p.get("axes",[]); axis_by={a.get("id"):a for a in axes if isinstance(a,dict)}
        if key=="cloud.axes.declare":
            ids=[a.get("id") for a in axes]; valid=all(i and a.get("kind") in {"numeric","categorical","time","spatial"} for i,a in axis_by.items()) and len(ids)==len(set(ids)); return {"valid":valid,"axes":axes,"historical_dimensions15_separate":True,"tree34_separate":True}
        if key=="cloud.dimension.qualify":
            return {"qualified":[{"id":x.get("id"),"values":{a.get("id"):_field_value(x,a.get("field",a.get("id"))) for a in axes},"missing_axes":[a.get("id") for a in axes if _field_value(x,a.get("field",a.get("id"))) is None]} for x in pts],"axis_definitions":axes}
        if key=="cloud.coordinates.compatible":
            signatures=[tuple((a.get("kind"),a.get("unit"),a.get("reference_system")) for a in x.get("axes",axes)) for x in pts]; return {"compatible":len(set(signatures))<=1,"signatures":[list(s) for s in signatures],"automatic_conversion":False}
        if key in {"cloud.project","cloud.normalize"}:
            selected=p.get("axis_ids",[]); out=[]
            for x in pts:
                row={"id":x.get("id")}
                for aid in selected:
                    a=axis_by.get(aid)
                    if not a: raise ValueError(f"axis is undeclared: {aid}")
                    val=_field_value(x,a.get("field",aid))
                    if key=="cloud.normalize" and val is not None:
                        bounds=p.get("bounds",{}).get(aid)
                        if not bounds or len(bounds)!=2 or bounds[1]<=bounds[0]: raise ValueError("normalization requires explicit nonzero bounds")
                        val=(_num(val)-bounds[0])/(bounds[1]-bounds[0])
                    row[aid]=val
                out.append(row)
            return {"points":out,"axes":selected,"normalization":p.get("method") if key=="cloud.normalize" else None,"unit_preserved":key!="cloud.normalize"}
        if key=="cloud.neighbors" or key=="cloud.axis.distance":
            metric=p.get("metric"); selected=p.get("axis_ids",[])
            if metric not in {"euclidean","manhattan"}: raise ValueError("explicit euclidean or manhattan metric required")
            if not selected or any(a not in axis_by or axis_by[a].get("kind")!="numeric" for a in selected): raise ValueError("declared numeric axes required")
            for a in selected:
                if axis_by[a].get("unit") is None: raise ValueError("axis unit required")
            dims, common_unit, convert=_axis_unit_transform(axis_by,selected)
            if len(set(dims))>1: raise ValueError("distance across incompatible physical dimensions is undefined")
            def d(a,b):
                dif=[abs(convert(a.get(k),k)-convert(b.get(k),k)) for k in selected]
                return sum(dif) if metric=="manhattan" else math.sqrt(sum(x*x for x in dif))
            if key=="cloud.axis.distance": return {"distance":d(p.get("left",{}),p.get("right",{})),"metric":metric,"axes":selected,"unit":common_unit}
            target=p.get("point",{}); return {"neighbors":sorted([{"id":x.get("id"),"distance":d(target,x)} for x in pts if x.get("id")!=target.get("id")],key=lambda z:z["distance"])[:int(p.get("limit",20))],"metric":metric,"axes":selected,"unit":common_unit}
        if key=="cloud.differences":
            return {"differences":[{"id":a.get("id"),"fields":{k:{"left":a.get(k),"right":b.get(k)} for k in set(a)|set(b) if a.get(k)!=b.get(k)}} for a,b in zip(p.get("left",[]),p.get("right",[]))]}
        if key=="cloud.profiles.compare":
            fields=p.get("axis_ids",[]); return {"profile_differences":[{"axis":f,"left_mean":_mean([x.get(f) for x in p.get("left",[]) ]),"right_mean":_mean([x.get(f) for x in p.get("right",[])])} for f in fields],"missingness_reported":True}
        if key=="cloud.density.grid":
            axes=p.get("axis_ids",[]); widths=p.get("cell_widths",[])
            if not axes or len(axes)!=len(widths): raise ValueError("axis_ids and cell_widths required")
            cells={}
            for x in pts:
                cell=tuple(math.floor(_num(x[a])/_num(w)) for a,w in zip(axes,widths)); cells[cell]=cells.get(cell,0)+1
            return {"cells":[{"index":list(k),"count":v} for k,v in sorted(cells.items())],"grid_widths":widths}
        if key=="cloud.cluster.radius":
            metric=p.get("metric"); axes=p.get("axis_ids",[]); radius=_num(p.get("radius"))
            if metric not in {"euclidean","manhattan"} or not axes: raise ValueError("explicit supported metric and axes required")
            dims, common_unit, convert=_axis_unit_transform(axis_by,axes)
            if len(set(dims))>1: raise ValueError("radius clustering across incompatible physical dimensions is undefined")
            clusters=[]; unseen=set(range(len(pts)))
            while unseen:
                seed=unseen.pop(); c={seed}; stack=[seed]
                while stack:
                    i=stack.pop()
                    for j in list(unseen):
                        dif=[abs(convert(pts[i][a],a)-convert(pts[j][a],a)) for a in axes]; dist=sum(dif) if metric=="manhattan" else math.sqrt(sum(x*x for x in dif))
                        if dist<=radius: unseen.remove(j); c.add(j); stack.append(j)
                clusters.append([pts[i].get("id",i) for i in sorted(c)])
            return {"clusters":clusters,"metric":metric,"radius":radius,"axes":axes,"unit":common_unit}
        if key=="cloud.outliers.iqr":
            field=p.get("axis_id"); vals=[_num(x[field]) for x in pts if x.get(field) is not None]; vals.sort()
            if len(vals)<4: return {"outliers":[],"status":"INSUFFICIENT_DATA","count":len(vals)}
            q1=_quantile(vals,.25); q3=_quantile(vals,.75); lo=q1-1.5*(q3-q1); hi=q3+1.5*(q3-q1); return {"outliers":[x for x in pts if x.get(field) is not None and (_num(x[field])<lo or _num(x[field])>hi)],"q1":q1,"q3":q3,"bounds":[lo,hi],"unit":axis_by.get(field,{}).get("unit")}
        if key=="cloud.compare":
            ax1={a.get("id"):a for a in p.get("left_axes",[])}; ax2={a.get("id"):a for a in p.get("right_axes",[])}; common=set(ax1)&set(ax2); compatible=[a for a in common if (ax1[a].get("kind"),ax1[a].get("unit"),ax1[a].get("reference_system"))==(ax2[a].get("kind"),ax2[a].get("unit"),ax2[a].get("reference_system"))]; return {"shared_axes":sorted(common),"compatible_axes":sorted(compatible),"incompatible_axes":sorted(common-set(compatible)),"left_count":len(p.get("left",[])),"right_count":len(p.get("right",[]))}
        if key=="cloud.coordinates.transform":
            maps=p.get("axis_transforms",{}); out=[]
            for x in pts:
                row=dict(x)
                for aid,tr in maps.items():
                    if tr.get("source_unit")!=axis_by.get(aid,{}).get("unit"): raise ValueError("explicit source unit must match declared axis")
                    row[aid]=_num(x[aid])*_num(tr.get("factor"))+_num(tr.get("offset",0)); row.setdefault("transformation_provenance",[]).append({"axis":aid,**tr})
                out.append(row)
            return {"points":out,"transformation":"explicit axis affine map","semantic_inference":False}
        if key=="cloud.memberships": return {"memberships":[{"record_id":x.get("id"),"memberships":x.get("memberships",[])} for x in pts],"multiple_membership_preserved":True,"spatial_coordinates":False}
        if key=="cloud.projections.relate":
            a={x.get("id"):x for x in p.get("left",[])}; b={x.get("id"):x for x in p.get("right",[])}; return {"shared_source_ids":sorted(a.keys()&b.keys()),"left_only":sorted(a.keys()-b.keys()),"right_only":sorted(b.keys()-a.keys()),"relation":"projection lineage only"}
        if key=="cloud.tree34.link":
            ids=p.get("tree_ids",[]); known=set(p.get("known_tree_ids",[]))
            if not known: known={r[0] for r in ctx.store.db.execute("SELECT id FROM nodes WHERE kind='taxonomy_tree'").fetchall()}
            return {"links":[x for x in ids if x in known],"unknown_tree_ids":[x for x in ids if x not in known],"weights_added":False,"categories":p.get("categories",[]),"registry":"shared persisted Tree34 taxonomy"}
        if key=="cloud.dimensions15.link":
            dims=p.get("dimensions",[]); valid=set(range(1,16)); return {"links":[x for x in dims if x.get("dimension_index") in valid],"invalid_dimension_indices":[x.get("dimension_index") for x in dims if x.get("dimension_index") not in valid],"register":"15 historical dimensions","tree34_conflated":False}
        raise ValueError(f"unsupported cloud operation {key}")
    if key.startswith("timeline."):
        if key=="timeline.interval.compare" or key=="timeline.interval.overlap":
            left=p.get("left",{}); right=p.get("right",{})
            lr=left.get("time_reference",left.get("frame_id",p.get("time_reference"))); rr=right.get("time_reference",right.get("frame_id",p.get("time_reference")))
            if lr is not None and rr is not None and lr!=rr: raise ValueError("time references differ; explicit conversion required")
            if left.get("scale") is not None and right.get("scale") is not None and left.get("scale")!=right.get("scale"): raise ValueError("time scales differ; explicit conversion required")
            a=_interval(left); b=_interval(right)
            if key.endswith("overlap"):
                if None in (*a,*b): return {"overlaps":None,"duration":None,"status":"INDETERMINATE_OPEN_BOUND"}
                d=max(0,min(a[1],b[1])-max(a[0],b[0])); return {"overlaps":d>0,"duration":d,"reference":p.get("time_reference"),"uncertainty":{"left":left.get("uncertainty"),"right":right.get("uncertainty")},"uncertainty_used_in_bounds":False}
            descending=str(left.get("scale","")).casefold() in {"ma","ka","ga","years_before_present"}
            rel=("before" if _time_scalar(left.get("end"))>_time_scalar(right.get("start")) else "after" if _time_scalar(right.get("end"))>_time_scalar(left.get("start")) else "overlap_or_indeterminate") if descending else ("before" if a[1] is not None and b[0] is not None and a[1]<b[0] else "after" if b[1] is not None and a[0] is not None and b[1]<a[0] else "overlap_or_indeterminate")
            return {"relation":rel,"left":p["left"],"right":p["right"],"causality":False,"uncertainty":{"left":left.get("uncertainty"),"right":right.get("uncertainty")},"uncertainty_used_in_bounds":False}
        if key in {"timeline.contemporaneous","timeline.successors","timeline.period.members","timeline.project","timeline.multiscale.compare","timeline.parallel","timeline.hierarchy"}:
            records=_items(p,"records")
            if key=="timeline.contemporaneous":
                query=_interval(p.get("interval",{})); found=[]; invalid=[]
                for r in records:
                    iv=r.get("interval",r.get("temporal",{}))
                    q=p.get("interval",{})
                    if iv.get("frame_id") and q.get("frame_id") and iv.get("frame_id")!=q.get("frame_id"):
                        invalid.append({"id":r.get("id"),"interval":iv,"error":"incompatible_time_reference"}); continue
                    if iv.get("scale") and q.get("scale") and iv.get("scale")!=q.get("scale"):
                        invalid.append({"id":r.get("id"),"interval":iv,"error":"incompatible_time_scale"}); continue
                    try: it=_interval(iv)
                    except ValueError as exc: invalid.append({"id":r.get("id"),"interval":r.get("interval",r.get("temporal")),"error":str(exc)}); continue
                    overlap=None if None in (*query,*it) else max(query[0],it[0])<=min(query[1],it[1]);
                    if overlap: found.append(r)
                indeterminate=0
                for r in records:
                    try:
                        if None in (*_interval(r.get("interval",r.get("temporal",{}))),*query): indeterminate+=1
                    except ValueError: pass
                return {"records":found,"invalid_intervals":invalid,"indeterminate_count":indeterminate,"causality_inferred":False}
            if key=="timeline.successors":
                groups={}; unknown=[]
                for x in records:
                    iv=x.get("interval",x.get("temporal",{})); start=iv.get("start") if isinstance(iv,dict) else x.get(p.get("time_field","date"))
                    if start is None: unknown.append(x); continue
                    scale=iv.get("scale") if isinstance(iv,dict) else None; frame=iv.get("frame_id") if isinstance(iv,dict) else None; groups.setdefault((frame,scale),[]).append((start,x))
                ordered=[]
                for (frame,scale),values in groups.items():
                    descending=str(scale or "").casefold() in {"ma","ka","ga","years_before_present"}
                    values.sort(key=lambda t:_time_scalar(t[0]),reverse=descending)
                    ordered.extend({"record":item,"time_reference":frame,"time_scale":scale,"declared_uncertainty":item.get("temporal",{}).get("uncertainty")} for _,item in values)
                return {"ordered_by_reference_and_scale":ordered,"ordered":[x["record"] for x in ordered],"unknown_time":unknown,"cross_scale_ordering":"not inferred","causality_inferred":False}
            if key=="timeline.period.members":
                event=_interval(p.get("event_interval",{})); result=[]
                for r in records:
                    period=r.get("interval",r.get("temporal",{})); event_input=p.get("event_interval",{})
                    if period.get("scale") and event_input.get("scale") and period.get("scale")!=event_input.get("scale"): result.append({"period":r,"relation":"incompatible_scale","conversion_required":True}); continue
                    if period.get("frame_id") and event_input.get("frame_id") and period.get("frame_id")!=event_input.get("frame_id"): result.append({"period":r,"relation":"incompatible_reference","conversion_required":True}); continue
                    try: per=_interval(period)
                    except ValueError as exc:
                        result.append({"period":r,"relation":"invalid_interval","error":str(exc),"source_interval_preserved":True}); continue
                    relation="indeterminate" if None in (*event,*per) else "contains" if per[0]<=event[0] and per[1]>=event[1] else "overlaps" if max(per[0],event[0])<=min(per[1],event[1]) else "disjoint"
                    if relation in {"contains","overlaps","indeterminate"}: result.append({"period":r,"relation":relation})
                return {"periods":result,"event_interval":event_input,"uncertainty_used_in_relation":False}
            if key=="timeline.project":
                width=_num(p.get("bucket_width")); grouped={}; invalid=[]
                for r in records:
                    iv=r.get("interval",r.get("temporal",{})); requested_ref=p.get("time_reference"); requested_scale=p.get("time_scale")
                    if requested_ref and iv.get("frame_id") and requested_ref!=iv.get("frame_id"):
                        invalid.append({"id":r.get("id"),"error":"incompatible_time_reference","reference":iv.get("frame_id")}); continue
                    if requested_scale and iv.get("scale") and requested_scale!=iv.get("scale"):
                        invalid.append({"id":r.get("id"),"error":"incompatible_time_scale","scale":iv.get("scale")}); continue
                    try: a,b=_interval(iv)
                    except ValueError as exc: invalid.append({"id":r.get("id"),"error":str(exc)}); continue
                    ix=math.floor(a/width) if a is not None else None; grouped.setdefault((iv.get("frame_id",requested_ref),iv.get("scale",requested_scale),ix),[]).append(r.get("id"))
                return {"buckets":[{"time_reference":frame,"time_scale":scale,"index":i,"record_ids":v,"unknown_start":i is None} for (frame,scale,i),v in sorted(grouped.items(),key=lambda z:(str(z[0][0]),str(z[0][1]),z[0][2] is None,z[0][2] or 0))],"invalid_intervals":invalid,"width":width,"reference":p.get("time_reference"),"source_intervals":[{"id":r.get("id"),"interval":r.get("interval",r.get("temporal")),"uncertainty":r.get("interval",r.get("temporal",{})).get("uncertainty")} for r in records]}
            if key=="timeline.multiscale.compare":
                return {"coarse_count":len(p.get("coarse",[])),"fine_count":len(p.get("fine",[])),"coarse_interval":p.get("coarse_interval"),"fine_interval":p.get("fine_interval"),"relation":_run("timeline.interval.compare",ctx,{"left":p.get("coarse_interval",{}),"right":p.get("fine_interval",{})},registry)["relation"]}
            if key=="timeline.parallel":
                return {"timelines":[{"id":x.get("id"),"reference":x.get("time_reference"),"intervals":x.get("intervals",[])} for x in records],"shared_reference":len({x.get("time_reference") for x in records})<=1,"automatic_calendar_conversion":False}
            if key=="timeline.hierarchy":
                by={x.get("id"):x for x in records}; issues=[]
                for x in records:
                    parent=by.get(x.get("parent_id"))
                    if parent:
                        try: a=_interval(parent.get("interval",parent.get("temporal",{}))); b=_interval(x.get("interval",x.get("temporal",{})))
                        except ValueError as exc: issues.append({"child":x.get("id"),"parent":parent.get("id"),"violation":"invalid_interval","error":str(exc)}); continue
                        if None not in (*a,*b) and not (a[0]<=b[0] and a[1]>=b[1]): issues.append({"child":x.get("id"),"parent":parent.get("id"),"violation":"not_contained"})
                return {"valid":not issues,"violations":issues}
        if key=="timeline.observation.roles":
            r=p.get("record",{}); return {"phenomenon_time":r.get("phenomenon_time"),"observation_time":r.get("observation_time"),"record_time":r.get("record_time"),"acquisition_time":r.get("acquisition_time"),"valid_time":r.get("valid_time"),"roles_distinct":True}
        if key=="timeline.causal.guard": return {"status":"REFUSED_INFERENCE","reason":"temporal succession alone does not establish causality","succession":p.get("succession"),"additional_evidence_required":["causal mechanism","confounder assessment","domain-appropriate evidence"]}
        if key=="timeline.trajectory.project":
            time_field=p.get("time_field","time"); role=p.get("time_role","observation_time"); scale=p.get("time_scale"); frame=p.get("time_reference"); result=[]
            for item in _items(p,"items"):
                t=item.get(time_field)
                temporal={"start":t,"end":t,"scale":scale,"frame_id":frame,"precision":item.get("time_precision"),"uncertainty":item.get("time_uncertainty"),"uncertainty_model":item.get("uncertainty_model","unspecified")}
                result.append({"id":item.get("id"),"temporal":temporal,"time_role":role,"nominal_time_only":item.get("time_uncertainty") is not None,"uncertainty_used_to_expand_bounds":False,"coordinates":item.get("coordinates"),"spatial_reference":item.get("reference_system",item.get("crs")),"spatial_unit":item.get("unit"),"spatial_uncertainty":item.get("uncertainty"),"source_record_id":item.get("id"),"causality_inferred":False})
            return {"records":result,"time_role":role,"source_records":len(result),"time_uncertainty_preserved":True}
        if key in {"timeline.state.reconstruct","timeline.entity.evolution","timeline.concept.evolution","timeline.knowledge.evolution","timeline.navigate"}:
            ids=p.get("record_ids",[]); records=[]
            for rid in ids:
                value=ctx.store.get_node(rid); kind=ctx.store.node_kind(rid)
                if value is not None: records.append({"id":rid,"kind":kind,"record":value})
            if not records and key=="timeline.navigate": records=_items(p,"records")
            if key=="timeline.navigate":
                records=sorted(records,key=lambda x:(x.get("record",x).get("interval",x.get("record",x).get("temporal",{})).get("start") is None,x.get("record",x).get("interval",x.get("record",x).get("temporal",{})).get("start"))); return {"records":records,"temporal_relations":[{"left":a.get("id"),"right":b.get("id"),"succession_only":True,"causality":False} for a,b in zip(records,records[1:])]}
            if key=="timeline.state.reconstruct":
                target=p.get("time"); applicable=[]
                for x in records:
                    rec=x["record"]; valid=rec.get("valid_time",rec.get("interval",rec.get("temporal",{}))); a,b=_interval(valid) if isinstance(valid,dict) else (None,None); t=_interval({"start":target,"end":target})[0] if target is not None else None
                    if t is not None and a is not None and b is not None and a<=t<=b: applicable.append(x)
                return {"time":target,"assertions":applicable,"status":"RECONSTRUCTED_FROM_AVAILABLE_SOURCED_RECORDS" if applicable else "INSUFFICIENT_RECORDS","snapshot_fallback":False}
            return {"evolution":sorted(records,key=lambda x:str(x["record"].get("valid_time",x["record"].get("date","")))),"comparison":"record-level, source content retained","causality_inferred":False}
    if key.startswith("space."):
        points=_items(p,"points")
        if key=="space.coordinate.validate":
            valid=[]; errors=[]
            for i,x in enumerate(points):
                try:
                    c,crs,u=_point(x); 
                    if not crs or not u: raise ValueError("named CRS and unit required")
                    valid.append({"index":i,"dimensions":len(c),"reference_system":crs,"unit":u})
                except ValueError as e: errors.append({"index":i,"error":str(e)})
            return {"valid":not errors,"points":valid,"errors":errors}
        if key=="space.extent":
            coords=[_point(x) for x in points]; refs={(x[1],x[2]) for x in coords};
            if len(refs)>1: raise ValueError("coordinate reference or units differ")
            vals=[x[0] for x in coords]; return {"extent":[[min(c[i] for c in vals),max(c[i] for c in vals)] for i in range(len(vals[0]))] if vals else [],"reference":next(iter(refs),None),"point_count":len(vals)}
        if key in {"space.distance","space.orientation"}:
            a,crs,u=_point(p.get("left")); b,crs2,u2=_point(p.get("right"));
            if crs is None or crs!=crs2 or u!=u2 or len(a)!=len(b): raise ValueError("matching named CRS and units required")
            if key=="space.distance":
                if crs in {"EPSG:4326","WGS84"} and u in {"degree","degrees"} and len(a)==2:
                    if any(abs(x)>90 for x in (a[1],b[1])): raise ValueError("latitude outside [-90,90]")
                    lon1,lat1=map(math.radians,a); lon2,lat2=map(math.radians,b); hav=math.sin((lat2-lat1)/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
                    dist=6371008.8*2*math.asin(math.sqrt(min(1,max(0,hav))))
                    return {"distance":dist,"unit":"m","reference_system":crs,"metric":"haversine_spherical_mean_earth_radius","approximation":"not ellipsoidal geodesic","uncertainty":{"left":p.get("left",{}).get("uncertainty"),"right":p.get("right",{}).get("uncertainty")}}
                return {"distance":math.dist(a,b),"unit":u,"reference_system":crs,"metric":"euclidean","uncertainty":{"left":p.get("left",{}).get("uncertainty"),"right":p.get("right",{}).get("uncertainty")}}
            if len(a)!=2: raise ValueError("orientation requires two dimensions")
            return {"radians":math.atan2(b[1]-a[1],b[0]-a[0]),"degrees":math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),"reference_system":crs}
        if key=="space.contains":
            c,crs,u=_point(p.get("point")); b=p.get("bounds"); ref=p.get("reference_system")
            if len(c)!=2 or len(b)!=4: raise ValueError("2D point and four bound values required")
            if crs is not None and ref is not None and crs!=ref: raise ValueError("point and bounds coordinate references differ")
            return {"contains":b[0]<=c[0]<=b[2] and b[1]<=c[1]<=b[3],"reference_system":ref,"boundary_inclusive":True}
        if key=="space.intersection":
            a=p.get("left"); b=p.get("right")
            if p.get("left_reference")!=p.get("right_reference"): raise ValueError("extent references differ")
            inter=[max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])]; return {"intersects":inter[0]<inter[2] and inter[1]<inter[3],"extent":inter if inter[0]<inter[2] and inter[1]<inter[3] else None,"reference_system":p.get("left_reference")}
        if key=="space.neighbors":
            center,crs,u=_point(p.get("center")); radius=_num(p.get("radius")); out=[]
            for x in points:
                c,r,unit=_point(x)
                if r!=crs or unit!=u: raise ValueError("all points must use same named CRS and units")
                d=math.dist(center,c)
                if d<=radius: out.append({"id":x.get("id"),"distance":d})
            return {"neighbors":sorted(out,key=lambda x:x["distance"]),"radius":radius,"unit":u,"reference_system":crs}
        if key in {"space.aggregate","space.project.affine"}:
            if key=="space.aggregate":
                size=_num(p.get("cell_size")); cells={}; refs=set()
                for x in points:
                    c,crs,u=_point(x); refs.add((crs,u)); cell=tuple(math.floor(a/size) for a in c); cells.setdefault(cell,[]).append(x.get("id"))
                if len(refs)>1: raise ValueError("all aggregated coordinates must share a reference and unit")
                return {"cells":[{"index":list(k),"record_ids":v,"count":len(v)} for k,v in cells.items()],"cell_size":size,"reference":p.get("reference_system")}
            if any(_point(x)[1]!=p.get("source_reference") for x in points): raise ValueError("source coordinates do not match declared source reference")
            if p.get("projection")=="web_mercator":
                if p.get("source_reference") not in {"EPSG:4326","WGS84"}: raise ValueError("Web Mercator requires WGS84/EPSG:4326 longitude/latitude input")
                out=[]
                for x in points:
                    lon,lat=_point(x)[0]
                    if abs(lat)>85.05112878: raise ValueError("latitude exceeds Web Mercator area of use")
                    out.append({"id":x.get("id"),"coordinates":[6378137.0*math.radians(lon),6378137.0*math.log(math.tan(math.pi/4+math.radians(lat)/2))],"reference_system":"EPSG:3857","unit":"m","uncertainty":x.get("uncertainty"),"source_record_id":x.get("id")})
                return {"records":out,"coordinates":[x["coordinates"] for x in out],"source_reference":"EPSG:4326","target_reference":"EPSG:3857","projection":"spherical Web Mercator","uncertainty_preserved":True}
            out=_run("transform.coordinate_affine",ctx,{"records":points,"matrix":p.get("matrix"),"offset":p.get("offset"),"source_reference":p.get("source_reference"),"target_reference":p.get("target_reference")},registry); return out
        if key=="space.spacetime.relate":
            spatial=_run("space.distance",ctx,{"left":p.get("left",{}),"right":p.get("right",{})},registry); t=_run("timeline.interval.overlap",ctx,{"left":p.get("left_time",{}),"right":p.get("right_time",{}),"time_reference":p.get("time_reference")},registry); return {"spatial_distance":spatial["distance"],"spatial_unit":spatial["unit"],"temporal_overlap":t["overlaps"],"temporal_overlap_duration":t["duration"],"causality":False}
        if key=="space.territories.compare":
            territories=p.get("territories")
            if isinstance(territories,list) and len(territories)>=2:
                t=[x.get("period",x) for x in territories[:2]]
                a=p.get("left_bounds",t[0].get("spatial",{}).get("bounds",t[0].get("bounds"))); b=p.get("right_bounds",t[1].get("spatial",{}).get("bounds",t[1].get("bounds")))
                left_ref=p.get("left_reference",t[0].get("spatial",{}).get("reference_system")); right_ref=p.get("right_reference",t[1].get("spatial",{}).get("reference_system"))
            else: a=p.get("left_bounds"); b=p.get("right_bounds"); left_ref=p.get("left_reference"); right_ref=p.get("right_reference")
            if left_ref!=right_ref: raise ValueError("territory coordinate references differ")
            if not isinstance(a,list) or not isinstance(b,list) or len(a)!=4 or len(b)!=4: raise ValueError("two territory bounds are required")
            ix=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1])); aa=(a[2]-a[0])*(a[3]-a[1]); ab=(b[2]-b[0])*(b[3]-b[1]); return {"intersection_area":ix,"left_area":aa,"right_area":ab,"union_area":aa+ab-ix,"reference_system":left_ref}
    if key.startswith("method.") or key.startswith("science."):
        if key=="method.requirements.check":
            m=p.get("method",{}); available=p.get("available",{}); missing=[r for r in m.get("prerequisites",[]) if r not in available]; instruments=[i for i in m.get("instruments",[]) if i not in p.get("available_instruments",[])]; return {"applicable":not missing and not instruments,"missing_prerequisites":missing,"missing_instruments":instruments,"conditions":m.get("conditions",[])}
        if key=="method.compatibility.compare":
            a=p.get("left",{}); b=p.get("right",{}); inputs=bool(set(a.get("outputs",[]))&set(b.get("inputs",[]))); domains=(not a.get("domain") or not b.get("domain") or a.get("domain")==b.get("domain")); conditions=not bool(set(a.get("constraints",[]))&set(b.get("constraints",[]))); return {"sequentially_compatible":inputs and domains and conditions,"shared_output_input_types":sorted(set(a.get("outputs",[]))&set(b.get("inputs",[]))),"domain_compatible":domains,"constraints_conflict":not conditions,"equivalence_claimed":False}
        if key=="method.compose.execute":
            value=p.get("input"); original=value; trace=[]; results={"$input":value}
            for step in _items(p,"steps",30):
                name=step.get("capability"); params=dict(step.get("parameters",{})); destination=step.get("input_field")
                if not isinstance(name,str) or not name.endswith("_v034"): raise ValueError("composition is limited to registered pure V0.34 operators")
                available=set(step.get("available_prerequisites",[])); missing=set(step.get("prerequisites",[]))-available
                if missing: return {"status":"PREREQUISITE_BLOCKED","missing_prerequisites":sorted(missing),"trace":trace,"result":None}
                refs=step.get("input_from")
                if refs:
                    refs=[refs] if isinstance(refs,str) else refs
                    for ref in refs:
                        if ref not in results: raise ValueError(f"composition references unavailable result: {ref}")
                    bindings=step.get("input_bindings",{})
                    if bindings:
                        for target,source in bindings.items():
                            ref=source.get("from"); path=source.get("path")
                            selected=results[ref]
                            if path:
                                for part in path.split("."): selected=selected[int(part)] if isinstance(selected,list) and part.isdigit() else selected.get(part) if isinstance(selected,dict) else None
                            params[target]=selected
                    elif len(refs)==1 and destination: params[destination]=results[refs[0]]
                    elif len(refs)==1 and isinstance(results[refs[0]],dict): params={**results[refs[0]],**params}
                    elif len(refs)==1: params.setdefault("input",results[refs[0]])
                elif destination: params[destination]=value
                elif isinstance(value,dict): params={**value,**params}
                elif value is not None: params.setdefault("input",value)
                condition=step.get("requires_result")
                if condition:
                    ref=condition.get("from"); path=condition.get("path"); observed=results.get(ref)
                    for part in (path or "").split(".") if path else []: observed=observed.get(part) if isinstance(observed,dict) else None
                    if observed!=condition.get("equals"): return {"status":"RESULT_CONDITION_BLOCKED","required_result":condition,"observed":observed,"trace":trace,"result":None}
                value=registry.invoke(name,ctx,params)
                path=step.get("output_path")
                if path:
                    for part in path.split("."):
                        value=value[int(part)] if isinstance(value,list) and part.isdigit() else value.get(part) if isinstance(value,dict) else None
                result_name=step.get("save_as",f"step_{len(trace)+1}"); results[result_name]=value
                trace.append({"capability":name,"status":"EXECUTED","output_hash":_hash(value),"output_path":path,"saved_as":result_name,"output_summary":_compact(value)})
            result_record=_persist(ctx,"method_result_v034",{"method_id":p.get("method_id"),"execution_hash":_hash({"method":p.get("method_id"),"input":original}),"input":original,"result":value,"trace":trace},"uwg-v034-method-result")
            return {"status":"EXECUTED" if trace else "EMPTY_COMPOSITION","result":value,"trace":trace,"result_record_id":result_record["id"]}
        if key=="method.results.reuse":
            digest=_hash({"method":p.get("method_id"),"input":p.get("input")}); rows=ctx.store.db.execute("SELECT id,kind,payload FROM nodes WHERE kind='method_result_v034' ORDER BY rowid DESC LIMIT 200").fetchall(); found=[json.loads(r[2]) for r in rows if json.loads(r[2]).get("execution_hash")==digest]; return {"reused":bool(found),"result":found[0].get("result") if found else None,"execution_hash":digest,"external_freshness":"not checked"}
        if key=="method.dependencies.order":
            graph={str(x.get("id")):set(map(str,x.get("depends_on",[]))) for x in _items(p,"methods")}; missing=sorted({d for deps in graph.values() for d in deps if d not in graph}); indegree={n:0 for n in graph}; outgoing={n:set() for n in graph}
            for n,deps in graph.items():
                for d in deps:
                    if d in graph: indegree[n]+=1; outgoing[d].add(n)
            queue=sorted(n for n,v in indegree.items() if v==0); order=[]
            while queue:
                n=queue.pop(0); order.append(n)
                for z in sorted(outgoing[n]):
                    indegree[z]-=1
                    if indegree[z]==0: queue.append(z); queue.sort()
            return {"order":order,"cycle_nodes":sorted(set(graph)-set(order)),"missing_dependencies":missing,"acyclic":len(order)==len(graph)}
        if key=="science.units.compatible":
            a=p.get("left_unit"); b=p.get("right_unit")
            try:
                import pint
                u=pint.UnitRegistry(); value=p.get("value",p.get("measurement",{}).get("mean",1)); q=(float(value)*u(a)).to(b); return {"compatible":True,"converted_value":q.magnitude,"target_unit":str(q.units),"engine":"Pint"}
            except ImportError: return {"compatible":None,"status":"BLOCKED_OPTIONAL_DEPENDENCY","dependency":"Pint"}
            except Exception as e: return {"compatible":False,"error":str(e)}
        if key=="science.interval.calculate":
            a=p.get("left"); b=p.get("right"); op=p.get("operator")
            if not isinstance(a,list) or len(a)!=2 or not isinstance(b,list) or len(b)!=2: raise ValueError("left/right intervals [min,max] required")
            lo1,hi1=map(_num,a); lo2,hi2=map(_num,b)
            if lo1>hi1 or lo2>hi2: raise ValueError("interval bounds reversed")
            vals={"add":[lo1+lo2,hi1+hi2],"sub":[lo1-hi2,hi1-lo2],"mul":[min(lo1*lo2,lo1*hi2,hi1*lo2,hi1*hi2),max(lo1*lo2,lo1*hi2,hi1*lo2,hi1*hi2)]}
            if op=="div":
                if lo2<=0<=hi2: return {"status":"REFUSED_ZERO_IN_DENOMINATOR_INTERVAL"}
                q=[lo1/lo2,lo1/hi2,hi1/lo2,hi1/hi2]; vals[op]=[min(q),max(q)]
            if op not in vals: raise ValueError("operator must be add/sub/mul/div")
            return {"interval":vals[op],"operator":op,"outward_ordering_applied":True}
        if key=="science.statistics.describe":
            raw=p.get("values",[]); raw=raw if isinstance(raw,list) else [raw]
            return _stats([_num(x) for x in raw if x is not None],missing=sum(x is None for x in raw),unit=p.get("unit"))
        if key=="science.interpolate.linear":
            pts=sorted(_items(p,"observations"),key=lambda x:x[0]); x=_num(p.get("x"))
            for a,b in zip(pts,pts[1:]):
                if a[0]<=x<=b[0]: return {"x":x,"y":a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]),"extrapolated":False}
            return {"status":"OUT_OF_RANGE","extrapolation":False}
        if key in {"science.models.compare","science.residuals.analyze"}:
            observed=p.get("observed",[]); predicted=p.get("predicted",[]); pairs=[(_num(a),_num(b)) for a,b in zip(observed,predicted) if a is not None and b is not None]; residual=[a-b for a,b in pairs]; return {"paired":len(pairs),"missing_pairs":max(len(observed),len(predicted))-len(pairs),"residuals":residual,"mean_residual":statistics.mean(residual) if residual else None,"mean_absolute_error":statistics.mean(map(abs,residual)) if residual else None,"units":p.get("unit"),"model_validation":"not established"}
        if key=="science.sensitivity.finite_difference":
            points=_items(p,"evaluations"); parameter=p.get("parameter"); step=_num(p.get("step")); by={_num(x[parameter]):_num(x["output"]) for x in points}; x=_num(p.get("at")); lo=x-step; hi=x+step
            if lo not in by or hi not in by: return {"status":"MISSING_BRACKETING_EVALUATIONS","required_parameters":[lo,hi]}
            return {"derivative_estimate":(by[hi]-by[lo])/(2*step),"method":"central finite difference","step":step,"at":x}
        if key=="science.symbolic.transform":
            expr=_safe_sympy(p.get("expression"),p.get("symbols",[])); operation=p.get("operation")
            import sympy as sp
            if operation=="simplify": out=sp.simplify(expr)
            elif operation=="expand": out=sp.expand(expr)
            elif operation=="factor": out=sp.factor(expr)
            elif operation in {"differentiate","integrate","solve_zero"}:
                var=sp.Symbol(str(p.get("variable")))
                if var not in expr.free_symbols: raise ValueError("requested variable is absent from expression")
                out=sp.diff(expr,var) if operation=="differentiate" else sp.integrate(expr,var) if operation=="integrate" else sp.solve(sp.Eq(expr,0),var)
            else: raise ValueError("unsupported symbolic operation")
            return {"expression":str(out),"srepr":sp.srepr(out),"operation":operation,"engine":"SymPy","source_code_executed":False,"domain_validity":"symbolic result; source-domain assumptions remain caller-owned"}
    raise ValueError(f"unimplemented V0.34 operation {key}")


def _stats(vals,missing=0,unit=None):
    if not vals: return {"count":0,"missing":missing,"unit":unit}
    return {"count":len(vals),"missing":missing,"minimum":min(vals),"maximum":max(vals),"mean":statistics.mean(vals),"median":statistics.median(vals),"stdev_sample":statistics.stdev(vals) if len(vals)>1 else None,"unit":unit}
def _compact(value):
    if isinstance(value,list): return {"type":"list","count":len(value)}
    if not isinstance(value,dict): return {"type":type(value).__name__}
    result={"type":"object","keys":sorted(value)}
    for key,item in value.items():
        if isinstance(item,(str,int,float,bool)) or item is None: result[key]=item
        elif isinstance(item,(list,dict)) and key in {"records","points","coordinates","edges","buckets","groups","periods","qualified","memberships","invalid_intervals","cycles"}: result[key+"_count"]=len(item)
    return result
def _mean(vals):
    x=[_num(v) for v in vals if v is not None]; return statistics.mean(x) if x else None
def _axis_unit_transform(axis_by, axis_ids):
    units=[axis_by[a].get("unit") for a in axis_ids]
    if any(u is None for u in units): raise ValueError("unit declaration missing for one or more axes")
    try:
        import pint
        registry=pint.UnitRegistry(); dimensionalities=[str((1*registry(u)).dimensionality) for u in units]
        common=units[0]
        def convert(value,axis): return (_num(value)*registry(axis_by[axis]["unit"])).to(common).magnitude
        return dimensionalities,common,convert
    except ImportError:
        if len(set(units))>1: raise ValueError("Pint is required to compare axes with different units")
        return [axis_by[a].get("dimension",units[0]) for a in axis_ids],units[0],lambda value,axis:_num(value)
    except Exception as exc:
        raise ValueError(f"axis units are incompatible or invalid: {exc}") from exc
def _quantile(vals,q):
    pos=(len(vals)-1)*q; lo=math.floor(pos); hi=math.ceil(pos); return vals[lo] if lo==hi else vals[lo]*(hi-pos)+vals[hi]*(pos-lo)
def _safe_sympy(source,declared):
    import ast
    import sympy as sp
    if not isinstance(source,str) or len(source)>1000: raise ValueError("bounded symbolic expression string required")
    names={str(x):sp.Symbol(str(x)) for x in declared}
    functions={"sqrt":sp.sqrt,"sin":sp.sin,"cos":sp.cos,"tan":sp.tan,"exp":sp.exp,"log":sp.log,"Abs":sp.Abs}
    operators={ast.Add:lambda a,b:a+b,ast.Sub:lambda a,b:a-b,ast.Mult:lambda a,b:a*b,ast.Div:lambda a,b:a/b,ast.Pow:lambda a,b:a**b}
    def convert(node):
        if isinstance(node,ast.Expression): return convert(node.body)
        if isinstance(node,ast.Constant) and isinstance(node.value,(int,float)): return sp.Integer(node.value) if isinstance(node.value,int) else sp.Float(node.value)
        if isinstance(node,ast.Name):
            if node.id not in names: raise ValueError(f"undeclared symbolic name: {node.id}")
            return names[node.id]
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
            x=convert(node.operand); return x if isinstance(node.op,ast.UAdd) else -x
        if isinstance(node,ast.BinOp) and type(node.op) in operators: return operators[type(node.op)](convert(node.left),convert(node.right))
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in functions and not node.keywords: return functions[node.func.id](*(convert(x) for x in node.args))
        raise ValueError(f"symbolic syntax not allowed: {type(node).__name__}")
    try: return convert(ast.parse(source,mode="eval"))
    except SyntaxError as exc: raise ValueError(f"invalid symbolic expression: {exc.msg}") from exc
def _compare_records(before,after):
    a={x.get("id",str(i)):x for i,x in enumerate(before) if isinstance(x,dict)}; b={x.get("id",str(i)):x for i,x in enumerate(after) if isinstance(x,dict)}; shared=a.keys()&b.keys(); diffs=[]
    for i in sorted(shared):
        changed={k:{"before":a[i].get(k),"after":b[i].get(k)} for k in set(a[i])|set(b[i]) if a[i].get(k)!=b[i].get(k)}
        if changed: diffs.append({"id":i,"changed":changed})
    return {"changed":diffs,"added":sorted(b.keys()-a.keys()),"removed":sorted(a.keys()-b.keys()),"field_change_count":sum(len(x["changed"]) for x in diffs)}


def install_universal_representation_v034(engine,registry):
    existing={x["name"] for x in registry.descriptors()}
    for family,key,suffix,description,inputs,outputs in SPECS:
        name=f"{key}_v034"
        if name in existing: raise ValueError(f"duplicate capability {name}")
        def handler(ctx,payload,_key=key):
            if not isinstance(payload,dict): raise ValueError("capability payload must be an object")
            return _run(_key,ctx,payload,registry)
        registry.register(CapabilityDescriptor(name=name,version="0.34",description=description,inputs=inputs.split(", "),outputs=outputs.split(", ")),handler)
