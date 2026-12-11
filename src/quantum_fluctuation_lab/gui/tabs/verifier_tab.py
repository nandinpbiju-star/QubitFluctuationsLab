"""Verifier tab."""

from __future__ import annotations

import datetime
import os
from tkinter import filedialog, messagebox, ttk

from ... import verifier
from .. import theme
from ..widgets import add_guide, add_header


class VerifierTab:
    def __init__(self, app, tab: ttk.Frame) -> None:
        self.app = app
        add_header(tab, "Verifier", "Independent cross-checks of every number this app shows.")
        add_guide(
            tab,
            "Each check recomputes a result by a different method (partition sums, Fock-space states, partial transposes, "
            "closed-form error rates, Monte Carlo simulations, a full teleportation circuit) and compares it with what the "
            "app shows. Quick = analytic checks over a grid of settings. Full adds the simulations (about a second). "
            "The badge at the top shows the latest result, and every tab also verifies its own live numbers (last line of THE NUMBERS).",
            "press “Run full verification”, then move a slider on any other tab and read the verifier line under THE NUMBERS.",
        )

        bar = ttk.Frame(tab)
        bar.pack(fill="x", padx=14)
        box = ttk.Frame(bar, style="Panel.TFrame")
        box.pack(side="left", padx=6, pady=7)
        ttk.Button(box, text="Run quick verification", command=lambda: app.run_verifier(False)).pack(
            side="left", padx=(10, 6), pady=10
        )
        ttk.Button(box, text="Run full verification", command=lambda: app.run_verifier(True)).pack(
            side="left", padx=6, pady=10
        )
        ttk.Button(box, text="Save verification report…", command=self.save_report).pack(
            side="left", padx=6, pady=10
        )
        self.vsum = ttk.Label(box, text="", style="Status.TLabel")
        self.vsum.pack(side="left", padx=(10, 14))

        wrap = ttk.Frame(tab, style="Panel.TFrame")
        wrap.pack(fill="both", expand=True, padx=16, pady=(4, 12))
        cols = ("status", "area", "check", "expected", "found")
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings", selectmode="browse")
        for col, title, width in [
            ("status", "Result", 80),
            ("area", "Area", 150),
            ("check", "Check", 430),
            ("expected", "Expected", 250),
            ("found", "Found", 220),
        ]:
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="w", stretch=(col == "check"))
        self.tree.tag_configure("pass", foreground=theme.GREEN)
        self.tree.tag_configure("fail", foreground=theme.ERROR_FG)
        sb = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y", pady=8, padx=(0, 8))
        self.tree.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)

    def show_results(self, checks: list) -> tuple[int, bool]:
        self.tree.delete(*self.tree.get_children())
        for c in checks:
            self.tree.insert(
                "",
                "end",
                values=("✔ PASS" if c.ok else "✘ FAIL", c.area, c.name, c.expected, c.found),
                tags=("pass" if c.ok else "fail",),
            )
        ok = sum(c.ok for c in checks)
        good = ok == len(checks)
        self.vsum.configure(
            text=f"{ok}/{len(checks)} checks passed" + (" ✔" if good else " - see red rows"),
            foreground=theme.GREEN if good else theme.ERROR_FG,
        )
        return ok, good

    def save_report(self) -> None:
        if not self.app.vchecks:
            self.app.run_verifier(True)
        stamp = datetime.datetime.now()
        path = filedialog.asksaveasfilename(
            parent=self.app.root,
            title="Save verification report",
            defaultextension=".txt",
            initialfile=f"QuantumLab_verification_{stamp:%Y%m%d_%H%M%S}",
            filetypes=[("Plain-text report (.txt)", "*.txt")],
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(verifier.format_report(self.app.vchecks, self.app.vdeep))
        except OSError as exc:
            messagebox.showerror(
                theme.APP_NAME, f"Could not save the report:\n{exc}", parent=self.app.root
            )
            return
        self.vsum.configure(text="✔ Saved " + os.path.basename(path))
