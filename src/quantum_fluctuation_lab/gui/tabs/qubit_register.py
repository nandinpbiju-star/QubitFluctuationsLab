"""Qubit Register tab."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from ... import verifier
from ...physics import compute_qubits
from .. import theme
from ..widgets import ResultPanel, add_combo, add_guide, add_header, add_spin, create_plot_area, num, style_axes


class QubitRegisterTab:
    def __init__(self, app, tab: ttk.Frame) -> None:
        self.app = app
        add_header(
            tab,
            "Qubit register & multipartite entanglement",
            "Prepare simple multi-qubit states and see what a measurement would give.",
        )
        add_guide(
            tab,
            "Choose how many qubits and which state to prepare. The bars show every result a measurement can give and "
            "how likely each is. Entanglement is reported for the first qubit versus all the others.",
            "pick GHZ with 3 qubits: you will only ever measure 000 or 111, never a mix.",
        )
        bar = app.controls(tab, "qubits")
        self.qcount = tk.IntVar(value=3)
        self.qstate = tk.StringVar(value="GHZ")
        add_spin(bar, "Qubits", self.qcount, 1, 8, app.live(self.update), "How many qubits (1–8).")
        add_combo(
            bar,
            "State",
            self.qstate,
            ["Product |0…0⟩", "Bell pair (first two)", "GHZ"],
            self.update,
            "Product = no entanglement. Bell and GHZ = entangled.",
        )

        body = ttk.Frame(tab)
        body.pack(fill="both", expand=True)
        self.out = ResultPanel(body)
        self.fig, self.ax, self.canvas = create_plot_area(body)
        app.reports.register("qubits", "Qubit register", "qubit-register", self.fig, [self.update])
        self.update()

    def update(self) -> None:
        n = int(num(self.qcount, 3, 1, 8))
        choice = self.qstate.get()
        R = compute_qubits(n, choice)
        psi, probs, labels, inds, purity, entropy = (
            R["psi"],
            R["probs"],
            R["labels"],
            R["inds"],
            R["purity"],
            R["entropy"],
        )

        ax = self.ax
        ax.clear()
        ax.set_facecolor(theme.BG_AX)
        style_axes(ax)
        bars = ax.bar([labels[i] for i in inds], probs[inds], color=theme.GREEN)
        ax.bar_label(bars, labels=[f"{probs[i]:.0%}" for i in inds], color=theme.FG, padding=3)
        ax.set_ylim(0, 1.1)
        ax.set_ylabel("Chance of this result")
        ax.set_xlabel("Measurement result (one digit per qubit)")
        ax.set_title("Possible measurement results")
        self.canvas.draw()

        if choice.startswith("Product"):
            head, body = "Product state: no randomness, no entanglement.", f"Measuring always gives {labels[0]}."
        elif choice.startswith("Bell"):
            if n < 2:
                head, body = (
                    "A Bell pair needs at least 2 qubits.",
                    "With one qubit the register just stays in |0⟩. Increase the qubit count.",
                )
            else:
                head = "Bell pair on the first two qubits."
                body = (
                    "The first two qubits always agree (00 or 11, 50% each). "
                    "Alone each looks random; together they are perfectly correlated."
                )
        elif n == 1:
            head, body = (
                "GHZ with 1 qubit is just a superposition.",
                "(|0⟩+|1⟩)/√2 has nothing to be entangled with. Use 2 or more qubits.",
            )
        else:
            head = f"GHZ state on {n} qubits."
            body = f"Measuring gives all 0s ({labels[0]}) or all 1s ({labels[-1]}), 50% each, never a mix."

        paras = [body, f"Entanglement of the first qubit with the rest: {entropy:.2f} bit (0 = none, 1 = maximum)."]
        amps = "\n".join(f"|{labels[i]}⟩ : {psi[i].real:+.4f}{psi[i].imag:+.4f}i" for i in inds)
        details = (
            f"Prepared state: {choice}; register size: {n} qubit(s)\nNonzero amplitudes:\n{amps}\n"
            f"First-qubit purity Tr(ρ₁²) = {purity:.6f}\nFirst-qubit entanglement entropy S(ρ₁) = {entropy:.6f} bits"
        ) + self.app.vline(verifier.verify_qubits, n, choice)

        self.app.reports.publish(
            "qubits",
            0,
            self.out,
            "Qubit register",
            [("Qubits", str(n)), ("State", choice)],
            head,
            paras,
            details,
        )
