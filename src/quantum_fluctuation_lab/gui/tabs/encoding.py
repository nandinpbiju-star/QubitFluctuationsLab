"""Information Encoding tab."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import numpy as np

from ... import verifier
from ...physics import compute_encoding
from .. import theme
from ..widgets import ResultPanel, add_guide, add_header, add_legend, add_scale, create_plot_area, num, style_axes


class EncodingTab:
    def __init__(self, app, tab: ttk.Frame) -> None:
        self.app = app
        add_header(
            tab,
            "Encode information in fluctuations",
            "Two symbols, Code 0 and Code 1: can a receiver tell them apart?",
        )
        add_guide(
            tab,
            "Code 0 is the vacuum. Code 1 is shifted (displacement) and reshaped (squeezing). The farther apart the outlines, "
            "the easier the symbols are to tell apart; added noise blurs them. This is a teaching model, not a validated communication protocol.",
            "increase Added noise until the outlines overlap: that is when the symbols become hard to decode.",
        )
        bar = app.controls(tab, "encoding")
        self.code_amp = tk.DoubleVar(value=0.8)
        self.code_squeeze = tk.DoubleVar(value=0.35)
        self.code_noise = tk.DoubleVar(value=0.08)
        cb = app.live(self.update)
        add_scale(bar, "Displacement α", self.code_amp, 0, 2, cb, "How far Code 1 is shifted from Code 0.")
        add_scale(
            bar,
            "Squeezing code r",
            self.code_squeeze,
            0,
            1,
            cb,
            "Narrows Code 1 along X (the direction the receiver reads), which helps decoding.",
        )
        add_scale(bar, "Added noise", self.code_noise, 0, 0.8, cb, "Blurs both outlines; more overlap = harder to decode.")

        body = ttk.Frame(tab)
        body.pack(fill="both", expand=True)
        self.out = ResultPanel(body)
        self.fig, self.ax, self.canvas = create_plot_area(body)
        app.reports.register("encoding", "Information encoding", "information-encoding", self.fig, [self.update])
        self.update()

    def update(self) -> None:
        a = num(self.code_amp, 0.8, 0, 2)
        r = num(self.code_squeeze, 0.35, 0, 1)
        noise = num(self.code_noise, 0.08, 0, 0.8)
        R = compute_encoding(a, r, noise)
        V0, V1, snr, err = R["V0"], R["V1"], R["snr"], R["bayes_error"]

        ax = self.ax
        ax.clear()
        ax.set_facecolor(theme.BG_AX)
        style_axes(ax)
        th = np.linspace(0, 2 * np.pi, 400)
        unit = np.array([np.cos(th), np.sin(th)])
        for V, off, color, label in [
            (V0, np.array([0.0, 0.0]), theme.GREEN, "Code 0: vacuum"),
            (V1, np.array([a, 0.0]), theme.GOLD, "Code 1: displaced + squeezed"),
        ]:
            pts = np.linalg.cholesky(V + np.eye(2) * noise) @ unit + off[:, None]
            ax.plot(pts[0], pts[1], color=color, lw=2.5, label=label)
            ax.scatter([off[0]], [off[1]], color=color)
        ax.margins(0.15)
        ax.set_aspect("equal", adjustable="datalim")
        ax.set_title("Two fluctuation-encoded symbols")
        ax.set_xlabel("X")
        ax.set_ylabel("P")
        add_legend(ax, loc="upper right")
        self.canvas.draw()

        if R["level"] == "easy":
            head = "Easy to tell apart: the outlines are clearly separated."
        elif R["level"] == "partial":
            head = "Partly distinguishable: the outlines overlap somewhat."
        else:
            head = "Hard to tell apart: the outlines overlap heavily."

        paras = [
            f"Code 1 is shifted by α = {a:.2f} along X and squeezed by r = {r:.2f} (narrower along X). Added noise of {noise:.2f} fattens both outlines.",
            f"Separation score = {snr:.3f}. Rough guide: 1 or more = clearly separated, 0.25 to 1 = partly overlapping, "
            "below 0.25 = mostly overlapping. It is a simple proxy, not a channel capacity.",
            f"A receiver reading X with the best threshold (equal chances for both symbols) would guess wrong {100 * err:.1f}% of the time (50% = pure guessing).",
        ]
        details = (
            f"Symbol 0: undisplaced vacuum covariance =\n{np.array2string(V0, precision=4)}\n"
            f"Symbol 1: displacement (α,0)=({a:.3f},0), squeezing r={r:.3f}\n"
            f"Symbol 1 covariance (before added noise) =\n{np.array2string(V1, precision=4)}\n"
            f"Added isotropic noise variance = {noise:.4f}\n"
            f"Read-out (X) variances: symbol 0 = {R['var0']:.5f}, symbol 1 = {R['var1']:.5f}\n"
            f"Separation proxy α²/[2 (var0 + var1)] = {snr:.5f}\n"
            f"Best-threshold decoding error (equal priors) = {err:.5f}"
        ) + self.app.vline(verifier.verify_encoding, a, r, noise)

        self.app.reports.publish(
            "encoding",
            0,
            self.out,
            "Information encoding",
            [("Displacement α", f"{a:.2f}"), ("Squeezing code r", f"{r:.2f}"), ("Added noise", f"{noise:.2f}")],
            head,
            paras,
            details,
        )
