"""Visual theme, constants, and ttk styling for Quantum Fluctuation Lab."""

from __future__ import annotations

from tkinter import ttk

APP_NAME = "Quantum Fluctuation Lab"
WINDOW_TITLE = "Quantum Fluctuation Lab | Offline Simulator"

MODEL_NOTE = (
    "Educational numerical model (hbar = 1, vacuum variance = 1/2, dimensionless units). "
    "It is not an experimental instrument and does not claim that vacuum fluctuations "
    "can be read out as a signal or used as a communication channel."
)

# Color palette (black-and-emerald theme)
BG = "#080d0c"
BG_AX = "#0b1210"
BG_NOTES = "#0d1114"
PANEL = "#111a17"
PANEL2 = "#101a15"
GREEN = "#5de0a0"
GREEN_DIM = "#21875d"
GREEN_HOVER = "#20352a"
FG = "#e8f2ec"
MUTED = "#91a69a"
LINE = "#263b31"
ERROR_FG = "#ff6b6b"
GOLD = "#f0c85a"
LEGEND_BG = "#151b20"
AXIS_ZERO = "#58636b"
VACUUM_REF = "#c9d6cf"
SELECTED_TAB_FG = "#07110c"
BUTTON_FG = "#06110b"


def configure_styles(style: ttk.Style) -> None:
    """Apply the application's ttk theme and widget styles."""
    style.theme_use("clam")
    style.configure(".", font=("Segoe UI", 10))
    style.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(3, 8, 3, 0))
    style.configure(
        "TNotebook.Tab",
        background=PANEL2,
        foreground=MUTED,
        padding=(17, 11),
        font=("Segoe UI", 9, "bold"),
        borderwidth=0,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", GREEN_DIM), ("active", GREEN_HOVER)],
        foreground=[("selected", SELECTED_TAB_FG), ("active", FG)],
    )
    style.configure("TFrame", background=BG)
    style.configure("Panel.TFrame", background=PANEL, relief="flat")
    style.configure("TLabel", background=BG, foreground=FG)
    style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), foreground=GREEN)
    style.configure("Sub.TLabel", foreground=MUTED, font=("Segoe UI", 9))
    style.configure("Section.TLabel", background=PANEL, foreground=GREEN, font=("Segoe UI", 10, "bold"))
    style.configure("Body.TLabel", background=PANEL, foreground=FG)
    style.configure("Try.TLabel", background=PANEL, foreground=GREEN, font=("Segoe UI", 9, "italic"))
    style.configure("Hint.TLabel", background=PANEL, foreground=MUTED, font=("Segoe UI", 8))
    style.configure("Status.TLabel", background=PANEL, foreground=GREEN, font=("Segoe UI", 8, "bold"))
    style.configure(
        "TButton",
        background=GREEN_DIM,
        foreground=BUTTON_FG,
        padding=(13, 9),
        font=("Segoe UI", 9, "bold"),
        borderwidth=0,
    )
    style.map(
        "TButton",
        background=[("active", GREEN), ("disabled", LINE)],
        foreground=[("active", BUTTON_FG)],
    )
    style.configure(
        "TSpinbox",
        fieldbackground=PANEL2,
        foreground=FG,
        arrowsize=13,
        bordercolor=LINE,
    )
    style.configure(
        "TCombobox",
        fieldbackground=PANEL2,
        background=PANEL2,
        foreground=FG,
        arrowcolor=GREEN,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", PANEL2)],
        foreground=[("readonly", FG)],
    )
    style.configure(
        "Vertical.TScrollbar",
        background=GREEN_DIM,
        troughcolor=PANEL2,
        bordercolor=PANEL,
        lightcolor=GREEN_DIM,
        darkcolor=GREEN_DIM,
        arrowcolor=FG,
        gripcount=0,
    )
    style.map("Vertical.TScrollbar", background=[("active", GREEN)])
    style.configure(
        "Treeview",
        background=PANEL2,
        fieldbackground=PANEL2,
        foreground=FG,
        rowheight=24,
        borderwidth=0,
        font=("Segoe UI", 9),
    )
    style.configure(
        "Treeview.Heading",
        background=GREEN_DIM,
        foreground=BUTTON_FG,
        font=("Segoe UI", 9, "bold"),
        borderwidth=0,
    )
    style.map("Treeview", background=[("selected", GREEN_HOVER)], foreground=[("selected", FG)])
    style.map("Treeview.Heading", background=[("active", GREEN)])
