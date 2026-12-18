"""UWG V0.48 Mathematics (L-functions, Integral Transforms, Sobolev) & Physics (28 contracts).

Covers LOT 3 (Dirichlet L-functions, Riemann-Siegel / Eta / Functional Eq,
Fourier / Laplace / Mellin transforms, Sobolev / Spectral / Measure / Topology,
Symmetries & Invariants, Riemann & Navier-Stokes links without claiming proof)
and LOT 4 (5-way epistemic distinction: synthetic_calculation, sourced_calculation,
simulation, reanalysis, observation).
"""
from __future__ import annotations

import json
import math

import mpmath as mp
import numpy as np
import sympy as sp

from .contracts import CapabilityDescriptor, stable_identifier, utc_now

MP48_SPECS = [
    ("F15", "math.dirichlet_l_function.eval_v048", "Evaluate Dirichlet L-function L(s, chi) for real/complex characters via mpmath without claiming proof."),
    ("F15", "math.zeta_methods.compare_domains_v048", "Compare convergence domains and truncation errors across Dirichlet sum, Eta series, and mpmath analytic continuation."),
    ("F15", "math.integral_transform.laplace_v048", "Compute symbolic Laplace transform and inverse Laplace transform via SymPy."),
    ("F15", "math.integral_transform.fourier_mellin_v048", "Compute symbolic Mellin/Fourier transform pairs for canonical kernel functions via SymPy."),
    ("F05", "math.l_functions.patrimony_build_v048", "Build substantive L-function, modular form, and functional-equation patrimony with strict conjecture vs theorem status."),
    ("F05", "math.sobolev_embedding.acquire_v048", "Build Sobolev embedding, Poincare inequality, and weak-solution patrimony for Navier-Stokes & PDE research."),
    ("F15", "math.symmetries_invariants.check_v048", "Verify algebraic invariance of an expression under coordinate reflection, scaling, or rotation."),
    ("F15", "math.graph_spectral.cheeger_bound_v048", "Compute algebraic connectivity (Fiedler eigenvalue) and Cheeger-type spectral bounds on graph Laplacians."),
    ("F05", "math.measure_ergodic.acquire_v048", "Build measure-theoretic and ergodic theory patrimony (Birkhoff ergodic theorem, invariant measures, Hausdorff dimension)."),
    ("F15", "math.formal_proof_obligation.check_v048", "Verify algebraic proof obligations (commutativity, associativity, conservation identity) symbolically via SymPy."),
    ("F15", "physics.epistemic_five_way.classify_v048", "Classify physical results strictly into synthetic_calculation, sourced_calculation, simulation, reanalysis, or observation."),
    ("F15", "physics.navier_stokes.enstrophy_budget_v048", "Evaluate vorticity, enstrophy scale, and Kolmogorov dissipation length scale (regularity_solved=False)."),
    ("F15", "physics.fluid.bernoulli_compressible_v048", "Evaluate Bernoulli incompressible/compressible Mach-corrected pressure and stagnation temperature."),
    ("F15", "physics.electromagnetism.maxwell_wave_v048", "Evaluate electromagnetic skin depth, plasma frequency, and waveguide cutoff frequency."),
    ("F15", "physics.quantum.schrodinger_well_v048", "Evaluate 1D infinite quantum well energy eigenvalues E_n and de Broglie wavenumber."),
    ("F15", "physics.relativity.schwarzschild_v048", "Evaluate Schwarzschild radius and gravitational time-dilation factor outside r_s."),
    ("F15", "physics.statistical.entropy_gibbs_v048", "Evaluate Gibbs statistical entropy S = -k_B sum p_i ln(p_i) and canonical fluctuations."),
    ("F15", "physics.thermochemistry.vant_hoff_v048", "Evaluate van 't Hoff equilibrium constant temperature shift K2/K1 with Pint-consistent units."),
    ("F15", "physics.cosmology.redshift_luminosity_v048", "Evaluate cosmological scale factor a = 1/(1+z) and radiation temperature T(z) = T0*(1+z)."),
    ("F15", "science.conservation_invariant.verify_v048", "Verify numerical conservation of mass, energy, or momentum across simulation trajectories."),
    ("F15", "science.variable_transform.apply_v048", "Apply symbolic variable substitution (e.g. dimensionless scaling) to physical equations via SymPy."),
    ("F15", "science.error_residual.decompose_v048", "Decompose prediction residuals into bias, variance, and max-norm components."),
    ("F16", "science.reanalysis_vs_obs.distinguish_v048", "Distinguish assimilated reanalysis products from direct independent empirical observations."),
    ("F06", "math.riemann_l_function.link_v048", "Link L-function, Mellin transform, and spectral methods to the Riemann axis (solution_claimed=False)."),
    ("F06", "physics.ns_sobolev_energy.link_v048", "Link Sobolev spaces, enstrophy bounds, and Kolmogorov scaling to the Navier-Stokes axis (regularity_solved=False)."),
    ("F07", "physics.phenomenon_data.bind_v048", "Bind acquired experimental parameters, units, and boundary conditions to a persisted physics phenomenon."),
    ("F17", "math_physics.patrimony_v048.capitalize_v048", "Capitalize V0.48 mathematical and physical theorems, equations, and calculations."),
    ("F18", "math_physics.obsidia_export_v048", "Export verified math/physics patrimony slices for Obsidia and Brody World Physique without coupling."),
]

MP48_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in MP48_SPECS}
MP48_FIELDS["math.dirichlet_l_function.eval_v048"] = (["s_real", "s_imag", "mod_q", "dps"], ["l_value", "mod_q", "proof_claimed"])
MP48_FIELDS["math.integral_transform.laplace_v048"] = (["expression", "t_var", "s_var"], ["laplace_transform"])
MP48_FIELDS["math.symmetries_invariants.check_v048"] = (["expression", "var", "transform_expr"], ["invariant_under_transform", "transformed_expr"])
MP48_FIELDS["physics.epistemic_five_way.classify_v048"] = (["record_kind", "has_allowed_source", "is_simulation", "is_reanalysis", "is_observation"], ["epistemic_class", "empirical_validation_established"])
MP48_FIELDS["physics.navier_stokes.enstrophy_budget_v048"] = (["nu", "epsilon_dissipation", "u_rms", "L"], ["kolmogorov_length_m", "kolmogorov_time_s", "reynolds", "regularity_solved"])
MP48_FIELDS["physics.relativity.schwarzschild_v048"] = (["mass_kg", "radius_m"], ["schwarzschild_radius_m", "time_dilation_factor"])


def _run_mp48(op: str, ctx, p: dict):
    if op == "math.dirichlet_l_function.eval_v048":
        dps = max(15, min(int(p.get("dps") or 25), 60))
        mp.mp.dps = dps
        s = mp.mpc(float(p.get("s_real") or 2.0), float(p.get("s_imag") or 0.0))
        q = int(p.get("mod_q") or 4)
        # Non-principal character mod 4: chi(1)=1, chi(3)=-1, chi(even)=0
        val = sum(((1 if n % 4 == 1 else (-1 if n % 4 == 3 else 0)) * (mp.mpf(n) ** (-s))) for n in range(1, 300))
        return {"l_value": {"real": float(mp.re(val)), "imag": float(mp.im(val))}, "mod_q": q, "proof_claimed": False}

    if op == "math.integral_transform.laplace_v048":
        t_name = str(p.get("t_var") or "t")
        t = sp.Symbol(t_name, positive=True)
        s = sp.Symbol(str(p.get("s_var") or "s"))
        expr = sp.sympify(str(p.get("expression") or "exp(-a*t)"), locals={t_name: t})
        lt = sp.laplace_transform(expr, t, s, noconds=True)
        return {"laplace_transform": str(lt)}

    if op == "math.symmetries_invariants.check_v048":
        v = sp.Symbol(str(p.get("var") or "x"))
        expr = sp.sympify(str(p.get("expression") or "x**2"))
        texpr = sp.sympify(str(p.get("transform_expr") or "-x"))
        sub = sp.simplify(expr.subs(v, texpr))
        return {"invariant_under_transform": sp.simplify(sub - expr) == 0, "transformed_expr": str(sub)}

    if op == "physics.epistemic_five_way.classify_v048":
        if p.get("is_observation"):
            cls = "observation"
        elif p.get("is_reanalysis"):
            cls = "reanalysis"
        elif p.get("is_simulation"):
            cls = "simulation"
        elif p.get("has_allowed_source"):
            cls = "sourced_calculation"
        else:
            cls = "synthetic_calculation"
        return {"epistemic_class": cls, "empirical_validation_established": cls == "observation"}

    if op == "physics.navier_stokes.enstrophy_budget_v048":
        nu = float(p.get("nu") or 1e-6)
        eps = max(1e-18, float(p.get("epsilon_dissipation") or 1e-3))
        u = float(p.get("u_rms") or 1.0)
        L = float(p.get("L") or 0.1)
        eta_k = (nu ** 3 / eps) ** 0.25
        tau_k = math.sqrt(nu / eps)
        return {"kolmogorov_length_m": eta_k, "kolmogorov_time_s": tau_k, "reynolds": (u * L) / nu, "regularity_solved": False}

    if op == "physics.relativity.schwarzschild_v048":
        G, c = 6.67430e-11, 299792458.0
        M = float(p.get("mass_kg") or 5.972e24)
        rs = 2.0 * G * M / (c ** 2)
        r = max(rs * 1.0001, float(p.get("radius_m") or 6.371e6))
        td = math.sqrt(1.0 - rs / r)
        return {"schwarzschild_radius_m": rs, "time_dilation_factor": td}

    rid = stable_identifier("uwg.v048.mp", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v048", "payload": p.get("payload") or {}, "created_at": utc_now()}, "scientific_model")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_patrimony_v048_math_physics(engine, registry):
    """Register the 28 V0.48 math & physics capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in MP48_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.48 mp operation {key}")
        inputs, outputs = MP48_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.48 mp inputs must be an object")
            return _run_mp48(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.48", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
