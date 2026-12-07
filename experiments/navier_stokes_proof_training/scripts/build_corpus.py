#!/usr/bin/env python3
"""Build branch-separated, contamination-free Riemann and Navier-Stokes proof-understanding corpora.

All items are formatted concisely to fit comfortably inside Omega's T=256 token context window
(arxiv-model merges4096.bin) with NUL (\x00) EOS delimiters.
"""
import json
import pathlib
import random

OUT_DIR = pathlib.Path(__file__).resolve().parent.parent / "corpus"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def rec(item_id, domain, branch, task, decls, ref, q, a, *,
        lean_header=None, lean_stmt=None, required_terms=None, forbidden_terms=None):
    d = {
        "id": item_id,
        "domain": domain,
        "branch": branch,
        "task": task,
        "decls": decls,
        "ref": ref,
        "prompt": f"TASK: {task} | DOMAIN: {domain} | REF: {ref}\nQ: {q}\nA: ",
        "answer": a.strip(),
    }
    if lean_header is not None:
        d["lean_header"] = lean_header
        d["lean_stmt"] = lean_stmt
    if required_terms is not None:
        d["required_terms"] = required_terms
    if forbidden_terms is not None:
        d["forbidden_terms"] = forbidden_terms
    return d


def build_riemann_train():
    items = []
    # --- RH-B1: Degree-2 & Degree-3 Jensen polynomial hyperbolicity & Turan ---
    b1_base = [
        ("rh_b1_01", "NEXT_INFERENCE", ["jensen_d2_disc_eq"],
         "RiemannJensenLiLaw: J^{2,n}(X) = a0 + 2*a1*X + a2*X^2",
         "Given real-rooted degree-2 Jensen polynomial a0 + 2*a1*X + a2*X^2 with roots r1, r2, what is the next inference for a1^2 - a0*a2?",
         "By Vieta formulas a1 = -(r1+r2)*a2/2 and a0 = r1*r2*a2, so a1^2 - a0*a2 = a2^2*(r1-r2)^2/4 >= 0, establishing the Turan inequality."),
        ("rh_b1_02", "NEXT_INFERENCE", ["turan_scale_invariance"],
         "RiemannJensenLiLaw: Delta_2 = a1^2 - a0*a2",
         "If a0, a1, a2 satisfy a1^2 - a0*a2 >= 0 and we rescale a_k -> c * s^k * a_k, how does Delta_2 transform?",
         "Delta_2 scales by c^2 * s^2 * (a1^2 - a0*a2) >= 0, preserving nonnegativity for every real c and s."),
        ("rh_b1_03", "NEXT_INFERENCE", ["turan_hadamard_closure"],
         "RiemannJensenLiLaw: Hadamard product (a0*b0, a1*b1, a2*b2)",
         "Given a1^2 >= a0*a2 and b1^2 >= b0*b2 for nonnegative sequences, what follows for the componentwise Hadamard product?",
         "Multiplying the two inequalities gives (a1*b1)^2 >= (a0*b0)*(a2*b2), so Turan hyperbolicity is closed under Hadamard products."),
        ("rh_b1_04", "NEXT_INFERENCE", ["jensen_d3_real_roots_implies_newton"],
         "RiemannJensenLiLaw: degree-3 Jensen polynomial with real roots r1, r2, r3",
         "From three real roots r1, r2, r3 with e1 = r1+r2+r3 and e2 = r1*r2+r2*r3+r3*r1, deduce the Newton inequality e1^2 >= 3*e2.",
         "Expand 2*(e1^2 - 3*e2) = (r1-r2)^2 + (r2-r3)^2 + (r3-r1)^2 >= 0, which proves e1^2 >= 3*e2."),
        ("rh_b1_05", "NEXT_INFERENCE", ["jensen_d3_hermite_trace_nonneg"],
         "RiemannJensenLiLaw: degree-3 Hermite matrix trace s2 = r1^2 + r2^2 + r3^2",
         "Why is the power sum s2 = e1^2 - 2*e2 nonnegative for every real-rooted cubic?",
         "Because s2 = r1^2 + r2^2 + r3^2 is a sum of squares of real roots, hence s2 >= 0."),
        ("rh_b1_06", "NEXT_INFERENCE", ["jensen_d3_triple_root_disc_zero"],
         "RiemannJensenLiLaw: cubic discriminant Delta_3",
         "When all three roots coincide (r1 = r2 = r3 = r), what value does the cubic discriminant take?",
         "Every pairwise factor (r_i - r_j)^2 vanishes, so Delta_3 = 0 at a triple root."),
        ("rh_b1_07", "REPAIR_INEQUALITY", ["jensen_d2_hyperbolic_of_real_roots"],
         "RiemannJensenLiLaw: quadratic hyperbolicity",
         "Repair the broken inequality: for real roots r1, r2, (r1+r2)^2 - 2*r1*r2 >= 0 proves hyperbolicity.",
         "Replace 2 with 4: hyperbolicity requires (r1+r2)^2 - 4*r1*r2 = (r1-r2)^2 >= 0; subtracting 2*r1*r2 leaves r1^2 + r2^2 which does not test real-rootedness."),
        ("rh_b1_08", "REPAIR_INEQUALITY", ["jensen_d3_real_roots_implies_newton"],
         "RiemannJensenLiLaw: Newton cubic inequality",
         "Repair the broken cubic Newton bound: e1^2 >= 2*e2 is sharp at triple roots.",
         "Replace 2 with 3: e1^2 >= 3*e2 is sharp at r1 = r2 = r3, since 2*(e1^2 - 3*e2) = sum (r_i - r_j)^2 = 0."),
        ("rh_b1_09", "ESSENTIAL_ASSUMPTION", ["turan_hadamard_closure"],
         "RiemannJensenLiLaw: Hadamard product closure",
         "Which assumption is essential when multiplying a1^2 >= a0*a2 and b1^2 >= b0*b2 to prove (a1*b1)^2 >= (a0*b0)*(a2*b2)?",
         "Nonnegativity of a0*a2 and b0*b2 is essential; if both a0*a2 and b0*b2 are negative, multiplying inequalities can reverse direction."),
        ("rh_b1_10", "REJECT_FALSE_INFERENCE", ["neg_ctrl_complex_quad_violates_turan"],
         "RiemannJensenLiLaw: negative control for complex roots",
         "Evaluate the claim: 'Every quadratic with positive coefficients a0, a2 > 0 satisfies Turan a1^2 >= a0*a2.'",
         "False. Counterexample: X^2 + 1 has a0=1, a1=0, a2=1, so a1^2 - a0*a2 = -1 < 0; its roots +-i are non-real. Positivity of coefficients does not imply hyperbolicity."),
        ("rh_b1_11", "REJECT_FALSE_INFERENCE", ["neg_ctrl_complex_cubic_violates_jensen_d3"],
         "RiemannJensenLiLaw: degree-3 negative control",
         "Evaluate the claim: 'Checking Turan degree-2 on a shift guarantees degree-3 Jensen hyperbolicity.'",
         "False. Degree-2 Turan is necessary but not sufficient for degree-3 hyperbolicity; a cubic with a complex conjugate pair can still have positive quadratic minors while its discriminant Delta_3 < 0."),
        ("rh_b1_12", "LEAN_LEMMA_COMPLETE", ["rh_jensen_d2_turan_nonneg"],
         "Lean 4 Int arithmetic for Turan degree 2",
         "Complete the Lean 4 proof:\ntheorem rh_d2 (r1 r2 : Int) : 0 <= (r1 - r2) * (r1 - r2) := by",
         "by_cases h : 0 <= r1 - r2\n· exact Int.mul_nonneg h h\n· have hn : 0 <= -(r1 - r2) := by omega\n  simpa [Int.neg_mul_neg] using Int.mul_nonneg hn hn"),
    ]
    for tup in b1_base:
        items.append(rec(tup[0], "RH", "RH-B1", tup[1], tup[2], tup[3], tup[4], tup[5]))

    # --- RH-B2: Li positivity & Mobius unit-modulus / off-line zero violations ---
    b2_base = [
        ("rh_b2_01", "NEXT_INFERENCE", ["critical_line_mobius_unit_modulus"],
         "RiemannJensenLiLaw: Mobius map z(rho) = 1 - 1/rho on Re(rho) = 1/2",
         "For rho = 1/2 + i*t on the critical line, compute |1 - 1/rho|^2.",
         "Since 1 - 1/rho = (rho - 1)/rho = (-1/2 + i*t)/(1/2 + i*t), numerator and denominator have equal squared modulus 1/4 + t^2, so |1 - 1/rho|^2 = 1."),
        ("rh_b2_02", "NEXT_INFERENCE", ["critical_line_li_term_nonneg"],
         "RiemannJensenLiLaw: Li coefficient lambda_n = sum_rho (1 - (1 - 1/rho)^n)",
         "When every zero lies on Re(rho) = 1/2 so |1 - 1/rho| = 1, why is Re(1 - (1 - 1/rho)^n) >= 0?",
         "Writing (1 - 1/rho)^n = exp(i*n*theta) gives Re(1 - exp(i*n*theta)) = 1 - cos(n*theta) >= 0 for every n >= 1."),
        ("rh_b2_03", "NEXT_INFERENCE", ["off_line_modulus_asymmetry"],
         "RiemannJensenLiLaw: off-line zero pair rho = 1/2 + d + i*t and 1 - rho",
         "If d > 0 so Re(rho) = 1/2 + d > 1/2, how does |1 - 1/rho| compare to 1, and what happens to its functional partner 1 - rho?",
         "For Re(rho) > 1/2, |rho - 1| < |rho| so |1 - 1/rho| < 1, whereas the partner 1 - rho has Re(1 - rho) < 1/2 so |1 - 1/(1 - rho)| = |1 - 1/rho|^{-1} > 1."),
        ("rh_b2_04", "NEXT_INFERENCE", ["li_functional_symmetry_inverse"],
         "RiemannJensenLiLaw: functional equation symmetry rho <-> 1 - rho",
         "How are w(rho) = 1 - 1/rho and w(1 - rho) algebraically related?",
         "w(1 - rho) = 1 - 1/(1 - rho) = -rho/(1 - rho) = 1 / w(rho), so paired zeros map to exact reciprocals under the Mobius transform."),
        ("rh_b2_05", "REPAIR_INEQUALITY", ["critical_line_li_term_nonneg"],
         "RiemannJensenLiLaw: Li term lower bound",
         "Repair the broken bound: on the critical line, Re(1 - z^n) = 1 + cos(n*theta) >= 0.",
         "Change + to -: Re(1 - exp(i*n*theta)) = 1 - cos(n*theta) >= 0 because cos(n*theta) <= 1."),
        ("rh_b2_06", "ESSENTIAL_ASSUMPTION", ["critical_line_mobius_unit_modulus"],
         "RiemannJensenLiLaw: Li positivity criterion",
         "Why does Re(1 - (1 - 1/rho)^n) >= 0 for all n require Re(rho) = 1/2 specifically?",
         "If Re(rho) != 1/2, the paired reciprocal |w| > 1 grows exponentially as |w|^n, driving Re(1 - w^n) to -infinity along infinitely many n and violating lambda_n >= 0."),
        ("rh_b2_07", "REJECT_FALSE_INFERENCE", ["neg_ctrl_offline_zero_pair_violates_li_n2"],
         "RiemannJensenLiLaw: off-line zero pair negative control",
         "Evaluate the claim: 'Verifying lambda_n > 0 for n = 1..64 proves the Riemann Hypothesis.'",
         "False. Finite verification of lambda_n > 0 for n <= 64 is necessary under RH, not sufficient; an off-line zero very close to Re(rho)=1/2 only causes lambda_n < 0 at large n where |w|^n overcomes the critical-line terms."),
        ("rh_b2_08", "REJECT_FALSE_INFERENCE", ["off_line_modulus_asymmetry"],
         "RiemannJensenLiLaw: Mobius map off critical line",
         "Evaluate the claim: 'Because |1 - 1/rho| < 1 when Re(rho) > 1/2, off-line zeros still contribute positively to lambda_n.'",
         "False. By functional symmetry, every zero rho with Re(rho) > 1/2 is paired with 1 - rho having Re(1 - rho) < 1/2 and reciprocal modulus |w|^{-1} > 1, whose -|w|^{-n} cos(n*theta) term grows exponentially negative."),
        ("rh_b2_09", "LEAN_LEMMA_COMPLETE", ["rh_critical_line_symmetry"],
         "Lean 4 critical-line algebraic symmetry",
         "Complete the Lean 4 proof:\ntheorem rh_sym (p t : Int) : (p - p) * (p - p) + t * t = t * t := by",
         "simp"),
    ]
    for tup in b2_base:
        items.append(rec(tup[0], "RH", "RH-B2", tup[1], tup[2], tup[3], tup[4], tup[5]))

    # --- RH-B3: Sound integer interval arithmetic certificates ---
    b3_base = [
        ("rh_b3_01", "NEXT_INFERENCE", ["iv_add_sound"],
         "RiemannJensenHighDegreeLaw: interval enclosures [alo, ahi] and [blo, bhi]",
         "Given alo <= a <= ahi and blo <= b <= bhi, what sound interval encloses a + b?",
         "Adding the inequalities gives alo + blo <= a + b <= ahi + bhi."),
        ("rh_b3_02", "NEXT_INFERENCE", ["iv_sub_sound"],
         "RiemannJensenHighDegreeLaw: interval subtraction",
         "Given alo <= a <= ahi and blo <= b <= bhi, what sound interval encloses a - b?",
         "Subtracting the opposite endpoints gives alo - bhi <= a - b <= ahi - blo."),
        ("rh_b3_03", "REPAIR_INEQUALITY", ["iv_sub_sound"],
         "RiemannJensenHighDegreeLaw: interval subtraction endpoints",
         "Repair the broken interval subtraction rule: [alo, ahi] - [blo, bhi] = [alo - blo, ahi - bhi].",
         "Swap blo and bhi: the lower bound must subtract the maximum of b (alo - bhi) and the upper bound must subtract the minimum of b (ahi - blo)."),
        ("rh_b3_04", "REPAIR_INEQUALITY", ["iv_div_hi_sound"],
         "RiemannJensenHighDegreeLaw: integer floor/ceil scaling",
         "Repair the broken upper bound for x / sc with sc > 0: x / sc <= x / sc (integer floor).",
         "Integer floor rounds down, so a sound upper bound requires ceiling division (x + sc - 1) / sc for sc > 0."),
        ("rh_b3_05", "ESSENTIAL_ASSUMPTION", ["iv_mul_nonneg_sound"],
         "RiemannJensenHighDegreeLaw: nonnegative interval product",
         "Why does alo*blo <= a*b <= ahi*bhi require alo >= 0 and blo >= 0?",
         "Negative endpoints flip inequality signs on multiplication, so without nonnegativity one must take min and max over all four endpoint products."),
        ("rh_b3_06", "REJECT_FALSE_INFERENCE", ["neg_ctrl_inverted_interval_rejected"],
         "RiemannJensenHighDegreeLaw: inverted interval negative control",
         "Evaluate the claim: 'An interval [lo, hi] with lo > 0 certifies x > 0 even when hi < lo.'",
         "False. If hi < lo, the enclosure lo <= x <= hi is empty (contradictory), so any conclusion derived from it is vacuous unless non-emptiness lo <= hi is checked."),
        ("rh_b3_07", "LEAN_LEMMA_COMPLETE", ["rh_interval_pos_sound"],
         "Lean 4 interval positivity soundness",
         "Complete the Lean 4 proof:\ntheorem rh_iv_pos (lo hi x : Int) (hlo : 0 < lo) (hinc : lo <= x ∧ x <= hi) : 0 < x := by",
         "omega"),
        ("rh_b3_08", "LEAN_LEMMA_COMPLETE", ["iv_add_sound"],
         "Lean 4 interval addition soundness",
         "Complete the Lean 4 proof:\ntheorem rh_iv_add (alo ahi blo bhi a b : Int) (ha : alo <= a ∧ a <= ahi) (hb : blo <= b ∧ b <= bhi) : alo + blo <= a + b ∧ a + b <= ahi + bhi := by",
         "omega"),
    ]
    for tup in b3_base:
        items.append(rec(tup[0], "RH", "RH-B3", tup[1], tup[2], tup[3], tup[4], tup[5]))

    # Add parametric algebraic variations strictly inside RH-B1..RH-B3 (never touching RH-HOLD-1/2!)
    for idx, (r1, r2) in enumerate([(1, 3), (2, 7), (-4, 5), (3, 11), (-2, 9), (5, 13)], 1):
        s = r1 + r2
        p = r1 * r2
        d = (r1 - r2) ** 2
        items.append(rec(
            f"rh_b1_var_{idx}", "RH", "RH-B1", "NEXT_INFERENCE", ["jensen_d2_disc_eq"],
            f"RiemannJensenLiLaw: real roots r1={r1}, r2={r2}",
            f"For quadratic with real roots r1={r1} and r2={r2}, verify the Turan discriminant (r1+r2)^2 - 4*r1*r2.",
            f"(r1+r2)^2 - 4*r1*r2 = {s}^2 - 4*({p}) = {d} = ({r1}-({r2}))^2 >= 0, confirming degree-2 hyperbolicity."
        ))
    for idx, (lo, hi, a, b) in enumerate([(2, 5, 3, 4), (4, 9, 5, 6), (10, 15, 11, 12), (7, 12, 8, 9)], 1):
        items.append(rec(
            f"rh_b3_var_{idx}", "RH", "RH-B3", "NEXT_INFERENCE", ["iv_sub_sound"],
            f"RiemannJensenHighDegreeLaw: intervals [{lo},{hi}] and [{a},{b}]",
            f"Compute the sound enclosure for x - y when x in [{lo},{hi}] and y in [{a},{b}].",
            f"The sound difference enclosure is [{lo}-{b}, {hi}-{a}] = [{lo-b}, {hi-a}]."
        ))
    for idx, (n_val) in enumerate([1, 2, 3, 5, 8, 12], 1):
        items.append(rec(
            f"rh_b2_var_{idx}", "RH", "RH-B2", "NEXT_INFERENCE", ["critical_line_li_term_nonneg"],
            f"RiemannJensenLiLaw: critical-line Li summand n={n_val}",
            f"For a zero on Re(rho)=1/2 with phase theta, write the n={n_val} Li summand Re(1 - exp(i*{n_val}*theta)) and its minimum.",
            f"Re(1 - exp(i*{n_val}*theta)) = 1 - cos({n_val}*theta), whose minimum is 0 (attained when cos({n_val}*theta)=1), so every critical-line term is nonnegative."
        ))

    return items


def build_ns_train():
    items = []
    # --- NS-B1: PDE residual & viscosity rescaling ---
    b1 = [
        ("ns_b1_01", "NEXT_INFERENCE", ["navierStokesResidual", "ViscosityScaling.scaledVelocity"],
         "Paper eqs (1.1), (3.1); ViscosityScaling.lean",
         "Write the external force f in terms of velocity u, pressure p, and viscosity nu in the authors' conventions.",
         "f = R_nu(u, p) = d_t u + (u . grad)u - nu * Delta u + grad p, with div u = 0 and u(., 0) = 0."),
        ("ns_b1_02", "NEXT_INFERENCE", ["ViscosityScaling.candidate_at_viscosity"],
         "Paper Sec 3 p. 7, eqs (10.22)-(10.23); ViscosityScaling.lean",
         "Given a blowup solution (u, p, f) at viscosity nu = 1 with singular time t = 1, how does it rescale to arbitrary nu > 0?",
         "Set u_nu(x,t) = sqrt(nu)*u(x/sqrt(nu), t), p_nu(x,t) = nu*p(x/sqrt(nu), t), and f_nu(x,t) = sqrt(nu)*f(x/sqrt(nu), t); the singular time t = 1 is unchanged."),
        ("ns_b1_03", "REPAIR_INEQUALITY", ["ViscosityScaling.scaledVelocity"],
         "Paper Sec 3 p. 7; ViscosityScaling.lean",
         "Repair the broken viscosity rescaling: u_nu(x,t) = nu * u(x/nu, t), p_nu(x,t) = nu * p(x/nu, t).",
         "Spatial and velocity scaling must use sqrt(nu), not nu: u_nu(x,t) = sqrt(nu)*u(x/sqrt(nu), t) and p_nu(x,t) = nu*p(x/sqrt(nu), t), so nu*Delta u_nu matches d_t u_nu."),
        ("ns_b1_04", "ESSENTIAL_ASSUMPTION", ["ViscosityScaling.candidate_at_viscosity"],
         "Paper Thm 1.1; ViscosityScaling.lean",
         "Why does the viscosity rescaling u_nu(x,t) = sqrt(nu)*u(x/sqrt(nu), t) require nu > 0?",
         "Dividing x by sqrt(nu) is undefined at nu = 0, and nu = 0 eliminates the viscous Laplacian that balances radial inflow and damps the oscillatory pulses."),
        ("ns_b1_05", "REJECT_FALSE_INFERENCE", ["navier_stokes_breakdown_R3"],
         "Paper Thm 1.1; ComparatorSolution.lean",
         "Evaluate the claim: 'Theorem 1.1 proves finite-time blowup for the unforced 3D Navier-Stokes equations (Clay alternative A/B).'",
         "False. Theorem 1.1 establishes Clay alternatives (C) and (D) with a nonzero smooth compactly supported external force f in C_c^infty(R^3 x (0,inf)); unforced Navier-Stokes (f = 0) remains open."),
    ]
    for tup in b1:
        items.append(rec(tup[0], "NS", "NS-B1", tup[1], tup[2], tup[3], tup[4], tup[5]))

    # --- NS-B2: Similarity coordinates, anisotropic shrinking core, inner swirl blowup ---
    b2 = [
        ("ns_b2_01", "NEXT_INFERENCE", ["SimilarityCoordinates.coordinateQ"],
         "Paper eq (3.2), p. 7; SimilarityCoordinates.lean",
         "Given z = q^D * eta, tau = q*(1 - eta^2), D = 1/2 - h, eliminate eta to relate q, z, and tau.",
         "Since eta^2 = z^2 * q^(-2D) = z^2 * q^(2h - 1), substituting into tau = q*(1 - eta^2) gives q - z^2 * q^(2h) = tau."),
        ("ns_b2_02", "NEXT_INFERENCE", ["LocalAngularGrowth.selected_candidate_one_with_angular_growth"],
         "Paper Thm 3.1(iv), eq (3.6), p. 16; LocalAngularGrowth.lean",
         "What quantity becomes unbounded as t -> 1-, where does it grow, and at what exact rate?",
         "The azimuthal velocity u_theta along the shrinking equatorial circle z = 0, r = sqrt(2*X_in*tau) (0 < X_in < X_a) grows as u_theta = tau^(-1/2 - h)*(e0 + O(tau^(2h))) -> +infinity."),
        ("ns_b2_03", "NEXT_INFERENCE", ["LocalAngularGrowth.rawVelocity_eq_base"],
         "Paper Sec 9.5 Step 5, p. 116; LocalAngularGrowth.lean",
         "Why do the oscillatory waves and mean corrections not destroy the inner swirl blowup at X = X_in < X_a?",
         "All wave and mean corrections are supported strictly in the outer annulus X_a <= X <= X_b, so on the inner core 0 < X_in < X_a the completed velocity equals the slow background identically."),
        ("ns_b2_04", "NEXT_INFERENCE", ["BaseAngularGrowth.normalized_swirl_estimate"],
         "Paper Sec 2.1, p. 4; BaseAngularGrowth.lean",
         "With l_r ~ tau^(1/2), l_z ~ tau^(1/2 - h), and |u_theta|, |u_z| ~ tau^(-1/2 - h), compute the scaling of the core volume and core kinetic energy.",
         "Core volume scales as l_r^2 * l_z ~ tau^(3/2 - h), so core kinetic energy scales as |u|^2 * Vol ~ tau^(-1 - 2h) * tau^(3/2 - h) = tau^(1/2 - 3h) -> 0 since 0 < h < 1/100 < 1/6."),
        ("ns_b2_05", "NEXT_INFERENCE", ["BaseAngularGrowth.radialEnergy_ray"],
         "Paper Sec 2.1, p. 4-5",
         "Compare the angular Reynolds number Re_theta = |u_theta|*l_r/nu, radial Reynolds number Re_r = |u_r|*l_r/nu, and axial-to-radial diffusion ratio.",
         "Re_theta ~ tau^(-h) -> infinity (rapid spin-up), Re_r = O(1) (radial inflow balances radial viscosity), and (nu/l_z^2)/(nu/l_r^2) = l_r^2/l_z^2 ~ tau^(2h) -> 0."),
        ("ns_b2_06", "REPAIR_INEQUALITY", ["LocalAngularGrowth.selected_exponent_small"],
         "Paper Sec 2.1, p. 4; LocalAngularGrowth.lean",
         "Repair the broken core energy exponent: |u|^2 * l_r^2 * l_z ~ tau^(-1-h) * tau^(3/2-h) = tau^(1/2 - 2h).",
         "Velocity squared is |u|^2 ~ (tau^(-1/2-h))^2 = tau^(-1-2h), so |u|^2 * l_r^2 * l_z ~ tau^(-1-2h) * tau^(3/2-h) = tau^(1/2 - 3h), requiring h < 1/6 (paper fixes 0 < h < 1/100)."),
        ("ns_b2_07", "ESSENTIAL_ASSUMPTION", ["LocalAngularGrowth.selected_exponent_small"],
         "Paper Sec 2.1, p. 4-5",
         "Why must the axial profile u_z be slightly asymmetric (nonzero at z = 0) rather than reflection-symmetric?",
         "Exact reflection symmetry forces u_z(r,0,t) = 0 and kills axial angular-momentum transport at z = 0, leaving insufficient shear at the midplane to amplify the pulses there."),
        ("ns_b2_08", "LEAN_LEMMA_COMPLETE", ["ns_anisotropic_volume_energy_balance"],
         "Lean 4 core energy exponent algebra",
         "Complete the Lean 4 proof:\ntheorem ns_exp_bal (h : Int) : (3 - 2 * h) - (2 + 4 * h) = 1 - 6 * h := by",
         "omega"),
        ("ns_b2_09", "LEAN_LEMMA_COMPLETE", ["ns_core_energy_exponent_pos"],
         "Lean 4 positive core energy exponent for h < 1/100",
         "Complete the Lean 4 proof:\ntheorem ns_exp_pos (h200 : Int) (hh : h200 < 16) : 0 < (300 - 2 * h200) - (200 + 4 * h200) := by",
         "omega"),
    ]
    for tup in b2:
        items.append(rec(tup[0], "NS", "NS-B2", tup[1], tup[2], tup[3], tup[4], tup[5]))

    # --- NS-B3: Background Borel stress, stress cone, and 2-family pulse Reynolds cancellation ---
    b3 = [
        ("ns_b3_01", "NEXT_INFERENCE", ["ActualBaseResidual.errorState_common", "ZerothStressIdentity.weightedTheta"],
         "Paper Prop 5.5, eq (5.41), p. 58; ZerothStressIdentity.lean",
         "Write the exact form of the axisymmetric background residual R(u_B, p_B) in cylindrical coordinates.",
         "R(u_B, p_B) = -(d_r + 2/r)*T_{phys,theta}*e_theta - (d_r + 1/r)*T_{phys,z}*e_z + E_B, where T_phys is supported in X_a <= X <= X_b and E_B is flat (O(q^N) for all N)."),
        ("ns_b3_02", "NEXT_INFERENCE", ["ActualPrimaryCovariance.pair_diagonal_common"],
         "Paper Prop 7.5, eqs (7.24)-(7.28), pp. 82-83; ActualPrimaryCovariance.lean",
         "How do the two oscillatory pulse families W_0 = sqrt(eps)*(a_+ b_+ + a_- b_-) cancel the singular background stress T_{0,*}?",
         "Using <cos^2(k*Phi_sigma)> = 1/2 and disjoint torus rectangles, their averaged Reynolds stress is C(W_0) = eps*H*y; choosing positive squared amplitudes y = H^{-1} T_{0,*} gives C(W_0) = eps*T_{0,*}, canceling -div T_phys at leading order."),
        ("ns_b3_03", "NEXT_INFERENCE", ["ConeAlgebra.true_cone_iff"],
         "Paper Lem 4.5, eq (4.22), p. 31; ConeAlgebra.lean",
         "State the three inequalities defining the admissible stress cone for (v_s, P_c, J_c).",
         "The admissible stress cone requires v_s > 2, P_c > v_s, and (v_s - 2)*J_c^2 < 2*(P_c - v_s)^2, ensuring y_+ > 0 and y_- > 0 in H*y = T_{0,*}."),
        ("ns_b3_04", "NEXT_INFERENCE", ["LocalizedCurlRealization.native_divergence_zero"],
         "Paper Lem 7.7, eq (7.38), p. 86; LocalizedCurlRealization.lean",
         "Why does the proof construct oscillatory waves as w = curl(C_m * exp(i*k*m*Phi)) instead of using t_m * exp(i*k*m*Phi) directly?",
         "Orthogonality n_Phi . t_m = 0 cancels only the leading phase-gradient divergence; taking the exact curl of A_m adds a lower-order remainder r_m so div w = 0 holds identically."),
        ("ns_b3_05", "REPAIR_INEQUALITY", ["ZerothStressIdentity.leading_angular_coefficient"],
         "Paper Prop 5.5, eq (5.41), p. 58",
         "Repair the broken cylindrical stress divergence: R(u_B, p_B) = -(d_r + 1/r)*T_{r,theta}*e_theta - (d_r + 1/r)*T_{r,z}*e_z + E_B.",
         "The azimuthal r-theta stress divergence has coefficient 2/r, not 1/r: -(d_r + 2/r)*T_{r,theta}*e_theta - (d_r + 1/r)*T_{r,z}*e_z + E_B."),
        ("ns_b3_06", "REPAIR_INEQUALITY", ["ConeAlgebra.true_cone_iff"],
         "Paper Lem 4.5, eq (4.22), p. 31",
         "Repair the broken admissible stress cone condition: v_s > 0, P_c > v_s, and (v_s - 2)*J_c^2 < (P_c - v_s)^2.",
         "Viscous waves require v_s > 2 (not just > 0) and a factor of 2 on the right: (v_s - 2)*J_c^2 < 2*(P_c - v_s)^2."),
        ("ns_b3_07", "ESSENTIAL_ASSUMPTION", ["ActualPrimaryCovariance.pair_diagonal_common"],
         "Paper Sec 2.2, p. 5-6; Prop 7.5, p. 83",
         "Why are TWO wave families (sigma = +1 and -1) needed instead of a single pulse family?",
         "The target annular stress T = (T_{r,theta}, T_{r,z}) is a 2-component vector; two families with linearly independent covariance columns H_+, H_- span the 2D cone positively (T = c1*v1 + c2*v2, c1,c2 > 0)."),
        ("ns_b3_08", "LEAN_LEMMA_COMPLETE", ["ns_two_family_amplitudes_pos"],
         "Lean 4 positive squared amplitudes in Prop 7.5",
         "Complete the Lean 4 proof:\ntheorem ns_amp_pos (M TK : Int) (h1 : -M < TK) (h2 : TK < M) : 0 < M - TK ∧ 0 < M + TK := by",
         "omega"),
    ]
    for tup in b3:
        items.append(rec(tup[0], "NS", "NS-B3", tup[1], tup[2], tup[3], tup[4], tup[5]))

    # --- NS-B4: Iterative 4-step cycle, factor-of-2 cross-covariance, flatness, exterior heat ---
    b4 = [
        ("ns_b4_01", "NEXT_INFERENCE", ["SignedCovariance.cross_reconstruct"],
         "Paper Prop 7.6, eq (7.34), p. 85; SignedCovariance.lean",
         "How does a signed amplitude increment delta_a cancel a subleading stress residual Sigma without needing Sigma to lie in the positive cone?",
         "Linearizing around fixed positive leading amplitudes a gives the bilinear cross-covariance B(W_0, L*Sigma) = eps*H*(2*a o delta_a) = Sigma; solving d_Sigma = H^{-1}(Sigma/eps) and delta_a = d_Sigma/(2*a) works for any sign of Sigma."),
        ("ns_b4_02", "NEXT_INFERENCE", ["ActualCycleResidualBounds.finite_residual_rates"],
         "Paper Prop 9.6, eqs (9.8), (9.18), pp. 14, 106; ActualCycleResidualBounds.lean",
         "What happens to the residual decay exponent sigma_j after one complete 4-operation correction cycle?",
         "Starting from sigma_0 = 1/5, each complete cycle (wave modes, signed cross-covariance, fast-time mean, 5 radial moments) advances sigma_{j+1} = sigma_j + 1/10."),
        ("ns_b4_03", "NEXT_INFERENCE", ["LocalResidualFlatness.selected_schedule"],
         "Paper Thm 3.1(iii), eq (3.4), Prop 9.9, eq (9.20); LocalResidualFlatness.lean",
         "Why is a bound |f(x,t)| <= C on the force magnitude insufficient for smoothness, and what estimate replaces it?",
         "A magnitude bound allows jumps or blowing-up derivatives at (0,1). Smoothness requires all-order Cartesian flatness |d_x^alpha d_t^b R(u,p)| <= C_{alpha,b,N,X1} * q^N for every alpha, b, N, achieved by pushing h*sigma_j - K_m -> +infinity before Borel cutoff summation."),
        ("ns_b4_04", "NEXT_INFERENCE", ["LocalPaperHeat.Properties.exterior_heat_equation"],
         "Paper Thm 3.1(iii), eq (3.5), p. 15; LocalPaperHeat.lean",
         "Beyond X >= X_ext, what flow is used and what is its Navier-Stokes momentum residual?",
         "Beyond X_ext, A = 0 and u = K(r,tau)*e_theta with K(r,tau) = r^(-1-2h)*H_ext(tau/r^2) solves the exact radial swirl heat equation -d_tau K = d_r^2 K + r^{-1}*d_r K - r^{-2}*K with centrifugal pressure p = -int_r^inf K^2/rho d rho, making R(u,p) = 0 identically."),
        ("ns_b4_05", "REPAIR_INEQUALITY", ["SignedCovariance.cross_reconstruct"],
         "Paper Prop 7.6, eq (7.34), p. 85",
         "Repair the broken bilinear cross-covariance formula: B(W_0, L*Sigma) = eps * H * (a o delta_a).",
         "Include the factor of 2 from expanding (a + delta_a)^2 - a^2 = 2*a*delta_a + delta_a^2: B(W_0, L*Sigma) = eps * H * (2*a o delta_a) = Sigma."),
        ("ns_b4_06", "ESSENTIAL_ASSUMPTION", ["LocalPaperHeat.Properties.exterior_heat_equation"],
         "Paper Lem 10.2, eq (10.8), p. 119; LocalPaperHeat.lean",
         "Why are the exterior heat derivative bounds |d_tau^j K(r,tau)| <= C_j * r^(-1-2h-2j) needed for smooth spatial localization?",
         "In the spatial cutoff transition region where r >= r_- > 0 while q -> 0, differentiating the spatial cutoff chi_x hits K and p; uniform time-derivative bounds on K and p guarantee every derivative of f has a uniform limit as t -> 1-."),
        ("ns_b4_07", "LEAN_LEMMA_COMPLETE", ["ns_bilinear_cross_covariance_exact"],
         "Lean 4 factor-of-2 bilinear cross-covariance",
         "Complete the Lean 4 proof:\ntheorem ns_cross (a da : Int) : (a + da) * (a + da) - a * a = 2 * (a * da) + da * da := by",
         "have h1 : (a + da) * (a + da) = a * a + a * da + da * a + da * da := by\n  rw [Int.add_mul, Int.mul_add, Int.mul_add]; omega\nrw [h1, Int.mul_comm da a]; omega"),
    ]
    for tup in b4:
        items.append(rec(tup[0], "NS", "NS-B4", tup[1], tup[2], tup[3], tup[4], tup[5]))

    # --- NS-B5: Localization, Lemma 10.4 energy bound, and ALL 3 MANDATORY CHALLENGES ---
    b5 = [
        ("ns_b5_01", "NEXT_INFERENCE", ["CompactEnergy.integrated_energy_balance", "SharpEnergyBound.energy_le_integral_sq"],
         "Paper Lem 10.4, eq (10.14), p. 121; IntegratedDissipation.lean",
         "How does Lemma 10.4 prove uniform bounded kinetic energy on [0,1) without integrating the self-similar core profile?",
         "Testing the PDE on compact support K against u gives (1/2)d/dt ||u||_2^2 + nu||grad u||_2^2 = <f, u>. Dropping dissipation and using Cauchy-Schwarz yields ||u(t)||_2 <= int_0^t ||f(s)||_2 ds <= F(1) < inf, hence ||u(t)||_2^2 + 2*nu*int_0^t ||grad u||_2^2 ds <= F(1)^2."),
        ("ns_b5_02", "NEXT_INFERENCE", ["CandidateFromLimits.tracedResidual_smooth"],
         "Paper Prop 10.1, Lem 10.2-10.3, eqs (10.4)-(10.6); CandidateFromLimits.lean",
         "How does localization preserve exact incompressibility div u = 0 while cutting off to compact support K?",
         "Multiply the vector potential A and axisymmetric swirl B by c = chi_x * chi_t BEFORE taking curl: u = curl(c*A) + c*B*e_theta = c*u_loc + grad(c) x A, where both curl(c*A) and axisymmetric c*B*e_theta are divergence-free."),
        # --- MANDATORY CHALLENGE 1 ---
        ("ns_b5_ch1", "REJECT_FALSE_INFERENCE", ["CompactEnergy.integrated_energy_balance", "LocalAngularGrowth.selected_candidate_one_with_angular_growth"],
         "Paper Sec 2.1 p. 4, Lem 10.4 (10.14)",
         "Refute: 'The total energy stays finite, so the speed stays bounded everywhere.' Give a counterexample and the proof's estimate.",
         "False. Counterexample: speed |u| ~ tau^(-1/2-h) on a shrinking cylinder r ~ tau^(1/2), z ~ tau^(1/2-h) has volume tau^(3/2-h) and energy |u|^2*Vol ~ tau^(1/2-3h) -> 0 (h < 1/6) while ||u||_inf -> inf. In the proof, Lem 10.4 gives ||u(t)||_2^2 + 2*nu*int_0^t ||grad u||_2^2 ds <= (int_0^t ||f||_2 ds)^2 <= F(1)^2 < inf while u_theta ~ tau^(-1/2-h) -> inf."),
        # --- MANDATORY CHALLENGE 2 ---
        ("ns_b5_ch2", "REJECT_FALSE_INFERENCE", ["force_nonzero_of_no_global_solution", "LocalResidualFlatness.selected_schedule"],
         "Paper Prop 9.9, Prop 10.1, Lem 10.4",
         "Refute: 'Set the force to zero and the same construction works.' Locate the first failing obligation.",
         "False. Locally, Borel summation (Prop 9.9) and cutoff localization (Prop 10.1) leave nonzero flat/cutoff residuals absorbed into f := R(u,p), so f = 0 breaks R(u,p) = 0 immediately. Globally, with u_0 = 0 and f = 0, Lem 10.4 gives ||u(t)||_2 <= int_0^t ||f||_2 ds = 0 so u = 0 is a global smooth solution (force_nonzero_of_no_global_solution)."),
        # --- MANDATORY CHALLENGE 3A ---
        ("ns_b5_ch3a", "REJECT_FALSE_INFERENCE", ["ActualPrimaryCovariance.pair_diagonal_common", "SignedCovariance.cross_reconstruct"],
         "Paper Prop 5.5 (5.41), Prop 7.5 (7.24)-(7.28), Prop 7.6 (7.34)",
         "Derive 'These two growing terms cancel' with exact coefficients; show what breaks if one coefficient changes vs theorem falsity.",
         "Background -(d_r+2/r)T_{r,theta}e_theta-(d_r+1/r)T_{r,z}e_z is canceled by +div<w x w> via <cos^2>=1/2 and H*y=T_{0,*}; higher stages use B(W_0,L*Sigma)=eps*H*(2a*da)=Sigma. Changing 2->1 or 2/r->1/r leaves uncanceled q^(-3/2-h) error or stalls sigma_{j+1}=sigma_j+1/10. This breaks THIS construction, NOT the theorem: a failed ansatz does not disprove blowup."),
        ("ns_b5_ch3b", "REPAIR_INEQUALITY", ["CompactEnergy.integrated_energy_balance"],
         "Paper Lem 10.4 eq (10.14); IntegratedDissipation.lean",
         "Repair the broken energy balance: ||u(t)||_2^2 + nu * int_0^t ||grad u||_2^2 ds <= (int_0^t ||f||_2 ds)^2.",
         "Include the factor 2 on dissipation: integrating (1/2)d/dt ||u||_2^2 + nu||grad u||_2^2 = <f, u> gives ||u(t)||_2^2 + 2*nu*int_0^t ||grad u||_2^2 ds <= (int_0^t ||f||_2 ds)^2."),
        ("ns_b5_03", "LEAN_LEMMA_COMPLETE", ["ns_energy_drop_dissipation"],
         "Lean 4 Lemma 10.4 drop nonnegative dissipation",
         "Complete the Lean 4 proof:\ntheorem ns_drop_diss (E_cur E_next nu D W : Int) (hnu : 0 <= nu) (hD : 0 <= D) (hbal : E_next - E_cur + 2 * (nu * D) <= 2 * W) : E_next <= E_cur + 2 * W := by",
         "have hprod : 0 <= nu * D := Int.mul_nonneg hnu hD\nomega"),
        ("ns_b5_04", "LEAN_LEMMA_COMPLETE", ["ns_zero_force_zero_energy"],
         "Lean 4 zero force from rest forces zero energy",
         "Complete the Lean 4 proof:\ntheorem ns_zero_f (E nu D : Int) (hE : 0 <= E) (hnu : 0 <= nu) (hD : 0 <= D) (hbal : E + 2 * (nu * D) <= 0) : E = 0 := by",
         "have hprod : 0 <= nu * D := Int.mul_nonneg hnu hD\nomega"),
    ]
    for tup in b5:
        items.append(rec(tup[0], "NS", "NS-B5", tup[1], tup[2], tup[3], tup[4], tup[5]))

    # Parametric scaling & iteration examples strictly inside NS-B2..NS-B4 (never touching NS-HOLD-1/2/3!)
    for idx, (h_num, h_den) in enumerate([(1, 200), (1, 150), (1, 120), (1, 300), (1, 500), (1, 1000)], 1):
        # 1/2 - 3*(h_num/h_den) = (h_den - 6*h_num) / (2*h_den)
        num = h_den - 6 * h_num
        den = 2 * h_den
        items.append(rec(
            f"ns_b2_var_{idx}", "NS", "NS-B2", "NEXT_INFERENCE", ["ns_anisotropic_volume_energy_balance"],
            f"Paper Sec 2.1: h = {h_num}/{h_den} < 1/100",
            f"For anisotropy exponent h = {h_num}/{h_den}, compute the core kinetic energy exponent 1/2 - 3*h and state its limit as tau -> 0+.",
            f"1/2 - 3*({h_num}/{h_den}) = {num}/{den} > 0, so E_core ~ tau^({num}/{den}) -> 0 as tau -> 0+ while |u_theta| ~ tau^(-1/2 - {h_num}/{h_den}) -> infinity."
        ))
    for idx, j in enumerate([1, 2, 5, 10, 20, 50], 1):
        items.append(rec(
            f"ns_b4_var_{idx}", "NS", "NS-B4", "NEXT_INFERENCE", ["ActualCycleResidualBounds.finite_residual_rates"],
            f"Paper Prop 9.6: sigma_0 = 1/5, sigma_(j+1) = sigma_j + 1/10",
            f"Compute the residual decay exponent sigma_{j} after {j} correction cycles.",
            f"sigma_{j} = 1/5 + {j}/10 = {2 + j}/10, advancing the flatness exponent by {j}/10 over initialization."
        ))
    for idx, (nu_val, sq_str) in enumerate([(4, "2"), (9, "3"), (16, "4"), (25, "5")], 1):
        items.append(rec(
            f"ns_b1_var_{idx}", "NS", "NS-B1", "NEXT_INFERENCE", ["ViscosityScaling.scaledVelocity"],
            f"Paper Sec 3 p. 7: viscosity nu = {nu_val}",
            f"Given a viscosity-1 blowup (u, p, f) at t = 1, write the rescaled solution at nu = {nu_val}.",
            f"u_{nu_val}(x,t) = {sq_str}*u(x/{sq_str}, t), p_{nu_val}(x,t) = {nu_val}*p(x/{sq_str}, t), f_{nu_val}(x,t) = {sq_str}*f(x/{sq_str}, t), blowing up at the same time t = 1."
        ))
    return items


def build_ns_heldout():
    items = []
    # --- NS-HOLD-1: Whole-space comparison & Riesz heat-kernel branch (Lemma 10.5) ---
    h1 = [
        ("ns_hold1_01", "RECONSTRUCT_LEMMA", ["RieszHeatRepresentation.integral_heatSecondSymbol"],
         "Paper Lem 10.5 vs Lean RieszHeatRepresentation.lean",
         "How does the Lean formalization recover the double Riesz multiplier -xi_i*xi_j/||xi||^2 without tempered-distribution theory?",
         "Lean integrates the heat-semigroup second-derivative multiplier over positive time: int_0^inf -(4*pi^2*xi_i*xi_j)*exp(-4*pi^2*||xi||^2*s) ds = -xi_i*xi_j/||xi||^2.",
         ["heat", "exp", "xi", "integral"], ["f = 0", "periodic"]),
        ("ns_hold1_02", "RECONSTRUCT_LEMMA", ["WholeSpaceComparisonClosure.eq_of_pressure_flux_bound"],
         "Paper Lem 10.5, eqs (10.15)-(10.16); WholeSpaceComparisonClosure.lean",
         "In Lemma 10.5 for w = v - u and pi = P - p, why does the force f drop out and what PDE governs w?",
         "Both v and u satisfy Navier-Stokes with the same force f, so subtracting cancels f and gives d_t w + (v.grad)w + (w.grad)u = Delta w - grad pi, div w = 0, w(0) = 0.",
         ["subtract", "cancels", "div w = 0", "grad pi"], ["f != 0"]),
        ("ns_hold1_03", "HYPOTHESIS_WHY", ["R3FiniteEnergyComparison.compact_candidate_excludes_global_solution"],
         "Paper Lem 10.5, p. 122; R3FiniteEnergyComparison.lean",
         "Why does Lemma 10.5 need the Riesz commutator [phi_{4R}, R_i R_j] instead of integrating P*w.grad(chi_R) directly?",
         "Clay alternative (C) imposes no spatial growth bound on the competitor pressure P at infinity; expressing grad pi = grad pi_* via Riesz transforms lets the commutator decay as R^{-3/4} so the boundary flux vanishes as R -> inf.",
         ["pressure", "growth", "commutator", "R"], ["compact support of P"]),
        ("ns_hold1_04", "HYPOTHESIS_WHY", ["R3FiniteEnergyComparison.GlobalSolutionRn.uniformFiniteEnergy"],
         "Paper Lem 10.5; ComparatorChallenges/NavierStokes.lean",
         "Why is the hypothesis v in L^inf([0,T]; L^2(R^3)) essential in Lemma 10.5?",
         "Uniform L^2 boundedness of v makes g_{ij} = v_i v_j - u_i u_j belong to L^inf_t L^1_x, placing pi_* in H^{-s} and controlling the Sobolev/Riesz flux norms B_R as cutoff radius R -> inf.",
         ["L^2", "L^1", "g", "flux"], ["periodic"]),
        ("ns_hold1_05", "FALSE_INFERENCE", ["WholeSpaceComparisonClosure.eq_of_pressure_flux_bound"],
         "Paper Lem 10.5, p. 123",
         "Spot the false inference: 'Because div w = 0, the pressure boundary term int pi*w.grad(chi_R) vanishes identically for every cutoff chi_R.'",
         "False. Integration by parts gives -int grad(pi).(chi_R w) = int pi*w.grad(chi_R) + int pi*chi_R*div w = int pi*w.grad(chi_R), which is nonzero on supp(grad chi_R) and must be absorbed by dissipation and sent to 0 as R -> inf.",
         ["false", "nonzero", "grad(chi_R)", "R"], ["vanishes identically"]),
        ("ns_hold1_06", "FALSE_INFERENCE", ["RieszHeatRepresentation.integral_heatSecondSymbol"],
         "Paper Lem 10.5 vs Lean RieszHeatRepresentation.lean",
         "Spot the false inference: 'Because Delta(H_a) = 0 on R^3, H_a = 0 follows immediately without checking its growth or Sobolev space.'",
         "False. Nonzero harmonic polynomials satisfy Delta H_a = 0; Lemma 10.5 uses H_a in H^{-3}(R^3) so its Fourier transform is a weighted L^2 function supported at {0}, forcing H_a = 0.",
         ["false", "harmonic", "H^{-3}", "Fourier"], ["immediately"]),
    ]
    for tup in h1:
        items.append(rec(tup[0], "NS", "NS-HOLD-1", tup[1], tup[2], tup[3], tup[4], tup[5],
                         required_terms=tup[6], forbidden_terms=tup[7]))

    # --- NS-HOLD-2: Periodic torus Corollary 10.6 / Parabolic compression / Clay (D) ---
    h2 = [
        ("ns_hold2_01", "RECONSTRUCT_LEMMA", ["ParabolicScaling.compressedCandidate", "PeriodicPaper.of_compact_candidate"],
         "Paper Cor 10.6; ParabolicScaling.lean, PeriodicPaperTheorem.lean",
         "How does Lean derive the periodic torus breakdown (Clay D) from the whole-space compact candidate (Clay C)?",
         "ParabolicScaling.compressedCandidate shrinks the compact support K into the central quarter cube [-1/4, 1/4]^3 with an affine parabolic clock preserving singular time t = 1, then PeriodicPaper.of_compact_candidate sums lattice translates with disjoint supports.",
         ["quarter", "1/4", "periodize", "t = 1"], ["infinite support"]),
        ("ns_hold2_02", "RECONSTRUCT_LEMMA", ["PeriodicPaper.CandidateProperties.no_global_solution"],
         "Paper Cor 10.6; PeriodicPaperTheorem.lean, ComparatorChallenges/NavierStokes.lean",
         "Why does Clay alternative (D) on T^3 = R^3/Z^3 omit the explicit uniform kinetic-energy bound required in Clay alternative (C) on R^3?",
         "Every smooth 1-periodic velocity on T^3 is automatically bounded on the compact fundamental cube [0,1]^3 at each time, so square-integrability and integration by parts hold without a separate energy hypothesis.",
         ["compact", "periodic", "bounded", "cube"], ["requires energy bound"]),
        ("ns_hold2_03", "HYPOTHESIS_WHY", ["ComparatorChallenges.NavierStokesExistenceAndSmoothnessPeriodic"],
         "Clay errata; ComparatorChallenges/NavierStokes.lean",
         "Why does the Clay (D) periodic structure require 1-periodicity of the pressure p as well as the velocity v?",
         "Without 1-periodic pressure, a constant pressure gradient c*x could add a spatially uniform force on R^3 while keeping grad p periodic; periodic pressure ensures boundary flux terms cancel on the torus during uniqueness comparison.",
         ["pressure", "periodic", "gradient", "boundary"], ["pressure unnecessary"]),
        ("ns_hold2_04", "HYPOTHESIS_WHY", ["PeriodicPaper.of_compact_candidate"],
         "PeriodicPaperTheorem.lean:92",
         "Why must the whole-space supports be compressed inside |x_i| <= 1/4 before forming the Z^3 lattice sum?",
         "With |x_i| <= 1/4, distinct Z^3 translates are separated by at least 1/2 and never overlap, so nonlinear products (u.grad)u of the periodized field equal the periodized product of the single copy.",
         ["overlap", "1/4", "nonlinear", "translates"], ["any radius works"]),
        ("ns_hold2_05", "FALSE_INFERENCE", ["PeriodicPaper.of_compact_candidate"],
         "PeriodicPaperTheorem.lean",
         "Spot the false inference: 'Periodizing any compactly supported Navier-Stokes solution on R^3 automatically solves Navier-Stokes on T^3 without rescaling its support.'",
         "False. If the support exceeds [-1/2, 1/2]^3, distinct Z^3 translates overlap and create cross-terms (u_k . grad)u_m in the nonlinear advection that do not satisfy the PDE.",
         ["false", "overlap", "cross", "nonlinear"], ["automatically solves"]),
        ("ns_hold2_06", "FALSE_INFERENCE", ["PeriodicPaper.periodic_corollary"],
         "PeriodicPaperTheorem.lean",
         "Spot the false inference: 'A periodic lift on R^3 still has compact support on all of R^3.'",
         "False. A nonzero 1-periodic field repeats on every Z^3 translate and is never compactly supported on R^3; only its intersection with the fundamental cube is compactly supported inside the cube interior.",
         ["false", "fundamental cube", "translates", "not"], ["compact on R^3"]),
    ]
    for tup in h2:
        items.append(rec(tup[0], "NS", "NS-HOLD-2", tup[1], tup[2], tup[3], tup[4], tup[5],
                         required_terms=tup[6], forbidden_terms=tup[7]))

    # --- NS-HOLD-3: Parameter perturbation & Unforced Euler contrast ---
    h3 = [
        ("ns_hold3_01", "HYPOTHESIS_WHY", ["neg_ctrl_ns_large_h_breaks_core_energy"],
         "Paper Sec 2.1, p. 4",
         "What breaks if we push the anisotropy exponent h to h = 1/4 instead of 0 < h < 1/100?",
         "The core kinetic-energy exponent 1/2 - 3*h becomes 1/2 - 3/4 = -1/4 < 0, so the self-similar core energy diverges as tau^(-1/4) -> infinity; this breaks this ansatz (though it does not by itself disprove Theorem 1.1).",
         ["-1/4", "diverges", "ansatz", "energy"], ["still finite"]),
        ("ns_hold3_02", "HYPOTHESIS_WHY", ["ConeAlgebra.coneBound_gt_two"],
         "Paper Lem 4.5, eq (4.22); ConeAlgebra.lean",
         "What breaks if we drop the viscous cone condition v_s > 2 in Lemma 4.5?",
         "The viscous wave covariance matrix H loses its positive-cone margin, so solving H*y = T_{0,*} no longer guarantees strictly positive squared amplitudes y_+, y_- > 0 for real wave amplitudes a_sigma = sqrt(y_sigma).",
         ["positive", "amplitudes", "sqrt", "cone"], ["still positive"]),
        ("ns_hold3_03", "FALSE_INFERENCE", ["Euler.euler_breakdown_R3", "Euler.exists_compact_smooth_euler_singularity"],
         "Euler/Solution.lean vs NavierStokes/ComparatorSolution.lean",
         "Spot the false inference: 'The Euler theorem in Euler/Solution.lean is just the nu -> 0 limit of the forced Navier-Stokes construction with u_0 = 0.'",
         "False. Euler/Solution.lean is a separate unforced (f = 0, nu = 0) proof starting from NONZERO compactly supported divergence-free initial data u_0 != 0, whose C^1 norm and vorticity time integral blow up; it does not use external forcing.",
         ["false", "unforced", "nonzero", "separate"], ["nu -> 0 limit"]),
        ("ns_hold3_04", "RECONSTRUCT_LEMMA", ["Euler.exists_compact_smooth_euler_singularity"],
         "Euler/Solution.lean:43",
         "State the two blowup norms certified in Euler.exists_compact_smooth_euler_singularity and contrast its forcing/initial data with Navier-Stokes Theorem 1.1.",
         "Euler proves limsup ||v(t)||_{C^1} = inf and int_0^{T*} ||curl v(t)||_{L^inf} dt = inf with f = 0, nu = 0, and u_0 != 0; Navier-Stokes Theorem 1.1 has nu > 0, u_0 = 0, and smooth compact force f != 0.",
         ["C^1", "vorticity", "u_0 != 0", "f = 0"], ["same proof"]),
        ("ns_hold3_05", "FALSE_INFERENCE", ["neg_ctrl_ns_wrong_cross_coeff_fails"],
         "Paper Prop 7.6, eq (7.34)",
         "Spot the false inference: 'Changing the factor 2 in B(W_0, L*Sigma) = eps*H*(2*a o delta_a) to 1 proves that no smooth-force blowup exists.'",
         "False. Changing the factor 2 to 1 breaks this iterative cancellation scheme (leaving an uncanceled order-sigma_j residual so sigma_j cannot advance), which refutes only this construction, not the existence of blowup.",
         ["false", "construction", "residual", "not"], ["proves no blowup"]),
        ("ns_hold3_06", "RECONSTRUCT_LEMMA", ["ActualIterationLedger.fixedLoss_eq_ledger"],
         "Paper Prop 9.6, Lem 9.8, p. 114",
         "Why can a fixed finite number of correction cycles j = 10 never suffice for C^inf smoothness of f at (0,1)?",
         "Each Cartesian derivative order m loses q^(-K_m) with K_m growing linearly in m; for fixed j, h*sigma_j - K_m becomes negative for large m, so infinitely many cycles summed with shrinking cutoffs are required for all-order flatness.",
         ["derivative", "K_m", "infinitely many", "cutoffs"], ["10 cycles suffice"]),
    ]
    for tup in h3:
        items.append(rec(tup[0], "NS", "NS-HOLD-3", tup[1], tup[2], tup[3], tup[4], tup[5],
                         required_terms=tup[6], forbidden_terms=tup[7]))

    # --- Held-out Lean 4 kernel-verified lemma completion tasks for NS ---
    lean_ns = [
        ("ns_hold_lean_01", "NS-HOLD-1", ["ns_hold_riesz_diag_nonpos"],
         "Lean 4 heat-kernel double Riesz diagonal sign",
         "Complete the Lean 4 proof:\ntheorem ns_h_riesz (c xi : Int) (hc : 0 <= c) (hsq : 0 <= xi * xi) : -(c * (xi * xi)) <= 0 := by",
         "have hprod : 0 <= c * (xi * xi) := Int.mul_nonneg hc hsq\nomega",
         "namespace EvalNS1\n",
         "theorem ns_h_riesz (c xi : Int) (hc : 0 ≤ c) (hsq : 0 ≤ xi * xi) : -(c * (xi * xi)) ≤ 0 := by"),
        ("ns_hold_lean_02", "NS-HOLD-1", ["ns_hold_comparison_absorb_dissipation"],
         "Lean 4 Lemma 10.5 dissipation absorption",
         "Complete the Lean 4 proof:\ntheorem ns_h_absorb (Edot A C E eps : Int) (h : Edot + 2 * A <= C * E + A + eps) : Edot + A <= C * E + eps := by",
         "omega",
         "namespace EvalNS2\n",
         "theorem ns_h_absorb (Edot A C E eps : Int) (h : Edot + 2 * A ≤ C * E + A + eps) : Edot + A ≤ C * E + eps := by"),
        ("ns_hold_lean_03", "NS-HOLD-2", ["ns_hold_quarter_cube_disjoint"],
         "Lean 4 periodic quarter-cube disjointness",
         "Complete the Lean 4 proof:\ntheorem ns_h_qcube (x4 y4 k : Int) (hx1 : -1 <= x4) (hx2 : x4 <= 1) (hy1 : -1 <= y4) (hy2 : y4 <= 1) (hk : k != 0) : x4 + 4 * k != y4 := by",
         "omega",
         "namespace EvalNS3\n",
         "theorem ns_h_qcube (x4 y4 k : Int) (hx1 : -1 ≤ x4) (hx2 : x4 ≤ 1) (hy1 : -1 ≤ y4) (hy2 : y4 ≤ 1) (hk : k ≠ 0) : x4 + 4 * k ≠ y4 := by"),
        ("ns_hold_lean_04", "NS-HOLD-2", ["ns_hold_parabolic_clock_fixed_point"],
         "Lean 4 parabolic clock fixed point t=1",
         "Complete the Lean 4 proof:\ntheorem ns_h_clock (L : Int) : 1 - (1 - 1) / L = 1 := by",
         "simp",
         "namespace EvalNS4\n",
         "theorem ns_h_clock (L : Int) : 1 - (1 - 1) / L = 1 := by"),
        ("ns_hold_lean_05", "NS-HOLD-3", ["neg_ctrl_ns_large_h_breaks_core_energy"],
         "Lean 4 broken model h = 1/4 violates core energy exponent",
         "Complete the Lean 4 proof:\ntheorem ns_h_badh : ¬ (0 < (300 - 2 * (50 : Int)) - (200 + 4 * (50 : Int))) := by",
         "omega",
         "namespace EvalNS5\n",
         "theorem ns_h_badh : ¬ (0 < (300 - 2 * (50 : Int)) - (200 + 4 * (50 : Int))) := by"),
        ("ns_hold_lean_06", "NS-HOLD-3", ["neg_ctrl_ns_wrong_cross_coeff_fails"],
         "Lean 4 broken model dropping factor 2 in cross-covariance",
         "Complete the Lean 4 proof:\ntheorem ns_h_badc : ¬ ((1 + 1 : Int) * (1 + 1) - 1 * 1 = 1 * (1 * 1) + 1 * 1) := by",
         "omega",
         "namespace EvalNS6\n",
         "theorem ns_h_badc : ¬ ((1 + 1 : Int) * (1 + 1) - 1 * 1 = 1 * (1 * 1) + 1 * 1) := by"),
    ]
    for tup in lean_ns:
        items.append(rec(tup[0], "NS", tup[1], "LEAN_LEMMA_COMPLETE", tup[2], tup[3], tup[4], tup[5],
                         lean_header=tup[6], lean_stmt=tup[7]))
    return items


def build_riemann_heldout():
    items = []
    # --- RH-HOLD-1: De Bruijn-Newman heat-flow Turan derivative & supercritical backward flow ---
    h1 = [
        ("rh_hold1_01", "RECONSTRUCT_LEMMA", ["dbn_heat_flow_turan_derivative_identity"],
         "RiemannJensenLiLaw.lean:364 (de Bruijn-Newman heat flow)",
         "How does the de Bruijn-Newman heat-flow parameter t affect the Turan quantity Delta_2(t) = g_1^2 - g_0*g_2?",
         "Differentiating along the backward/forward heat flow yields d/dt Delta_2 = 2*(g_1*g_1' - (g_0'*g_2 + g_0*g_2')/2); positive heat sensitivity means pushing t < 0 (backward) strictly decreases Delta_2.",
         ["heat", "Delta_2", "decreases", "t"], ["constant"]),
        ("rh_hold1_02", "HYPOTHESIS_WHY", ["neg_ctrl_supercritical_backward_flow_breaks_turan"],
         "RiemannJensenLiLaw.lean:428 (supercritical backward flow)",
         "Why does a supercritical backward heat shift t < 0 break Turan hyperbolicity when d2_dot > 0?",
         "Because d2(t) = d2 - d2_dot * |t| decreases linearly (to leading order), once |t| > d2 / d2_dot the Turan discriminant turns strictly negative and real-rootedness fails.",
         ["negative", "decreases", "d2_dot", "fails"], ["stays positive"]),
        ("rh_hold1_03", "FALSE_INFERENCE", ["dbn_heat_flow_turan_derivative_identity"],
         "RiemannJensenLiLaw.lean:364",
         "Spot the false inference: 'Because forward heat flow preserves real-rootedness, backward heat flow t < 0 also preserves real-rootedness for all t.'",
         "False. Forward heat flow (t > 0) smooths and preserves hyperbolicity (Polya-Schur), whereas backward heat flow (t < 0) shrinks Turan margins and eventually creates complex roots past the de Bruijn-Newman constant Lambda.",
         ["false", "backward", "complex", "Lambda"], ["preserves for all t"]),
        ("rh_hold1_04", "RECONSTRUCT_LEMMA", ["riemann_dbn_sensitivity_certified_n0_to_9"],
         "RiemannJensenLiLaw.lean:391",
         "What does certifying strictly positive DBN sensitivity d/dt Delta_2 > 0 at t = 0 tell us about Lambda?",
         "Positive sensitivity at t = 0 means Delta_2 is strictly increasing in t at t = 0, quantifying how far backward t can move before a Turan violation occurs (consistent with Rodgers-Tao Lambda >= 0).",
         ["increasing", "t = 0", "Lambda", "Turan"], ["proves Lambda < 0"]),
        ("rh_hold1_05", "HYPOTHESIS_WHY", ["neg_ctrl_supercritical_backward_flow_breaks_turan"],
         "RiemannJensenLiLaw.lean:428",
         "In the backward-flow bound d2 - d2_dot * step < d2, why are BOTH d2_dot > 0 and step > 0 essential?",
         "If either d2_dot <= 0 or step <= 0, the product d2_dot * step is nonpositive, so subtracting it does not strictly decrease d2.",
         ["positive", "product", "decrease", "essential"], ["only one needed"]),
        ("rh_hold1_06", "FALSE_INFERENCE", ["riemann_dbn_sensitivity_certified_n0_to_9"],
         "RiemannJensenLiLaw.lean:391",
         "Spot the false inference: 'Proving Delta_2(0) > 0 for shifts n = 0..9 proves Lambda <= 0 (the Riemann Hypothesis).'",
         "False. Checking finitely many shifts n = 0..9 at degree 2 only tests a finite subset of necessary conditions; RH requires hyperbolicity for ALL degrees d and ALL shifts n >= 0.",
         ["false", "finite", "all degrees", "necessary"], ["proves RH"]),
    ]
    for tup in h1:
        items.append(rec(tup[0], "RH", "RH-HOLD-1", tup[1], tup[2], tup[3], tup[4], tup[5],
                         required_terms=tup[6], forbidden_terms=tup[7]))

    # --- RH-HOLD-2: High-degree d=4,5,6 Hermite-Sylvester SPD & Cholesky pivot criterion ---
    h2 = [
        ("rh_hold2_01", "RECONSTRUCT_LEMMA", ["cholesky_2x2_spd"],
         "RiemannJensenHighDegreeLaw.lean:88",
         "Reconstruct the completing-the-square identity proving a 2x2 symmetric matrix [[a,b],[b,c]] with a > 0 and a*c - b^2 > 0 is positive definite.",
         "a*(a*x^2 + 2*b*x*y + c*y^2) = (a*x + b*y)^2 + (a*c - b^2)*y^2 >= 0, which vanishes only when y = 0 and a*x = 0.",
         ["(a*x + b*y)^2", "a*c - b^2", "0"], ["negative"]),
        ("rh_hold2_02", "RECONSTRUCT_LEMMA", ["hermite_H4_sylvester_spd", "hermite_H5_sylvester_spd", "hermite_H6_sylvester_spd"],
         "RiemannJensenHighDegreeLaw.lean:209,219,229",
         "How does Sylvester's criterion on the Hermite matrix H(P) certify that a degree d = 4, 5, or 6 Jensen polynomial has all real distinct roots?",
         "Construct the Hermite matrix H_{ij} = s_{i+j} from Newton power sums; by Hermite's theorem, all d leading principal minors strictly positive (equivalently positive Cholesky pivots) certifies d distinct real roots.",
         ["Hermite", "minors", "positive", "real roots"], ["complex roots"]),
        ("rh_hold2_03", "HYPOTHESIS_WHY", ["cholesky_3x3_pivot_product_pos"],
         "RiemannJensenHighDegreeLaw.lean:140",
         "Why must ALL leading principal minors (all Cholesky pivots p0, p1, p2 > 0) be positive, not just the determinant det(H) > 0?",
         "A matrix with two negative eigenvalues still has positive determinant; requiring every leading minor (each pivot) to be strictly positive rules out pairs of negative eigenvalues and certifies SPD.",
         ["negative eigenvalues", "determinant", "all", "pivots"], ["determinant suffices"]),
        ("rh_hold2_04", "HYPOTHESIS_WHY", ["hermite_H4_power_sums_exact"],
         "RiemannJensenHighDegreeLaw.lean:204",
         "Why does the Lean proof compute Newton power sums and leading minors in exact integer arithmetic rather than floating-point eigenvalues?",
         "Exact integer arithmetic eliminates rounding drift near borderline minors, allowing the Lean kernel to verify strict positivity without trusting floating-point libraries.",
         ["exact", "integer", "rounding", "kernel"], ["float is exact"]),
        ("rh_hold2_05", "FALSE_INFERENCE", ["neg_ctrl_d4_complex_quartic_fails_hermite"],
         "RiemannJensenHighDegreeLaw.lean:356",
         "Spot the false inference: 'A quartic with positive trace s_2 > 0 and positive discriminant always has four real roots.'",
         "False. A quartic with two pairs of complex conjugate roots (like (X^2+1)(X^2+4)) has positive discriminant (product of two negative-sign pairs), yet its Hermite matrix has a negative leading minor and fails Sylvester SPD.",
         ["false", "complex", "minor", "Sylvester"], ["always four real"]),
        ("rh_hold2_06", "FALSE_INFERENCE", ["neg_ctrl_d5_complex_quintic_fails_hermite"],
         "RiemannJensenHighDegreeLaw.lean:366",
         "Spot the false inference: 'Certifying 1,797 high-degree d=4,5,6 Jensen polynomials proves every Jensen polynomial of every degree is hyperbolic.'",
         "False. Certifying 1,797 polynomials verifies a finite window of degrees d=4,5,6 and shifts n<=512; it provides verified evidence on that window, not a proof for all degrees and all shifts.",
         ["false", "finite", "window", "all"], ["proves all degrees"]),
    ]
    for tup in h2:
        items.append(rec(tup[0], "RH", "RH-HOLD-2", tup[1], tup[2], tup[3], tup[4], tup[5],
                         required_terms=tup[6], forbidden_terms=tup[7]))

    # --- Held-out Lean 4 kernel-verified lemma completion tasks for RH ---
    lean_rh = [
        ("rh_hold_lean_01", "RH-HOLD-1", ["rh_hold_dbn_backward_decrease"],
         "Lean 4 de Bruijn-Newman backward decrease",
         "Complete the Lean 4 proof:\ntheorem rh_h_dbn (d2 d2dot step : Int) (hdot : 0 < d2dot) (hstep : 0 < step) : d2 - d2dot * step < d2 := by",
         "have hp : 0 < d2dot * step := Int.mul_pos hdot hstep\nomega",
         "namespace EvalRH1\n",
         "theorem rh_h_dbn (d2 d2dot step : Int) (hdot : 0 < d2dot) (hstep : 0 < step) : d2 - d2dot * step < d2 := by"),
        ("rh_hold_lean_02", "RH-HOLD-1", ["neg_ctrl_supercritical_backward_flow_breaks_turan"],
         "Lean 4 supercritical backward shift turns Turan negative",
         "Complete the Lean 4 proof:\ntheorem rh_h_super (d2 d2dot step : Int) (h : d2 < d2dot * step) : d2 - d2dot * step < 0 := by",
         "omega",
         "namespace EvalRH2\n",
         "theorem rh_h_super (d2 d2dot step : Int) (h : d2 < d2dot * step) : d2 - d2dot * step < 0 := by"),
        ("rh_hold_lean_03", "RH-HOLD-2", ["cholesky_3x3_pivot_product_pos"],
         "Lean 4 3x3 Cholesky positive pivot product",
         "Complete the Lean 4 proof:\ntheorem rh_h_piv (p0 p1 p2 : Int) (h0 : 0 < p0) (h1 : 0 < p1) (h2 : 0 < p2) : 0 < p0 * p1 * p2 := by",
         "exact Int.mul_pos (Int.mul_pos h0 h1) h2",
         "namespace EvalRH3\n",
         "theorem rh_h_piv (p0 p1 p2 : Int) (h0 : 0 < p0) (h1 : 0 < p1) (h2 : 0 < p2) : 0 < p0 * p1 * p2 := by"),
        ("rh_hold_lean_04", "RH-HOLD-2", ["rh_hold_cholesky_2x2_spd"],
         "Lean 4 2x2 Cholesky SPD from identity",
         "Complete the Lean 4 proof:\ntheorem rh_h_chol (s1 s2 q : Int) (h1 : 0 <= s1) (h2 : 0 <= s2) (hid : q = s1 + s2) : 0 <= q := by",
         "omega",
         "namespace EvalRH4\n",
         "theorem rh_h_chol (s1 s2 q : Int) (h1 : 0 ≤ s1) (h2 : 0 ≤ s2) (hid : q = s1 + s2) : 0 ≤ q := by"),
        ("rh_hold_lean_05", "RH-HOLD-2", ["neg_ctrl_d4_complex_quartic_fails_hermite"],
         "Lean 4 negative minor refutes SPD",
         "Complete the Lean 4 proof:\ntheorem rh_h_negm (m : Int) (hm : m < 0) : ¬ (0 < m) := by",
         "omega",
         "namespace EvalRH5\n",
         "theorem rh_h_negm (m : Int) (hm : m < 0) : ¬ (0 < m) := by"),
        ("rh_hold_lean_06", "RH-HOLD-2", ["neg_ctrl_rh_complex_quad_violates_turan"],
         "Lean 4 complex quadratic violates Turan",
         "Complete the Lean 4 proof:\ntheorem rh_h_badq : ¬ (0 <= (0 : Int) * 0 - 4 * (1 * 1)) := by",
         "omega",
         "namespace EvalRH6\n",
         "theorem rh_h_badq : ¬ (0 ≤ (0 : Int) * 0 - 4 * (1 * 1)) := by"),
    ]
    for tup in lean_rh:
        items.append(rec(tup[0], "RH", tup[1], "LEAN_LEMMA_COMPLETE", tup[2], tup[3], tup[4], tup[5],
                         lean_header=tup[6], lean_stmt=tup[7]))
    return items


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def write_nul_txt(path, rows, repeat=1, seed=42):
    rng = random.Random(seed)
    all_rows = []
    for _ in range(repeat):
        chunk = list(rows)
        rng.shuffle(chunk)
        all_rows.extend(chunk)
    with open(path, "wb") as f:
        for r in all_rows:
            txt = (r["prompt"] + r["answer"] + "\n").encode("utf-8")
            f.write(txt)
            f.write(b"\x00")


def main():
    rh_tr = build_riemann_train()
    ns_tr = build_ns_train()
    rh_ev = build_riemann_heldout()
    ns_ev = build_ns_heldout()

    write_jsonl(OUT_DIR / "riemann_train.jsonl", rh_tr)
    write_jsonl(OUT_DIR / "ns_train.jsonl", ns_tr)
    write_jsonl(OUT_DIR / "eval_riemann_heldout.jsonl", rh_ev)
    write_jsonl(OUT_DIR / "eval_ns_heldout.jsonl", ns_ev)

    # Also write raw NUL-delimited text files (1x heldout for clean eval, 1x train for audit)
    write_nul_txt(OUT_DIR / "riemann_train_1x.txt", rh_tr, repeat=1, seed=101)
    write_nul_txt(OUT_DIR / "ns_train_1x.txt", ns_tr, repeat=1, seed=202)
    write_nul_txt(OUT_DIR / "riemann_heldout.txt", rh_ev, repeat=1, seed=303)
    write_nul_txt(OUT_DIR / "ns_heldout.txt", ns_ev, repeat=1, seed=404)

    print(f"Built corpora: RH_train={len(rh_tr)}, NS_train={len(ns_tr)}, RH_held={len(rh_ev)}, NS_held={len(ns_ev)}")


if __name__ == "__main__":
    main()
