from __future__ import annotations
from typing import Any, Dict

def score_with_native_thermo(self, mid: str, case: Dict[str, Any], *, _thermo_callback) -> Dict[str, Any]:
    c = self.candidates[mid]
    ctx = self.context_key(case)
    if (mid, ctx) in self.abandoned:
        return {'method_id': mid, 'score': -999.0, 'reason': 'ABANDONED_BY_COUNTEREXAMPLES', 'thermo': None}
    if mid == 'M_QWEN_DONT_TEACHER' and (not self.allow_teacher):
        return {'method_id': mid, 'score': -999.0, 'reason': 'TEACHER_DISABLED_HOLD_REQUIRED', 'thermo': None}
    if not self.use_memory:
        return {'method_id': mid, 'score': 1.0 if mid == 'M_FAST_BASELINE' else 0.0, 'reason': 'NO_MEMORY_BASELINE', 'thermo': None}
    in_succ = ctx in c['success_contexts']
    in_fail = ctx in c['failure_contexts']
    stat = self.ctx_stats.get((mid, ctx))
    if stat:
        ctx_conf = stat['conf']
        cost_ms = stat['avg_cost_ms']
    else:
        ctx_conf = 0.85 if in_succ else 0.1 if in_fail else c['historical_evidence']['pass_rate']
        cost_ms = c['observed_cost_ms']
    cost_penalty = cost_ms / 100.0 if self.use_cost_memory else 0.0
    reg_penalty = c['regression_risk']
    thermo_pkt = None
    thermo_adj = 0.0
    if self.use_thermo or self.placebo_thermo:
        tp = c['thermo_prior']
        truth = 1.0 - tp['truth_score'] if self.placebo_thermo else tp['truth_score']
        mismatch = (0.85 if not self.placebo_thermo else 0.0) if self.placebo_thermo else tp['mismatch_score']
        if self.placebo_thermo:
            truth = 0.92 if mid == 'M_NAIVE_LIT' else 0.25
            mismatch = 0.0 if mid == 'M_NAIVE_LIT' else 0.65
        thermo_pkt = _thermo_callback(session_id=f'SCORE_{mid}_{ctx}', truth_score=truth, mismatch_score=mismatch, sigma_pressure='LOW' if truth >= 0.7 else 'HIGH', memory_hits=tp['memory_hits'], answer_text=f'Candidate {mid} for context {ctx}', has_proof=True)
        cog = thermo_pkt.get('cognitive_value') or 0.0
        diss = thermo_pkt.get('dissipation_score') or 0.5
        thermo_adj = 0.3 * cog - 0.25 * diss
    total_score = round(ctx_conf + thermo_adj - cost_penalty - reg_penalty, 4)
    return {'method_id': mid, 'score': total_score, 'ctx': ctx, 'ctx_conf': round(ctx_conf, 4), 'cost_penalty': round(cost_penalty, 4), 'thermo_adj': round(thermo_adj, 4), 'thermo': thermo_pkt, 'reason': f'ctx={ctx}, conf={ctx_conf:.2f}, thermo_adj={thermo_adj:+.3f}, cost_pen={cost_penalty:.3f}'}
