"""
Quantum Fluctuation Lab - physics core (no GUI, numpy only).

Conventions: hbar = 1, [X, P] = i, vacuum quadrature variance = 1/2,
oscillator frequency omega = 1, temperature dimensionless (k_B = 1).

Everything the GUI displays is produced by the compute_* functions below, so
the GUI and the independent verifier (verifier.py) always look at exactly the
same numbers.
"""
import numpy as np

HBAR = 1.0
CLASSICAL_CV_FIDELITY = 0.5          # best classical coherent-state teleportation fidelity
CLASSICAL_QUBIT_FIDELITY = 2.0 / 3.0  # best classical average fidelity for one qubit


# ------------------------------------------------------------ basic pieces
def thermal_nbar(T, omega=1.0):
    """Bose-Einstein mean occupation 1/(exp(hbar*omega/T) - 1); 0 at T <= 0."""
    if T <= 0:
        return 0.0
    x = HBAR * omega / T
    if x > 700:
        return 0.0
    return float(1.0 / np.expm1(x))


def vacuum_variance():
    return HBAR / 2.0


def single_mode_covariance(r=0.0, nbar=0.0, angle=0.0):
    """Covariance matrix of a squeezed thermal state in (X, P)."""
    v = (nbar + 0.5) * HBAR
    D = np.diag([v * np.exp(-2 * r), v * np.exp(2 * r)])
    c, s = np.cos(angle), np.sin(angle)
    R = np.array([[c, -s], [s, c]])
    return R @ D @ R.T


def two_mode_squeezed_covariance(r=0.7, nbar=0.0):
    """Symmetric two-mode squeezed thermal covariance, ordered X1, P1, X2, P2."""
    a = (nbar + 0.5) * np.cosh(2 * r)
    c = (nbar + 0.5) * np.sinh(2 * r)
    return np.array([[a, 0, c, 0], [0, a, 0, -c], [c, 0, a, 0], [0, -c, 0, a]], dtype=float)


def omega_matrix(n_modes):
    """Symplectic form for the ordering X1, P1, X2, P2, ..."""
    w = np.zeros((2 * n_modes, 2 * n_modes))
    for k in range(n_modes):
        w[2 * k, 2 * k + 1] = 1.0
        w[2 * k + 1, 2 * k] = -1.0
    return w


def symplectic_eigenvalues(V):
    """Symplectic eigenvalues (ascending). Vacuum = 1/2 each."""
    n = V.shape[0] // 2
    ev = np.sort(np.abs(np.linalg.eigvals(omega_matrix(n) @ V)))
    return ev[::2]


def physical_margin(V):
    """Smallest eigenvalue of V + (i/2)Omega. A physical state needs this >= 0."""
    n = V.shape[0] // 2
    return float(np.linalg.eigvalsh(V + 0.5j * omega_matrix(n))[0])


def cv_teleport_fidelity(r, excess_noise=0.0):
    """Unity-gain coherent-state teleportation with a two-mode squeezed resource.
    excess_noise is an added variance per quadrature, in the same units as the
    covariance matrices (vacuum variance = 1/2)."""
    return 1.0 / (1.0 + np.exp(-2 * r) + max(0.0, excess_noise))


def qubit_teleport_fidelity(p):
    """Average pure-state fidelity of the depolarizing channel rho -> (1-p) rho + p I/2."""
    return 1.0 - p / 2.0


def ring_correlation_matrix(m, strength):
    """Ring of m modes with nearest-neighbour link `strength`.
    The strength is capped so the result is always a valid (positive
    semidefinite) correlation matrix. Returns (matrix, strength_used, capped)."""
    A = np.zeros((m, m))
    for i in range(m):
        A[i, (i + 1) % m] = 1.0
        A[(i + 1) % m, i] = 1.0
    lam_min = float(np.linalg.eigvalsh(A)[0])
    s_max = 1.0 / (-lam_min) if lam_min < 0 else 1.0
    s_max = min(1.0, s_max)
    s = min(float(strength), s_max)
    return np.eye(m) + s * A, s, float(strength) > s_max + 1e-12


def qubit_state(n, choice):
    """State vector for n qubits (qubit 1 = most significant bit in the labels)."""
    psi = np.zeros(2 ** n, dtype=complex)
    if choice.startswith("Product"):
        psi[0] = 1
    elif choice.startswith("Bell"):
        if n < 2:
            psi[0] = 1
        else:
            psi[0] = psi[3 * 2 ** (n - 2)] = 1 / np.sqrt(2)     # (|00> + |11>) (x) |0...0>
    else:
        psi[0] = psi[-1] = 1 / np.sqrt(2)                          # GHZ
    return psi


def first_qubit_stats(psi):
    """Reduced state of qubit 1: (rho, purity, entropy in bits)."""
    mat = psi.reshape(2, -1)
    rho = mat @ mat.conj().T
    lam = np.linalg.eigvalsh(rho)
    lam = lam[lam > 1e-14]
    entropy = float(max(0.0, -np.sum(lam * np.log2(lam))))
    purity = float(np.real(np.trace(rho @ rho)))
    return rho, purity, entropy


# ------------------------------------------------------- tab computations
def compute_single(T, r, angle):
    n = thermal_nbar(T)
    V = single_mode_covariance(r, n, angle)
    eig = np.linalg.eigvalsh(V)
    vac = vacuum_variance()
    th = np.linspace(0, 2 * np.pi, 500)
    xy = np.linalg.cholesky(V) @ np.vstack([np.cos(th), np.sin(th)])
    margin = physical_margin(V)
    if n < 1e-9 and r < 1e-9:
        kind = "vacuum"
    elif r < 1e-9:
        kind = "thermal"
    elif n < 1e-9:
        kind = "squeezed_vacuum"
    else:
        kind = "squeezed_thermal"
    return dict(T=T, r=r, angle=angle, n=n, V=V, eig=eig, vac=vac, xy=xy, det=float(np.linalg.det(V)),
                margin=margin, unc_ok=bool(margin > -1e-12 and np.linalg.det(V) >= 0.25 - 1e-12),
                below=bool(eig[0] < vac - 1e-9), kind=kind)


def compute_entangled(r, n, m):
    V2 = two_mode_squeezed_covariance(r, n)
    Vpt = V2.copy()                       # partial transpose: P2 -> -P2
    Vpt[3, :] *= -1
    Vpt[:, 3] *= -1
    nu_minus = float(symplectic_eigenvalues(Vpt)[0])
    u = np.array([1.0, 0, -1.0, 0]); v = np.array([0, 1.0, 0, 1.0])
    epr = float(u @ V2 @ u + v @ V2 @ v)  # Var(X1-X2) + Var(P1+P2)
    entangled = nu_minus < 0.5 - 1e-9     # PPT: exact for two-mode Gaussian states
    strength = max(0.0, 1.0 - 2.0 * nu_minus)
    corr, s_used, capped = ring_correlation_matrix(m, strength)
    return dict(r=r, n=n, m=m, V2=V2, nu_minus=nu_minus, epr=epr, entangled=bool(entangled),
                log_neg=max(0.0, float(-np.log(2.0 * nu_minus))), strength=strength,
                corr=corr, s_used=s_used, capped=bool(capped), det=float(np.linalg.det(V2)),
                margin=physical_margin(V2))


def compute_qubits(n, choice):
    psi = qubit_state(n, choice)
    probs = np.abs(psi) ** 2
    rho, purity, entropy = first_qubit_stats(psi)
    labels = [format(i, f"0{n}b") for i in range(2 ** n)]
    inds = np.where(probs > 1e-12)[0]
    return dict(n=n, choice=choice, psi=psi, probs=probs, rho=rho, purity=purity, entropy=entropy,
                labels=labels, inds=inds)


def compute_encoding(a, r, noise):
    """Two symbols: vacuum, and a displaced (a along X) squeezed state, both with
    isotropic added noise. The receiver reads out the X quadrature, which is the one
    carrying the displacement, so only the X variances matter."""
    V0 = np.eye(2) * 0.5
    V1 = single_mode_covariance(r, 0.0)
    var0 = float(V0[0, 0] + noise)
    var1 = float(V1[0, 0] + noise)
    snr = a ** 2 / (2.0 * (var0 + var1))            # equals a^2 / (4 sigma^2) when var0 == var1
    span = 8.0 * np.sqrt(max(var0, var1))
    xs = np.linspace(min(0.0, a) - span, max(0.0, a) + span, 20001)
    p0 = np.exp(-xs ** 2 / (2 * var0)) / np.sqrt(2 * np.pi * var0)
    p1 = np.exp(-(xs - a) ** 2 / (2 * var1)) / np.sqrt(2 * np.pi * var1)
    err = float(0.5 * np.trapezoid(np.minimum(p0, p1), xs))   # equal priors, best threshold
    level = "easy" if snr >= 1 else ("partial" if snr >= 0.25 else "hard")
    return dict(a=a, r=r, noise=noise, V0=V0, V1=V1, var0=var0, var1=var1, snr=float(snr),
                bayes_error=err, level=level)


def compute_teleport(r, excess):
    F = float(cv_teleport_fidelity(r, excess))
    return dict(r=r, excess=excess, F=F, beats=bool(F > CLASSICAL_CV_FIDELITY + 1e-9))


def compute_qtele(p):
    F = float(qubit_teleport_fidelity(p))
    return dict(p=p, F=F, beats=bool(F > CLASSICAL_QUBIT_FIDELITY + 1e-9))
