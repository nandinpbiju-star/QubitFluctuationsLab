"""Theory & Notes tab."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .. import theme
from ..widgets import add_header

NOTES_TEXT = """QUICK GLOSSARY
• Quadratures X and P: the two “directions” of an oscillator's fluctuation, like position and momentum.
• Vacuum: the lowest-energy state. It still fluctuates; that is the zero-point fluctuation.
• Squeezing: making one quadrature quieter than vacuum at the cost of making the other noisier.
• Entanglement: correlations between parts of a system that no independent parts could produce.
• Fidelity: how close one state is to another (1 = identical, 0 = completely different).

HOW TO SAVE A REPORT
• Every tab updates live. Press “Save report…” on a tab to export what you see: an HTML page with the graph, a plain-text file, or just the graph as a PNG.

CORE CONVENTIONS
• Set ħ = 1 and [X,P] = i. The vacuum has ΔX² = ΔP² = 1/2.
• Zero-point fluctuations are irreducible quantum uncertainties, not a classical random signal that can be freely read out.
• Temperature T is dimensionless here; oscillator frequency is fixed to ω = 1.
• Squeezing changes the quadrature variances while respecting the uncertainty principle.

WHAT IS SIMULATED
1. Single bosonic mode: vacuum/thermal/squeezed Gaussian covariance.
2. Two-mode entanglement: explicit 4×4 covariance matrix of a two-mode squeezed resource.
3. Multiple modes: a pedagogical entanglement-strength map on a ring. It is not a full N-mode state solver.
4. Qubit register: product, Bell-pair and GHZ state vectors (not a general circuit simulator).
5. Information encoding: symbols represented by displacement and covariance changes.
6. Teleportation: idealized continuous-variable coherent-state fidelity, plus a depolarizing qubit channel.
7. Verifier: every number above is re-derived by an independent method (see the Verifier tab).

IMPORTANT DISTINCTIONS
• Teleportation also needs a classical message, so it cannot send information faster than light.
• A qubit is a two-level system; an oscillator mode is a continuous-variable system. They are not interchangeable.
• This version does not claim that vacuum fluctuations themselves have been experimentally measured or used as a communication channel.
• A rigorous N-qubit circuit simulator, full symplectic Gaussian-channel propagation, state tomography, and experimental-unit calibration are future extensions.
"""


class NotesTab:
    def __init__(self, _app, tab: ttk.Frame) -> None:
        add_header(
            tab,
            "Model assumptions & scientific notes",
            "Read before interpreting any output as a physical prediction.",
        )
        box = ttk.Frame(tab)
        box.pack(fill="both", expand=True, padx=16, pady=12)
        text = tk.Text(
            box,
            bg=theme.BG_NOTES,
            fg=theme.FG,
            wrap="word",
            font=("Segoe UI", 11),
            relief="flat",
            padx=18,
            pady=16,
        )
        sb = ttk.Scrollbar(box, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        text.pack(side="left", fill="both", expand=True)
        text.insert("1.0", NOTES_TEXT)
        text.configure(state="disabled")
