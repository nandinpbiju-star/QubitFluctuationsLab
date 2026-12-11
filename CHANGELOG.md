# Changes in v5

## New
- `verifier.py` — independent verification layer (CLI, Verifier tab, start-up badge, per-tab live check).
- `qfl_physics.py` — the physics now lives in a GUI-free module shared by the app and the verifier.
- `verify.bat` — run the verifier from a double-click.
- Entangled tab also reports the smallest partially-transposed symplectic eigenvalue and the logarithmic negativity;
  the entanglement verdict uses the partial-transpose test (exact for two-mode Gaussian states).
- Information-encoding tab also reports the best-threshold decoding error.

## Errors found by the verifier and corrected
1. **Information encoding — wrong separation score.** The score averaged the variances of *both* quadratures, so
   squeezing made the symbols look *harder* to tell apart. The receiver reads the X quadrature (the displaced one),
   so only the X variances matter: score = α² / [2(σ₀² + σ₁²)]. Squeezing now helps, as it should.
2. **Entangled tab — invalid correlation map.** For 4 or more modes the ring matrix was not a valid correlation
   matrix (negative eigenvalues down to -0.99 at r = 1.5). The link strength is now capped so the matrix is always
   valid, and the app says when it was capped.
3. **Entangled tab — map disagreed with the exact matrix.** Mode 1-2 showed tanh(2r)/(1+2n) (e.g. 0.31) while the
   exact 4x4 matrix on the same screen had correlation 0.92. The map now shows 1 - 2*nu_minus (0 exactly when there is
   no entanglement), so it is consistent with the verdict, and it is labelled as an entanglement-strength map.
4. **Single mode — hard-coded and misleading text.** "It is." after the uncertainty-principle check was printed
   regardless of the result; it is now computed (det V >= 1/4 and V + i*Omega/2 >= 0). "Each quadrature keeps a variance
   of 0.50" was false for squeezed states (now refers to the vacuum). "Multiplying the spread by 2n+1" is now "the variance".
5. **Qubit register — entropy clipping artefact.** Eigenvalues were clipped at 1e-15 before the logarithm, leaving
   ~5e-14 where the entropy should be exactly 0. Zero eigenvalues are now dropped.
6. Hint text "flip from YES to NO" now matches the on-screen verdict wording; README backslash typo in the exe path fixed.
7. `thermal_nbar` uses `expm1` (accurate at small hbar*omega/T).

## Checked and found correct
Thermal occupation, single/two-mode covariance matrices (also against Fock-space states), the EPR/Duan criterion,
qubit state preparation and bit ordering, CV teleportation fidelity 1/(1+e^-2r+noise) (also by Monte Carlo of the
protocol), and the depolarizing-channel fidelity 1 - p/2 with its 2/3 classical limit (also against a full
teleportation circuit).
