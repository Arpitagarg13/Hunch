"""
PDF reports (Company Profile and Home watchlist), built with fpdf2 + matplotlib.
Bundled DejaVu fonts make the ₹ sign print correctly everywhere.
"""
from __future__ import annotations

import io
import os
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt          # noqa: E402
import pandas as pd                      # noqa: E402
from fpdf import FPDF                    # noqa: E402

from utils.config import APP_NAME, GROUP_MEMBERS, GROUP_NAME, SCHOOL   # noqa: E402

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
BLUE, INK, MUTED, LINE = (31, 78, 140), (29, 39, 51), (100, 110, 122), (226, 230, 236)
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]


class _PDF(FPDF):
    def __init__(self, title: str):
        super().__init__(format="A4")
        self.doc_title = title
        self.add_font("DejaVu", "", os.path.join(FONT_DIR, "DejaVuSans.ttf"))
        self.add_font("DejaVu", "B", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"))
        self.set_auto_page_break(True, margin=18)
        self.set_margins(16, 16, 16)

    def header(self):
        self.set_fill_color(*BLUE)
        self.rect(0, 0, 210, 4, "F")
        self.set_y(9)
        self.set_font("DejaVu", "B", 10)
        self.set_text_color(*BLUE)
        self.cell(0, 6, APP_NAME, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def footer(self):
        self.set_y(-14)
        self.set_font("DejaVu", "", 7)
        self.set_text_color(*MUTED)
        team = ", ".join(n for _, n, _ in GROUP_MEMBERS)
        self.multi_cell(0, 3.5, f"{APP_NAME} · {GROUP_NAME}, {SCHOOL} ({team}). For education only — not investment "
                                f"advice. Page {self.page_no()}", align="C")

    def fit(self, text: str, width: float, size: float, style: str = "", min_size: float = 6.0) -> str:
        """Shrink the font until `text` fits in `width` mm; truncate with … as a last resort."""
        while size > min_size:
            self.set_font("DejaVu", style, size)
            if self.get_string_width(text) <= width:
                return text
            size -= 0.5
        self.set_font("DejaVu", style, min_size)
        while text and self.get_string_width(text + "…") > width:
            text = text[:-1]
        return text + "…"

    # --- building blocks ---
    def h1(self, text, sub=""):
        self.set_font("DejaVu", "B", 20)
        self.set_text_color(*INK)
        self.multi_cell(0, 9, text, new_x="LMARGIN", new_y="NEXT")
        if sub:
            self.set_font("DejaVu", "", 9.5)
            self.set_text_color(*MUTED)
            self.multi_cell(0, 5, sub, new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def h2(self, text):
        self.ln(2)
        self.set_font("DejaVu", "B", 12.5)
        self.set_text_color(*BLUE)
        self.cell(0, 7, text, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*LINE)
        self.line(self.l_margin, self.get_y(), 210 - self.r_margin, self.get_y())
        self.ln(2.5)

    def para(self, text, size=9.5):
        self.set_font("DejaVu", "", size)
        self.set_text_color(*INK)
        self.multi_cell(0, 5, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def tiles(self, items: list[tuple[str, str]], per_row: int = 4):
        """Grid of label / value boxes."""
        w = (210 - self.l_margin - self.r_margin - (per_row - 1) * 3) / per_row
        for r in range(0, len(items), per_row):
            y = self.get_y()
            if y > 260:
                self.add_page()
                y = self.get_y()
            for c, (lab, val) in enumerate(items[r:r + per_row]):
                x = self.l_margin + c * (w + 3)
                self.set_fill_color(245, 247, 250)
                self.set_draw_color(*LINE)
                self.rect(x, y, w, 15, "DF")
                self.set_xy(x + 3, y + 2)
                self.set_font("DejaVu", "", 7)
                self.set_text_color(*MUTED)
                self.cell(w - 6, 4, lab.upper())
                self.set_xy(x + 3, y + 7)
                self.set_text_color(*INK)
                self.cell(w - 6, 6, self.fit(val, w - 6, 11, "B"))
            self.set_y(y + 18)

    def table(self, df: pd.DataFrame, fmt: dict | None = None, first_w: float = 46):
        fmt = fmt or {}
        cols = list(df.columns)
        avail = 210 - self.l_margin - self.r_margin - first_w
        w = avail / max(len(cols), 1)
        self.set_font("DejaVu", "B", 7.5)
        self.set_fill_color(227, 236, 248)
        self.set_text_color(*BLUE)
        self.cell(first_w, 7, str(df.index.name or ""), fill=True)
        for c in cols:
            self.cell(w, 7, self.fit(str(c), w - 2.5, 7.5, "B"), fill=True, align="R")
        self.set_font("DejaVu", "B", 7.5)
        self.ln()
        self.set_font("DejaVu", "", 8)
        for i, (idx, row) in enumerate(df.iterrows()):
            if self.get_y() > 268:
                self.add_page()
            self.set_fill_color(*((250, 251, 253) if i % 2 else (255, 255, 255)))
            self.set_text_color(*INK)
            self.cell(first_w, 6.5, self.fit(str(idx), first_w - 2, 8), fill=True)
            self.set_font("DejaVu", "", 8)
            for c in cols:
                v = row[c]
                f = fmt.get(c, "{:,.2f}")
                try:
                    txt = "–" if pd.isna(v) else f.format(v)
                except (ValueError, TypeError):
                    txt = str(v)
                self.cell(w, 6.5, txt, fill=True, align="R")
            self.ln()
        self.ln(2)

    def image_fig(self, fig, h: float = 70):
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
        plt.close(fig)
        buf.seek(0)
        if self.get_y() + h > 275:
            self.add_page()
        self.image(buf, x=self.l_margin, w=210 - self.l_margin - self.r_margin, h=h)
        self.ln(2)


def _axes(figsize=(9, 3.4)):
    fig, ax = plt.subplots(figsize=figsize)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#c8ced6")
    ax.spines["bottom"].set_color("#c8ced6")
    ax.tick_params(colors="#4a5563", labelsize=8)
    ax.grid(axis="y", color="#e6e9ee", linewidth=0.8)
    return fig, ax


def company_report(company: str, ticker: str, tags: list[str], price: float, change: float, as_of,
                   key_numbers: list[tuple[str, str]], take: str, px: pd.Series, returns: dict,
                   about: str = "", dividends: list[tuple[str, str]] | None = None) -> bytes:
    pdf = _PDF(f"{company} report")
    pdf.add_page()
    pdf.h1(company, f"{ticker}  ·  {'  ·  '.join(t for t in tags if t)}  ·  Report generated "
                    f"{datetime.now():%d %b %Y}")
    pdf.tiles([("Last price", f"₹{price:,.2f}"), ("Day change", f"{change:+.2%}"),
               ("As of", f"{as_of:%d %b %Y}"), ("1-year return", returns.get("1 Year", "–"))])
    pdf.h2("Our 1-line take")
    pdf.para(take)
    pdf.h2("Price — last 12 months")
    p = px.tail(253)
    fig, ax = _axes()
    ax.plot(p.index, p.values, color=SERIES[0], linewidth=1.6, label="Price")
    ax.fill_between(p.index, p.values, p.min() * 0.97, color=SERIES[0], alpha=0.08)
    ma = px.rolling(50).mean().reindex(p.index)
    ax.plot(ma.index, ma.values, color="#1d2733", linewidth=1, linestyle=":", label="50-day average")
    ax.set_ylim(p.min() * 0.97, p.max() * 1.03)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    pdf.image_fig(fig, 62)
    pdf.h2("Key numbers")
    pdf.tiles(key_numbers)
    pdf.h2("Returns")
    pdf.table(pd.DataFrame([returns], index=pd.Index([company], name="Period")), {c: "{}" for c in returns})
    if dividends:
        pdf.h2("Dividends & corporate actions")
        pdf.tiles(dividends)
    if about:
        pdf.h2("About the company")
        pdf.para(about[:1500] + ("…" if len(about) > 1500 else ""), 9)
    pdf.ln(2)
    pdf.set_font("DejaVu", "", 7.5)
    pdf.set_text_color(*MUTED)
    pdf.multi_cell(0, 4, "Prices: Yahoo Finance (adjusted for dividends and splits). Bank fundamentals: Bloomberg "
                         "Terminal. Figures are for education and research only and are not investment advice.")
    return bytes(pdf.output())


def watchlist_report(names: dict, close: pd.DataFrame, perf: pd.DataFrame, vol: pd.Series,
                     highlights: list[tuple[str, str]]) -> bytes:
    pdf = _PDF("Watchlist report")
    pdf.add_page()
    pdf.h1("Watchlist report", f"{len(names)} stocks · prices as of {close.index.max():%d %b %Y} · generated "
                               f"{datetime.now():%d %b %Y}")
    pdf.tiles(highlights, per_row=3)
    pdf.h2("Value of ₹100 invested a year ago")
    px = close[list(names)].ffill().dropna().tail(253)
    reb = px / px.iloc[0] * 100
    fig, ax = _axes((9, 3.8))
    for i, t in enumerate(names):
        ax.plot(reb.index, reb[t], linewidth=1.5, color=SERIES[i % len(SERIES)], label=names[t])
    ax.axhline(100, color="#9aa3ad", linestyle=":", linewidth=1)
    ax.legend(frameon=False, fontsize=7.5, ncol=4, loc="upper left")
    pdf.image_fig(fig, 70)
    pdf.h2("Returns by period")
    tab = perf.copy()
    tab["Volatility 1Y"] = vol
    tab.index = [names.get(t, t) for t in tab.index]
    tab.index.name = "Stock"
    pdf.table(tab, {c: "{:+.1f}%" for c in perf.columns} | {"Volatility 1Y": "{:.1f}%"})
    latest = pd.DataFrame({"Last price (₹)": close[list(names)].ffill().iloc[-1],
                           "Day change": close[list(names)].ffill().pct_change().iloc[-1] * 100})
    latest.index = [names[t] for t in latest.index]
    latest.index.name = "Stock"
    pdf.h2("Latest prices")
    pdf.table(latest, {"Last price (₹)": "₹{:,.2f}", "Day change": "{:+.2f}%"}, first_w=70)
    pdf.set_font("DejaVu", "", 7.5)
    pdf.set_text_color(*MUTED)
    pdf.multi_cell(0, 4, "Returns are price changes over each period (adjusted for dividends and splits). "
                         "Volatility is the annualised standard deviation of daily returns over the last year.")
    return bytes(pdf.output())
