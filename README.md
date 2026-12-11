# Quantum Fluctuation Lab — Guided Edition (v5, with Verifier)

An offline educational desktop simulator with a black-and-emerald interface.
The controls are simplified, each tab begins with a short explanation, and the graph
and results update live as you move the controls. There are no Run buttons: use
**Save report…** when you want to keep what you see.

## Start here

1. Extract or clone the repository.
2. Install Python 3.10 or newer.
3. Open the `Quantum_Fluctuation_Lab` folder.
4. Double-click `scripts\run_app.bat` (or use the terminal commands below).
5. Choose a tab, read **What this tab shows** (and its *Try this* suggestion), move a slider, and watch the graph.
6. Read **In plain English** (the explanation) and **The numbers** (the raw values) beside the graph.
7. Press **Save report…** to export the current tab as an HTML page with the graph,
   a plain-text file, or the graph alone as a PNG. The report lists the settings used.

First experiment: open **Single Mode**, set Temperature = 0 and Squeezing = 0.
You should see a circular vacuum uncertainty contour. Increase squeezing to see
one quadrature narrow while the other broadens.

## Project structure

```text
Quantum_Fluctuation_Lab/
├── assets/                          # App icons and logos
├── docs/
│   └── verification_report.txt      # Sample full verification output
├── packaging/
│   └── QuantumFluctuationLab.spec   # PyInstaller build specification
├── scripts/
│   ├── build_exe.bat                # Build standalone Windows .exe
│   ├── run_app.bat                  # Launch the desktop GUI
│   └── verify.bat                   # Run the CLI verifier
├── src/
│   └── quantum_fluctuation_lab/
│       ├── __init__.py
│       ├── __main__.py              # `python -m quantum_fluctuation_lab`
│       ├── paths.py                 # Source & PyInstaller asset resolution
│       ├── physics.py               # GUI-free physics core (NumPy only)
│       ├── verifier.py              # Independent cross-checking layer
│       └── gui/
│           ├── app.py               # Main window & tab coordinator
│           ├── reporting.py         # HTML / text / PNG export
│           ├── theme.py             # Palette & ttk styling
│           ├── widgets.py           # ResultPanel & plot/control helpers
│           └── tabs/                # Individual simulator tabs
├── tests/                           # Unit tests
├── .gitignore
├── CHANGELOG.md
├── pyproject.toml
└── requirements.txt
```

## Tabs

- **Single Mode** — vacuum/thermal oscillator uncertainty and squeezing.
- **Entangled Modes** — a two-mode squeezed covariance matrix, an exact entanglement test
  (partial transpose, EPR variance, log-negativity) and an illustrative multi-mode
  entanglement-strength map.
- **Qubit Register** — product, Bell-pair and GHZ state probabilities (1–8 qubits).
- **Information Encoding** — compare vacuum with a displaced/squeezed symbol and
  see how added noise affects a simple separation proxy.
- **Teleportation** — simplified continuous-variable fidelity and a separate
  depolarizing qubit-channel estimate.
- **Verifier** — independent cross-checks of every number the app computes (see below).
- **Theory & Notes** — conventions, assumptions, limitations and experiment steps.

## Verifier

`quantum_fluctuation_lab.verifier` recomputes every result by a *different* method and compares:

| Area | Independent reference |
| --- | --- |
| Thermal occupation | canonical-ensemble partition sum |
| Single-mode covariance | symplectic construction `S (ν I) Sᵀ`; Fock-space squeezed vacuum |
| Two-mode covariance | two-mode symplectic matrix; Fock-space two-mode squeezed vacuum |
| Entanglement verdict | partial-transpose symplectic eigenvalue, Duan/EPR test, log-negativity |
| Qubit register | kron-built states, SVD/Schmidt entropy, tensor partial trace, bit-label order |
| Information encoding | closed-form Bayes error (erf) and Monte Carlo decoding |
| CV teleportation | Gaussian overlap `1/√det(V_out+V_vac)` and Monte Carlo of the protocol |
| Qubit teleportation | Pauli-channel average over random states and a full 3-qubit circuit |
| Validity | `V + iΩ/2 ≥ 0`, symmetric/PSD ring matrices |

Three ways to use it:

- **Badge** at the top of the window: runs a quick verification at start-up.
- **Verifier tab**: quick or full verification, colour-coded table, *Save verification report…*.
- **Every tab** verifies its own live numbers; the last line under *The numbers* reads
  `Verifier: n/n independent checks passed ✔` (it names any check that fails).

From a terminal (no GUI needed): `python -m quantum_fluctuation_lab.verifier` (or `scripts\verify.bat`; add `--quick` to skip the simulations).
The exit code is 0 only if every check passes. [docs/verification_report.txt](docs/verification_report.txt) is a saved full run.

The verifier itself was mutation-tested: 10 deliberately injected bugs (including the three
original ones listed in `CHANGELOG.md`) were all detected.

## Run manually

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
python -m quantum_fluctuation_lab
```

Or without editable install:

```powershell
$env:PYTHONPATH = "src"
python -m quantum_fluctuation_lab
```

## Run tests

```bash
python -m unittest discover -s tests
```

## Build a Windows executable

Double-click `scripts\build_exe.bat`. It creates a clean build environment, installs the
requirements and produces a single file: `dist\QuantumFluctuationLab.exe` (the logo is
bundled and used as the app icon). The first build takes a few minutes.

### If you see "Failed to load Python DLL"

1. Run the **new** `scripts\build_exe.bat` again (older builds could be broken by a stale
   PyInstaller/Python mix or by UPX compression, both now avoided).
2. Install the **Microsoft Visual C++ Redistributable (x64)** from microsoft.com if the
   message says the module "could not be found".
3. Build with **64-bit Python 3.12 from python.org** (not the Microsoft Store version).
4. If your antivirus quarantines the exe, restore it or add the `dist` folder to its exceptions.
5. Until then, `scripts\run_app.bat` runs the app directly without an exe.

## Scientific conventions and limitations

The simulator uses dimensionless units with hbar = 1 and [X,P] = i, so vacuum
quadrature variances are 1/2. Oscillator frequency is fixed to 1 and temperature
is dimensionless.

The explicit Gaussian entanglement resource is a two-mode squeezed state. The
multi-mode map is a pedagogical entanglement-strength illustration, not a full
physical N-mode covariance solver or proof of genuine multipartite entanglement.
The qubit register prepares product, Bell-pair and GHZ state vectors; it is not a
general-purpose gate/circuit simulator. The qubit teleportation panel evaluates an
effective depolarizing channel rather than a gate-by-gate Bell-measurement circuit.
The continuous-variable panel uses a simplified idealized fidelity expression.

This is an educational numerical model, not an experimental instrument. It does
not claim that vacuum fluctuations can be directly read as a classical signal or
used as a practical communication channel.
