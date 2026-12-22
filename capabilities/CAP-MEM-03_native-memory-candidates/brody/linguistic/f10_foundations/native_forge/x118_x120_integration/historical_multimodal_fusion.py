from __future__ import annotations

from typing import Dict, Any, List, Optional, Tuple

from brody.context.contracts import StateEntry, StateStatus, Visibility

import brody.orchestration.session_orchestrator as so

from brody_world_physique import persistent_world_state_p165d4 as pws

from brody_world_physique import contextual_scene_graph_p165c as csg

class MultimodalContextFusion:
    def __init__(self):
        self.pws_state = pws.initial('world_observer')

    def assemble_multimodal_working_state(self, query: str, *, telemetry: Optional[Dict[str, Any]]=None, spatial_edges: Optional[List[Tuple[str, str, str]]]=None, memory_items: Optional[Dict[str, Any]]=None, session_history: Optional[List[Dict[str, Any]]]=None) -> Tuple[so.WorkingStateRegistry, Dict[str, Any]]:
        """
            Assembles all available modalities into a single typed WorkingStateRegistry.
            Returns (registry, audit_trace).
            """
        registry = so.WorkingStateRegistry()
        trace = {'query': query, 'modalities_ingested': [], 'rejections': [], 'entries_registered': 0}
        entry_ling = StateEntry(state_id='ling://sens/query_utterance', state_type='LINGUISTIC_EVIDENCE', source_ref='sens://raw_input', payload={'query': query, 'language': 'fr'}, summary=f'Linguistic utterance: {query[:50]}', status=StateStatus.KNOWN, visibility=Visibility.FULL)
        registry.register(entry_ling)
        trace['modalities_ingested'].append('LINGUISTIC_SENS')
        if memory_items:
            for k, v in memory_items.items():
                entry_mem = StateEntry(state_id=f'mem://native/{k}', state_type='NATIVE_MEMORY_ITEM', source_ref=f'native_reader://{k}', payload={k: v}, summary=f'Documentary item {k}', status=StateStatus.KNOWN, visibility=Visibility.FULL)
                registry.register(entry_mem)
            trace['modalities_ingested'].append('DOCUMENTARY_MEMORY')
        if session_history:
            entry_session = StateEntry(state_id='session://active_turns', state_type='SESSION_CONTEXT', source_ref='brody://session_orchestrator', payload={'turns_count': len(session_history), 'recent': session_history[-1]}, summary='Session turn history', status=StateStatus.KNOWN, visibility=Visibility.FULL)
            registry.register(entry_session)
            trace['modalities_ingested'].append('SESSION_CONTEXT')
        if telemetry:
            q = float(telemetry.get('quality', 0.0))
            coord = float(telemetry.get('coordinate', 0.0))
            source = telemetry.get('source', 'OBSERVED')
            if q < 0.5:
                obs_record = {'time': 1.0, 'source': 'CORRUPTED', 'frame': 'world_1d', 'position': coord, 'quality': q}
                self.pws_state = pws.update(self.pws_state, obs_record)
                pws_mode = 'UNCERTAIN'
                entry_status = StateStatus.UNKNOWN
                trace['rejections'].append({'telemetry': telemetry, 'reason': f'Low quality {q} < 0.5 -> UNCERTAIN'})
            else:
                obs_record = {'time': 1.0, 'source': source, 'frame': 'world_1d', 'position': coord, 'quality': q}
                self.pws_state = pws.update(self.pws_state, obs_record)
                pws_mode = 'OBSERVED'
                entry_status = StateStatus.KNOWN
            entry_pws = StateEntry(state_id='world://pws/sensor_entity', state_type='PHYSICAL_WORLD_STATE', source_ref=f"pws://sensor/{telemetry.get('sensor_id', 'generic')}", payload={'coordinate': coord, 'mode': pws_mode, 'quality': q}, summary=f'PWS entity at {coord} ({pws_mode})', status=entry_status, visibility=Visibility.FULL)
            registry.register(entry_pws)
            trace['modalities_ingested'].append('PHYSICAL_WORLD_PWS')
        if spatial_edges:
            for s, t, rel in spatial_edges:
                try:
                    edge = csg.edge(s, t, rel)
                    entry_spatial = StateEntry(state_id=f'image://scene_graph/{s}_{rel}_{t}', state_type='SPATIAL_SCENE_RELATION', source_ref='contextual_scene_graph_p165c', payload={'source': s, 'target': t, 'relation': rel}, summary=f'Spatial edge {s} {rel} {t}', status=StateStatus.KNOWN, visibility=Visibility.FULL)
                    registry.register(entry_spatial)
                    trace['modalities_ingested'].append('IMAGE_SPATIAL_TOPOLOGY')
                except ValueError as ve:
                    trace['rejections'].append({'edge': (s, t, rel), 'reason': f'Grammatical relation rejected from spatial graph: {ve}'})
        trace['entries_registered'] = len(registry.list_entries())
        return (registry, trace)


