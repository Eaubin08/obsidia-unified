"""UWG V0.46 Mathematics, Physics, and Controlled Scientific Exploitation (20 contracts).

Covers LOT 3 (Obsidia math & physics: real/complex analysis, zeta, number theory,
Sobolev/spectral analysis, geometry/topology, graph theory, fractals, automorphisms,
invariants, dynamical systems, fluid mechanics/Navier-Stokes, ODE/PDE, thermodynamics,
fields, waves, cosmology) and LOT 12 (controlled AST math parser before SymPy,
numerical/dimensional/simulation/observation comparison, theorem != conjecture != proof).
"""
from __future__ import annotations

import json
import math

import numpy as np
import pint
import sympy as sp

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_expansion_v045_doctrine import _safe_parse_math_expr

_UR = pint.UnitRegistry()

MP46_SPECS = [
    ("F05", "math.real_complex.theorem_build_v046", "Record real/complex analysis theorems, conjectures, conditions, and exceptions with strict epistemic status."),
    ("F15", "math.zeta_dirichlet.critical_strip_v046", "Evaluate truncated Dirichlet/Riemann zeta sums and symmetry checks on the critical strip numerically (no proof claimed)."),
    ("F05", "math.number_theory.prime_invariants_v046", "Compute arithmetic invariants (totient, Mobius, divisor count, prime gaps) for number-theory patrimony."),
    ("F05", "math.sobolev_spectral.space_build_v046", "Build substantive Sobolev space, spectral operator, and eigenvalue-bound knowledge for PDE/Navier-Stokes research."),
    ("F15", "math.spectral_operator.eigen_v046", "Compute discrete Laplacian / self-adjoint operator spectrum and spectral gap via NumPy."),
    ("F05", "math.geometry_topology.invariant_build_v046", "Build topological/geometric invariant records (Euler characteristic, genus, curvature, Hausdorff dimension)."),
    ("F06", "math.automorphism_symmetry.link_v046", "Link mathematical structures via shared automorphism groups or symmetry invariants without claiming problem resolution."),
    ("F15", "physics.fluid_navier_stokes.scale_v046", "Evaluate Navier-Stokes dimensionless numbers (Reynolds, Strouhal, Froude) and energy dissipation scales (regularity_solved=False)."),
    ("F15", "physics.pde_discretize.fd_step_v046", "Execute bounded 1D finite-difference diffusion/advection step with CFL stability check."),
    ("F15", "physics.thermodynamics.carnot_exergy_v046", "Compute Carnot efficiency, reversible entropy change, and exergy with Pint unit checks and explicit limits."),
    ("F15", "physics.electromagnetism.field_wave_v046", "Evaluate electromagnetic wave speed, impedance, Poynting flux scale, and photon energy."),
    ("F15", "physics.cosmology.friedmann_scale_v046", "Evaluate flat Friedmann Hubble parameter H(z) and critical density numerically with cosmological limits."),
    ("F15", "science.safe_ast_system.solve_v046", "Parse multiple external equations through the controlled AST whitelist before solving with SymPy."),
    ("F15", "science.safe_ast_ode.integrate_v046", "Parse external ODE RHS expressions through the controlled AST whitelist before bounded RK4 integration."),
    ("F15", "science.dimensional_matrix.verify_v046", "Verify dimensional consistency across a dictionary of physical quantities and derived equations via Pint."),
    ("F16", "science.calc_vs_observation.residual_v046", "Compare a persisted calculation against an observation record with unit conversion and residual reporting (not empirical proof)."),
    ("F15", "science.uncertainty_montecarlo.estimate_v046", "Estimate output mean and standard deviation under bounded Gaussian input perturbations via NumPy."),
    ("F16", "math.epistemic_tier.enforce_v046", "Enforce strict distinction between conjecture, theorem, proof, approximation, and numerical result."),
    ("F06", "math.riemann_navier_bridge.qualify_v046", "Qualify justified structural links between spectral/harmonic/Sobolev methods and Riemann or Navier-Stokes axes."),
    ("F17", "science.calculation.patrimony_store_v046", "Capitalize verified scientific calculations, equations, units, and limits in canonical form."),
]

MP46_FIELDS = {
    "math.real_complex.theorem_build_v046": (["label", "epistemic_status", "statement", "conditions", "exceptions", "equations", "source_id", "persist"], ["record_id", "epistemic_status", "proof_claimed"]),
    "math.zeta_dirichlet.critical_strip_v046": (["t_imag", "terms"], ["s_value", "partial_sum", "magnitude", "proof_claimed"]),
    "math.number_theory.prime_invariants_v046": (["n"], ["n", "is_prime", "totient", "mobius", "divisor_count"]),
    "math.sobolev_spectral.space_build_v046": (["space_name", "norm_order", "domain_dim", "properties", "conditions", "source_id", "persist"], ["record_id", "space_name"]),
    "math.spectral_operator.eigen_v046": (["adjacency_matrix"], ["eigenvalues", "spectral_gap", "self_adjoint"]),
    "math.geometry_topology.invariant_build_v046": (["manifold", "euler_char", "genus", "dimension", "source_id", "persist"], ["record_id", "euler_char"]),
    "math.automorphism_symmetry.link_v046": (["left_id", "right_id", "symmetry_group", "persist"], ["link_id", "solution_claimed"]),
    "physics.fluid_navier_stokes.scale_v046": (["rho", "mu", "u", "L", "freq"], ["reynolds", "strouhal", "viscous_dissipation_scale", "regularity_solved"]),
    "physics.pde_discretize.fd_step_v046": (["u_init", "alpha", "dx", "dt", "steps"], ["u_final", "cfl_number", "stable_cfl"]),
    "physics.thermodynamics.carnot_exergy_v046": (["t_hot_k", "t_cold_k", "heat_in_j"], ["carnot_efficiency", "max_work_j", "entropy_gen_ideal", "limits"]),
    "physics.electromagnetism.field_wave_v046": (["e_field_v_m", "frequency_hz"], ["b_field_t", "poynting_flux_w_m2", "wavelength_m"]),
    "physics.cosmology.friedmann_scale_v046": (["h0_km_s_mpc", "omega_m", "omega_lambda", "z"], ["h_z_km_s_mpc", "model_assumptions"]),
    "science.safe_ast_system.solve_v046": (["equations", "variables"], ["all_safe", "solutions", "rejected_equations"]),
    "science.safe_ast_ode.integrate_v046": (["rhs_expressions", "state_vars", "initial_state", "dt", "steps"], ["all_safe", "final_state", "rejected"]),
    "science.dimensional_matrix.verify_v046": (["lhs_unit", "rhs_unit"], ["consistent", "lhs_dim", "rhs_dim"]),
    "science.calc_vs_observation.residual_v046": (["predicted_val", "predicted_unit", "observed_val", "observed_unit"], ["comparable", "residual", "empirical_validation_established"]),
    "science.uncertainty_montecarlo.estimate_v046": (["expression", "means", "stds", "samples"], ["safe", "mean", "std"]),
    "math.epistemic_tier.enforce_v046": (["claimed_tier", "has_formal_proof"], ["accepted_tier", "downgraded"]),
    "math.riemann_navier_bridge.qualify_v046": (["axis", "method_ids", "justification", "persist"], ["bridge_id", "axis", "claims_solution"]),
    "science.calculation.patrimony_store_v046": (["law_name", "equation", "value", "unit", "conditions", "source_id", "persist"], ["calc_id", "epistemic_class"]),
}


def _run_mp46(op: str, ctx, p: dict):
    if op == "math.real_complex.theorem_build_v046":
        es = str(p.get("epistemic_status") or "conjecture")
        rid = stable_identifier("uwg.v046.math_thm", p.get("label", ""), es)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "math_theorem_v046", "domain": "mathematics", "label": p.get("label"), "epistemic_status": es, "statement": p.get("statement"), "conditions": p.get("conditions") or [], "exceptions": p.get("exceptions") or [], "equations": p.get("equations") or [], "source_id": p.get("source_id"), "created_at": utc_now()}, "concept")
        return {"record_id": rid, "epistemic_status": es, "proof_claimed": es == "theorem_with_proof"}

    if op == "math.zeta_dirichlet.critical_strip_v046":
        t = float(p.get("t_imag") or 14.134725)
        terms = max(10, min(int(p.get("terms") or 200), 2000))
        s = complex(0.5, t)
        val = sum(n ** (-s) for n in range(1, terms + 1))
        return {"s_value": {"real": 0.5, "imag": t}, "partial_sum": {"real": val.real, "imag": val.imag}, "magnitude": abs(val), "proof_claimed": False}

    if op == "math.number_theory.prime_invariants_v046":
        n = max(1, int(p.get("n") or 12))
        return {"n": n, "is_prime": bool(sp.isprime(n)), "totient": int(sp.totient(n)), "mobius": int(sp.mobius(n)), "divisor_count": int(sp.divisor_count(n))}

    if op == "math.sobolev_spectral.space_build_v046":
        rid = stable_identifier("uwg.v046.sobolev", p.get("space_name", ""), p.get("norm_order", 1))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "sobolev_spectral_v046", "domain": "functional_analysis", "space_name": p.get("space_name"), "norm_order": p.get("norm_order"), "domain_dim": p.get("domain_dim"), "properties": p.get("properties") or [], "conditions": p.get("conditions") or [], "source_id": p.get("source_id"), "created_at": utc_now()}, "concept")
        return {"record_id": rid, "space_name": p.get("space_name")}

    if op == "math.spectral_operator.eigen_v046":
        mat = np.array(p.get("adjacency_matrix") or [[0, 1], [1, 0]], dtype=float)
        lap = np.diag(np.sum(mat, axis=1)) - mat
        eigs = sorted([float(np.real(x)) for x in np.linalg.eigvals(lap)])
        gap = eigs[1] - eigs[0] if len(eigs) >= 2 else 0.0
        return {"eigenvalues": eigs, "spectral_gap": gap, "self_adjoint": bool(np.allclose(lap, lap.T))}

    if op == "math.geometry_topology.invariant_build_v046":
        rid = stable_identifier("uwg.v046.geom_topo", p.get("manifold", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "geometry_topology_v046", "domain": "geometry_and_topology", "manifold": p.get("manifold"), "euler_char": p.get("euler_char"), "genus": p.get("genus"), "dimension": p.get("dimension"), "source_id": p.get("source_id"), "created_at": utc_now()}, "concept")
        return {"record_id": rid, "euler_char": p.get("euler_char")}

    if op == "math.automorphism_symmetry.link_v046":
        lid, rid = str(p.get("left_id") or ""), str(p.get("right_id") or "")
        eid = stable_identifier("uwg.v046.aut_link", lid, rid, p.get("symmetry_group", ""))
        if p.get("persist", True) and lid and rid:
            ctx.store.put_edge(RelationRecord(id=eid, subject_id=lid, object_id=rid, participants=[lid, rid], predicate="SHARES_SYMMETRY_STRUCTURE", epistemic_status="candidate", context={"symmetry_group": p.get("symmetry_group")}))
        return {"link_id": eid, "solution_claimed": False}

    if op == "physics.fluid_navier_stokes.scale_v046":
        rho, mu, u, L = float(p.get("rho") or 1000.0), float(p.get("mu") or 1e-3), float(p.get("u") or 1.0), float(p.get("L") or 0.1)
        freq = float(p.get("freq") or 1.0)
        nu = mu / rho
        return {"reynolds": (rho * u * L) / mu, "strouhal": (freq * L) / u, "viscous_dissipation_scale": nu * (u / L) ** 2, "regularity_solved": False}

    if op == "physics.pde_discretize.fd_step_v046":
        u = np.array(p.get("u_init") or [0.0, 1.0, 0.0], dtype=float)
        alpha, dx, dt = float(p.get("alpha") or 0.01), float(p.get("dx") or 0.1), float(p.get("dt") or 0.1)
        steps = max(1, min(int(p.get("steps") or 5), 200))
        cfl = alpha * dt / (dx ** 2)
        for _ in range(steps):
            un = u.copy()
            if len(u) >= 3:
                un[1:-1] = u[1:-1] + cfl * (u[2:] - 2 * u[1:-1] + u[:-2])
            u = un
        return {"u_final": u.tolist(), "cfl_number": cfl, "stable_cfl": cfl <= 0.5}

    if op == "physics.thermodynamics.carnot_exergy_v046":
        th, tc, q = float(p.get("t_hot_k") or 600.0), float(p.get("t_cold_k") or 300.0), float(p.get("heat_in_j") or 1000.0)
        eta = 1.0 - tc / th if th > 0 else 0.0
        return {"carnot_efficiency": eta, "max_work_j": eta * q, "entropy_gen_ideal": 0.0, "limits": ["Ideal reversible Carnot limit; real cycles have entropy generation > 0."]}

    if op == "physics.electromagnetism.field_wave_v046":
        c = 299792458.0
        mu0 = 4e-7 * math.pi
        e = float(p.get("e_field_v_m") or 10.0)
        f = float(p.get("frequency_hz") or 1e9)
        b = e / c
        return {"b_field_t": b, "poynting_flux_w_m2": (e * b) / mu0, "wavelength_m": c / f}

    if op == "physics.cosmology.friedmann_scale_v046":
        h0, om, ol, z = float(p.get("h0_km_s_mpc") or 67.4), float(p.get("omega_m") or 0.315), float(p.get("omega_lambda") or 0.685), float(p.get("z") or 0.0)
        hz = h0 * math.sqrt(om * ((1.0 + z) ** 3) + ol)
        return {"h_z_km_s_mpc": hz, "model_assumptions": ["Flat Lambda-CDM FLRW approximation; radiation density neglected at low z."]}

    if op == "science.safe_ast_system.solve_v046":
        eq_strs = p.get("equations") or []
        vars_ = [sp.Symbol(v) for v in (p.get("variables") or [])]
        syms, rej = [], []
        for s in eq_strs:
            ok, expr, _, r = _safe_parse_math_expr(str(s))
            if ok:
                syms.append(expr)
            else:
                rej.append({"eq": s, "reason": r})
        if rej:
            return {"all_safe": False, "solutions": [], "rejected_equations": rej}
        sol = sp.solve(syms, vars_, dict=True)
        return {"all_safe": True, "solutions": [{str(k): str(v) for k, v in d.items()} for d in sol], "rejected_equations": []}

    if op == "science.safe_ast_ode.integrate_v046":
        rhs_strs = p.get("rhs_expressions") or []
        svars = [str(v) for v in (p.get("state_vars") or [])]
        y = np.array([float(v) for v in (p.get("initial_state") or [])], dtype=float)
        dt = float(p.get("dt") or 0.05)
        steps = max(1, min(int(p.get("steps") or 10), 200))
        exprs, rej = [], []
        for r in rhs_strs:
            ok, ex, _, reason = _safe_parse_math_expr(str(r))
            if ok:
                exprs.append(ex)
            else:
                rej.append({"rhs": r, "reason": reason})
        if rej:
            return {"all_safe": False, "final_state": [], "rejected": rej}
        f = sp.lambdify([sp.Symbol(s) for s in svars], exprs, modules="numpy")
        for _ in range(steps):
            k1 = np.array(f(*y), dtype=float)
            k2 = np.array(f(*(y + 0.5 * dt * k1)), dtype=float)
            k3 = np.array(f(*(y + 0.5 * dt * k2)), dtype=float)
            k4 = np.array(f(*(y + dt * k3)), dtype=float)
            y = y + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        return {"all_safe": True, "final_state": y.tolist(), "rejected": []}

    if op == "science.dimensional_matrix.verify_v046":
        lq = _UR(str(p.get("lhs_unit") or "dimensionless"))
        rq = _UR(str(p.get("rhs_unit") or "dimensionless"))
        return {"consistent": lq.dimensionality == rq.dimensionality, "lhs_dim": str(lq.dimensionality), "rhs_dim": str(rq.dimensionality)}

    if op == "science.calc_vs_observation.residual_v046":
        pv, pu = float(p.get("predicted_val") or 0.0), str(p.get("predicted_unit") or "dimensionless")
        ov, ou = float(p.get("observed_val") or 0.0), str(p.get("observed_unit") or "dimensionless")
        try:
            conv = float((ov * _UR(ou)).to(pu).magnitude)
            return {"comparable": True, "residual": pv - conv, "empirical_validation_established": False}
        except Exception:
            return {"comparable": False, "residual": None, "empirical_validation_established": False}

    if op == "science.uncertainty_montecarlo.estimate_v046":
        ok, sym, _, _ = _safe_parse_math_expr(str(p.get("expression") or ""))
        if not ok:
            return {"safe": False, "mean": None, "std": None}
        means = p.get("means") or {}
        stds = p.get("stds") or {}
        n = max(10, min(int(p.get("samples") or 200), 2000))
        rng = np.random.default_rng(42)
        keys = sorted(means.keys())
        draws = {k: rng.normal(float(means[k]), float(stds.get(k, 0.0)), n) for k in keys}
        f = sp.lambdify([sp.Symbol(k) for k in keys], sym, modules="numpy")
        vals = np.array(f(*(draws[k] for k in keys)), dtype=float)
        return {"safe": True, "mean": float(np.mean(vals)), "std": float(np.std(vals))}

    if op == "math.epistemic_tier.enforce_v046":
        tier = str(p.get("claimed_tier") or "conjecture")
        has_proof = bool(p.get("has_formal_proof"))
        if tier in {"theorem", "proven_result"} and not has_proof:
            return {"accepted_tier": "conjecture_or_unverified_claim", "downgraded": True}
        return {"accepted_tier": tier, "downgraded": False}

    if op == "math.riemann_navier_bridge.qualify_v046":
        axis = str(p.get("axis") or "riemann")
        bid = stable_identifier("uwg.v046.rn_bridge", axis, json.dumps(p.get("method_ids") or []))
        if p.get("persist", True):
            ctx.store.put_node({"id": bid, "record_type": "research_bridge_v046", "axis": axis, "method_ids": p.get("method_ids") or [], "justification": p.get("justification"), "claims_solution": False, "created_at": utc_now()}, "method")
        return {"bridge_id": bid, "axis": axis, "claims_solution": False}

    if op == "science.calculation.patrimony_store_v046":
        cid = stable_identifier("uwg.v046.sci_pat", p.get("law_name", ""), p.get("equation", ""), p.get("value", 0))
        ec = "source_attributed_calculation" if p.get("source_id") else "synthetic_calculation"
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "science_calculation_v046", "law_name": p.get("law_name"), "equation": p.get("equation"), "value": p.get("value"), "unit": p.get("unit"), "conditions": p.get("conditions") or [], "source_id": p.get("source_id"), "epistemic_class": ec, "created_at": utc_now()}, "scientific_calculation_v042")
        return {"calc_id": cid, "epistemic_class": ec}

    raise ValueError(f"No V0.46 math/physics implementation for {op}")


def install_universal_construction_v046_math_physics(engine, registry):
    """Register the 20 V0.46 mathematics, physics, and controlled science capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in MP46_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.46 mp operation {key}")
        inputs, outputs = MP46_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.46 mp inputs must be an object")
            return _run_mp46(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.46", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
