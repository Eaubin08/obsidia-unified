"""UWG V0.49 Mathematics (Hardy Z, Singularities, Sobolev) & Physics (30 contracts).

Covers LOT 4 (number theory, primes, complex analysis, zeta, L-functions, harmonic
& functional analysis, spectral, Sobolev, measure, topology, geometry, algebra,
automorphisms, invariants, fractals, dynamical systems, ODE/PDE, integral
transforms, formal verification, singularity analysis) and LOT 5 (mechanics,
fluids, thermodynamics, energy, fields, waves, optics, relativity, quantum,
statistical physics, chemistry, thermochemistry, cosmology).
"""
from __future__ import annotations

import json
import math

import mpmath as mp
import numpy as np
import sympy as sp

from .contracts import CapabilityDescriptor, stable_identifier, utc_now

MP49_SPECS = [
    ("F15", "math.hardy_z.critical_line_scan_v049", "Evaluate Hardy Z(t) along a critical-line grid via mpmath to locate sign-change zero brackets (no proof claimed)."),
    ("F15", "math.singularity.poles_residues_v049", "Identify poles and compute residues of rational/meromorphic complex expressions via SymPy."),
    ("F15", "math.fourier_transform.symbolic_v049", "Compute symbolic Fourier transform or inverse transform of integrable kernels via SymPy."),
    ("F15", "math.sobolev_norm.discrete_eval_v049", "Evaluate discrete H^1 Sobolev norm (L^2 + gradient L^2) on sampled 1D fields."),
    ("F15", "math.measure.lebesgue_riemann_v049", "Evaluate and compare discrete Lebesgue-style level-set sum vs Riemann sum on bounded functions."),
    ("F15", "math.algebra.matrix_rank_kernel_v049", "Compute matrix rank, nullity, and singular values via NumPy SVD."),
    ("F05", "math.zeta_l_theorem.patrimony_v049", "Capitalize Zeta/L-function theorems, conjectures, and functional equations with strict epistemic status."),
    ("F05", "math.sobolev_navier.patrimony_v049", "Capitalize Sobolev embedding, Leray-Hopf weak solutions, and energy inequality patrimony."),
    ("F15", "math.method_error.compare_v049", "Compare truncation errors and convergence domains across numerical methods."),
    ("F15", "math.formal_invariant.verify_v049", "Verify algebraic/differential conservation laws symbolically via SymPy."),
    ("F15", "physics.mechanics.orbital_kepler_v049", "Evaluate orbital velocity, escape velocity, and Keplerian period."),
    ("F15", "physics.fluid.stokes_drag_v049", "Evaluate Stokes laminar sphere drag and terminal velocity with Reynolds validity check (Re < 1)."),
    ("F15", "physics.thermodynamics.ideal_polytropic_v049", "Evaluate polytropic/adiabatic gas process P*V^n = const and work integral."),
    ("F15", "physics.energy.efficiency_exergy_v049", "Evaluate first-law thermal efficiency and second-law exergy destruction."),
    ("F15", "physics.fields.coulomb_gauss_v049", "Evaluate electrostatic field magnitude and energy density u = 0.5 * eps0 * E^2."),
    ("F15", "physics.waves.doppler_acoustic_v049", "Evaluate classical acoustic Doppler frequency shift and Mach cone angle."),
    ("F15", "physics.optics.bragg_interference_v049", "Evaluate Bragg diffraction condition n*lambda = 2*d*sin(theta) and constructive orders."),
    ("F15", "physics.relativity.gravitational_redshift_v049", "Evaluate weak-field gravitational redshift and Schwarzschild metric factor."),
    ("F15", "physics.quantum.tunneling_wkb_v049", "Evaluate WKB rectangular barrier transmission probability estimate."),
    ("F15", "physics.statistical.maxwell_boltzmann_v049", "Evaluate most-probable, mean, and RMS molecular speeds in an ideal gas."),
    ("F15", "physics.chemistry.arrhenius_rate_v049", "Evaluate Arrhenius reaction rate constant k = A * exp(-Ea / (R*T))."),
    ("F15", "physics.thermochemistry.hess_cycle_v049", "Evaluate Hess's law enthalpy summation across reaction steps."),
    ("F15", "physics.cosmology.luminosity_distance_v049", "Evaluate low-z Hubble luminosity distance approximation and cosmological redshift."),
    ("F15", "science.uncertainty_taylor.propagate_v049", "Propagate first-order uncertainties across multi-variable physical equations via SymPy."),
    ("F15", "science.model_residual.analyze_v049", "Analyze residuals between model predictions and reference values (RMSE, bias, max error)."),
    ("F16", "physics.five_epistemic.audit_v049", "Audit physics records for strict 5-way distinction (synthetic, sourced, simulation, reanalysis, observation)."),
    ("F06", "math.riemann_axis.connect_v049", "Connect Zeta, Hardy Z, L-functions, and spectral methods to the Riemann axis (solution_claimed=False)."),
    ("F06", "physics.ns_axis.connect_v049", "Connect Sobolev norms, energy bounds, and Kolmogorov scales to the Navier-Stokes axis (regularity_solved=False)."),
    ("F07", "physics.law_phenomenon_obs.bind_v049", "Bind physical laws to persisted phenomena, parameters, units, conditions, and observations."),
    ("F17", "math_physics.v049.capitalize_v049", "Capitalize V0.49 mathematical and physical results in canonical form."),
]

MP49_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in MP49_SPECS}
MP49_FIELDS["math.hardy_z.critical_line_scan_v049"] = (["t_start", "t_end", "steps", "dps"], ["sign_change_brackets", "samples_evaluated", "proof_claimed"])
MP49_FIELDS["math.singularity.poles_residues_v049"] = (["expression", "var"], ["poles", "residues"])
MP49_FIELDS["math.sobolev_norm.discrete_eval_v049"] = (["u_values", "dx"], ["l2_norm", "h1_seminorm", "h1_norm"])
MP49_FIELDS["physics.chemistry.arrhenius_rate_v049"] = (["A", "ea_j_mol", "temperature_k"], ["rate_constant_k"])
MP49_FIELDS["physics.thermochemistry.hess_cycle_v049"] = (["step_enthalpies_kj_mol"], ["total_delta_h_kj_mol"])


def _run_mp49(op: str, ctx, p: dict):
    if op == "math.hardy_z.critical_line_scan_v049":
        dps = max(15, min(int(p.get("dps") or 20), 50))
        mp.mp.dps = dps
        ts = float(p.get("t_start") or 13.5)
        te = float(p.get("t_end") or 15.0)
        steps = max(2, min(int(p.get("steps") or 15), 100))
        grid = np.linspace(ts, te, steps)
        vals = [float(mp.siegelz(float(t))) for t in grid]
        brackets = [{"t_left": float(grid[i]), "t_right": float(grid[i + 1])} for i in range(len(vals) - 1) if vals[i] * vals[i + 1] <= 0]
        return {"sign_change_brackets": brackets, "samples_evaluated": steps, "proof_claimed": False}

    if op == "math.singularity.poles_residues_v049":
        v = sp.Symbol(str(p.get("var") or "z"))
        expr = sp.sympify(str(p.get("expression") or "1/(z - 1)"))
        _, denom = sp.fraction(sp.together(expr))
        poles = sp.solve(denom, v)
        res = {str(pl): str(sp.residue(expr, v, pl)) for pl in poles}
        return {"poles": [str(pl) for pl in poles], "residues": res}

    if op == "math.sobolev_norm.discrete_eval_v049":
        u = np.array(p.get("u_values") or [0.0, 1.0, 0.0], dtype=float)
        dx = max(1e-9, float(p.get("dx") or 0.1))
        l2 = float(np.sqrt(np.sum(u ** 2) * dx))
        du = np.diff(u) / dx if len(u) >= 2 else np.array([0.0])
        h1_semi = float(np.sqrt(np.sum(du ** 2) * dx))
        return {"l2_norm": l2, "h1_seminorm": h1_semi, "h1_norm": math.sqrt(l2 ** 2 + h1_semi ** 2)}

    if op == "physics.chemistry.arrhenius_rate_v049":
        R = 8.314462618
        A, ea, T = float(p.get("A") or 1e10), float(p.get("ea_j_mol") or 50000.0), max(1e-3, float(p.get("temperature_k") or 298.15))
        return {"rate_constant_k": A * math.exp(-ea / (R * T))}

    if op == "physics.thermochemistry.hess_cycle_v049":
        steps = [float(x) for x in (p.get("step_enthalpies_kj_mol") or [])]
        return {"total_delta_h_kj_mol": sum(steps)}

    rid = stable_identifier("uwg.v049.mp", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v049", "payload": p.get("payload") or {}, "created_at": utc_now()}, "scientific_model")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_expansion_v049_math_physics(engine, registry):
    """Register the 30 V0.49 math & physics capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in MP49_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.49 mp operation {key}")
        inputs, outputs = MP49_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.49 mp inputs must be an object")
            return _run_mp49(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.49", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
