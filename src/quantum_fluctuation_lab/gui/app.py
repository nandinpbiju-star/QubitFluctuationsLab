"""Main application window and coordinator for Quantum Fluctuation Lab."""

from __future__ import annotations

import os
import tkinter as tk
from tkinter import messagebox, ttk

from .. import verifier
from ..paths import asset_path
from . import theme
from .reporting import ReportManager
from .tabs import (
    EncodingTab,
    EntangledModesTab,
    NotesTab,
    QubitRegisterTab,
    SingleModeTab,
    TeleportationTab,
    VerifierTab,
)


class App:
    """Top-level Tkinter application controller."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title(theme.WINDOW_TITLE)
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        w, h = min(1440, sw - 60), min(940, sh - 100)
        root.geometry(f"{w}x{h}+{max(0, (sw - w) // 2)}+{max(0, (sh - h) // 2 - 20)}")
        root.minsize(1000, 640)
        root.configure(bg=theme.BG)

        self.logo = self.logo_small = None
        try:
            self.logo = tk.PhotoImage(file=asset_path("logo.png"))
            self.logo_small = tk.PhotoImage(file=asset_path("logo_small.png"))
            root.iconphoto(True, self.logo)
            if os.name == "nt":
                root.iconbitmap(asset_path("icon.ico"))
        except Exception:
            pass  # the app works fine without the logo files

        self._pending: dict = {}
        self.reports = ReportManager(root)
        self.style = ttk.Style()
        theme.configure_styles(self.style)

        self.vchecks: list = []
        self.vdeep: bool = False
        self.tabs: dict = {}
        self._build()

    @staticmethod
    def vline(fn, *args) -> str:
        """One-line independent verification of the numbers just computed (can never crash the UI)."""
        try:
            return "\n\n" + verifier.summary(fn(*args))
        except Exception as exc:
            return f"\n\nVerifier could not run: {exc}"

    def controls(self, tab: ttk.Frame, key: str) -> ttk.Frame:
        """Control bar with the Save-report panel on the right (packed first so it never gets clipped)."""
        bar = ttk.Frame(tab)
        bar.pack(fill="x", padx=14)
        box = ttk.Frame(bar, style="Panel.TFrame")
        box.pack(side="right", padx=6, pady=7, fill="y")
        ttk.Label(box, text="●  LIVE PREVIEW", style="Section.TLabel").pack(anchor="w", padx=10, pady=(7, 0))
        ttk.Label(
            box,
            text="Results update as you change a\ncontrol, so there is no Run button.",
            style="Hint.TLabel",
            justify="left",
        ).pack(anchor="w", padx=10)
        ttk.Button(box, text="Save report…", command=lambda: self.reports.save_report(key)).pack(
            fill="x", padx=10, pady=(7, 3)
        )
        status_label = ttk.Label(box, text="", style="Status.TLabel", wraplength=190, justify="left")
        status_label.pack(anchor="w", padx=10, pady=(0, 6))
        self.reports.bind_status(key, status_label)
        return bar

    def live(self, fn):
        """Wrap an update callback so rapid slider movement redraws smoothly."""

        def cb(*_):
            if fn in self._pending:
                self.root.after_cancel(self._pending[fn])
            self._pending[fn] = self.root.after(30, lambda: (self._pending.pop(fn, None), fn()))

        return cb

    def _build(self) -> None:
        mast = ttk.Frame(self.root)
        mast.pack(fill="x", padx=22, pady=(10, 2))
        if self.logo_small:
            tk.Label(mast, image=self.logo_small, bg=theme.BG, bd=0).pack(side="left", padx=(0, 12))
        left = ttk.Frame(mast)
        left.pack(side="left", fill="x", expand=True)
        ttk.Label(left, text="QUANTUM FLUCTUATION LAB", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            left,
            text="Move a control and the graph and explanation update instantly. "
            "Press “Save report…” to keep a copy of what you see.",
            style="Sub.TLabel",
        ).pack(anchor="w", pady=(3, 0))
        ttk.Label(
            mast,
            text="OFFLINE  •  LIVE PREVIEW  •  ħ = 1",
            foreground=theme.GREEN,
            background=theme.BG,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="right", anchor="e", pady=8)
        self.badge = ttk.Label(
            mast,
            text="SELF-CHECK  running…",
            foreground=theme.MUTED,
            background=theme.BG,
            font=("Segoe UI", 8, "bold"),
        )
        self.badge.pack(side="right", anchor="e", padx=16, pady=8)

        ttk.Separator(self.root, orient="horizontal").pack(fill="x", padx=22, pady=(2, 2))
        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True, padx=18, pady=(4, 12))

        builders = [
            ("Single Mode", SingleModeTab),
            ("Entangled Modes", EntangledModesTab),
            ("Qubit Register", QubitRegisterTab),
            ("Information Encoding", EncodingTab),
            ("Teleportation", TeleportationTab),
            ("Verifier", VerifierTab),
            ("Theory & Notes", NotesTab),
        ]
        for name, cls in builders:
            frame = ttk.Frame(nb)
            nb.add(frame, text=name)
            self.tabs[name] = cls(self, frame)

        self.root.after(400, lambda: self.run_verifier(False))

    def run_verifier(self, deep: bool) -> None:
        self.root.configure(cursor="watch")
        self.root.update_idletasks()
        try:
            checks = verifier.run_all(deep=deep)
        except Exception as exc:
            self.root.configure(cursor="")
            messagebox.showerror(theme.APP_NAME, f"The verifier could not run:\n{exc}", parent=self.root)
            return

        self.root.configure(cursor="")
        self.vchecks, self.vdeep = checks, deep
        ok, good = self.tabs["Verifier"].show_results(checks)
        self.badge.configure(
            text=f"SELF-CHECK  {ok}/{len(checks)} {'✔' if good else '✘'}",
            foreground=theme.GREEN if good else theme.ERROR_FG,
        )


def main() -> None:
    root = tk.Tk()
    try:
        App(root)
        root.mainloop()
    except Exception as exc:
        messagebox.showerror(theme.APP_NAME, f"The application could not start:\n{exc}")
        raise
