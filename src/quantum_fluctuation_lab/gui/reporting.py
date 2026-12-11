"""Report generation (HTML, plain text, PNG) and save dialogs."""

from __future__ import annotations

import base64
import datetime
import html
import io
import os
import textwrap
import webbrowser
from tkinter import filedialog, messagebox, ttk

from . import theme
from .widgets import ResultPanel


def format_text_report(title: str, parts: dict[int, dict], stamp: datetime.datetime) -> str:
    """Render a tab's current state as a plain-text report."""
    out = [
        theme.APP_NAME.upper(),
        "Report: " + title,
        f"Generated: {stamp:%Y-%m-%d %H:%M:%S}",
        "=" * 70,
        "",
    ]
    for i in sorted(parts):
        p = parts[i]
        out += [p["heading"].upper(), "-" * 70, "Settings used:"]
        out += [f"  {k}: {v}" for k, v in p["params"]]
        out += ["", p["headline"], ""]
        for para in p["paras"]:
            out += textwrap.wrap(para, 78) + [""]
        out += ["Numbers:", p["details"], ""]
    return "\n".join(out + ["=" * 70] + textwrap.wrap("Note: " + theme.MODEL_NOTE, 78))


def format_html_report(
    title: str,
    parts: dict[int, dict],
    fig,
    stamp: datetime.datetime,
) -> str:
    """Render a tab's current state and embedded figure as a standalone HTML report."""
    esc = html.escape
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, facecolor=fig.get_facecolor())
    img = base64.b64encode(buf.getvalue()).decode("ascii")
    css = (
        "body{font-family:'Segoe UI',Arial,sans-serif;max-width:900px;margin:30px auto;"
        "padding:0 18px;color:#1b2a22}"
        "h1{color:#0f6b45;margin-bottom:2px}"
        "h2{color:#0f6b45;border-bottom:2px solid #cfe8da;padding-bottom:4px;margin-top:28px}"
        ".meta,.note{color:#667a6f;font-size:13px}"
        "table{border-collapse:collapse;margin:8px 0}"
        "td{padding:3px 16px 3px 0}td:first-child{color:#667a6f}"
        ".head{font-size:18px;font-weight:600;margin:14px 0 6px}"
        "pre{background:#f1f6f3;padding:12px;border-radius:6px;overflow-x:auto;font-size:13px}"
        "img{max-width:100%;border-radius:6px}"
    )
    h = [
        f"<!doctype html><html><head><meta charset='utf-8'><title>{esc(title)} - report</title>"
        f"<style>{css}</style></head><body>",
        f"<h1>{esc(theme.APP_NAME)}</h1>"
        f"<div class='meta'>Report: {esc(title)} &middot; generated {stamp:%Y-%m-%d %H:%M:%S}</div>",
        f"<h2>Graph</h2><img alt='graph' src='data:image/png;base64,{img}'>",
    ]
    for i in sorted(parts):
        p = parts[i]
        h.append(f"<h2>{esc(p['heading'])}</h2><table>")
        h += [f"<tr><td>{esc(k)}</td><td><b>{esc(v)}</b></td></tr>" for k, v in p["params"]]
        h.append(f"</table><div class='head'>{esc(p['headline'])}</div>")
        h += [f"<p>{esc(x)}</p>" for x in p["paras"]]
        h.append(f"<pre>{esc(p['details'])}</pre>")
    h.append(f"<p class='note'>{esc(theme.MODEL_NOTE)}</p></body></html>")
    return "\n".join(h)


class ReportManager:
    """Tracks live tab outputs and exports HTML, text, or PNG reports."""

    def __init__(self, root) -> None:
        self.root = root
        self.parts: dict[str, dict[int, dict]] = {}
        self.meta: dict[str, dict] = {}
        self.status: dict[str, ttk.Label] = {}

    def register(self, key: str, title: str, slug: str, fig, refresh: list) -> None:
        self.meta[key] = dict(title=title, slug=slug, fig=fig, refresh=refresh)

    def bind_status(self, key: str, label: ttk.Label) -> None:
        self.status[key] = label

    def publish(
        self,
        key: str,
        idx: int,
        panel: ResultPanel,
        heading: str,
        params: list[tuple[str, str]],
        headline: str,
        paras: list[str],
        details: str,
    ) -> None:
        panel.show(headline, paras, details)
        self.parts.setdefault(key, {})[idx] = dict(
            heading=heading, params=params, headline=headline, paras=paras, details=details
        )
        if key in self.status:
            self.status[key].configure(text="")

    def save_report(self, key: str) -> None:
        m = self.meta[key]
        for fn in m["refresh"]:
            fn()
        stamp = datetime.datetime.now()
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save report",
            defaultextension=".html",
            initialfile=f"QuantumLab_{m['slug']}_{stamp:%Y%m%d_%H%M%S}",
            filetypes=[
                ("Report with graph (.html)", "*.html"),
                ("Plain-text report (.txt)", "*.txt"),
                ("Graph image only (.png)", "*.png"),
            ],
        )
        if not path:
            return
        ext = os.path.splitext(path)[1].lower()
        if ext not in (".html", ".txt", ".png"):
            path, ext = path + ".html", ".html"
        try:
            if ext == ".png":
                m["fig"].savefig(path, dpi=150, facecolor=m["fig"].get_facecolor())
            else:
                parts = self.parts.get(key, {})
                body = (
                    format_html_report(m["title"], parts, m["fig"], stamp)
                    if ext == ".html"
                    else format_text_report(m["title"], parts, stamp)
                )
                with open(path, "w", encoding="utf-8") as f:
                    f.write(body)
        except OSError as exc:
            messagebox.showerror(
                theme.APP_NAME, f"Could not save the report:\n{exc}", parent=self.root
            )
            return

        if key in self.status:
            self.status[key].configure(text="✔ Saved " + os.path.basename(path))
        if messagebox.askyesno(
            theme.APP_NAME, f"Report saved to:\n{path}\n\nOpen it now?", parent=self.root
        ):
            try:
                if hasattr(os, "startfile"):
                    os.startfile(path)
                else:
                    webbrowser.open("file://" + os.path.abspath(path))
            except Exception:
                pass
