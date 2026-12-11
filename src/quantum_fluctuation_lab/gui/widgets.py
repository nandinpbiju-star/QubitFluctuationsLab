"""Reusable Tkinter and Matplotlib UI components and helpers."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from . import theme


def num(var: tk.Variable, default: float, lo: float, hi: float) -> float:
    """Read a Tk variable safely (empty/invalid text in a spinbox must not crash)."""
    try:
        v = var.get()
    except tk.TclError:
        v = default
    return max(lo, min(hi, v))


class ResultPanel:
    """Plain-English explanation plus the raw numbers (scrollable).

    Default: a column to the right of the graph.
    ``compact=True``: a wide strip (used for the qubit teleportation row).
    """

    def __init__(self, parent: ttk.Frame, lines: int = 8, compact: bool = False) -> None:
        wrap = ttk.Frame(parent, style="Panel.TFrame")
        if compact:
            wrap.pack(side="left", fill="both", expand=True, padx=(4, 14), pady=7)
            wrap.columnconfigure(0, weight=5, uniform="res")
            wrap.columnconfigure(1, weight=4, uniform="res")
            cells = [(0, 0, 1, 0), (0, 1, 1, 1)]
        else:
            wrap.pack(side="right", fill="y", padx=(0, 14), pady=8)
            wrap.columnconfigure(0, weight=1)
            wrap.rowconfigure(1, weight=3)
            wrap.rowconfigure(3, weight=2)
            cells = [(0, 0, 1, 0), (2, 0, 3, 0)]

        width = 40 if compact else 50
        ttk.Label(wrap, text="IN PLAIN ENGLISH", style="Section.TLabel").grid(
            row=cells[0][0], column=cells[0][1], sticky="w", padx=12, pady=(8, 0)
        )
        ttk.Label(wrap, text="THE NUMBERS", style="Section.TLabel").grid(
            row=cells[1][0], column=cells[1][1], sticky="w", padx=12, pady=(8, 0)
        )
        self.plain = self._text(wrap, cells[0][2:], lines, width, ("Segoe UI", 10))
        self.plain.tag_configure(
            "head", font=("Segoe UI", 11, "bold"), foreground=theme.GREEN, spacing3=5
        )
        self.plain.tag_configure("para", spacing3=5)
        self.details = self._text(wrap, cells[1][2:], lines, width, ("Consolas", 9))

    def _text(self, wrap: ttk.Frame, cell: tuple[int, int], lines: int, width: int, font: tuple) -> tk.Text:
        box = ttk.Frame(wrap, style="Panel.TFrame")
        box.grid(row=cell[0], column=cell[1], sticky="nsew", padx=10, pady=(2, 8))
        widget = tk.Text(
            box,
            height=lines,
            width=width,
            wrap="word",
            font=font,
            bg=theme.BG_AX,
            fg=theme.FG,
            relief="flat",
            padx=12,
            pady=7,
            highlightthickness=1,
            highlightbackground=theme.LINE,
            selectbackground=theme.GREEN_DIM,
            insertbackground=theme.GREEN,
            state="disabled",
        )
        sb = ttk.Scrollbar(box, orient="vertical", command=widget.yview)
        widget.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        widget.pack(side="left", fill="both", expand=True)
        return widget

    def show(self, headline: str, paras: list[str], details: str) -> None:
        self.plain.configure(state="normal")
        self.plain.delete("1.0", "end")
        self.plain.insert("end", headline + "\n", "head")
        for p in paras:
            self.plain.insert("end", p + "\n", "para")
        self.plain.configure(state="disabled")

        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("1.0", details)
        self.details.configure(state="disabled")


def add_header(parent: ttk.Frame, title: str, subtitle: str) -> None:
    ttk.Label(parent, text=title, style="Header.TLabel").pack(anchor="w", padx=18, pady=(6, 0))
    ttk.Label(parent, text=subtitle, style="Sub.TLabel").pack(anchor="w", padx=18, pady=(0, 7))


def add_guide(parent: ttk.Frame, text: str, try_text: str) -> None:
    card = ttk.Frame(parent, style="Panel.TFrame")
    card.pack(fill="x", padx=16, pady=(0, 8))
    ttk.Label(card, text="WHAT THIS TAB SHOWS", style="Section.TLabel").pack(
        anchor="w", padx=12, pady=(8, 2)
    )
    l1 = ttk.Label(card, text=text, style="Body.TLabel", justify="left")
    l1.pack(anchor="w", padx=12)
    l2 = ttk.Label(card, text="Try this:  " + try_text, style="Try.TLabel", justify="left")
    l2.pack(anchor="w", padx=12, pady=(3, 9))
    card.bind(
        "<Configure>",
        lambda e: [lbl.configure(wraplength=max(300, e.width - 30)) for lbl in (l1, l2)],
    )


def _control_box(parent: ttk.Frame, label: str) -> ttk.Frame:
    box = ttk.Frame(parent, style="Panel.TFrame")
    box.pack(side="left", padx=6, pady=7, fill="y")
    ttk.Label(box, text=label, style="Section.TLabel").pack(anchor="w", padx=10, pady=(7, 0))
    return box


def _control_hint(box: ttk.Frame, hint: str) -> None:
    ttk.Label(box, text=hint, style="Hint.TLabel", wraplength=225, justify="left").pack(
        anchor="w", padx=10, pady=(0, 7)
    )


def add_scale(
    parent: ttk.Frame,
    label: str,
    var: tk.Variable,
    lo: float,
    hi: float,
    callback,
    hint: str = "",
) -> None:
    box = _control_box(parent, label)
    tk.Scale(
        box,
        variable=var,
        from_=lo,
        to=hi,
        resolution=0.01,
        orient="horizontal",
        length=225,
        width=12,
        sliderlength=26,
        bg=theme.PANEL,
        fg=theme.FG,
        highlightthickness=0,
        troughcolor=theme.LINE,
        activebackground=theme.GREEN,
        bd=0,
        relief="flat",
        font=("Segoe UI", 8),
        showvalue=True,
        command=lambda _v: callback(),
    ).pack(padx=5, pady=(0, 2))
    _control_hint(box, hint)


def add_spin(
    parent: ttk.Frame,
    label: str,
    var: tk.Variable,
    lo: int,
    hi: int,
    callback,
    hint: str = "",
) -> None:
    box = _control_box(parent, label)
    ttk.Spinbox(box, from_=lo, to=hi, textvariable=var, width=6, command=callback).pack(
        anchor="w", padx=10, pady=(6, 6)
    )
    var.trace_add("write", lambda *_: callback())
    _control_hint(box, hint)


def add_combo(
    parent: ttk.Frame,
    label: str,
    var: tk.Variable,
    values: list[str],
    callback,
    hint: str = "",
) -> None:
    box = _control_box(parent, label)
    cb = ttk.Combobox(box, textvariable=var, values=values, state="readonly", width=22)
    cb.pack(anchor="w", padx=10, pady=(6, 6))
    cb.bind("<<ComboboxSelected>>", lambda _e: callback())
    _control_hint(box, hint)


def style_axes(ax) -> None:
    ax.tick_params(colors=theme.MUTED, labelsize=8)
    ax.xaxis.label.set_color(theme.FG)
    ax.yaxis.label.set_color(theme.FG)
    ax.title.set_color(theme.GREEN)
    ax.title.set_fontsize(11)
    ax.title.set_fontweight("bold")
    for spine in ax.spines.values():
        spine.set_color(theme.LINE)
    ax.grid(color=theme.LINE, alpha=0.35, linewidth=0.6)


def create_plot_area(parent: ttk.Frame):
    fig = Figure(figsize=(8.0, 4.8), dpi=110, facecolor=theme.PANEL)
    fig.subplots_adjust(left=0.12, right=0.96, top=0.88, bottom=0.15)
    ax = fig.add_subplot(111)
    ax.set_facecolor(theme.BG_AX)
    style_axes(ax)
    canvas = FigureCanvasTkAgg(fig, master=parent)
    canvas.get_tk_widget().pack(side="left", fill="both", expand=True, padx=(12, 4), pady=8)
    return fig, ax, canvas


def add_legend(ax, **kw) -> None:
    ax.legend(
        facecolor=theme.LEGEND_BG,
        labelcolor=theme.FG,
        edgecolor=theme.LINE,
        fontsize=8,
        **kw,
    )
