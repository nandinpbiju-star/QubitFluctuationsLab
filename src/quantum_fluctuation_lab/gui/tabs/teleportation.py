"""Quantum Teleportation tab (CV + Qubit depolarizing channel)."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import numpy as np

from ... import physics as phys
from ... import verifier
from ...physics import compute_qtele, compute_teleport
from .. import theme
from ..widgets import ResultPanel, add_guide, add_header, add_legend, add_scale, create_plot_area, num, style_axes


class TeleportationTab:
    def __init__(self, app, tab: ttk.Frame) -> None:
        self.app = app
        add_header(
            tab,
            "Quantum teleportation",
            "Sending an unknown quantum state using shared entanglement plus ordinary classical communication.",
        )
        add_guide(
            tab,
            "Fidelity = how close the received state is to the sent one (1 = identical). Top: continuous-variable model; "
            "bottom: noisy-qubit model. Both are formulas, not full circuits.",
            "set noise to 0 and slide r up from 0: fidelity starts at the classical benchmark (0.5) and climbs toward 1.",
        )
        bar = app.controls(tab, "teleport")
        self.tr = tk.DoubleVar(value=1.0)
        self.tnoise = tk.DoubleVar(value=0.0)
        self.talpha = tk.DoubleVar(value=0.7)
        self.qtele_noise = tk.DoubleVar(value=0.0)
        cb = app.live(self.update_cv)
        add_scale(bar, "Resource squeezing r", self.tr, 0, 2, cb, "More entanglement = better teleportation.")
        add_scale(bar, "Excess noise", self.tnoise, 0, 2, cb, "Imperfections that lower the fidelity.")
        add_scale(
            bar,
            "Input displacement α",
            self.talpha,
            0,
            2,
            cb,
            "The state being sent. It does not change the fidelity in this model.",
        )

        # Bottom area: qubit channel (packed first so it sits lowest), then CV results, then the plot
        qwrap = ttk.Frame(tab)
        qwrap.pack(side="bottom", fill="x")
        ttk.Label(qwrap, text="QUBIT VERSION: a simple noisy channel", style="Sub.TLabel").pack(anchor="w", padx=18)
        qrow = ttk.Frame(qwrap)
        qrow.pack(fill="x", padx=10)
        add_scale(
            qrow,
            "Qubit-channel noise p",
            self.qtele_noise,
            0,
            1,
            app.live(self.update_qubit),
            "0 = perfect, 1 = the output is completely random.",
        )
        self.qteleout = ResultPanel(qrow, lines=4, compact=True)

        body = ttk.Frame(tab)
        body.pack(fill="both", expand=True)
        self.out = ResultPanel(body)
        self.fig, self.ax, self.canvas = create_plot_area(body)
        app.reports.register(
            "teleport",
            "Quantum teleportation",
            "teleportation",
            self.fig,
            [self.update_cv, self.update_qubit],
        )
        self.update_cv()
        self.update_qubit()

    def update_qubit(self) -> None:
        p = num(self.qtele_noise, 0, 0, 1)
        R = compute_qtele(p)
        favg = R["F"]
        head = "Beats the best classical strategy." if R["beats"] else "No better than a classical strategy."
        paras = [
            f"Average fidelity {favg:.3f} versus the classical limit of 0.667 (noise p must stay below 0.667 to beat it)."
        ]
        details = (
            f"Channel: ρ_out = (1-p)ρ_in + p I/2, p = {p:.4f}\n"
            f"Average pure-state fidelity = 1 - p/2 = {favg:.6f}\nClassical limit = 2/3"
        ) + self.app.vline(verifier.verify_qtele, p)
        self.app.reports.publish(
            "teleport",
            1,
            self.qteleout,
            "Qubit teleportation channel",
            [("Qubit-channel noise p", f"{p:.2f}")],
            head,
            paras,
            details,
        )

    def update_cv(self) -> None:
        r = num(self.tr, 1, 0, 2)
        n = num(self.tnoise, 0, 0, 2)
        a = num(self.talpha, 0.7, 0, 2)
        R = compute_teleport(r, n)
        F = R["F"]

        rs = np.linspace(0, 2, 200)
        fs = [phys.cv_teleport_fidelity(x, n) for x in rs]
        ax = self.ax
        ax.clear()
        ax.set_facecolor(theme.BG_AX)
        style_axes(ax)
        ax.fill_between(rs, 0.5, 1.02, color=theme.GREEN, alpha=0.07)
        ax.plot(rs, fs, color=theme.GREEN, lw=2.5, label="Predicted fidelity")
        ax.axhline(0.5, color=theme.VACUUM_REF, ls="--", label="Classical benchmark (0.5)")
        ax.scatter([r], [F], color="#ffffff", zorder=5, label=f"Current setting: {F:.3f}")
        ax.set_ylim(0, 1.02)
        ax.set_xlim(0, 2)
        ax.set_xlabel("Resource squeezing r (more entanglement →)")
        ax.set_ylabel("Fidelity (1 = perfect)")
        ax.set_title("Teleportation fidelity vs entanglement")
        add_legend(ax, loc="lower right")
        self.canvas.draw()

        above = R["beats"]
        head = f"Fidelity {F:.3f}: " + (
            "better than any classical method." if above else "no better than a classical method."
        )
        paras = [
            f"With r = {r:.2f} and excess noise {n:.2f} the received state matches the sent one with fidelity {F:.3f}. "
            "Above 0.5 needs shared entanglement; more squeezing raises it, noise lowers it."
        ]
        details = (
            f"Input coherent-state displacement α = {a:.3f} (unity gain; does not affect F here)\n"
            f"Two-mode squeezing r = {r:.3f}; excess noise (added variance per quadrature) = {n:.3f}\n"
            f"F = 1 / [1 + exp(-2r) + excess_noise] = {F:.6f}\n"
            f"Classical benchmark = 0.5; above it? {'YES' if above else 'NO'}"
        ) + self.app.vline(verifier.verify_teleport, r, n)

        self.app.reports.publish(
            "teleport",
            0,
            self.out,
            "Continuous-variable teleportation",
            [("Resource squeezing r", f"{r:.2f}"), ("Excess noise", f"{n:.2f}"), ("Input displacement α", f"{a:.2f}")],
            head,
            paras,
            details,
        )
