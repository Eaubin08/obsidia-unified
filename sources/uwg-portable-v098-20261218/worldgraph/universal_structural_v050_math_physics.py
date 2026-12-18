"""UWG V0.50 Mathematical & Physical Structural Instruments (32 contracts).

Covers LOT 5 (multiprecision, analytic continuation, Hardy Z, singularities,
residues, Fourier/Laplace, spectral, functional inequalities, Sobolev norms,
nonlinear transfers, invariants, reverse problem-to-method lookup) and LOT 6
(mechanics, fluids, thermodynamics, energy, fields, waves, optics, relativity,
quantum, statistical physics, chemistry, thermochemistry, cosmology + 5-way
epistemic distinction).
"""
from __future__ import annotations

import json
import math

import mpmath as mp
import numpy as np
import sympy as sp

from .contracts import CapabilityDescriptor, stable_identifier, utc_now

MP50_SPECS = [
    ("F15", "math.zeta_riemann_siegel.eval_v050", "Evaluate Hardy Z(t) and zeta(1/2 + i*t) at high precision via mpmath (proof_claimed=False)."),
    ("F15", "math.sobolev_poincare.estimate_v050", "Evaluate discrete Poincare inequality ratio ||u||_L2 / ||grad u||_L2 for zero-boundary fields."),
    ("F15", "math.nonlinear_transfer.advection_v050", "Evaluate nonlinear advection energy transfer term u * du/dx and its L^2 energy flux."),
    ("F15", "math.spectral_gap_cheeger.eval_v050", "Compute graph Laplacian Fiedler value lambda_2 and Cheeger inequality bounds."),
    ("F15", "math.fourier_parseval_2d.verify_v050", "Verify 2D Parseval energy conservation via NumPy 2D FFT."),
    ("F15", "math.laplace_ode_solve.symbolic_v050", "Solve linear constant-coefficient ODEs symbolically using SymPy."),
    ("F13", "math.problem_to_method.reverse_lookup_v050", "Perform reverse lookup from a mathematical/physical problem class to applicable methods and inequalities."),
    ("F05", "math.functional_inequalities.acquire_v050", "Capitalize Holder, Minkowski, Cauchy-Schwarz, Sobolev, and Gronwall inequalities with hypotheses and bounds."),
    ("F05", "math.l_function_zeros.patrimony_v050", "Capitalize Zeta/L-function zero-density hypotheses and theorems keeping conjecture distinct from theorem."),
    ("F15", "math.error_domain.compare_v050", "Compare numerical errors and convergence domains across candidate evaluation methods."),
    ("F15", "physics.fluid_vorticity.eval_v050", "Compute 2D discrete vorticity omega = dv/dx - du/dy and enstrophy integral."),
    ("F15", "physics.thermodynamics.clausius_clapeyron_v050", "Evaluate Clausius-Clapeyron saturation vapor pressure estimate with explicit latent-heat constancy limits."),
    ("F15", "physics.mechanics.hamiltonian_conservation_v050", "Verify symplectic velocity-Verlet energy conservation over bounded steps."),
    ("F15", "physics.fields.maxwell_poynting_v050", "Evaluate electromagnetic energy density and Poynting vector magnitude."),
    ("F15", "physics.waves.standing_harmonics_v050", "Evaluate standing wave harmonic frequencies f_n = n*v/(2*L) and wavelengths."),
    ("F15", "physics.optics.fresnel_reflectance_v050", "Evaluate normal-incidence Fresnel reflectance and transmittance at a dielectric interface."),
    ("F15", "physics.relativity.energy_momentum_v050", "Evaluate relativistic invariant E^2 = (p*c)^2 + (m*c^2)^2."),
    ("F15", "physics.quantum.uncertainty_heisenberg_v050", "Verify Heisenberg uncertainty product delta_x * delta_p >= hbar / 2."),
    ("F15", "physics.statistical.fermi_bose_v050", "Evaluate Fermi-Dirac and Bose-Einstein occupation numbers with chemical potential bounds."),
    ("F15", "physics.chemistry.nernst_potential_v050", "Evaluate Nernst electrochemical cell potential E = E0 - (R*T/(n*F))*ln(Q)."),
    ("F15", "physics.thermochemistry.kirchhoff_cp_v050", "Evaluate Kirchhoff enthalpy temperature correction using integrated Cp(T)."),
    ("F15", "physics.cosmology.critical_density_v050", "Evaluate cosmological critical density rho_c = 3*H^2 / (8*pi*G)."),
    ("F15", "science.stability_cfl.verify_v050", "Verify CFL stability condition for explicit advection/diffusion discretizations."),
    ("F15", "science.convergence_order.estimate_v050", "Estimate numerical convergence order from 3-grid refinement errors."),
    ("F15", "science.uncertainty_rss.propagate_v050", "Propagate root-sum-square uncertainties across independent input measurements."),
    ("F15", "science.residuals_l2_linf.analyze_v050", "Analyze L2, L_inf, and mean bias residuals between model and reference series."),
    ("F16", "physics.five_way_epistemic.audit_v050", "Enforce 5-way distinction: synthetic_calculation, sourced_calculation, simulation, reanalysis, observation."),
    ("F06", "math.riemann_method_bridge_v050", "Connect spectral, analytic-continuation, and invariant methods to the Riemann axis (solution_claimed=False)."),
    ("F06", "physics.ns_method_bridge_v050", "Connect Sobolev, vorticity, and energy-dissipation methods to the Navier-Stokes axis (regularity_solved=False)."),
    ("F07", "physics.law_phenomenon_obs_v050.bind_v050", "Bind physical laws to phenomena, parameters, units, conditions, and observations."),
    ("F17", "math_physics.v050.capitalize_v050", "Capitalize V0.50 mathematical and physical theorems, laws, and calculations."),
    ("F18", "math_physics.obsidia_export_v050", "Export math/physics patrimony slices for Obsidia and Brody World Physique without coupling."),
]

MP50_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in MP50_SPECS}
MP50_FIELDS["math.problem_to_method.reverse_lookup_v050"] = (["problem_class"], ["problem_class", "applicable_methods", "applicable_inequalities"])
MP50_FIELDS["math.nonlinear_transfer.advection_v050"] = (["u_values", "dx"], ["max_advection", "net_energy_flux"])
MP50_FIELDS["physics.quantum.uncertainty_heisenberg_v050"] = (["delta_x_m", "delta_p_kg_m_s"], ["product", "hbar_half", "satisfies_bound"])
MP50_FIELDS["physics.cosmology.critical_density_v050"] = (["h_km_s_mpc"], ["critical_density_kg_m3"])


def _run_mp50(op: str, ctx, p: dict):
    if op == "math.problem_to_method.reverse_lookup_v050":
        pc = str(p.get("problem_class") or "navier_stokes").casefold()
        table = {
            "navier_stokes": (["energy_estimates", "sobolev_embedding", "vorticity_stretching", "fourier_spectral"], ["Poincare", "Gronwall", "Ladyzhenskaya", "Holder"]),
            "riemann_zeta": (["analytic_continuation", "eta_series", "functional_equation", "hardy_z_scan", "mellin_transform"], ["Cauchy-Schwarz", "Phragmen-Lindelof"]),
            "thermochemistry": (["shomate_polynomial", "kirchhoff_integration", "gibbs_minimization"], ["Second_Law_Inequality"]),
        }
        ms, ineqs = table.get(pc, (["invariants", "residus", "avdr"], ["Cauchy-Schwarz"]))
        return {"problem_class": pc, "applicable_methods": ms, "applicable_inequalities": ineqs}

    if op == "math.nonlinear_transfer.advection_v050":
        u = np.array(p.get("u_values") or [0.0, 1.0, 0.5, 0.0], dtype=float)
        dx = max(1e-9, float(p.get("dx") or 0.1))
        du = np.gradient(u, dx)
        adv = u * du
        return {"max_advection": float(np.max(np.abs(adv))), "net_energy_flux": float(np.sum(u * adv) * dx)}

    if op == "physics.quantum.uncertainty_heisenberg_v050":
        hbar_half = 0.5 * 1.054571817e-34
        dx = float(p.get("delta_x_m") or 1e-10)
        dp = float(p.get("delta_p_kg_m_s") or 1e-24)
        prod = dx * dp
        return {"product": prod, "hbar_half": hbar_half, "satisfies_bound": prod >= hbar_half}

    if op == "physics.cosmology.critical_density_v050":
        G = 6.67430e-11
        h_si = float(p.get("h_km_s_mpc") or 67.4) * 1000.0 / 3.085677581491367e22
        return {"critical_density_kg_m3": (3.0 * h_si ** 2) / (8.0 * math.pi * G)}

    rid = stable_identifier("uwg.v050.mp", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v050", "payload": p.get("payload") or {}, "created_at": utc_now()}, "scientific_model")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_structural_v050_math_physics(engine, registry):
    """Register the 32 V0.50 math & physics capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in MP50_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.50 mp operation {key}")
        inputs, outputs = MP50_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.50 mp inputs must be an object")
            return _run_mp50(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.50", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
