"""
Shared UI helpers: stock picker, cached data loading, look & feel,
consistent Plotly styling, and the "technical details" switch that keeps
analyst-level output out of the way of everyday users.
"""
import re

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.config import (APP_NAME, DEFAULT_STOCKS, GROUP_MEMBERS, GROUP_NAME, MAX_STOCKS, PRESETS, RISK_FREE,
                          SCHOOL, STOCK_UNIVERSE, WINDOWS, INDEX_NAMES)
from utils.data import load_data

# ============================================================
# ########## MAKE CHANGES HERE: COLOURS ##########
# ============================================================
# Colour themes users can pick in the sidebar. Each has a light version; dark mode
# (from the device setting or the ⋮ menu) keeps the accent and switches to dark surfaces.
THEMES = {
    "Hunch Classic": dict(primary="#1F4E8C", primary2="#2F6DB5", primary_dark="#7FB2F0", hero1="#163A6B",
                          bg="#FAF6EE", card="#FFFDF8", side="#F3ECDD", border="#ECE3D0", chip="#E3ECF8"),
    "Clean White": dict(primary="#1F4E8C", primary2="#2F6DB5", primary_dark="#7FB2F0", hero1="#163A6B",
                        bg="#FFFFFF", card="#F7F9FC", side="#F1F4F9", border="#E3E8EF", chip="#E3ECF8"),
    "NMIMS Red": dict(primary="#A4161A", primary2="#D62828", primary_dark="#F28B82", hero1="#6B0F12",
                      bg="#FFFBF7", card="#FFFFFF", side="#F7ECE6", border="#EEDFD6", chip="#F8E1E1"),
    "Forest Green": dict(primary="#1E5631", primary2="#2E8B57", primary_dark="#7CCB98", hero1="#123B22",
                         bg="#F7FAF5", card="#FFFFFF", side="#EAF1E6", border="#DCE6D6", chip="#E1F0E4"),
}
DARK = dict(bg="#0E1621", card="#162130", side="#111B27", border="#26354A", text="#E6EAF0", muted="#A3AFBF",
            ink="#E6EAF0", grid="rgba(255,255,255,0.10)")
LIGHT = dict(text="#1D2733", muted="#4a5563", ink="#191919", grid="rgba(128,128,128,0.15)")

# CSS-variable names: HTML snippets use these so they follow the active theme
PRIMARY = "var(--ss-primary)"
NEUTRAL = "#8a8a8a"
GOOD, BAD = "#008a17", "#ec4647"
# Validated categorical palette (8 slots, fixed order)
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
FONT = "Inter, 'Segoe UI', sans-serif"


def is_dark() -> bool:
    try:
        return st.context.theme.type == "dark"
    except Exception:
        return False


def T() -> dict:
    """Resolved colours of the active theme (for Plotly and anything that can't use CSS variables)."""
    base = dict(THEMES.get(st.session_state.get("ui_theme", "Hunch Classic"), THEMES["Hunch Classic"]))
    if is_dark():
        base.update(DARK)
        base["primary"] = base["primary_dark"]
        base["chip"] = "#1F3550"
    else:
        base.update(LIGHT)
    return base


def _hue_shift(target_hex: str, base_hex: str = "#2F6DB5") -> float:
    """Degrees to rotate the built-in blue widget accent so it matches the theme colour."""
    import colorsys
    def hue(h):
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
        return colorsys.rgb_to_hls(r, g, b)[0] * 360
    d = hue(target_hex) - hue(base_hex)
    return (d + 180) % 360 - 180


def ink() -> str:
    """Colour for benchmark / reference lines (black in light mode, off-white in dark mode)."""
    return T()["ink"]
# ============================================================
# ########## END CUSTOMIZATION ZONE ##########
# ============================================================


# ----------------------------------------------------------------------------
# Stock selection (shared by every page through session state)
# ----------------------------------------------------------------------------
def _clean_ticker(t: str) -> str:
    t = t.strip().upper()
    if t and not re.search(r"[.^=]", t):
        t += ".NS"                       # plain NSE symbol -> Yahoo ticker
    return t


def stocks() -> dict:
    """Ordered {ticker: display name} of the stocks the user selected."""
    sel = st.session_state.get("selected_stocks") or list(DEFAULT_STOCKS)
    names = st.session_state.get("custom_names", {})
    return {t: STOCK_UNIVERSE.get(t, names.get(t, t.replace(".NS", "").replace(".BO", ""))) for t in sel}


def name(ticker: str) -> str:
    return stocks().get(ticker, STOCK_UNIVERSE.get(ticker, INDEX_NAMES.get(
        ticker, ticker.replace(".NS", "").replace(".BO", ""))))


def go_company(ticker: str):
    """Open Company Profile with this stock already selected."""
    st.session_state["goto_company"] = ticker
    pages = st.session_state.get("_pages", {})
    if "company" in pages:
        st.switch_page(pages["company"])


def go_index(index_ticker: str):
    """Open the Market Indices page on this index."""
    st.session_state["goto_index"] = index_ticker
    pages = st.session_state.get("_pages", {})
    if "indices" in pages:
        st.switch_page(pages["indices"])


def color(ticker: str) -> str:
    """Colour follows the stock's position in the user's list (max 8 stocks)."""
    keys = list(stocks())
    return SERIES[keys.index(ticker) % len(SERIES)] if ticker in keys else NEUTRAL


class _ColorMap(dict):
    def get(self, k, default=None):
        return color(k)

    def __getitem__(self, k):
        return color(k)


BANK_COLORS = _ColorMap()          # backwards-compatible name used across pages


def _add_stock_cb():
    t = _clean_ticker(st.session_state.get("custom_ticker", ""))
    cur = list(st.session_state.get("stock_multiselect", []))
    if not t:
        return
    if t in cur:
        st.session_state["_picker_msg"] = f"{t} is already selected."
    elif len(cur) >= MAX_STOCKS:
        st.session_state["_picker_msg"] = f"Maximum {MAX_STOCKS} stocks — remove one first."
    else:
        st.session_state.setdefault("custom_names", {})[t] = t.replace(".NS", "").replace(".BO", "")
        st.session_state["stock_multiselect"] = cur + [t]
        st.session_state["_picker_msg"] = f"Added {t}."
    st.session_state["custom_ticker"] = ""


def _reset_cb():
    st.session_state["stock_multiselect"] = list(DEFAULT_STOCKS)


def _preset_cb():
    choice = st.session_state.get("preset_pick")
    if choice in PRESETS:
        st.session_state["stock_multiselect"] = list(PRESETS[choice])


def _stocks_from_url() -> list:
    """Stocks saved in the page address (?stocks=DLF,LODHA,...), so a reload keeps the last pick."""
    raw = st.query_params.get("stocks", "")
    picks = []
    for sym in raw.split(","):
        t = _clean_ticker(sym)
        if t and t not in picks:
            picks.append(t)
    picks = picks[:MAX_STOCKS]
    for t in picks:
        if t not in STOCK_UNIVERSE:
            st.session_state.setdefault("custom_names", {})[t] = t.replace(".NS", "").replace(".BO", "")
    return picks if len(picks) >= 2 else []


def _stocks_to_url(chosen: list):
    """Keep the address bar in step with the current pick (plain address for the default banks)."""
    value = ",".join(t.replace(".NS", "") for t in chosen)
    if list(chosen) == list(DEFAULT_STOCKS):
        if "stocks" in st.query_params:
            del st.query_params["stocks"]
    elif st.query_params.get("stocks") != value:
        st.query_params["stocks"] = value


def stock_picker():
    """Sidebar widget to choose which stocks the whole app analyses."""
    st.sidebar.markdown("#### 📌 Your stocks")
    if "stock_multiselect" not in st.session_state:
        st.session_state["stock_multiselect"] = _stocks_from_url() or list(DEFAULT_STOCKS)
    st.sidebar.selectbox("Quick pick a basket", ["—"] + list(PRESETS), key="preset_pick", on_change=_preset_cb)
    current = st.session_state["stock_multiselect"]
    options = list(dict.fromkeys(list(STOCK_UNIVERSE) + current))
    names = st.session_state.get("custom_names", {})
    chosen = st.sidebar.multiselect(
        f"Choose 2–{MAX_STOCKS} stocks", options,
        format_func=lambda t: STOCK_UNIVERSE.get(t, names.get(t, t)),
        max_selections=MAX_STOCKS, key="stock_multiselect",
        help="Compare any NSE-listed companies. Start from a basket above or type to search.")
    with st.sidebar.expander("➕ Add any NSE stock"):
        st.text_input("NSE symbol (e.g. TATASTEEL, ZOMATO)", key="custom_ticker")
        st.button("Add stock", key="add_ticker", on_click=_add_stock_cb)
        if st.session_state.get("_picker_msg"):
            st.caption(st.session_state.pop("_picker_msg"))
    if len(chosen) < 2:
        st.sidebar.warning("Pick at least 2 stocks — showing the default banks for now.")
        chosen = list(DEFAULT_STOCKS)
    st.session_state["selected_stocks"] = list(chosen)
    _stocks_to_url(chosen)
    st.sidebar.button("↺ Reset to default", key="reset_stocks", on_click=_reset_cb)


def show_technical() -> bool:
    return bool(st.session_state.get("show_technical", False))


def technical(title: str = "🔬 Technical details (for analysts)"):
    """Expander for analyst-level output. Pages only draw it when show_technical() is True."""
    return st.expander(title, expanded=False)


# ----------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------
@st.cache_data(ttl=3600, show_spinner="Fetching the latest market data…")
def get_data(tickers: tuple, prefer_live: bool = True):
    return load_data(list(tickers), prefer_live)


def data_or_stop():
    """Load prices for the selected stocks; stop the page cleanly on failure."""
    offline = st.session_state.get("offline_mode", False)
    sel = tuple(stocks())
    try:
        close, volume, source, missing = get_data(sel, prefer_live=not offline)
    except Exception as exc:
        st.error(f"Market data could not be loaded right now: {exc}")
        st.stop()
    if missing:
        st.warning("No price data found for: " + ", ".join(name(t) for t in missing)
                   + ". Check the symbol, or switch off Offline mode to fetch it live.")
        keep = [t for t in sel if t not in missing]
        if len(keep) < 2:
            st.error("At least two stocks with price data are needed. Add another stock or reset to the 4 banks.")
            st.stop()
        st.session_state["selected_stocks"] = keep      # analyse only stocks that have data
    st.caption(f"📡 {source}")
    return close, volume


# ----------------------------------------------------------------------------
# Inputs
# ----------------------------------------------------------------------------
def window_selector(key: str, default: str = "5 Years"):
    labels = list(WINDOWS)
    label = st.radio("Time period", labels, index=labels.index(default), horizontal=True, key=key)
    return label, WINDOWS[label]


def rf_input(key: str):
    return st.number_input("Risk-free rate (annual, %)", 0.0, 15.0, RISK_FREE * 100, 0.25,
                           key=key, help="Return on a safe investment such as a 91-day T-bill") / 100


# ----------------------------------------------------------------------------
# Look & feel
# ----------------------------------------------------------------------------
def inject_css():
    t = T()
    st.markdown(f"""
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@500;600;700&display=swap');
      :root {{ --ss-primary: {t['primary']}; --ss-primary2: {t['primary2']}; --ss-bg: {t['bg']}; --ss-card: {t['card']};
               --ss-side: {t['side']}; --ss-border: {t['border']}; --ss-text: {t['text']}; --ss-muted: {t['muted']};
               --ss-chip: {t['chip']}; --ss-hero1: {t['hero1']}; }}
      .stApp {{ background-color: var(--ss-bg); }}
      html, body, .stApp, [data-testid="stMarkdownContainer"], .stMarkdown, p, li, label {{ font-family: 'Inter', 'Segoe UI', sans-serif; }}
      h1, h2, h3, h4 {{ font-family: 'Poppins', 'Inter', sans-serif !important; }}
      [data-testid="stHeader"] {{ background: transparent; }}
      [data-testid="stToolbarActions"], [data-testid="stAppDeployButton"] {{ display: none; }}
      h1, h2, h3 {{ color: var(--ss-primary) !important; letter-spacing: -0.01em; }}
      [data-testid="stSidebar"] {{ background: var(--ss-side); border-right: 1px solid var(--ss-border); }}
      [data-testid="stMetric"] {{ background: var(--ss-card); border: 1px solid var(--ss-border); border-radius: 12px;
                                  padding: 12px 14px; box-shadow: 0 1px 2px rgba(0,0,0,0.06); }}
      [data-testid="stMetricLabel"] p {{ font-weight: 600; color: var(--ss-muted); }}
      [data-testid="stMetricValue"] {{ font-size: 1.45rem; font-weight: 650; }}
      [data-testid="stMetricValue"] > div {{ overflow: visible; text-overflow: clip; white-space: normal; }}
      [data-testid="stExpander"] {{ background: var(--ss-card); border-radius: 10px; }}
      .ss-card {{ background: var(--ss-card); border: 1px solid var(--ss-border); border-radius: 14px; padding: 18px 20px;
                  box-shadow: 0 1px 3px rgba(0,0,0,0.06); height: 100%; color: var(--ss-text); }}
      .ss-card h4 {{ margin: 0 0 6px 0; color: var(--ss-primary); font-size: 1.05rem; }}
      .ss-muted {{ color: var(--ss-muted); }}
      .ss-pill {{ display:inline-block; padding: 2px 10px; border-radius: 999px; font-size: 0.8rem;
                  background: var(--ss-chip); color: var(--ss-primary); margin-right: 6px; }}
      .ss-hero {{ padding: 1.6rem 1.8rem; border-radius: 16px; color: white;
                  background: linear-gradient(120deg, var(--ss-hero1) 0%, var(--ss-primary2) 100%); }}
      [data-testid="stHeaderActionElements"], .stMarkdown a.anchor-link, h1 a[href^="#"], h2 a[href^="#"],
      h3 a[href^="#"], h4 a[href^="#"] {{ display: none !important; }}
      [data-testid="stPageLink"] a {{ background: var(--ss-chip); border-radius: 10px; padding: 6px 12px; font-weight: 600; }}
      footer {{ visibility: hidden; }}
      /* recolour Streamlit's built-in blue widget accents to the theme colour (greys and text unaffected) */
      [data-testid="stMultiSelectTagsContainer"] span[role="group"] > span {{ background-color: #2F6DB5 !important; color: #fff !important; }}
      [data-testid="stSlider"], [data-testid="stRadio"], [data-testid="stCheckbox"], [data-testid="stToggle"],
      [data-testid="stMultiSelectTagsContainer"] {{ filter: hue-rotate({_hue_shift(THEMES.get(st.session_state.get("ui_theme", "Hunch Classic"), THEMES["Hunch Classic"])["primary2"]):.0f}deg); }}
      /* clickable stock cards (Market snapshot, index lists) */
      div[class*="st-key-snap_"] {{ background: var(--ss-card); border: 1px solid var(--ss-border); border-radius: 12px;
                                    padding: 10px 14px 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); gap: 0 !important; }}
      div[class*="st-key-snap_"] [data-testid="stMetric"] {{ background: transparent; border: none; box-shadow: none; padding: 0; }}
      div[class*="st-key-snap_"] button {{ padding: 0 !important; min-height: 0 !important; justify-content: flex-start; }}
      div[class*="st-key-snap_"] button p, div[class*="st-key-lnk_"] button p {{ font-weight: 600; color: var(--ss-primary2); text-align: left; }}
      div[class*="st-key-snap_"] button:hover p, div[class*="st-key-lnk_"] button:hover p {{ text-decoration: underline; }}
      div[class*="st-key-lnk_"] button {{ padding: 0 !important; min-height: 0 !important; }}
      a {{ color: var(--ss-primary2); }}
    </style>
    """, unsafe_allow_html=True)


def header(title: str, subtitle: str = ""):
    st.title(title)
    if subtitle:
        st.markdown(f"<div class='ss-muted' style='font-size:1.05rem;margin-top:-6px'>{subtitle}</div>",
                    unsafe_allow_html=True)
        st.write("")


def _is_time_axis(fig: go.Figure) -> bool:
    for tr in fig.data:
        x = getattr(tr, "x", None)
        if x is not None and len(x) > 1:
            try:
                return pd.api.types.is_datetime64_any_dtype(pd.Series(x[:5])) or isinstance(x[0], pd.Timestamp)
            except Exception:
                return False
    return False


def _span_days(fig: go.Figure) -> float:
    lo, hi = None, None
    for tr in fig.data:
        x = getattr(tr, "x", None)
        if x is None or len(x) < 2:
            continue
        xs = pd.to_datetime(pd.Series(x), errors="coerce").dropna()
        if xs.empty:
            continue
        lo = xs.min() if lo is None else min(lo, xs.min())
        hi = xs.max() if hi is None else max(hi, xs.max())
    return (hi - lo).days if lo is not None else 0


def style(fig: go.Figure, height: int = 420, y_title: str | None = None, x_title: str | None = None,
          movable: bool = True):
    """House style for every chart. Time charts become movable: drag to pan, range buttons, a slider."""
    t = T()
    timey = movable and _is_time_axis(fig)
    single = not getattr(fig, "_grid_ref", None) or len(fig._grid_ref) == 1
    fig.update_layout(
        height=height + (60 if timey and single else 0), margin=dict(l=10, r=10, t=50, b=10),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="top", y=-0.22 if x_title else -0.1, x=0),
        template="plotly_dark" if is_dark() else "plotly_white", paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=t["card"], font=dict(family=FONT, color=t["text"]),
        title_font=dict(color=t["primary"], size=16),
        hoverlabel=dict(bgcolor=t["card"], font_color=t["text"]),
    )
    fig.update_xaxes(showgrid=False, title=x_title, linecolor=t["border"])
    fig.update_yaxes(gridcolor=t["grid"], title=y_title, zerolinecolor=t["grid"])
    if timey:
        fig.update_layout(dragmode="pan")
        fig.update_xaxes(showspikes=True, spikemode="across", spikethickness=1, spikedash="dot",
                         spikecolor=t["muted"], spikesnap="cursor")
        if single:
            span = _span_days(fig)
            opts = [("1M", 1, "month", 45), ("6M", 6, "month", 200), ("1Y", 1, "year", 400),
                    ("3Y", 3, "year", 1150)]
            buttons = [dict(count=c, label=l, step=st_, stepmode="backward") for l, c, st_, need in opts if span > need]
            fig.update_layout(
                margin=dict(l=10, r=10, t=80, b=10),
                xaxis=dict(
                    rangeslider=dict(visible=True, thickness=0.07, bgcolor=t["chip"], bordercolor=t["border"]),
                    rangeselector=dict(buttons=buttons + [dict(step="all", label="All")] if buttons else [],
                                       x=1, xanchor="right", y=1.02, yanchor="bottom",
                                       bgcolor=t["chip"], activecolor=t["primary2"],
                                       font=dict(color=t["text"], size=11)),
                ),
                legend=dict(orientation="h", yanchor="top", y=-0.32 if x_title else -0.25, x=0),
            )
    return fig


def line_chart(df: pd.DataFrame, title: str, y_title: str, pct: bool = False):
    fig = go.Figure()
    for col in df:
        fig.add_trace(go.Scatter(
            x=df.index, y=df[col] * (100 if pct else 1), name=name(col), mode="lines",
            line=dict(width=2, color=color(col)),
            hovertemplate="%{y:.2f}" + ("%" if pct else "")))
    fig.update_layout(title=title)
    return style(fig, y_title=y_title)


def download_csv(df: pd.DataFrame, filename: str, label: str = "⬇️ Download as CSV"):
    """Download button for any results table (tickers replaced by names)."""
    out = df.rename(index=lambda t: name(t) if isinstance(t, str) else t)
    st.download_button(label, out.to_csv().encode("utf-8"), file_name=filename,
                       mime="text/csv", key=f"dl_{filename}")


def fmt_table(df: pd.DataFrame, digits: int = 2):
    return df.rename(index=lambda t: name(t)).style.format(precision=digits, na_rep="–")


def footer():
    st.divider()
    team = ", ".join(nm for _, nm, _ in GROUP_MEMBERS)
    st.caption(f"{APP_NAME} — built by {team} ({GROUP_NAME}, {SCHOOL}). "
               "For educational purposes only — not investment advice.")
