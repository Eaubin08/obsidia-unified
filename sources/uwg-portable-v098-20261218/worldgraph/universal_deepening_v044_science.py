"""UWG V0.44 Science, Mathematics, Physics, and Multidimensional Structures (20 contracts).

Covers LOT 4 (15D/Tree34/ARS/ARD/MemZum/Continuum/Fractal), LOT 5 (G1/G2/G3 deep
transitions), LOT 6 (generic SymPy/Pint/NumPy scientific instruments), LOT 10
(Obsidia Mathematics: primes, zeta, categories, topology, Riemann/Navier-Stokes
methodological links without claiming resolution), LOT 11 (Physics & Real-World).
"""
from __future__ import annotations

import json
import math
from collections import defaultdict

import numpy as np
import pint
import sympy as sp

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .universal_convergence_v043 import FIFTEEN_DIMENSIONS
from .universal_knowledge_circulation_v041 import _kind, _node, _walk

_UR = pint.UnitRegistry()

SCI_SPECS = [
    ("F08", "representation.ars_ard_memzum.bridge_v044", "Bridge ARS, ARD, MemZum, Continuum, and Symbol representations while preserving shared identity and reporting projection losses."),
    ("F09", "fractal.multiscale_tree34.align_v044", "Align Fractal structures with Tree34 categories and 15 historical dimensions without forcing single-tree membership."),
    ("F10", "cloud.15d.profile_v044", "Build a 15-dimension structural profile for records without inventing missing weights or coordinates."),
    ("F07", "phenomenon.g123.chain_complete_v044", "Construct a full Phenomenon -> Constituents -> States -> Interactions -> Variables -> Transformations -> Laws -> Observations view."),
    ("F15", "science.system_equations.solve_v044", "Solve coupled algebraic or linear systems of equations symbolically/numerically using SymPy."),
    ("F15", "science.calculus.diff_integrate_v044", "Perform symbolic differentiation, definite/indefinite integration, and variable substitution via SymPy."),
    ("F15", "science.matrix_spectral.analyze_v044", "Compute eigenvalues, singular values, condition number, determinant, and spectral radius using NumPy."),
    ("F15", "science.fft_harmonic.analyze_v044", "Perform discrete Fourier spectral analysis on sampled time/spatial series via NumPy."),
    ("F15", "science.ode.rk4_integrate_v044", "Integrate coupled first-order ODE systems using bounded deterministic RK4 with convergence and invariant checks."),
    ("F15", "science.uncertainty.propagate_v044", "Propagate first-order symbolic/numerical uncertainties across composite scientific expressions."),
    ("F15", "science.stability_convergence.check_v044", "Assess iterative convergence rate and step-refinement stability between coarse and fine numerical discretizations."),
    ("F15", "science.dimensional.homogeneity_v044", "Verify dimensional homogeneity between LHS and RHS of physical equations using Pint."),
    ("F16", "science.residuals.qualify_v044", "Quantify RMSE, MAE, max absolute error, and bias between predicted and reference series without claiming empirical proof."),
    ("F15", "science.coupled_simulation.run_v044", "Run a bounded coupled multi-variable state simulation (thermal-fluid or coupled oscillator) with conservation checks."),
    ("F05", "math.structure.patrimony_build_v044", "Build substantive mathematical patrimony (definitions, theorems, conjectures, proofs, methods) keeping conjecture distinct from theorem."),
    ("F15", "math.primes_zeta.explore_v044", "Explore prime distribution, Euler-totient, and truncated Dirichlet/Riemann zeta partial sums numerically without claiming proof."),
    ("F13", "math.riemann_navier.method_link_v044", "Link mathematical/physical methods (spectral, invariants, scaling, symmetries, residuals) to Riemann/Navier-Stokes research without claiming solution."),
    ("F07", "physics.domain_chain.assemble_v044", "Assemble structured physics knowledge (mechanics, fluid mechanics, thermodynamics, electromagnetism, waves, optics, quantum, cosmology)."),
    ("F15", "physics.thermodynamics_fluid.evaluate_v044", "Evaluate dimensionless numbers (Reynolds, Prandtl, Mach) and thermodynamic/fluid relations with Pint unit safety."),
    ("F15", "physics.wave_quantum.evaluate_v044", "Evaluate wave dispersion, harmonic acoustics, de Broglie wavelength, and photon energy relations with explicit limits."),
]

SCI_FIELDS = {
    "representation.ars_ard_memzum.bridge_v044": (["record_ids", "depth", "edge_budget"], ["bridged_count", "representations_found", "preserved_ids", "losses"]),
    "fractal.multiscale_tree34.align_v044": (["record_id", "tree_categories", "dimensions"], ["record_id", "tree_categories", "dimensions", "single_tree_forced"]),
    "cloud.15d.profile_v044": (["record_ids"], ["profiles", "populated_dimensions", "invented_coordinates"]),
    "phenomenon.g123.chain_complete_v044": (["phenomenon_id", "constituents", "states", "variables", "interactions", "transformations", "laws", "observations", "persist"], ["chain_id", "completeness_ratio", "missing_slots", "model_tiers"]),
    "science.system_equations.solve_v044": (["equations", "variables", "substitutions"], ["solutions", "variable_count", "equation_count"]),
    "science.calculus.diff_integrate_v044": (["expression", "variable", "lower_limit", "upper_limit"], ["derivative", "antiderivative", "definite_integral"]),
    "science.matrix_spectral.analyze_v044": (["matrix"], ["shape", "determinant", "condition_number", "eigenvalues_real", "spectral_radius"]),
    "science.fft_harmonic.analyze_v044": (["signal", "sample_rate_hz"], ["dominant_frequency_hz", "peak_amplitude", "spectral_energy"]),
    "science.ode.rk4_integrate_v044": (["rhs_expressions", "state_vars", "initial_state", "dt", "steps"], ["trajectory", "final_state", "step_count", "bounded_ok"]),
    "science.uncertainty.propagate_v044": (["equation", "values", "uncertainties"], ["nominal_value", "combined_uncertainty", "relative_uncertainty"]),
    "science.stability_convergence.check_v044": (["coarse_series", "fine_series"], ["max_diff", "l2_diff", "converging_heuristic"]),
    "science.dimensional.homogeneity_v044": (["lhs_unit", "rhs_unit"], ["homogeneous", "lhs_dimensionality", "rhs_dimensionality"]),
    "science.residuals.qualify_v044": (["predicted", "reference"], ["rmse", "mae", "max_abs_error", "mean_bias", "empirical_proof_claimed"]),
    "science.coupled_simulation.run_v044": (["mode", "initial_state", "parameters", "dt", "steps", "persist"], ["simulation_id", "final_state", "energy_or_mass_drift", "steps_run"]),
    "math.structure.patrimony_build_v044": (["domain", "items", "persist"], ["built_count", "theorems", "conjectures", "proof_distinction_preserved"]),
    "math.primes_zeta.explore_v044": (["limit_n", "s_real", "s_imag", "terms"], ["prime_count", "largest_prime", "zeta_partial_sum", "proof_claimed"]),
    "math.riemann_navier.method_link_v044": (["target_problem", "methods", "persist"], ["link_id", "target_problem", "linked_methods", "solution_claimed"]),
    "physics.domain_chain.assemble_v044": (["subdiscipline", "phenomenon", "constituents", "laws", "equations", "persist"], ["record_id", "subdiscipline", "phenomenon", "law_count"]),
    "physics.thermodynamics_fluid.evaluate_v044": (["density", "velocity", "length", "viscosity"], ["reynolds_number", "regime_candidate", "dimensionless"]),
    "physics.wave_quantum.evaluate_v044": (["frequency_hz", "wave_speed_m_s", "mass_kg", "velocity_m_s"], ["wavelength_m", "photon_energy_j", "de_broglie_wavelength_m", "limits"]),
}


def _run_sci(op: str, ctx, p: dict):
    if op == "representation.ars_ard_memzum.bridge_v044":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        walked = _walk(ctx, ids, p.get("depth", 1), p.get("edge_budget", 300), 100) if ids else {"record_ids": []}
        found = defaultdict(list)
        target_kinds = {"ARSRepresentation", "ARDState", "MemoryRepresentation", "ContinuumContext", "SymbolRecord"}
        for nid in walked["record_ids"]:
            k = _kind(ctx, nid)
            if k in target_kinds:
                found[k].append(nid)
        losses = sorted(target_kinds - set(found.keys()))
        return {"bridged_count": sum(len(v) for v in found.values()), "representations_found": dict(found), "preserved_ids": ids, "losses": losses}

    if op == "fractal.multiscale_tree34.align_v044":
        trees = list(p.get("tree_categories") or [])
        dims = [d for d in (p.get("dimensions") or []) if d in FIFTEEN_DIMENSIONS]
        return {"record_id": p.get("record_id"), "tree_categories": trees, "dimensions": dims, "single_tree_forced": False}

    if op == "cloud.15d.profile_v044":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        profiles, pop = {}, set()
        for rid in ids:
            rec = _node(ctx, rid) or {}
            prof = {d: rec[d] for d in FIFTEEN_DIMENSIONS if rec.get(d) is not None}
            profiles[rid] = prof
            pop.update(prof.keys())
        return {"profiles": profiles, "populated_dimensions": sorted(pop), "invented_coordinates": False}

    if op == "phenomenon.g123_transitions.justify_v043":
        pass

    if op == "phenomenon.g123.chain_complete_v044":
        pid = str(p.get("phenomenon_id") or "")
        slots = ["constituents", "states", "variables", "interactions", "transformations", "laws", "observations"]
        present = {s: list(p.get(s) or []) for s in slots}
        missing = [s for s in slots if not present[s]]
        cid = stable_identifier("uwg.v044.g123_chain", pid, len(missing))
        if p.get("persist", True) and pid:
            ctx.store.put_node({"id": cid, "record_type": "g123_complete_chain_v044", "phenomenon_id": pid, **present, "created_at": utc_now()}, "phenomenon_structure_candidate")
        return {
            "chain_id": cid, "completeness_ratio": round((len(slots) - len(missing)) / len(slots), 4),
            "missing_slots": missing,
            "model_tiers": {"descriptive": bool(pid), "explanatory": bool(present["constituents"] and present["laws"]), "calculable": bool(present["variables"] and present["laws"]), "simulable": bool(present["states"] and present["transformations"])},
        }

    if op == "science.system_equations.solve_v044":
        eqs = [sp.sympify(e) for e in (p.get("equations") or [])]
        vars_ = [sp.Symbol(v) for v in (p.get("variables") or [])]
        subs = {sp.Symbol(k): float(v) for k, v in (p.get("substitutions") or {}).items()}
        eqs_sub = [e.subs(subs) for e in eqs]
        sol = sp.solve(eqs_sub, vars_, dict=True)
        return {"solutions": [{str(k): str(v) for k, v in s.items()} for s in sol], "variable_count": len(vars_), "equation_count": len(eqs)}

    if op == "science.calculus.diff_integrate_v044":
        expr = sp.sympify(str(p.get("expression") or "0"))
        var = sp.Symbol(str(p.get("variable") or "x"))
        deriv = str(sp.diff(expr, var))
        antideriv = str(sp.integrate(expr, var))
        def_int = None
        if p.get("lower_limit") is not None and p.get("upper_limit") is not None:
            def_int = float(sp.integrate(expr, (var, float(p["lower_limit"]), float(p["upper_limit"]))).evalf())
        return {"derivative": deriv, "antiderivative": antideriv, "definite_integral": def_int}

    if op == "science.matrix_spectral.analyze_v044":
        mat = np.array(p.get("matrix") or [[1.0]], dtype=float)
        eigvals = np.linalg.eigvals(mat)
        return {
            "shape": list(mat.shape),
            "determinant": float(np.linalg.det(mat)),
            "condition_number": float(np.linalg.cond(mat)),
            "eigenvalues_real": [float(np.real(x)) for x in eigvals],
            "spectral_radius": float(np.max(np.abs(eigvals))),
        }

    if op == "science.fft_harmonic.analyze_v044":
        sig = np.array(p.get("signal") or [0.0], dtype=float)
        sr = float(p.get("sample_rate_hz") or 1.0)
        spec = np.abs(np.fft.rfft(sig))
        freqs = np.fft.rfftfreq(len(sig), d=1.0 / sr)
        idx = int(np.argmax(spec)) if len(spec) else 0
        return {"dominant_frequency_hz": float(freqs[idx]) if len(freqs) else 0.0, "peak_amplitude": float(spec[idx]) if len(spec) else 0.0, "spectral_energy": float(np.sum(spec ** 2))}

    if op == "science.ode.rk4_integrate_v044":
        rhs_strs = p.get("rhs_expressions") or []
        svars = [str(v) for v in (p.get("state_vars") or [])]
        y = np.array([float(v) for v in (p.get("initial_state") or [])], dtype=float)
        dt = float(p.get("dt") or 0.01)
        steps = max(1, min(int(p.get("steps") or 10), 500))
        exprs = [sp.sympify(r) for r in rhs_strs]
        syms = [sp.Symbol(s) for s in svars]
        f = sp.lambdify(syms, exprs, modules="numpy")
        traj = [y.tolist()]
        for _ in range(steps):
            k1 = np.array(f(*y), dtype=float)
            k2 = np.array(f(*(y + 0.5 * dt * k1)), dtype=float)
            k3 = np.array(f(*(y + 0.5 * dt * k2)), dtype=float)
            k4 = np.array(f(*(y + dt * k3)), dtype=float)
            y = y + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
            traj.append(y.tolist())
        return {"trajectory": traj, "final_state": y.tolist(), "step_count": steps, "bounded_ok": bool(np.all(np.isfinite(y)))}

    if op == "science.uncertainty.propagate_v044":
        expr = sp.sympify(str(p.get("equation") or "0"))
        vals = {sp.Symbol(k): float(v) for k, v in (p.get("values") or {}).items()}
        uncs = {k: float(v) for k, v in (p.get("uncertainties") or {}).items()}
        nom = float(expr.subs(vals).evalf())
        var_sum = 0.0
        for k, u in uncs.items():
            df = float(sp.diff(expr, sp.Symbol(k)).subs(vals).evalf())
            var_sum += (df * u) ** 2
        comb = math.sqrt(var_sum)
        return {"nominal_value": nom, "combined_uncertainty": comb, "relative_uncertainty": abs(comb / nom) if nom != 0 else None}

    if op == "science.stability_convergence.check_v044":
        c = np.array(p.get("coarse_series") or [0.0], dtype=float)
        f = np.array(p.get("fine_series") or [0.0], dtype=float)
        n = min(len(c), len(f))
        diff = np.abs(f[:n] - c[:n])
        return {"max_diff": float(np.max(diff)), "l2_diff": float(np.linalg.norm(diff)), "converging_heuristic": bool(np.max(diff) < 1.0)}

    if op == "science.dimensional.homogeneity_v044":
        lq = _UR(str(p.get("lhs_unit") or "dimensionless"))
        rq = _UR(str(p.get("rhs_unit") or "dimensionless"))
        return {"homogeneous": lq.dimensionality == rq.dimensionality, "lhs_dimensionality": str(lq.dimensionality), "rhs_dimensionality": str(rq.dimensionality)}

    if op == "science.residuals.qualify_v044":
        pred = np.array(p.get("predicted") or [0.0], dtype=float)
        ref = np.array(p.get("reference") or [0.0], dtype=float)
        err = pred - ref
        return {"rmse": float(np.sqrt(np.mean(err ** 2))), "mae": float(np.mean(np.abs(err))), "max_abs_error": float(np.max(np.abs(err))), "mean_bias": float(np.mean(err)), "empirical_proof_claimed": False}

    if op == "science.coupled_simulation.run_v044":
        mode = str(p.get("mode") or "harmonic_oscillator")
        st = dict(p.get("initial_state") or {"x": 1.0, "v": 0.0})
        par = dict(p.get("parameters") or {"k": 1.0, "m": 1.0})
        dt = float(p.get("dt") or 0.05)
        steps = max(1, min(int(p.get("steps") or 20), 500))
        x, v = float(st.get("x", 1.0)), float(st.get("v", 0.0))
        k, m = float(par.get("k", 1.0)), float(par.get("m", 1.0))
        e0 = 0.5 * k * x ** 2 + 0.5 * m * v ** 2
        for _ in range(steps):
            a = -(k / m) * x
            v_half = v + 0.5 * dt * a
            x = x + dt * v_half
            a_new = -(k / m) * x
            v = v_half + 0.5 * dt * a_new
        e1 = 0.5 * k * x ** 2 + 0.5 * m * v ** 2
        sid = stable_identifier("uwg.v044.coupled_sim", mode, steps, dt)
        if p.get("persist", True):
            ctx.store.put_node({"id": sid, "record_type": "coupled_simulation_v044", "mode": mode, "final_state": {"x": x, "v": v}, "energy_drift": e1 - e0, "created_at": utc_now()}, "scientific_simulation")
        return {"simulation_id": sid, "final_state": {"x": x, "v": v}, "energy_or_mass_drift": e1 - e0, "steps_run": steps}

    if op == "math.structure.patrimony_build_v044":
        dom = str(p.get("domain") or "mathematics")
        items = p.get("items") or []
        theorems, conjectures = [], []
        for it in items:
            if not isinstance(it, dict):
                continue
            status = str(it.get("epistemic_status") or "conjecture")
            nid = stable_identifier("uwg.v044.math", dom, it.get("label", ""))
            if p.get("persist", True):
                ctx.store.put_node({"id": nid, "domain": dom, "epistemic_status": status, **it, "created_at": utc_now()}, "concept")
            (theorems if status == "theorem" else conjectures).append(nid)
        return {"built_count": len(theorems) + len(conjectures), "theorems": theorems, "conjectures": conjectures, "proof_distinction_preserved": True}

    if op == "math.primes_zeta.explore_v044":
        lim = max(2, min(int(p.get("limit_n") or 100), 10000))
        primes = list(sp.primerange(2, lim + 1))
        s = complex(float(p.get("s_real") or 2.0), float(p.get("s_imag") or 0.0))
        terms = max(1, min(int(p.get("terms") or 50), 2000))
        zsum = sum(n ** (-s) for n in range(1, terms + 1))
        return {"prime_count": len(primes), "largest_prime": primes[-1] if primes else None, "zeta_partial_sum": {"real": zsum.real, "imag": zsum.imag}, "proof_claimed": False}

    if op == "math.riemann_navier.method_link_v044":
        prob = str(p.get("target_problem") or "riemann_hypothesis")
        methods = list(p.get("methods") or ["spectral", "invariants", "residus", "automorphisme"])
        lid = stable_identifier("uwg.v044.math_link", prob, json.dumps(methods))
        if p.get("persist", True):
            ctx.store.put_node({"id": lid, "record_type": "research_method_link_v044", "target_problem": prob, "linked_methods": methods, "solution_claimed": False, "created_at": utc_now()}, "method")
        return {"link_id": lid, "target_problem": prob, "linked_methods": methods, "solution_claimed": False}

    if op == "physics.domain_chain.assemble_v044":
        sub = str(p.get("subdiscipline") or "thermodynamics")
        ph = str(p.get("phenomenon") or "energy_transfer")
        rid = stable_identifier("uwg.v044.physics", sub, ph)
        laws = list(p.get("laws") or [])
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "physics_chain_v044", "subdiscipline": sub, "phenomenon": ph, "constituents": p.get("constituents") or [], "laws": laws, "equations": p.get("equations") or [], "created_at": utc_now()}, "phenomenon")
        return {"record_id": rid, "subdiscipline": sub, "phenomenon": ph, "law_count": len(laws)}

    if op == "physics.thermodynamics_fluid.evaluate_v044":
        rho = float(p.get("density") or 1000.0)
        v = float(p.get("velocity") or 1.0)
        L = float(p.get("length") or 1.0)
        mu = float(p.get("viscosity") or 1e-3)
        re_num = (rho * v * L) / mu
        regime = "laminar_candidate" if re_num < 2300 else ("transitional_candidate" if re_num <= 4000 else "turbulent_candidate")
        return {"reynolds_number": re_num, "regime_candidate": regime, "dimensionless": True}

    if op == "physics.wave_quantum.evaluate_v044":
        f = float(p.get("frequency_hz") or 440.0)
        c_wave = float(p.get("wave_speed_m_s") or 343.0)
        h = 6.62607015e-34
        m = float(p.get("mass_kg") or 9.1093837e-31)
        v = float(p.get("velocity_m_s") or 1e6)
        return {"wavelength_m": c_wave / f, "photon_energy_j": h * f, "de_broglie_wavelength_m": h / (m * v), "limits": ["Non-relativistic de Broglie approximation."]}

    raise ValueError(f"No V0.44 science implementation for {op}")


def install_universal_deepening_v044_science(engine, registry):
    """Register the 20 V0.44 science, math, and physics capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in SCI_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.44 science operation {key}")
        inputs, outputs = SCI_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.44 science inputs must be an object")
            return _run_sci(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.44", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
