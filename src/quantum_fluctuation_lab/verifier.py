"""
Quantum Fluctuation Lab - Verifier
==================================
An independent cross-checking layer. For every quantity the app shows, the
verifier recomputes it by a DIFFERENT method (not by calling the app's own
formula) and compares:

  * thermal occupation      vs  canonical-ensemble partition sum
  * single-mode covariance  vs  symplectic construction S (nu I) S^T, and a
                                Fock-space squeezed-vacuum state
  * two-mode covariance     vs  two-mode symplectic matrix, and a Fock-space
                                two-mode squeezed vacuum (series sums)
  * entanglement verdict    vs  partial-transpose symplectic eigenvalue,
                                Duan/EPR criterion and log-negativity
  * qubit states            vs  kron-built vectors, SVD/Schmidt entropy,
                                tensor partial trace, bit-label order
  * encoding separation     vs  closed-form Bayes error (erf) and Monte Carlo
  * CV teleportation        vs  det-based Gaussian fidelity, Monte Carlo of the
                                Braunstein-Kimble protocol
  * qubit teleportation     vs  Pauli-channel average over random states and a
                                full 3-qubit teleportation circuit
  * physical validity       V + i*Omega/2 >= 0, symmetric/PSD ring matrices

Use from the GUI (Verifier tab), or from a terminal:

    python -m quantum_fluctuation_lab.verifier            # quick + deep checks
    python -m quantum_fluctuation_lab.verifier --quick    # skip Monte Carlo / Fock-space checks

Exit code is 0 when every check passes.
"""
from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass

import numpy as np

from . import physics as P


# ------------------------------------------------------------------ results
@dataclass
class Check:
    area: str
    name: str
    ok: bool
    expected: str
    found: str
    error: float = 0.0
    note: str = ""


def _fmt(x):
    a = np.asarray(x)
    if a.size == 1:
        v = a.reshape(-1)[0]
        if isinstance(v, (bool, np.bool_)):
            return str(bool(v))
        if isinstance(v, str):
            return v
        return f"{float(v):.8g}"
    return f"array{tuple(a.shape)}"


def _close(area, name, expected, found, tol):
    err = float(np.max(np.abs(np.asarray(found) - np.asarray(expected))))
    return Check(area, name, err <= tol, _fmt(expected), _fmt(found), err, f"tolerance {tol:g}")


def _true(area, name, cond, expected="True", found=None, note=""):
    cond = bool(cond)
    return Check(area, name, cond, expected, str(cond) if found is None else found, 0.0 if cond else 1.0, note)


def _same(area, name, expected, found, note=""):
    ok = expected == found
    return Check(area, name, ok, str(expected), str(found), 0.0 if ok else 1.0, note)


# ------------------------------------------------- independent references
def ref_nbar(T):
    """Mean occupation from the canonical ensemble, E_k = k (hbar*omega = 1)."""
    if T <= 0:
        return 0.0
    k = np.arange(0, 4000)
    w = np.exp(-k / T)
    return float((k * w).sum() / w.sum())


def ref_single_cov(T, r, theta):
    """Covariance as S (nu I) S^T with S = R(theta) diag(e^-r, e^r) R(theta)^T."""
    nu = ref_nbar(T) + 0.5
    c, s = math.cos(theta), math.sin(theta)
    R = np.array([[c, -s], [s, c]])
    S = R @ np.diag([math.exp(-r), math.exp(r)]) @ R.T
    return nu * (S @ S.T)


def ref_tmsv_cov(r, n=0.0):
    """Two-mode squeezed thermal covariance from the two-mode symplectic matrix."""
    Z = np.diag([1.0, -1.0])
    ch, sh = math.cosh(r), math.sinh(r)
    S = np.block([[ch * np.eye(2), sh * Z], [sh * Z, ch * np.eye(2)]])
    return (n + 0.5) * (S @ S.T)


def fock_squeezed_vacuum_variances(r, dim=400):
    """Var(X), Var(P) of S(r)|0> built in a truncated Fock space."""
    k = np.arange(dim // 2)
    logc = (0.5 * np.array([math.lgamma(2 * i + 1) for i in k]) - k * math.log(2.0)
            - np.array([math.lgamma(i + 1) for i in k]))
    c = (-math.tanh(r)) ** k * np.exp(logc) / math.sqrt(math.cosh(r))
    psi = np.zeros(dim)
    psi[2 * k] = c
    a = np.diag(np.sqrt(np.arange(1, dim)), 1)
    X = (a + a.T) / math.sqrt(2)
    Pq = (a - a.T) / (1j * math.sqrt(2))
    return float(psi @ X @ X @ psi), float(psi @ (Pq @ Pq).real @ psi)


def fock_tmsv_cov(r, K=800):
    """Covariance of (cosh r)^-1 sum_k tanh^k r |k,k> from series sums."""
    t, k = math.tanh(r), np.arange(K)
    c = t ** k / math.cosh(r)
    nbar = float((c ** 2 * k).sum())                         # <a^+ a> = <b^+ b>
    ab = float((c[:-1] * c[1:] * np.arange(1, K)).sum())     # <a b>
    vx = 0.5 + nbar
    return np.array([[vx, 0, ab, 0], [0, vx, 0, -ab], [ab, 0, vx, 0], [0, -ab, 0, vx]])


def ref_bayes_error(a, v0, v1):
    """Exact equal-prior error for symbol 0 ~ N(0, v0) vs symbol 1 ~ N(a, v1) (maximum likelihood)."""
    A = 1 / (2 * v0) - 1 / (2 * v1)
    B = a / v1
    C = -a * a / (2 * v1) - 0.5 * math.log(v1 / v0)           # log p1 - log p0 = A x^2 + B x + C
    f = lambda x: A * x * x + B * x + C
    if abs(A) < 1e-12:
        roots = [-C / B] if abs(B) > 1e-12 else []
    else:
        disc = B * B - 4 * A * C
        roots = sorted([(-B - math.sqrt(disc)) / (2 * A), (-B + math.sqrt(disc)) / (2 * A)]) if disc > 0 else []
    edges = [-math.inf] + roots + [math.inf]
    Phi = lambda x, mu, v: 0.5 * (1 + math.erf((x - mu) / math.sqrt(2 * v)))
    e0 = e1 = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        if math.isinf(lo) and math.isinf(hi):
            mid = 0.0
        elif math.isinf(lo):
            mid = hi - 1.0
        elif math.isinf(hi):
            mid = lo + 1.0
        else:
            mid = 0.5 * (lo + hi)
        if f(mid) > 0:                                         # decide "1" here
            e0 += Phi(hi, 0, v0) - Phi(lo, 0, v0)
        else:
            e1 += Phi(hi, a, v1) - Phi(lo, a, v1)
    return 0.5 * (e0 + e1)


def mc_bayes_error(a, v0, v1, N=400_000, seed=3):
    """Monte Carlo decoding with the maximum-likelihood rule."""
    rng = np.random.default_rng(seed)
    x0 = rng.normal(0, math.sqrt(v0), N)
    x1 = rng.normal(a, math.sqrt(v1), N)
    ll = lambda x, mu, v: -0.5 * np.log(v) - (x - mu) ** 2 / (2 * v)
    wrong0 = ll(x0, a, v1) > ll(x0, 0, v0)
    wrong1 = ll(x1, 0, v0) >= ll(x1, a, v1)
    return float(0.5 * (wrong0.mean() + wrong1.mean()))


def mc_teleport(r, exc, alpha, N=400_000, seed=11):
    """Simulate unity-gain Braunstein-Kimble teleportation of a coherent state."""
    rng = np.random.default_rng(seed)
    V2 = ref_tmsv_cov(r)
    z = rng.multivariate_normal(np.zeros(4), V2, size=N)              # X1, P1, X2, P2
    vin = rng.normal(0.0, math.sqrt(0.5), size=(N, 2)) + np.array([alpha, 0.0])
    noise = rng.normal(0.0, math.sqrt(exc), size=(N, 2)) if exc > 0 else 0.0
    out = np.column_stack([vin[:, 0] - z[:, 0] + z[:, 2], vin[:, 1] + z[:, 1] + z[:, 3]]) + noise
    mean, cov = out.mean(axis=0), np.cov(out.T)
    M = cov + 0.5 * np.eye(2)
    d = mean - np.array([alpha, 0.0])
    F = float(np.exp(-0.5 * d @ np.linalg.solve(M, d)) / math.sqrt(np.linalg.det(M)))
    return F, mean


def random_pure_states(k, seed=5):
    rng = np.random.default_rng(seed)
    v = rng.normal(size=(k, 2)) + 1j * rng.normal(size=(k, 2))
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def pauli_channel_fidelities(p, states):
    X = np.array([[0, 1], [1, 0]], complex)
    Y = np.array([[0, -1j], [1j, 0]])
    Z = np.array([[1, 0], [0, -1]], complex)
    out = []
    for psi in states:
        rho = np.outer(psi, psi.conj())
        rho2 = (1 - 0.75 * p) * rho + (p / 4) * sum(U @ rho @ U.conj().T for U in (X, Y, Z))
        out.append(float(np.real(psi.conj() @ rho2 @ psi)))
    return np.array(out)


def teleport_circuit_fidelities(psi):
    """Full noiseless 3-qubit teleportation: fidelity and probability for each of the 4 outcomes."""
    s2 = 1 / math.sqrt(2)
    bell = np.zeros((2, 2), complex)
    bell[0, 0] = bell[1, 1] = s2
    t = np.einsum("a,bc->abc", psi, bell)           # q0 = input, q1 = Alice half, q2 = Bob half
    t[1] = t[1, ::-1, :].copy()                      # CNOT(q0 -> q1)
    t = np.stack([(t[0] + t[1]) * s2, (t[0] - t[1]) * s2])   # Hadamard on q0
    res = []
    for m0 in (0, 1):
        for m1 in (0, 1):
            bob = t[m0, m1, :].copy()
            prob = float(np.vdot(bob, bob).real)
            bob /= math.sqrt(prob)
            if m1:
                bob = bob[::-1].copy()               # X^m1
            if m0:
                bob = bob * np.array([1, -1])        # Z^m0
            res.append((float(abs(np.vdot(psi, bob)) ** 2), prob))
    return res


# ------------------------------------------------------------ verification
def verify_single(T, r, ang, deep=False):
    R = P.compute_single(T, r, ang)
    A = "Single mode"
    out = []
    nu = ref_nbar(T) + 0.5
    Vref = ref_single_cov(T, r, ang)
    out.append(_close(A, "Thermal occupation vs partition sum", ref_nbar(T), R["n"], 1e-9))
    out.append(_close(A, "Covariance vs symplectic construction", Vref, R["V"], 1e-9))
    out.append(_close(A, "det V = (n + 1/2)^2 (symplectic invariant)", nu ** 2, R["det"], 1e-9))
    out.append(_close(A, "Principal variances = (n + 1/2) e^(+-2r)", [nu * math.exp(-2 * r), nu * math.exp(2 * r)],
                      R["eig"], 1e-9))
    ref_margin = float(np.linalg.eigvalsh(Vref + 0.5j * np.array([[0, 1], [-1, 0]]))[0])
    out.append(_true(A, "Uncertainty principle: V + i*Omega/2 >= 0", ref_margin >= -1e-12 and R["unc_ok"],
                     note=f"smallest eigenvalue {ref_margin:.3g}"))
    maha = np.einsum("ij,ij->j", R["xy"], np.linalg.solve(Vref, R["xy"]))
    out.append(_close(A, "Plotted outline is the 1-sigma contour (x^T V^-1 x = 1)", np.ones_like(maha), maha, 1e-9))
    lo = nu * math.exp(-2 * r)
    out.append(_same(A, "'Below vacuum' flag", bool(lo < 0.5 - 1e-9), R["below"]))
    if T == 0 and r == 0:
        out.append(_close(A, "Vacuum covariance is I/2", 0.5 * np.eye(2), R["V"], 1e-12))
    if ref_nbar(T) < 1e-9:
        kind = "vacuum" if r < 1e-9 else "squeezed_vacuum"
    else:
        kind = "thermal" if r < 1e-9 else "squeezed_thermal"
    out.append(_same(A, "Headline state type", kind, R["kind"]))
    if deep and ang == 0 and T == 0:
        vx, vp = fock_squeezed_vacuum_variances(r)
        out.append(_close(A, "Squeezed vacuum variances vs Fock-space state", [vx, vp], [R["V"][0, 0], R["V"][1, 1]], 1e-6))
    return out


def verify_entangled(r, n, m, deep=False):
    R = P.compute_entangled(r, n, m)
    A = "Entangled modes"
    out = []
    Vref = ref_tmsv_cov(r, n)
    out.append(_close(A, "Two-mode covariance vs symplectic construction", Vref, R["V2"], 1e-9))
    om = np.zeros((4, 4)); om[0, 1] = om[2, 3] = 1; om -= om.T
    ref_margin = float(np.linalg.eigvalsh(Vref + 0.5j * om)[0])
    out.append(_true(A, "Two-mode state is physical: V + i*Omega/2 >= 0", ref_margin >= -1e-12 and R["margin"] >= -1e-12,
                     note=f"smallest eigenvalue {ref_margin:.3g}"))
    nu_ref = (n + 0.5) * math.exp(-2 * r)
    out.append(_close(A, "Smallest partially-transposed symplectic eigenvalue", nu_ref, R["nu_minus"], 1e-9))
    ent_ref = nu_ref < 0.5 - 1e-9
    out.append(_same(A, "Entanglement verdict vs analytic PPT criterion", ent_ref, R["entangled"]))
    epr_ref = 2 * (2 * n + 1) * math.exp(-2 * r)
    out.append(_close(A, "EPR variance Var(X1-X2)+Var(P1+P2)", epr_ref, R["epr"], 1e-9))
    out.append(_same(A, "Duan (EPR < 2) agrees with PPT verdict", bool(epr_ref < 2 - 1e-9), R["entangled"]))
    out.append(_close(A, "Logarithmic negativity = max(0, 2r - ln(2n+1))", max(0.0, 2 * r - math.log(2 * n + 1)),
                      R["log_neg"], 1e-9))
    C = R["corr"]
    out.append(_true(A, "Ring map is a valid correlation matrix (symmetric, unit diagonal, PSD)",
                     np.allclose(C, C.T) and np.allclose(np.diag(C), 1) and np.linalg.eigvalsh(C)[0] >= -1e-10
                     and np.abs(C).max() <= 1 + 1e-12,
                     note=f"smallest eigenvalue {np.linalg.eigvalsh(C)[0]:.3g}"))
    out.append(_close(A, "Ring strength = max(0, 1 - 2 nu-) (or its PSD cap)", min(max(0.0, 1 - 2 * nu_ref), R["s_used"]),
                      R["s_used"], 1e-9))
    if deep and n == 0:
        out.append(_close(A, "Two-mode covariance vs Fock-space two-mode squeezed vacuum", fock_tmsv_cov(r), R["V2"], 1e-6))
    return out


def verify_qubits(n, choice, deep=False):
    R = P.compute_qubits(n, choice)
    A = "Qubit register"
    out = []
    zero = np.array([1, 0], complex); one = np.array([0, 1], complex)
    kron = lambda vs: _kron_all(vs)
    s2 = 1 / math.sqrt(2)
    if choice.startswith("Product"):
        ref = kron([zero] * n)
        exp_label_set = {"0" * n}
        exp_entropy = 0.0
    elif choice.startswith("Bell"):
        if n < 2:
            ref = kron([zero] * n)
            exp_label_set, exp_entropy = {"0" * n}, 0.0
        else:
            ref = s2 * (kron([zero, zero] + [zero] * (n - 2)) + kron([one, one] + [zero] * (n - 2)))
            exp_label_set, exp_entropy = {"0" * n, "11" + "0" * (n - 2)}, 1.0
    else:
        ref = s2 * (kron([zero] * n) + kron([one] * n))
        exp_label_set = {"0" * n, "1" * n}
        exp_entropy = 1.0 if n >= 2 else 0.0
    out.append(_close(A, "State vector vs kron-built reference", ref, R["psi"], 1e-12))
    out.append(_close(A, "Normalisation sum |amp|^2 = 1", 1.0, R["probs"].sum(), 1e-12))
    shown = {R["labels"][i] for i in R["inds"]}
    out.append(_same(A, "Measurement labels shown (bit order)", sorted(exp_label_set), sorted(shown)))
    sv = np.linalg.svd(ref.reshape(2, -1), compute_uv=False) ** 2        # Schmidt coefficients
    sv = sv[sv > 1e-14]
    ent_ref = float(-(sv * np.log2(sv)).sum())
    out.append(_close(A, "First-qubit entropy vs Schmidt/SVD", ent_ref, R["entropy"], 1e-12))
    out.append(_close(A, "First-qubit entropy vs analytic value", exp_entropy, R["entropy"], 1e-14))
    out.append(_close(A, "First-qubit purity = sum of Schmidt weights^2", float((sv ** 2).sum()), R["purity"], 1e-12))
    t = ref.reshape([2] * n)
    rho_ref = np.tensordot(t, t.conj(), axes=(list(range(1, n)), list(range(1, n)))) if n > 1 else np.outer(t, t.conj())
    out.append(_close(A, "Reduced state vs tensor partial trace", rho_ref, R["rho"], 1e-12))
    out.append(_true(A, "Reduced state is Hermitian with unit trace",
                     np.allclose(R["rho"], R["rho"].conj().T) and abs(np.trace(R["rho"]) - 1) < 1e-12))
    return out


def _kron_all(vs):
    out = np.array([1.0 + 0j])
    for v in vs:
        out = np.kron(out, v)
    return out


def verify_encoding(a, r, noise, deep=False):
    R = P.compute_encoding(a, r, noise)
    A = "Information encoding"
    out = []
    v0, v1 = 0.5 + noise, 0.5 * math.exp(-2 * r) + noise
    out.append(_close(A, "Read-out (X) variances of both symbols", [v0, v1], [R["var0"], R["var1"]], 1e-12))
    snr_ref = a * a / (2 * (v0 + v1))
    out.append(_close(A, "Separation score = a^2 / [2 (var0 + var1)]", snr_ref, R["snr"], 1e-12))
    lvl = "easy" if snr_ref >= 1 else ("partial" if snr_ref >= 0.25 else "hard")
    out.append(_same(A, "Separation verdict (easy / partial / hard)", lvl, R["level"]))
    be = ref_bayes_error(a, v0, v1)
    out.append(_close(A, "Decoding error vs closed form (erf)", be, R["bayes_error"], 2e-5))
    # physical sanity: squeezing the read-out quadrature, more displacement and less noise must all help
    d = 0.05
    out.append(_true(A, "More squeezing never hurts decoding",
                     P.compute_encoding(a, r + d, noise)["bayes_error"] <= R["bayes_error"] + 1e-9))
    out.append(_true(A, "More displacement never hurts decoding",
                     P.compute_encoding(a + d, r, noise)["bayes_error"] <= R["bayes_error"] + 1e-9))
    out.append(_true(A, "More added noise never helps decoding",
                     P.compute_encoding(a, r, noise + d)["bayes_error"] >= R["bayes_error"] - 1e-9))
    out.append(_true(A, "Decoding error within [0, 0.5]", -1e-12 <= R["bayes_error"] <= 0.5 + 1e-9))
    if deep:
        mc = mc_bayes_error(a, v0, v1)
        out.append(_close(A, "Decoding error vs Monte Carlo (400k samples)", be, mc, 4e-3))
    return out


def verify_teleport(r, exc, deep=False, alpha=0.7):
    R = P.compute_teleport(r, exc)
    A = "CV teleportation"
    out = []
    Vout = (0.5 + math.exp(-2 * r) + exc) * np.eye(2)                   # output covariance, unity gain
    F_ref = 1.0 / math.sqrt(np.linalg.det(Vout + 0.5 * np.eye(2)))
    out.append(_close(A, "Fidelity vs Gaussian overlap 1/sqrt(det(V_out + V_vac))", F_ref, R["F"], 1e-12))
    out.append(_true(A, "0 < F <= 1", 0 < R["F"] <= 1 + 1e-12))
    out.append(_same(A, "Beats-classical verdict (F > 0.5)", bool(F_ref > 0.5 + 1e-9), R["beats"]))
    d = 0.05
    out.append(_true(A, "More squeezing never lowers F", P.compute_teleport(r + d, exc)["F"] >= R["F"] - 1e-12))
    out.append(_true(A, "More excess noise never raises F", P.compute_teleport(r, exc + d)["F"] <= R["F"] + 1e-12))
    if r == 0 and exc == 0:
        out.append(_close(A, "No entanglement, no noise: F = 0.5 (classical limit)", 0.5, R["F"], 1e-12))
    if deep:
        F_mc, mean = mc_teleport(r, exc, alpha)
        out.append(_close(A, "Fidelity vs Monte Carlo of the protocol (400k)", F_ref, F_mc, 1e-2))
        out.append(_close(A, "Unity gain: output mean equals input displacement", [alpha, 0.0], mean, 1e-2))
    return out


def verify_qtele(p, deep=False):
    R = P.compute_qtele(p)
    A = "Qubit teleportation"
    out = []
    Fs = pauli_channel_fidelities(p, random_pure_states(2000 if deep else 40))
    out.append(_close(A, "Fidelity vs Pauli-channel average over random states", float(Fs.mean()), R["F"], 1e-10))
    out.append(_close(A, "Fidelity is the same for every input state", 0.0, Fs.max() - Fs.min(), 1e-10))
    out.append(_same(A, "Beats-classical verdict (F > 2/3)", bool(Fs.mean() > 2 / 3 + 1e-9), R["beats"]))
    out.append(_true(A, "Verdict agrees with p < 2/3", R["beats"] == (p < 2 / 3 - 1e-9) or abs(p - 2 / 3) < 1e-9))
    if deep:
        circ = []
        for psi in random_pure_states(200, seed=9):
            circ += teleport_circuit_fidelities(psi)
        out.append(_close(A, "Noiseless 3-qubit circuit: F = 1 for all 4 outcomes", 1.0, min(f for f, _ in circ), 1e-12))
        out.append(_close(A, "Each circuit outcome has probability 1/4", 0.25, [pr for _, pr in circ], 1e-12))
    return out


# --------------------------------------------------------------- suites
def _aggregate(checks):
    groups, order = {}, []
    for c in checks:
        k = (c.area, c.name)
        if k not in groups:
            groups[k] = []
            order.append(k)
        groups[k].append(c)
    rows = []
    for k in order:
        g = groups[k]
        bad = [c for c in g if not c.ok]
        worst = max(c.error for c in g)
        rows.append(Check(k[0], k[1], not bad, f"{len(g)} case(s) agree ({g[0].note})" if g[0].note else f"{len(g)} case(s) agree",
                          f"worst deviation {worst:.2e}" if not bad else f"{len(bad)} of {len(g)} FAILED, worst {worst:.2e}",
                          worst, g[0].note))
    return rows


def run_all(deep=True):
    """Full verification over parameter grids and edge cases."""
    out = []
    out += _aggregate([c for T in (0, 0.05, 0.5, 1.0, 3.0) for r in (0, 0.4, 1.5) for th in (0, 0.7, 3.14)
                       for c in verify_single(T, r, th, deep=False)])
    if deep:
        out += _aggregate([c for r in (0.2, 0.8, 1.5) for c in verify_single(0.0, r, 0.0, deep=True)
                           if "Fock" in c.name])
    grid_e = [(r, n, m) for r in (0, 0.3, 0.8, 1.5) for n in (0, 0.2, 0.5, 1.5) for m in (2, 3, 4, 5, 8)]
    ent = [c for g in grid_e for c in verify_entangled(*g)]
    for r in (0.3, 0.5, 1.0):                                         # sit just either side of the threshold
        thr = (math.exp(2 * r) - 1) / 2
        ent += [c for n in (max(0.0, thr - 1e-3), thr + 1e-3) for c in verify_entangled(r, n, 3)
                if "verdict" in c.name or "Duan" in c.name]
    out += _aggregate(ent)
    if deep:
        out += _aggregate([c for r in (0.2, 0.8, 1.5) for c in verify_entangled(r, 0.0, 2, deep=True) if "Fock" in c.name])
    out += _aggregate([c for n in range(1, 9) for ch in ("Product |0…0⟩", "Bell pair (first two)", "GHZ")
                       for c in verify_qubits(n, ch)])
    out += _aggregate([c for a in (0, 0.8, 2) for r in (0, 0.35, 1) for nz in (0, 0.08, 0.8)
                       for c in verify_encoding(a, r, nz)])
    if deep:
        out += _aggregate([c for a, r, nz in ((0.8, 0.35, 0.08), (2.0, 1.0, 0.0), (1.2, 0.0, 0.4))
                           for c in verify_encoding(a, r, nz, deep=True) if "Monte Carlo" in c.name])
    out += _aggregate([c for r in (0, 0.5, 1, 2) for e in (0, 0.3, 2) for c in verify_teleport(r, e)])
    if deep:
        out += _aggregate([c for r, e in ((0.0, 0.0), (1.0, 0.0), (1.0, 0.3), (2.0, 0.1))
                           for c in verify_teleport(r, e, deep=True) if "Monte Carlo" in c.name or "Unity gain" in c.name])
    out += _aggregate([c for p in (0, 0.2, 2 / 3, 0.9, 1) for c in verify_qtele(p)])
    if deep:
        out += _aggregate([c for p in (0.0, 0.3) for c in verify_qtele(p, deep=True) if "circuit" in c.name or "outcome" in c.name])
    return out


# ----------------------------------------------------------- presentation
def summary(checks):
    ok = sum(c.ok for c in checks)
    if ok == len(checks):
        return f"Verifier: {ok}/{len(checks)} independent checks passed ✔"
    names = "; ".join(c.name for c in checks if not c.ok)
    return f"Verifier: {ok}/{len(checks)} passed - FAILED: {names}"


def format_report(checks, deep=True):
    from datetime import datetime
    lines = ["QUANTUM FLUCTUATION LAB - VERIFICATION REPORT",
             f"Generated: {datetime.now():%Y-%m-%d %H:%M:%S}   mode: {'full (deep)' if deep else 'quick'}",
             "=" * 100, f"{'STATUS':7} {'AREA':22} {'CHECK':66}", "-" * 100]
    for c in checks:
        lines.append(f"{'PASS' if c.ok else 'FAIL':7} {c.area:22} {c.name}")
        lines.append(f"{'':7} {'':22}   expected: {c.expected}")
        lines.append(f"{'':7} {'':22}   found:    {c.found}")
    lines += ["=" * 100, summary(checks)]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Independent verification of Quantum Fluctuation Lab results.")
    ap.add_argument("--quick", action="store_true", help="skip Monte Carlo and Fock-space checks")
    args = ap.parse_args(argv)
    res = run_all(deep=not args.quick)
    print(format_report(res, deep=not args.quick))
    return 0 if all(c.ok for c in res) else 1


if __name__ == "__main__":
    sys.exit(main())
