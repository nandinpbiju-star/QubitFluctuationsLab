"""Single Mode oscillator tab."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import numpy as np

from ... import verifier
from ...physics import compute_single
from .. import theme
from ..widgets import ResultPanel, add_guide, add_header, add_legend, add_scale, create_plot_area, num, style_axes


class SingleModeTab:
    def __init__(self, app, tab: ttk.Frame) -> None:
        self.app = app
        add_header(
            tab,
            "Single oscillator mode",
            "One vibrating mode: how much does it fluctuate, and how do heat and squeezing change that?",
        )
        add_guide(
            tab,
            "The dashed circle is the vacuum: the smallest spread quantum mechanics allows. The solid outline is "
            "your state. Raise temperature to enlarge it; raise squeezing to shrink one direction and stretch the other.",
            "set squeezing to 1.0, then slide the angle and watch the ellipse rotate.",
        )
        bar = app.controls(tab, "single")
        self.temp = tk.DoubleVar(value=0.0)
        self.squeeze = tk.DoubleVar(value=0.0)
        self.angle = tk.DoubleVar(value=0.0)
        cb = app.live(self.update)
        add_scale(bar, "Temperature T", self.temp, 0, 3, cb, "Higher = hotter and noisier (bigger outline).")
        add_scale(bar, "Squeezing r", self.squeeze, 0, 1.5, cb, "Higher = one direction gets narrower, the other wider.")
        add_scale(bar, "Squeezing angle θ", self.angle, 0, 3.14, cb, "Rotates the squeezed direction. Only matters when r > 0.")

        body = ttk.Frame(tab)
        body.pack(fill="both", expand=True)
        self.out = ResultPanel(body)
        self.fig, self.ax, self.canvas = create_plot_area(body)
        app.reports.register("single", "Single oscillator mode", "single-mode", self.fig, [self.update])
        self.update()

    def update(self) -> None:
        T = num(self.temp, 0, 0, 3)
        r = num(self.squeeze, 0, 0, 1.5)
        ang = num(self.angle, 0, 0, 3.14)
        R = compute_single(T, r, ang)
        n, V, eig, vac, xy, lo = R["n"], R["V"], R["eig"], R["vac"], R["xy"], R["eig"][0]

        th = np.linspace(0, 2 * np.pi, 500)
        ax = self.ax
        ax.clear()
        ax.set_facecolor(theme.BG_AX)
        style_axes(ax)
        ax.plot(xy[0], xy[1], color=theme.GREEN, lw=2.5, label="Your state (1σ outline)")
        ax.plot(
            np.cos(th) * np.sqrt(vac),
            np.sin(th) * np.sqrt(vac),
            color=theme.VACUUM_REF,
            ls="--",
            lw=1.3,
            label="Vacuum reference",
        )
        ax.axhline(0, color=theme.AXIS_ZERO, lw=0.7)
        ax.axvline(0, color=theme.AXIS_ZERO, lw=0.7)
        limit = max(1.2, 1.15 * float(np.abs(xy).max()))
        ax.set_xlim(-limit, limit)
        ax.set_ylim(-limit, limit)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("X quadrature (like position)")
        ax.set_ylabel("P quadrature (like momentum)")
        ax.set_title("Quadrature uncertainty outline")
        add_legend(ax, loc="upper right")
        self.canvas.draw()

        head = {
            "vacuum": "Vacuum state: a perfect circle.",
            "thermal": "Thermal state: a bigger circle.",
            "squeezed_vacuum": "Squeezed vacuum: one direction is quieter than vacuum.",
            "squeezed_thermal": "Squeezed thermal state.",
        }[R["kind"]]
        paras = [
            f"Even at zero temperature the vacuum keeps a variance of {vac:.2f} in each quadrature. This is the "
            "zero-point fluctuation (dashed circle). Squeezing can push one direction below it, but never both."
        ]
        if n >= 1e-9:
            paras.append(
                f"Temperature T = {T:.2f} adds about {n:.3f} quanta on average, multiplying the variance by {2 * n + 1:.2f}."
            )
        if r >= 1e-9:
            t = (
                f"Squeezing r = {r:.2f} stretches the outline along one axis (variance ×{np.exp(2 * r):.2f}) and shrinks it along "
                f"the other (×{np.exp(-2 * r):.2f}); θ = {ang:.2f} rad rotates it. "
            )
            t += (
                f"The narrow direction is {100 * (1 - lo / vac):.0f}% quieter than vacuum."
                if R["below"]
                else "The narrow direction is not below vacuum because the thermal noise is too large."
            )
            paras.append(t)
        if R["unc_ok"]:
            paras.append(
                f"Uncertainty principle check: det(V) = {R['det']:.4f} (must be at least 0.25) and V + iΩ/2 is positive "
                f"semidefinite (smallest eigenvalue {R['margin']:.4f}), so this is a physically allowed state."
            )
        else:
            paras.append(
                f"WARNING: det(V) = {R['det']:.4f} violates the uncertainty principle (needs ≥ 0.25). This should never happen."
            )

        details = (
            f"Thermal mean occupation n̄ = {n:.6f}\n"
            f"Vacuum variance (T=0, r=0): ΔX² = ΔP² = {vac:.6f}\n"
            f"Covariance matrix in (X,P):\n{np.array2string(V, precision=5)}\n"
            f"Principal variances: {eig[0]:.6f}, {eig[1]:.6f}\n"
            f"det(V) = {R['det']:.6f}   (bound: ≥ 1/4)"
        ) + self.app.vline(verifier.verify_single, T, r, ang)

        self.app.reports.publish(
            "single",
            0,
            self.out,
            "Single oscillator mode",
            [("Temperature T", f"{T:.2f}"), ("Squeezing r", f"{r:.2f}"), ("Squeezing angle θ", f"{ang:.2f} rad")],
            head,
            paras,
            details,
        )
