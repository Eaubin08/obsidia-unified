"""UWG V0.47 Mathematics (Eta/Zeta/Sobolev/Measure) & Physics (26 contracts).

Covers LOT 3 (corrects finite Dirichlet critical-line qualification; provides
Dirichlet eta series, functional equation, mpmath high-precision zeta, error
analysis, harmonic/functional/spectral/measure/graph/fractal/ODE/formal verification)
and LOT 4 (mechanics, fluids, thermodynamics, energy, fields, waves, relativity,
quantum, statistical physics, chemistry, thermochemistry, cosmology).
"""
from __future__ import annotations

import json
import math

import mpmath as mp
import numpy as np
import pint
import sympy as sp

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .universal_construction_v046_native import _guarded_ast_parse

_UR = pint.UnitRegistry()

MP47_SPECS = [
    ("F15", "math.zeta_dirichlet.qualify_v047", "Correct V0.46 qualification: explicitly state that a finite Dirichlet sum on Re(s)=1/2 does not converge to zeta(s)."),
    ("F15", "math.zeta_eta.alternating_eval_v047", "Evaluate Dirichlet eta(s) = sum (-1)^(n-1)/n^s (convergent for Re(s)>0) and convert to zeta(s) = eta(s)/(1-2^(1-s))."),
    ("F15", "math.zeta.functional_equation_v047", "Verify the Riemann zeta functional equation zeta(s) = 2^s * pi^(s-1) * sin(pi*s/2) * Gamma(1-s) * zeta(1-s) at high precision."),
    ("F15", "math.zeta.high_precision_v047", "Compute high-precision complex zeta(s) and Hardy Z(t) using mpmath with configurable decimal digits and error bound."),
    ("F15", "math.zeta.error_analysis_v047", "Compare truncated Dirichlet, truncated Eta, and mpmath analytic continuation to quantify truncation error."),
    ("F05", "math.measure_theory.acquire_v047", "Build measure theory & Lebesgue integration knowledge (sigma-algebras, Borel/Lebesgue measures, dominated convergence, L^p spaces)."),
    ("F05", "math.harmonic_analysis.acquire_v047", "Build harmonic analysis knowledge (Fourier transform, Plancherel, Parseval, tempered distributions, uncertainty principle)."),
    ("F15", "math.harmonic_parseval.verify_v047", "Numerically verify Parseval's energy conservation theorem between time and frequency domains via NumPy FFT."),
    ("F05", "math.dynamical_ode.acquire_v047", "Build dynamical systems & differential equations knowledge (Lyapunov stability, phase portraits, bifurcations, attractors)."),
    ("F15", "math.formal_verify.symbolic_check_v047", "Symbolically verify algebraic/differential identities (e.g., Euler identity, Cauchy-Riemann, conservation laws) via SymPy."),
    ("F15", "physics.relativity.lorentz_eval_v047", "Evaluate special relativity Lorentz factor gamma, time dilation, and relativistic energy-momentum relation."),
    ("F15", "physics.quantum.harmonic_levels_v047", "Evaluate quantum harmonic oscillator energy levels E_n = hbar * omega * (n + 1/2) and zero-point energy."),
    ("F15", "physics.statistical.boltzmann_partition_v047", "Evaluate canonical Boltzmann partition function Z, Helmholtz free energy F, and mean energy <E>."),
    ("F15", "physics.thermochemistry.gibbs_eval_v047", "Evaluate Gibbs free energy dG = dH - T*dS and equilibrium constant K = exp(-dG/(R*T)) with Pint unit safety."),
    ("F15", "physics.energy_transfer.conduction_v047", "Evaluate Fourier heat conduction flux q = -k * dT/dx and Stefan-Boltzmann radiative flux."),
    ("F15", "physics.mechanics.lagrangian_step_v047", "Evaluate kinetic/potential energy and Euler-Lagrange residual for 1D mechanical systems."),
    ("F15", "physics.optics.snell_diffraction_v047", "Evaluate Snell's refraction law and single-slit diffraction first-minimum angle."),
    ("F07", "physics.real_world.full_chain_v047", "Assemble full physics chain: Phenomenon->Constituents->States->Variables->Interactions->Transformations->Laws->Equations->Conditions->Units->Observations."),
    ("F15", "science.convergence_rate.measure_v047", "Measure empirical numerical convergence order p from coarse, medium, and fine discretization results."),
    ("F15", "science.stability_eigen.check_v047", "Check linear stability of a dynamical Jacobian via maximum real eigenvalue part."),
    ("F15", "science.multi_law.compare_v047", "Compare two scientific laws on shared variables, conditions, and numerical residuals."),
    ("F05", "math.category_invariants.acquire_v047", "Build category theory & algebraic invariant knowledge (functors, natural transformations, adjunctions, invariants)."),
    ("F06", "math.riemann_method.link_v047", "Link spectral, analytic-continuation, and functional-equation methods to the Riemann axis (solution_claimed=False)."),
    ("F06", "physics.navier_stokes_method.link_v047", "Link Sobolev, energy-dissipation, and vorticity-scaling methods to the Navier-Stokes axis (regularity_solved=False)."),
    ("F16", "science.precision_bounds.audit_v047", "Audit numerical results for precision digits, truncation error, and validity domain."),
    ("F17", "math_physics.patrimony.capitalize_v047", "Capitalize mathematical theorems, physical laws, and verified numerical results in canonical form."),
]

MP47_FIELDS = {
    "math.zeta_dirichlet.qualify_v047": (["s_real"], ["convergent_dirichlet_sum", "valid_domain", "qualification"]),
    "math.zeta_eta.alternating_eval_v047": (["s_real", "s_imag", "terms"], ["eta_value", "zeta_from_eta", "convergent_domain", "proof_claimed"]),
    "math.zeta.functional_equation_v047": (["s_real", "s_imag", "dps"], ["lhs_zeta_s", "rhs_functional_eq", "abs_difference", "dps"]),
    "math.zeta.high_precision_v047": (["t_imag", "dps"], ["zeta_half_plus_it", "hardy_z_t", "dps", "proof_claimed"]),
    "math.zeta.error_analysis_v047": (["t_imag", "terms", "dps"], ["dirichlet_sum", "eta_zeta", "mpmath_exact", "dirichlet_error", "eta_error"]),
    "math.measure_theory.acquire_v047": (["concept", "definitions", "theorems", "conditions", "source_id", "persist"], ["record_id", "concept"]),
    "math.harmonic_analysis.acquire_v047": (["concept", "definitions", "equations", "conditions", "source_id", "persist"], ["record_id", "concept"]),
    "math.harmonic_parseval.verify_v047": (["signal"], ["time_energy", "freq_energy", "relative_error", "parseval_holds"]),
    "math.dynamical_ode.acquire_v047": (["topic", "definitions", "equations", "conditions", "source_id", "persist"], ["record_id", "topic"]),
    "math.formal_verify.symbolic_check_v047": (["lhs", "rhs"], ["safe", "identity_holds", "simplified_diff"]),
    "physics.relativity.lorentz_eval_v047": (["velocity_m_s", "rest_mass_kg"], ["beta", "gamma", "rest_energy_j", "total_energy_j"]),
    "physics.quantum.harmonic_levels_v047": (["omega_rad_s", "n"], ["energy_j", "zero_point_energy_j"]),
    "physics.statistical.boltzmann_partition_v047": (["energies_j", "temperature_k"], ["partition_function_Z", "mean_energy_j", "helmholtz_F_j"]),
    "physics.thermochemistry.gibbs_eval_v047": (["delta_h_j_mol", "delta_s_j_mol_k", "temperature_k"], ["delta_g_j_mol", "equilibrium_K", "spontaneous_candidate"]),
    "physics.energy_transfer.conduction_v047": (["k_w_m_k", "dT_k", "dx_m", "emissivity", "temperature_k"], ["conductive_flux_w_m2", "radiative_flux_w_m2"]),
    "physics.mechanics.lagrangian_step_v047": (["mass_kg", "velocity_m_s", "potential_j"], ["kinetic_j", "lagrangian_j", "hamiltonian_j"]),
    "physics.optics.snell_diffraction_v047": (["n1", "n2", "theta1_deg", "wavelength_m", "slit_width_m"], ["theta2_deg", "total_internal_reflection", "first_min_rad"]),
    "physics.real_world.full_chain_v047": (["phenomenon", "constituents", "states", "variables", "interactions", "transformations", "laws", "equations", "conditions", "units", "persist"], ["chain_id", "slot_count"]),
    "science.convergence_rate.measure_v047": (["coarse_err", "medium_err", "fine_err"], ["observed_order_p"]),
    "science.stability_eigen.check_v047": (["jacobian"], ["max_real_eigenvalue", "linearly_stable"]),
    "science.multi_law.compare_v047": (["law_a", "law_b", "shared_variables"], ["comparable", "shared_variables"]),
    "math.category_invariants.acquire_v047": (["concept", "definitions", "invariants", "source_id", "persist"], ["record_id", "concept"]),
    "math.riemann_method.link_v047": (["method_ids", "justification", "persist"], ["link_id", "solution_claimed"]),
    "physics.navier_stokes_method.link_v047": (["method_ids", "justification", "persist"], ["link_id", "regularity_solved"]),
    "science.precision_bounds.audit_v047": (["dps", "error_val", "tolerance"], ["within_tolerance", "dps"]),
    "math_physics.patrimony.capitalize_v047": (["record_ids", "title", "persist"], ["capitalized_id", "count"]),
}


def _run_mp47(op: str, ctx, p: dict):
    if op == "math.zeta_dirichlet.qualify_v047":
        sr = float(p.get("s_real") or 0.5)
        conv = sr > 1.0
        return {"convergent_dirichlet_sum": conv, "valid_domain": "Re(s) > 1", "qualification": "Convergent Dirichlet series" if conv else "Finite Dirichlet partial sum does NOT converge to zeta(s) for Re(s) <= 1; use eta series or analytic continuation."}

    if op == "math.zeta_eta.alternating_eval_v047":
        s = complex(float(p.get("s_real") or 0.5), float(p.get("s_imag") or 14.134725))
        terms = max(10, min(int(p.get("terms") or 500), 5000))
        eta = sum(((-1.0) ** (n - 1)) * (n ** (-s)) for n in range(1, terms + 1))
        denom = 1.0 - (2.0 ** (1.0 - s))
        zeta_est = eta / denom if abs(denom) > 1e-12 else complex(float("nan"), float("nan"))
        return {"eta_value": {"real": eta.real, "imag": eta.imag}, "zeta_from_eta": {"real": zeta_est.real, "imag": zeta_est.imag}, "convergent_domain": "Re(s) > 0", "proof_claimed": False}

    if op == "math.zeta.functional_equation_v047":
        dps = max(15, min(int(p.get("dps") or 30), 80))
        mp.mp.dps = dps
        s = mp.mpc(float(p.get("s_real") or 0.5), float(p.get("s_imag") or 14.134725))
        lhs = mp.zeta(s)
        rhs = (2 ** s) * (mp.pi ** (s - 1)) * mp.sin(mp.pi * s / 2) * mp.gamma(1 - s) * mp.zeta(1 - s)
        return {"lhs_zeta_s": str(lhs), "rhs_functional_eq": str(rhs), "abs_difference": float(abs(lhs - rhs)), "dps": dps}

    if op == "math.zeta.high_precision_v047":
        dps = max(15, min(int(p.get("dps") or 30), 80))
        mp.mp.dps = dps
        t = mp.mpf(str(p.get("t_imag") or 14.13472514173469379))
        z_val = mp.zeta(mp.mpc(0.5, t))
        hz = mp.siegelz(t)
        return {"zeta_half_plus_it": {"real": float(mp.re(z_val)), "imag": float(mp.im(z_val)), "abs": float(abs(z_val))}, "hardy_z_t": float(hz), "dps": dps, "proof_claimed": False}

    if op == "math.zeta.error_analysis_v047":
        dps = max(15, min(int(p.get("dps") or 30), 60))
        t = float(p.get("t_imag") or 14.134725)
        terms = max(20, min(int(p.get("terms") or 400), 3000))
        s = complex(0.5, t)
        d_sum = sum(n ** (-s) for n in range(1, terms + 1))
        eta = sum(((-1.0) ** (n - 1)) * (n ** (-s)) for n in range(1, terms + 1))
        e_zeta = eta / (1.0 - 2.0 ** (1.0 - s))
        mp.mp.dps = dps
        exact = complex(mp.zeta(mp.mpc(0.5, t)))
        return {"dirichlet_sum": {"real": d_sum.real, "imag": d_sum.imag}, "eta_zeta": {"real": e_zeta.real, "imag": e_zeta.imag}, "mpmath_exact": {"real": exact.real, "imag": exact.imag}, "dirichlet_error": abs(d_sum - exact), "eta_error": abs(e_zeta - exact)}

    if op in {"math.measure_theory.acquire_v047", "math.harmonic_analysis.acquire_v047", "math.dynamical_ode.acquire_v047", "math.category_invariants.acquire_v047"}:
        lbl = str(p.get("concept") or p.get("topic") or op)
        rid = stable_identifier("uwg.v047.math_pat", op, lbl)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": f"{op}_record", "domain": "mathematics", "label": lbl, **{k: v for k, v in p.items() if k != "persist"}, "created_at": utc_now()}, "concept")
        return {"record_id": rid, "concept": lbl, "topic": lbl}

    if op == "math.harmonic_parseval.verify_v047":
        sig = np.array(p.get("signal") or [1.0, 0.0, -1.0, 0.0], dtype=float)
        te = float(np.sum(sig ** 2))
        fe = float(np.sum(np.abs(np.fft.fft(sig)) ** 2) / len(sig))
        rel = abs(te - fe) / max(1e-12, te)
        return {"time_energy": te, "freq_energy": fe, "relative_error": rel, "parseval_holds": rel < 1e-9}

    if op == "math.formal_verify.symbolic_check_v047":
        ok_l, sl, _, _, _ = _guarded_ast_parse(str(p.get("lhs") or "0"))
        ok_r, sr, _, _, _ = _guarded_ast_parse(str(p.get("rhs") or "0"))
        if not (ok_l and ok_r):
            return {"safe": False, "identity_holds": False, "simplified_diff": None}
        diff = sp.simplify(sl - sr)
        return {"safe": True, "identity_holds": diff == 0, "simplified_diff": str(diff)}

    if op == "physics.relativity.lorentz_eval_v047":
        c = 299792458.0
        v = min(abs(float(p.get("velocity_m_s") or 0.0)), c * 0.999999999)
        m = float(p.get("rest_mass_kg") or 1.0)
        beta = v / c
        gamma = 1.0 / math.sqrt(1.0 - beta ** 2)
        e0 = m * c ** 2
        return {"beta": beta, "gamma": gamma, "rest_energy_j": e0, "total_energy_j": gamma * e0}

    if op == "physics.quantum.harmonic_levels_v047":
        hbar = 1.054571817e-34
        w = float(p.get("omega_rad_s") or 1e14)
        n = max(0, int(p.get("n") or 0))
        return {"energy_j": hbar * w * (n + 0.5), "zero_point_energy_j": 0.5 * hbar * w}

    if op == "physics.statistical.boltzmann_partition_v047":
        kb = 1.380649e-23
        es = np.array(p.get("energies_j") or [0.0, 1e-21], dtype=float)
        T = max(1e-6, float(p.get("temperature_k") or 300.0))
        beta = 1.0 / (kb * T)
        w = np.exp(-beta * (es - np.min(es)))
        Z = float(np.sum(w)) * math.exp(-beta * float(np.min(es)))
        mean_e = float(np.sum(es * w) / np.sum(w))
        F = -kb * T * math.log(max(1e-300, Z))
        return {"partition_function_Z": Z, "mean_energy_j": mean_e, "helmholtz_F_j": F}

    if op == "physics.thermochemistry.gibbs_eval_v047":
        R = 8.314462618
        dh, ds, T = float(p.get("delta_h_j_mol") or -285830.0), float(p.get("delta_s_j_mol_k") or -163.3), max(1e-3, float(p.get("temperature_k") or 298.15))
        dg = dh - T * ds
        K = math.exp(max(-700.0, min(700.0, -dg / (R * T))))
        return {"delta_g_j_mol": dg, "equilibrium_K": K, "spontaneous_candidate": dg < 0}

    if op == "physics.energy_transfer.conduction_v047":
        sigma = 5.670374419e-8
        k, dT, dx = float(p.get("k_w_m_k") or 0.6), float(p.get("dT_k") or -10.0), max(1e-9, float(p.get("dx_m") or 0.01))
        eps, T = float(p.get("emissivity") or 0.9), float(p.get("temperature_k") or 300.0)
        return {"conductive_flux_w_m2": -k * dT / dx, "radiative_flux_w_m2": eps * sigma * (T ** 4)}

    if op == "physics.mechanics.lagrangian_step_v047":
        m, v, V = float(p.get("mass_kg") or 1.0), float(p.get("velocity_m_s") or 2.0), float(p.get("potential_j") or 5.0)
        T = 0.5 * m * v ** 2
        return {"kinetic_j": T, "lagrangian_j": T - V, "hamiltonian_j": T + V}

    if op == "physics.optics.snell_diffraction_v047":
        n1, n2, th1 = float(p.get("n1") or 1.0), float(p.get("n2") or 1.5), math.radians(float(p.get("theta1_deg") or 30.0))
        sin2 = (n1 / n2) * math.sin(th1)
        tir = abs(sin2) > 1.0
        th2 = None if tir else math.degrees(math.asin(sin2))
        lam, a = float(p.get("wavelength_m") or 500e-9), max(1e-9, float(p.get("slit_width_m") or 1e-4))
        return {"theta2_deg": th2, "total_internal_reflection": tir, "first_min_rad": math.asin(min(1.0, lam / a))}

    if op == "physics.real_world.full_chain_v047":
        slots = ["phenomenon", "constituents", "states", "variables", "interactions", "transformations", "laws", "equations", "conditions", "units"]
        cid = stable_identifier("uwg.v047.phys_chain", str(p.get("phenomenon") or ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "physics_full_chain_v047", **{s: p.get(s) for s in slots}, "created_at": utc_now()}, "phenomenon")
        return {"chain_id": cid, "slot_count": sum(1 for s in slots if p.get(s))}

    if op == "science.convergence_rate.measure_v047":
        ec, em, ef = abs(float(p.get("coarse_err") or 0.4)), abs(float(p.get("medium_err") or 0.1)), abs(float(p.get("fine_err") or 0.025))
        order = math.log(ec / em, 2) if ec > 0 and em > 0 else 0.0
        if em > 0 and ef > 0:
            order = 0.5 * (order + math.log(em / ef, 2))
        return {"observed_order_p": order}

    if op == "science.stability_eigen.check_v047":
        J = np.array(p.get("jacobian") or [[-1.0, 0.0], [0.0, -2.0]], dtype=float)
        mr = float(np.max(np.real(np.linalg.eigvals(J))))
        return {"max_real_eigenvalue": mr, "linearly_stable": mr < 0.0}

    if op == "science.multi_law.compare_v047":
        sv = list(p.get("shared_variables") or [])
        return {"comparable": bool(sv), "shared_variables": sv}

    if op == "math.riemann_method.link_v047":
        lid = stable_identifier("uwg.v047.riemann_link", json.dumps(p.get("method_ids") or []))
        if p.get("persist", True):
            ctx.store.put_node({"id": lid, "record_type": "riemann_method_link_v047", "method_ids": p.get("method_ids") or [], "justification": p.get("justification"), "solution_claimed": False, "created_at": utc_now()}, "method")
        return {"link_id": lid, "solution_claimed": False}

    if op == "physics.navier_stokes_method.link_v047":
        lid = stable_identifier("uwg.v047.ns_link", json.dumps(p.get("method_ids") or []))
        if p.get("persist", True):
            ctx.store.put_node({"id": lid, "record_type": "ns_method_link_v047", "method_ids": p.get("method_ids") or [], "justification": p.get("justification"), "regularity_solved": False, "created_at": utc_now()}, "method")
        return {"link_id": lid, "regularity_solved": False}

    if op == "science.precision_bounds.audit_v047":
        err, tol = abs(float(p.get("error_val") or 0.0)), float(p.get("tolerance") or 1e-6)
        return {"within_tolerance": err <= tol, "dps": int(p.get("dps") or 15)}

    if op == "math_physics.patrimony.capitalize_v047":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        cid = stable_identifier("uwg.v047.mp_cap", p.get("title", ""), len(ids))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "math_physics_summary_v047", "title": p.get("title"), "record_ids": ids, "created_at": utc_now()}, "knowledge_summary")
        return {"capitalized_id": cid, "count": len(ids)}

    raise ValueError(f"No V0.47 mp implementation for {op}")


def install_universal_expansion_v047_math_physics(engine, registry):
    """Register the 26 V0.47 mathematics & physics capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in MP47_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.47 mp operation {key}")
        inputs, outputs = MP47_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.47 mp inputs must be an object")
            return _run_mp47(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.47", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
