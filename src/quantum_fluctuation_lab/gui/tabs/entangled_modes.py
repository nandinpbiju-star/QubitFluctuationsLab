"""Entangled Modes oscillator tab."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import numpy as np

from ... import verifier
from ...physics import compute_entangled
from .. import theme
from ..widgets import ResultPanel, add_guide, add_header, add_scale, add_spin, create_plot_area, num, style_axes


class EntangledModesTab:
    def __init__(self, app, tab: ttk.Frame) -> None:
        self.app = app
        add_header(
            tab,
            "Entangled oscillator modes",
            "Two or more modes whose fluctuations are linked, described by covariance matrices.",
        )
        add_guide(
            tab,
            "Raise squeezing to strengthen the entanglement between two modes; raise thermal noise to weaken it. "
            "The colour map for 2–8 modes illustrates entanglement strength around a ring of modes; it is not a full multi-mode calculation.",
            "set r = 0.30, then raise n̄ to 0.50 and watch the verdict flip from Entangled to Not entangled.",
        )
        bar = app.controls(tab, "entangled")
        self.er = tk.DoubleVar(value=0.8)
        self.en = tk.DoubleVar(value=0.0)
        self.modes = tk.IntVar(value=3)
        cb = app.live(self.update)
        add_scale(bar, "Two-mode squeezing r", self.er, 0, 1.5, cb, "Higher = stronger entanglement between the modes.")
        add_scale(bar, "Thermal occupation n̄", self.en, 0, 1.5, cb, "Extra noise that weakens the correlations.")
        add_spin(bar, "Number of modes", self.modes, 2, 8, cb, "2–8. Only changes the colour map.")

        body = ttk.Frame(tab)
        body.pack(fill="both", expand=True)
        self.out = ResultPanel(body)
        self.fig, _ax, self.canvas = create_plot_area(body)
        app.reports.register("entangled", "Entangled oscillator modes", "entangled-modes", self.fig, [self.update])
        self.update()

    def update(self) -> None:
        r = num(self.er, 0.8, 0, 1.5)
        n = num(self.en, 0, 0, 1.5)
        m = int(num(self.modes, 3, 2, 8))
        R = compute_entangled(r, n, m)
        V2, corr, epr, ent = R["V2"], R["corr"], R["epr"], R["entangled"]

        fig = self.fig
        fig.clear()
        ax = fig.add_subplot(111)
        ax.set_facecolor(theme.BG_AX)
        style_axes(ax)
        ax.grid(False)
        im = ax.imshow(corr, vmin=0, vmax=1, cmap="Greens", interpolation="nearest")
        ax.set_xticks(range(m))
        ax.set_xticklabels([str(i + 1) for i in range(m)])
        ax.set_yticks(range(m))
        ax.set_yticklabels([str(i + 1) for i in range(m)])
        for i in range(m):
            for j in range(m):
                ax.text(
                    j,
                    i,
                    f"{corr[i, j]:.2f}",
                    ha="center",
                    va="center",
                    fontsize=8 if m > 5 else 10,
                    color="white" if corr[i, j] > 0.55 else "#111",
                )
        ax.set_title("Illustrative entanglement map (ring of modes)")
        ax.set_xlabel("Mode number")
        ax.set_ylabel("Mode number")
        cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label("Link strength (0 = none, 1 = maximal)", color=theme.FG)
        cbar.ax.tick_params(colors=theme.MUTED)
        self.canvas.draw()

        head = (
            "Entangled: the two modes share quantum correlations."
            if ent
            else "Not entangled: the two modes are independent (by this test)."
        )
        paras = [
            f"Entanglement test: the combined variance Var(X1−X2) + Var(P1+P2) is {epr:.3f}. Two modes without entanglement "
            f"cannot get below 2.0, so yours is {'below' if ent else 'not below'} the limit.",
            f"Logarithmic negativity = {R['log_neg']:.3f} (0 means no entanglement; larger means more).",
            f"Raising r lowers the combined variance (stronger entanglement); thermal noise n̄ = {n:.2f} raises it.",
        ]
        map_txt = (
            f"The colour map shows an illustrative ring of {m} modes, each linked to its neighbours with strength "
            f"{R['s_used']:.2f} (this is 1 − 2ν₋, which is 0 when there is no entanglement)."
        )
        if R["capped"]:
            map_txt += f" The value was capped from {R['strength']:.2f} so that the map stays a valid correlation matrix."
        paras.append(map_txt + " It is for intuition only; the exact 4×4 matrix is for the first two modes.")

        details = (
            f"Two-mode squeezed resource, r={r:.3f}, thermal n̄={n:.3f}\n"
            f"4×4 covariance matrix (X1,P1,X2,P2):\n{np.array2string(V2, precision=5)}\n"
            f"EPR combined variance = {epr:.6f}  (separable limit: 2.0)\n"
            f"Smallest partially-transposed symplectic eigenvalue ν₋ = {R['nu_minus']:.6f}  (entangled if < 0.5)\n"
            f"Logarithmic negativity = {R['log_neg']:.6f}\n"
            f"Two-mode covariance determinant = {R['det']:.6f}\n"
            f"Requested modes = {m}; ring link strength used = {R['s_used']:.4f}"
        ) + self.app.vline(verifier.verify_entangled, r, n, m)

        self.app.reports.publish(
            "entangled",
            0,
            self.out,
            "Entangled oscillator modes",
            [("Two-mode squeezing r", f"{r:.2f}"), ("Thermal occupation n̄", f"{n:.2f}"), ("Number of modes", str(m))],
            head,
            paras,
            details,
        )
