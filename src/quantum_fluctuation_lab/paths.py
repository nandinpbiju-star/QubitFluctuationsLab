"""Filesystem resource resolution for source and PyInstaller bundles."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def asset_path(name: str) -> str:
    """Return the absolute path to a bundled file in ``assets/``.

    Works both when running from source and inside a PyInstaller bundle.
    """
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return os.path.join(meipass, "assets", name)

    # Walk upward from this module (src/quantum_fluctuation_lab/paths.py) to project root.
    project_root = Path(__file__).resolve().parents[2]
    return str(project_root / "assets" / name)
