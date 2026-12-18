
"""Deterministic local fractal exploration workers.

Ants traverse admissible graph paths.
Bees inspect structural provenance.
Events describe actual local computations.

Workers are not independent epistemic authorities.
No knowledge admission or permanent memory mutation.
"""

from collections import defaultdict, deque
from copy import deepcopy
import hashlib
import json

from .multidimensional_memory import (
    relation_identity,
    project_stigmergic_observations,
)



# F10_T10_4C3B_STIGMERGIC_FEEDBACK

from .stigmergic_terrain import (
    build_stigmergic_terrain,
    exploration_mode,
    order_admissible_edges,
    classify_relation,
)

MAX_SEEDS = 32
MAX_NODES = 128
MAX_DEPTH = 3
MAX_EVENTS = 128
MAX_LINKS = 4096


def _digest(value):

    return hashlib.sha256(

        json.dumps(
            value,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")

    ).hexdigest()


def _hold(reason, **details):

    return {

        "status": "HOLD",

        "reason": reason,

        **details,

        "decision_authority": "KX108_ONLY",

        "execution_authorized": False,

        "memory_write": False,

        "method_promotion": False,
    }


# ==================================================
# 3. CONSTRUCT SOURCE-BOUND EXPLORATION INPUT
# ==================================================

def prepare_exploration_graph(activation_context):

    if not isinstance(activation_context, dict):

        return _hold("FRACTAL_ACTIVATION_REQUIRED")

    if activation_context.get("status") != (
        "ACTIVE_FRACTAL_CONTEXT_AVAILABLE"
    ):

        return _hold("NO_ACTIVE_FRACTAL_CONTEXT")

    graph = activation_context.get("active_graph")

    if not isinstance(graph, dict):

        return _hold("ACTIVE_GRAPH_UNAVAILABLE")

    layer = graph.get("active_layer")

    if not isinstance(layer, dict):

        return _hold("ACTIVE_LAYER_UNAVAILABLE")

    nodes = layer.get("nodes")

    links = layer.get("links")

    seeds = layer.get("seed_entities")

    if not isinstance(nodes, dict):

        return _hold("ACTIVE_NODE_MAPPING_REQUIRED")

    if len(nodes) > MAX_NODES:

        return _hold("ACTIVE_NODE_BUDGET_EXCEEDED")

    if not isinstance(links, list):

        return _hold("ACTIVE_LINK_LIST_REQUIRED")

    if len(links) > MAX_LINKS:

        return _hold("ACTIVE_LINK_BUDGET_EXCEEDED")

    if not isinstance(seeds, list):

        return _hold("ACTIVE_SEED_LIST_REQUIRED")

    if len(seeds) > MAX_SEEDS:

        return _hold("ACTIVE_SEED_BUDGET_EXCEEDED")

    if any(

        not isinstance(seed, str)
        or seed not in nodes

        for seed in seeds
    ):

        return _hold("ACTIVE_SEED_INVALID")

    if not seeds:

        return _hold("NO_ACTIVE_SEEDS")

    accepted = {}

    rejected = []

    for index, link in enumerate(links):

        if not isinstance(link, dict):

            rejected.append({
                "index": index,
                "reason": "LINK_NOT_MAPPING",
            })

            continue

        if link.get("governance") != "KX108_ONLY":

            rejected.append({
                "index": index,
                "reason": "AUTHORITY_DIVERGENCE",
            })

            continue

        if link.get("type") in {

            "CONFLICT",

            "HYPOTHETICAL",
        }:

            rejected.append({
                "index": index,
                "reason": "NON_POSITIVE_RELATION",
            })

            continue

        source = link.get("source")
        target = link.get("target")

        if not isinstance(source, str):
            continue

        if not isinstance(target, str):
            continue

        if source not in nodes or target not in nodes:

            rejected.append({
                "index": index,
                "reason": "LINK_OUTSIDE_ACTIVE_LAYER",
            })

            continue

        try:

            rid = relation_identity(link)

        except (TypeError, ValueError):

            rejected.append({
                "index": index,
                "reason": "INVALID_RELATION_IDENTITY",
            })

            continue

        accepted[rid] = deepcopy(link)

    return {

        "status": "EXPLORATION_GRAPH_AVAILABLE",

        "seeds": sorted(set(seeds)),

        "nodes": deepcopy(nodes),

        "links": accepted,

        "rejected_links": rejected,

        "global_graph": graph,

        "global_map_sha256":
            graph.get("global_map_sha256"),

        "exploration_scope_sha256": _digest({

            "nodes": nodes,

            "links": accepted,

            "seeds": sorted(set(seeds)),
        }),
    }


# ==================================================
# 4. REAL ANT EXPLORATION
# ==================================================

def explore_ant_paths(
    prepared,
    event_budget=64,
    historical_context=None,
):

    if prepared.get("status") != (
        "EXPLORATION_GRAPH_AVAILABLE"
    ):

        return _hold("EXPLORATION_GRAPH_NOT_READY")

    if type(event_budget) is not int:

        return _hold("ANT_EVENT_BUDGET_INVALID")

    if not 0 <= event_budget <= MAX_EVENTS:

        return _hold("ANT_EVENT_BUDGET_INVALID")

    adjacency = defaultdict(list)

    for rid, link in prepared["links"].items():

        direction = link["direction"]

        if direction in {"->", "→", "FORWARD"}:

            adjacency[link["source"]].append(
                (link["target"], rid)
            )

        elif direction in {"<-", "←", "REVERSE"}:

            adjacency[link["target"]].append(
                (link["source"], rid)
            )

        elif direction in {
            "<->", "↔", "BIDIRECTIONAL"
        }:

            adjacency[link["source"]].append(
                (link["target"], rid)
            )

            adjacency[link["target"]].append(
                (link["source"], rid)
            )

    for edges in adjacency.values():

        edges.sort()

    events = []

    traces = []

    truncated = False

    terrain = build_stigmergic_terrain(

        historical_context,

        prepared["links"].keys(),
    )

    ordering_comparisons = 0

    ordering_changes = 0

    ordering_traces = []

    for worker_index, seed in enumerate(
        prepared["seeds"]
    ):

        if len(events) >= event_budget:

            truncated = True

            break

        actor_id = "ANT:" + _digest({

            "seed": seed,

            "algorithm": "BOUNDED_BFS_V2",

            "identity_version": 2,

        })[:24]

        pending = deque([
            (seed, 0, (seed,))
        ])

        visited = {seed}

        observed_relations = set()

        while pending:

            current, depth, path = pending.popleft()

            if depth >= MAX_DEPTH:

                continue

            mode = exploration_mode(
                worker_index,
                depth,
            )

            baseline_order = list(
                adjacency[current]
            )

            ordered_edges = order_admissible_edges(

                baseline_order,

                terrain,

                mode,
            )

            ordering_comparisons += 1

            changed_order = (
                ordered_edges != baseline_order
            )

            if changed_order:

                ordering_changes += 1

            if changed_order and len(ordering_traces) < 128:

                ordering_traces.append({

                    "seed": seed,

                    "entity": current,

                    "depth": depth,

                    "mode": mode,

                    "before": [
                        rid
                        for _, rid in baseline_order
                    ],

                    "after": [
                        rid
                        for _, rid in ordered_edges
                    ],
                })

            for target, rid in ordered_edges:

                if len(events) >= event_budget:

                    truncated = True

                    break

                link = prepared["links"][rid]

                if rid not in observed_relations:

                    observed_relations.add(rid)

                    event = {

                        "relation_id": rid,

                        "actor_id": actor_id,

                        "role": "ANT_EXPLORER",

                        "evidence_ref": link["evidence"],

                        "decision_authority":
                            "KX108_ONLY",
                    }

                    trace = {

                        "actor_id": actor_id,

                        "relation_id": rid,

                        "seed": seed,

                        "source": current,

                        "target": target,

                        "depth": depth + 1,

                        "path": list(path) + [target],

                        "operation":
                            "ACTUAL_ADJACENCY_TRAVERSAL",

                        "exploration_mode": mode,

                        "historical_terrain":
                            classify_relation(
                                rid,
                                terrain,
                            ),

                        "actor_identity_version": 2,
                    }

                    event["event_id"] = _digest(trace)

                    events.append(event)

                    traces.append(trace)

                if target not in visited:

                    if len(visited) >= MAX_NODES:

                        truncated = True

                        continue

                    visited.add(target)

                    pending.append((

                        target,

                        depth + 1,

                        path + (target,),
                    ))

    return {

        "status": "ANT_EXPLORATION_COMPLETED",

        "events": events,

        "traces": traces,

        "distinct_worker_count": len({

            event["actor_id"]

            for event in events
        }),

        "observed_relation_count": len({

            event["relation_id"]

            for event in events
        }),

        "event_count": len(events),

        "depth_limit": MAX_DEPTH,

        "truncated": truncated,

        "historical_terrain_relation_count":
            len(terrain),

        "ordering_comparisons":
            ordering_comparisons,

        "historical_ordering_changes":
            ordering_changes,

        "historical_ordering_traces":
            ordering_traces,

        "history_influenced_traversal_order":
            ordering_changes > 0,

        "actor_identity_version": 2,

        "historical_observations_as_new_votes":
            False,

        "independent_epistemic_agents": False,

        "knowledge_admission": False,

        "memory_write": False,

        "decision_authority": "KX108_ONLY",
    }


# ==================================================
# 5. REAL BEE STRUCTURAL FORAGING
# ==================================================

def inspect_bee_relations(
    prepared,
    ant_result,
    active_session,
    event_budget=64,
):

    if type(event_budget) is not int:

        return _hold("BEE_EVENT_BUDGET_INVALID")

    if not 0 <= event_budget <= MAX_EVENTS:

        return _hold("BEE_EVENT_BUDGET_INVALID")

    ledger = getattr(
        active_session,
        "cognitive_ledger",
        None,
    )

    if not isinstance(ledger, dict):

        return _hold("SESSION_LEDGER_REQUIRED")

    active_values = ledger.get("active_proofs", [])

    rejected_values = ledger.get("rejected_proofs", [])

    for values in (
        active_values,
        rejected_values,
    ):

        if not isinstance(values, (list, tuple)):

            return _hold("SESSION_PROOF_LIST_INVALID")

        if any(

            not isinstance(value, str)

            for value in values
        ):

            return _hold("SESSION_PROOF_REFERENCE_INVALID")

    active = set(active_values)

    rejected = set(rejected_values)

    visited_relations = sorted({

        event["relation_id"]

        for event in ant_result.get("events", [])

        if event.get("role") == "ANT_EXPLORER"
    })

    events = []

    traces = []

    for rid in visited_relations:

        if len(events) >= event_budget:

            break

        link = prepared["links"].get(rid)

        if link is None:

            continue

        evidence = link["evidence"]

        if evidence in rejected:

            continue

        # Actual provenance membership inspection.
        # It is not proof authentication.

        reference_active = evidence in active

        role = (

            "BEE_FORAGER"

            if reference_active

            else "BEE_OBSERVER_NOT_CONFIRMED"
        )

        actor_id = "BEE:" + _digest({

            "algorithm":
                "STRUCTURAL_PROVENANCE_INSPECTION_V2",

            "identity_version": 2,

        })[:24]

        trace = {

            "actor_id": actor_id,

            "relation_id": rid,

            "evidence_ref": evidence,

            "reference_active": reference_active,

            "reference_rejected": False,

            "operation":
                "ACTUAL_PROVENANCE_MEMBERSHIP_CHECK",

            "proof_authenticity_verified": False,

            "actor_identity_version": 2,
        }

        events.append({

            "event_id": _digest(trace),

            "relation_id": rid,

            "actor_id": actor_id,

            "role": role,

            "evidence_ref": evidence,

            "decision_authority": "KX108_ONLY",
        })

        traces.append(trace)

    return {

        "status": "BEE_INSPECTION_COMPLETED",

        "events": events,

        "traces": traces,

        "event_count": len(events),

        "foraging_count": sum(

            event["role"] == "BEE_FORAGER"

            for event in events
        ),

        "unconfirmed_observation_count": sum(

            event["role"]
            == "BEE_OBSERVER_NOT_CONFIRMED"

            for event in events
        ),

        "proof_authenticity_verified": False,

        "independent_confirmation_claimed": False,

        "memory_write": False,

        "decision_authority": "KX108_ONLY",
    }


# ==================================================
# 6. EXECUTE ACTUAL LOCAL SWARM CYCLE
# ==================================================

def run_local_fractal_swarm(
    activation_context,
    active_session,
):

    try:

        ledger = getattr(

            active_session,

            "cognitive_ledger",

            None,
        )

        if not isinstance(ledger, dict):

            return _hold("SESSION_LEDGER_UNAVAILABLE")

        before = _digest(ledger)

        prepared = prepare_exploration_graph(
            activation_context
        )

        if prepared["status"] != (
            "EXPLORATION_GRAPH_AVAILABLE"
        ):

            return prepared

        try:

            from .persistent_stigmergic_memory import (
                reload_stigmergic_context,
            )

            historical_context = reload_stigmergic_context(

                prepared["global_graph"],

                active_session,
            )

        except Exception as exc:

            historical_context = {

                "status": "HOLD",

                "reason": type(exc).__name__,

                "detail": str(exc)[:1024],
            }

        ants = explore_ant_paths(

            prepared,

            event_budget=64,

            historical_context=historical_context,
        )

        if ants["status"] != (
            "ANT_EXPLORATION_COMPLETED"
        ):

            return ants

        bees = inspect_bee_relations(

            prepared,

            ants,

            active_session,

            event_budget=64,
        )

        if bees["status"] != (
            "BEE_INSPECTION_COMPLETED"
        ):

            return bees

        events = (

            ants["events"]

            + bees["events"]
        )

        if len(events) > MAX_EVENTS:

            return _hold("TOTAL_SWARM_EVENT_BUDGET_EXCEEDED")

        # Keep raw executed observations even if
        # the historical projection refuses them.

        try:

            projection = project_stigmergic_observations(

                prepared["global_graph"],

                observations=events,
            )

        except Exception as exc:

            projection = _hold(

                type(exc).__name__,

                detail=str(exc)[:1024],
            )

        if before != _digest(
            active_session.cognitive_ledger
        ):

            return _hold(
                "SESSION_LEDGER_CHANGED_DURING_SWARM"
            )

        return {

            "schema": "F10_LOCAL_FRACTAL_SWARM_V1",

            "status": (

                "LOCAL_SWARM_EXPLORATION_EXECUTED"

                if events

                else "NO_TRAVERSABLE_RELATION"
            ),

            "ant_exploration": ants,

            "bee_inspection": bees,

            "historical_terrain_context":
                historical_context,

            "history_influenced_traversal_order":
                ants.get(
                    "history_influenced_traversal_order"
                ) is True,

            "historical_ordering_changes":
                ants.get(
                    "historical_ordering_changes",
                    0,
                ),

            "actor_identity_version": 2,

            "historical_observations_as_new_votes":
                False,

            "observation_events": events,

            "native_swarm_projection": projection,

            "event_count": len(events),

            "actual_local_traversal_performed":
                bool(ants["events"]),

            "actual_local_inspection_performed":
                bool(bees["events"]),

            "relation_identity_scheme":
                "F10_CANONICAL_LINK_SHA256",

            "relation_identity_matches_consumer":
                True,

            "historical_native_graph_id_equivalence":
                False,

            "actor_model":
                "DETERMINISTIC_LOCAL_WORKERS",

            "artificial_observation_counts": False,

            "independent_consensus_claimed": False,

            "permanent_pheromone_state": False,

            "session_ledger_mutated": False,

            "knowledge_admission": False,

            "method_promotion": False,

            "decision_authority": "KX108_ONLY",

            "execution_authorized": False,

            "memory_write": False,
        }

    except Exception as exc:

        return _hold(

            type(exc).__name__,

            detail=str(exc)[:2048],
        )


# ==================================================
# 7. NODE-LEVEL MULTIDIMENSIONAL REPRESENTATION
# ==================================================

def project_node_memory_dimensions(
    activation_context,
    swarm_result,
    point_cloud,
):

    if not isinstance(activation_context, dict):

        return _hold("FRACTAL_ACTIVATION_REQUIRED")

    if activation_context.get("status") != (
        "ACTIVE_FRACTAL_CONTEXT_AVAILABLE"
    ):

        return _hold("ACTIVE_FRACTAL_CONTEXT_REQUIRED")

    graph = activation_context["active_graph"]

    layer = graph["active_layer"]

    nodes = layer["nodes"]

    if len(nodes) > MAX_NODES:

        return _hold("NODE_PROJECTION_BUDGET_EXCEEDED")

    links = layer["links"]

    relation_nodes = {}

    features = {}

    for entity, depth in nodes.items():

        features[entity] = {

            "entity": entity,

            "graph_depth": depth,

            "incoming_relation_count": 0,

            "outgoing_relation_count": 0,

            "incident_relation_types": set(),

            "distinct_proof_refs": set(),

            "ant_explorers": set(),

            "bee_foragers": set(),

            "bee_unconfirmed_observers": set(),

            "tree_associations": [],
        }

    for link in links:

        rid = relation_identity(link)

        source = link["source"]

        target = link["target"]

        relation_nodes[rid] = (
            source,
            target,
        )

        if source in features:

            features[source][
                "outgoing_relation_count"
            ] += 1

        if target in features:

            features[target][
                "incoming_relation_count"
            ] += 1

        for entity in {source, target}:

            if entity not in features:

                continue

            features[entity][
                "incident_relation_types"
            ].add(link["type"])

            features[entity][
                "distinct_proof_refs"
            ].add(link["evidence"])

    roles = {

        "ANT_EXPLORER":
            "ant_explorers",

        "BEE_FORAGER":
            "bee_foragers",

        "BEE_OBSERVER_NOT_CONFIRMED":
            "bee_unconfirmed_observers",
    }

    for event in swarm_result.get(
        "observation_events", []
    ):

        rid = event.get("relation_id")

        field = roles.get(event.get("role"))

        if rid not in relation_nodes or field is None:

            continue

        for entity in set(relation_nodes[rid]):

            if entity in features:

                features[entity][field].add(
                    event["actor_id"]
                )

    rows = []

    for entity in sorted(features):

        row = features[entity]

        row["bee_unconfirmed_observers"] -= (
            row["bee_foragers"]
        )

        row["incident_relation_types"] = sorted(
            row["incident_relation_types"]
        )

        row["distinct_proof_refs"] = sorted(
            row["distinct_proof_refs"]
        )

        for field in roles.values():

            identities = sorted(row[field])

            row[field] = {

                "count": len(identities),

                "actor_ids": identities,
            }

        row["native_global_21d_context_ref"] = (

            point_cloud.get("source_sha256")

            if isinstance(point_cloud, dict)

            and point_cloud.get("status") == (
                "NATIVE_21D_CONTEXT_AVAILABLE"
            )

            else None
        )

        row["individual_native_21d_vector"] = None

        row["geometric_coordinates"] = None

        rows.append(row)

    return {

        "schema": "F10_NODE_MEMORY_FEATURES_V1",

        "status": "NODE_STRUCTURAL_FEATURES_AVAILABLE",

        "nodes": rows,

        "node_count": len(rows),

        "features_sha256": _digest(rows),

        "graph_depth_preserved": True,

        "distinct_actor_features": True,

        "native_global_21d_context_referenced": True,

        "individual_21d_vectors_computed": False,

        "arbitrary_coordinates_generated": False,

        "automatic_tree_mapping": False,

        "decision_authority": "KX108_ONLY",

        "execution_authorized": False,

        "memory_write": False,
    }
