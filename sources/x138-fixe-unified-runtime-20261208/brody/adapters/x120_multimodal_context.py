"""
OBSIDIA - X120 MULTIMODAL CONTEXT FUSION
=========================================
Assembles compatible evidence into WorkingStateRegistry before cognitive arbitration.
Enforces strict type contracts:
  - Spatial relations != grammatical relations.
  - Uncertain observations != verified facts.
  - Preserves provenance and confidence without injecting expected results.

LOT 1 (X138): PWS decisions are honoured (OBSERVED -> KNOWN only if PWS admitted it;
HOLD_SOURCE / HOLD_TIME / HOLD_FRAME / HOLD_QUALITY -> UNKNOWN with a traceable
rejection), telemetry is typed-validated, WORLD is resolved in place.
"""

import os
import sys
import json
import math
from typing import Dict, Any, List, Optional, Tuple

_WORLD_DEFAULT = r"C:\Users\Aubin\Desktop\OBSIDIA_WORLDS\brody-world-physique-image"


def _resolve_world_roots() -> List[str]:
    """Resolve the native WORLD package in place (no copy). Roots are APPENDED so
    they can never shadow this repo's own `brody` / `app` packages."""
    out = []
    for c in (os.environ.get("OBSIDIA_WORLD_DIR"), _WORLD_DEFAULT):
        if c and os.path.isfile(os.path.join(c, "brody_world_physique", "__init__.py")):
            out.append(c)
    return out


WORLD_ROOTS = _resolve_world_roots()
for _r in WORLD_ROOTS:
    if _r not in sys.path:
        sys.path.append(_r)

from brody.context.contracts import StateEntry, StateStatus, Visibility
import brody.orchestration.session_orchestrator as so
from brody.world import pws_native as _pws_native
from brody.world import contextual_scene_graph_p165c as csg

c0 = None
_WORLD_NATIVE = True


class _PWSShim:
    @staticmethod
    def initial(observer_id: str) -> dict:
        state = _pws_native.pws_initial(observer_id)
        return {
            "mode": state.mode.value,
            "contradictions": state.contradictions,
            "_state": state,
        }

    @staticmethod
    def update(state: dict, observation: dict) -> dict:
        current = state["_state"]
        updated = _pws_native.pws_update(
            current, observation
        )
        return {
            "mode": updated.mode.value,
            "contradictions": updated.contradictions,
            "_state": updated,
        }


pws = _PWSShim()

try:
    from app import world_model as wm
except ImportError:
    wm = None

class MultimodalContextFusion:
    def __init__(
        self,
        *,
        session_state=None,
        observer_id="world_observer",
    ):
        if session_state is None:
            self.pws_state = pws.initial(observer_id)
        elif isinstance(
            session_state, _pws_native.PWSState
        ):
            self.pws_state = {
                "mode": session_state.mode.value,
                "contradictions": session_state.contradictions,
                "_state": session_state,
            }
        else:
            raise TypeError("NATIVE_PWS_STATE_REQUIRED")

    def get_native_pws_state(self):
        return self.pws_state["_state"]

    def assemble_multimodal_working_state(
        self,
        query: str,
        *,
        telemetry: Optional[Dict[str, Any]] = None,
        spatial_edges: Optional[List[Tuple[str, str, str]]] = None,
        memory_items: Optional[Dict[str, Any]] = None,
        session_history: Optional[List[Dict[str, Any]]] = None
    ) -> Tuple[so.WorkingStateRegistry, Dict[str, Any]]:
        """
        Assembles all available modalities into a single typed WorkingStateRegistry.
        Returns (registry, audit_trace).
        """
        registry = so.WorkingStateRegistry()
        trace = {
            "query": query,
            "modalities_ingested": [],
            "rejections": [],
            "entries_registered": 0
        }

        # 1. Linguistic Modality (SENS)
        entry_ling = StateEntry(
            state_id="ling://sens/query_utterance",
            state_type="LINGUISTIC_EVIDENCE",
            source_ref="sens://raw_input",
            payload={"query": query, "language": "fr"},
            summary=f"Linguistic utterance: {query[:50]}",
            status=StateStatus.KNOWN,
            visibility=Visibility.FULL
        )
        registry.register(entry_ling)
        trace["modalities_ingested"].append("LINGUISTIC_SENS")

        # 2. Memory Modality (Documentary / Knowledge)
        if memory_items:
            for k, v in memory_items.items():
                entry_mem = StateEntry(
                    state_id=f"mem://native/{k}",
                    state_type="NATIVE_MEMORY_ITEM",
                    source_ref=f"native_reader://{k}",
                    payload={k: v},
                    summary=f"Documentary item {k}",
                    status=StateStatus.KNOWN,
                    visibility=Visibility.FULL
                )
                registry.register(entry_mem)
            trace["modalities_ingested"].append("DOCUMENTARY_MEMORY")

        # 3. Session Context Modality
        if session_history:
            entry_session = StateEntry(
                state_id="session://active_turns",
                state_type="SESSION_CONTEXT",
                source_ref="brody://session_orchestrator",
                payload={"turns_count": len(session_history), "recent": session_history[-1]},
                summary="Session turn history",
                status=StateStatus.KNOWN,
                visibility=Visibility.FULL
            )
            registry.register(entry_session)
            trace["modalities_ingested"].append("SESSION_CONTEXT")

        # 4. World / PWS Sensor Modality
        if telemetry:
            telemetry_ok = True
            try:
                if not isinstance(telemetry, dict):
                    raise TypeError("TELEMETRY_NOT_DICT")
                q = float(telemetry["quality"])
                coord = float(telemetry["coordinate"])
                if not (math.isfinite(q) and math.isfinite(coord) and 0.0 <= q <= 1.0):
                    raise ValueError("OUT_OF_RANGE")
                source = telemetry["source"]
                frame = telemetry["frame"]
                time_stamp = float(telemetry["time"])
                sensor_id = telemetry["sensor_id"]
                unit = telemetry["unit"]

                if not isinstance(unit, str) or not unit.strip():
                    raise ValueError("UNIT_REQUIRED")

                if any(
                    isinstance(telemetry[k], bool)
                    for k in ("coordinate", "quality", "time")
                ):
                    raise ValueError("BOOLEAN_NOT_MEASUREMENT")

                if source != "OBSERVED":
                    raise ValueError("SOURCE_NOT_OBSERVED")

                if not isinstance(frame, str) or not frame.strip():
                    raise ValueError("FRAME_REQUIRED")

                if not math.isfinite(time_stamp):
                    raise ValueError("TIME_NOT_FINITE")

                if not isinstance(sensor_id, str) or not sensor_id.strip():
                    raise ValueError("SENSOR_ID_REQUIRED")

                prior_entity = self.get_native_pws_state().entities.get(
                    sensor_id
                )

                if prior_entity is not None:
                    if time_stamp <= prior_entity.time_stamp:
                        raise ValueError("NON_MONOTONIC_OBSERVATION")

                    if frame != prior_entity.frame:
                        raise ValueError("FRAME_TRANSFORM_REQUIRED")

                self.pws_state = pws.update(self.pws_state, {
                    "time": time_stamp,
                    "source": source,
                    "frame": frame,
                    "position": coord,
                    "quality": q,
                    "entity_id": sensor_id,
                })
                pws_mode = self.pws_state["mode"]
            except (KeyError, TypeError, ValueError) as exc:
                telemetry_ok, q, coord, pws_mode = False, None, None, "NOT_ADMITTED"
                trace["rejections"].append({
                    "telemetry": telemetry,
                    "reason": f"TELEMETRY_NOT_ADMITTED:{type(exc).__name__}:{exc}",
                })
            # OBSERVED -> KNOWN only if PWS really admitted it; everything else UNKNOWN.
            entry_status = (
                StateStatus.KNOWN
                if telemetry_ok and pws_mode == "OBSERVED" and q >= 0.5
                else StateStatus.UNKNOWN
            )
            if telemetry_ok and entry_status == StateStatus.UNKNOWN:
                trace["rejections"].append({
                    "telemetry": telemetry,
                    "reason": pws_mode,
                    "contradictions": list(self.pws_state.get("contradictions", [])),
                })

            sensor_id = telemetry.get("sensor_id", "generic") if isinstance(telemetry, dict) else "generic"
            entry_pws = StateEntry(
                state_id="world://pws/sensor_entity",
                state_type="PHYSICAL_WORLD_STATE",
                source_ref=f"pws://sensor/{sensor_id}",
                payload={
                    "native_assessment": (
                        entry_status.value
                        if hasattr(entry_status, "value")
                        else str(entry_status)
                    ),
                    "coordinate": coord if telemetry_ok else None,
                    "mode": pws_mode,
                    "quality": q,
                    "entity": sensor_id,
                    "frame": telemetry.get("frame") if telemetry_ok else None,
                    "time": telemetry.get("time") if telemetry_ok else None,
                    "source": telemetry.get("source") if telemetry_ok else None,
                    "unit": telemetry.get("unit") if telemetry_ok else None,
                    "source_authentication": "NOT_ESTABLISHED",
                    "physical_observation_verified": False,
                },
                summary=f"PWS entity at {coord} ({pws_mode})",
                status=StateStatus.UNKNOWN,
                visibility=Visibility.FULL
            )
            registry.register(entry_pws)
            trace["modalities_ingested"].append("PHYSICAL_WORLD_PWS")

        # 5. Image Spatial Scene Graph Modality
        if spatial_edges:
            # Grammatical relation types are explicitly rejected from the spatial scene graph
            _GRAMMATICAL_RELS = frozenset({
                "SUBJECT", "OBJECT", "VERB", "MODIFIER", "ADJUNCT", "COMPLEMENT",
                "DETERMINER", "PREDICATE", "COPULA", "AUXILIARY", "NP_HEAD",
            })
            _SPATIAL_RELS = frozenset({
                "IN_FRONT_OF", "BEHIND", "NEXT_TO", "LEFT_OF", "RIGHT_OF",
                "ABOVE", "BELOW", "ON_TOP_OF", "INSIDE", "OUTSIDE", "NEAR",
                "FAR_FROM", "ADJACENT_TO", "OVERLAPS", "CONTAINS",
            })
            for s, t, rel in spatial_edges:
                try:
                    if csg is not None:
                        edge = csg.edge(s, t, rel)
                    else:
                        rel_up = rel.upper()
                        if rel_up in _GRAMMATICAL_RELS:
                            raise ValueError(f"Grammatical relation '{rel}' rejected from spatial scene graph")
                        if rel_up not in _SPATIAL_RELS:
                            raise ValueError(f"Unknown relation type '{rel}' rejected from spatial scene graph")
                        edge = {"source": s, "target": t, "relation": rel}
                    entry_spatial = StateEntry(
                        state_id=f"image://scene_graph/{s}_{rel}_{t}",
                        state_type="SPATIAL_SCENE_RELATION",
                        source_ref="contextual_scene_graph_p165c",
                        payload={
                            "source": s,
                            "target": t,
                            "relation": rel,
                            "epistemic_status": "CANDIDATE",
                            "physical_observation_verified": False,
                        },
                        summary=f"Candidate spatial edge {s} {rel} {t}",
                        status=StateStatus.UNKNOWN,
                        visibility=Visibility.FULL
                    )
                    registry.register(entry_spatial)
                    trace["modalities_ingested"].append("IMAGE_SPATIAL_TOPOLOGY")
                except ValueError as ve:
                    # Strict boundary: grammatical relations rejected from scene graph
                    trace["rejections"].append({"edge": (s, t, rel), "reason": f"Grammatical relation rejected from spatial graph: {ve}"})

        trace["entries_registered"] = len(registry.list_entries())
        return registry, trace

    def compute_relative_metric(self, registry: so.WorkingStateRegistry, entity_a: str, entity_b: str) -> Optional[float]:
        """
        Cross-modal metric computation (e.g. distance between landmark from memory and obstacle from PWS).
        """
        def observations(entity_id):
            found = []

            for entry in registry.list_entries():

                if entry.status != StateStatus.KNOWN:
                    continue

                payload = entry.payload

                if not isinstance(payload, dict):
                    continue

                record = payload.get(entity_id)

                if not isinstance(record, dict):
                    if payload.get("entity") != entity_id:
                        continue
                    record = payload

                if record.get("source") != "OBSERVED":
                    continue

                required = {
                    "coordinate",
                    "frame",
                    "time",
                    "unit",
                }

                if not required.issubset(record):
                    continue

                try:
                    coord = float(record["coordinate"])
                    stamp = float(record["time"])
                except (TypeError, ValueError):
                    continue

                if not math.isfinite(coord):
                    continue

                if not math.isfinite(stamp):
                    continue

                if not record["frame"] or not record["unit"]:
                    continue

                found.append((
                    coord,
                    record["frame"],
                    stamp,
                    record["unit"],
                ))

            return found

        a = observations(entity_a)
        b = observations(entity_b)

        if len(a) != 1 or len(b) != 1:
            return None

        coord_a, frame_a, time_a, unit_a = a[0]
        coord_b, frame_b, time_b, unit_b = b[0]

        if (
            frame_a != frame_b
            or time_a != time_b
            or unit_a != unit_b
        ):
            return None

        return round(abs(coord_b - coord_a), 4)


if __name__ == "__main__":
    fusion = MultimodalContextFusion()
    reg, tr = fusion.assemble_multimodal_working_state(
        "Distance obstacle landmark",
        telemetry={"sensor_id": "lidar_1", "coordinate": 7.5, "quality": 0.98},
        memory_items={"landmark_1": {"coordinate": 2.5}},
        spatial_edges=[("box_A", "box_B", "IN_FRONT_OF"), ("NP_DOG", "NP_CAT", "SUBJECT")]
    )
    print("Registered entries:", tr["entries_registered"])
    print("Modalities:", tr["modalities_ingested"])
    print("Rejections:", tr["rejections"])
    d = fusion.compute_relative_metric(reg, "landmark_1", "sensor_entity")
    print("Computed distance:", d)
