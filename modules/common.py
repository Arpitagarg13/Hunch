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
                          SCHOOL, STOCK_UNIVERSE, WINDOWS)
from utils.data import load_data

# ============================================================
# ########## MAKE CHANGES HERE: COLOURS ##########
# ============================================================
PRIMARY = "#1F4E8C"          # deep blue (brand)
PRIMARY_LIGHT = "#2F6DB5"
BEIGE = "#FAF6EE"            # page background
CARD = "#FFFDF8"             # card background
TEXT = "#1D2733"
NEUTRAL = "#8a8a8a"
GOOD, BAD = "#008a17", "#ec4647"
# Validated categorical palette (8 slots, fixed order)
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
FONT = "Inter, 'Segoe UI', sans-serif"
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
    return stocks().get(ticker, STOCK_UNIVERSE.get(ticker, ticker))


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


def stock_picker():
    """Sidebar widget to choose which stocks the whole app analyses."""
    st.sidebar.markdown("#### 📌 Your stocks")
    if "stock_multiselect" not in st.session_state:
        st.session_state["stock_multiselect"] = list(DEFAULT_STOCKS)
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
    st.markdown(f"""
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@500;600;700&display=swap');
      .stApp {{ background-color: {BEIGE}; }}
      html, body, .stApp, [data-testid="stMarkdownContainer"], .stMarkdown, p, li, label {{ font-family: 'Inter', 'Segoe UI', sans-serif; }}
      h1, h2, h3, h4 {{ font-family: 'Poppins', 'Inter', sans-serif !important; }}
      [data-testid="stHeader"] {{ background: transparent; }}
      [data-testid="stToolbarActions"], [data-testid="stAppDeployButton"] {{ display: none; }}
      h1, h2, h3 {{ color: {PRIMARY}; letter-spacing: -0.01em; }}
      [data-testid="stSidebar"] {{ background: #F3ECDD; border-right: 1px solid #E6DCC7; }}
      [data-testid="stMetric"] {{ background: {CARD}; border: 1px solid #ECE3D0; border-radius: 12px;
                                  padding: 12px 14px; box-shadow: 0 1px 2px rgba(31,78,140,0.06); }}
      [data-testid="stMetricLabel"] p {{ font-weight: 600; color: #4a5563; }}
      [data-testid="stMetricValue"] {{ font-size: 1.45rem; font-weight: 650; }}
      [data-testid="stMetricValue"] > div {{ overflow: visible; text-overflow: clip; white-space: normal; }}
      [data-testid="stExpander"] {{ background: {CARD}; border-radius: 10px; }}
      .ss-card {{ background: {CARD}; border: 1px solid #ECE3D0; border-radius: 14px; padding: 18px 20px;
                  box-shadow: 0 1px 3px rgba(31,78,140,0.06); height: 100%; }}
      .ss-card h4 {{ margin: 0 0 6px 0; color: {PRIMARY}; font-size: 1.05rem; }}
      .ss-pill {{ display:inline-block; padding: 2px 10px; border-radius: 999px; font-size: 0.8rem;
                  background: #E3ECF8; color: {PRIMARY}; margin-right: 6px; }}
      .ss-hero {{ padding: 1.6rem 1.8rem; border-radius: 16px; color: white;
                  background: linear-gradient(120deg, #163A6B 0%, {PRIMARY_LIGHT} 100%); }}
      #MainMenu, footer {{ visibility: hidden; }}
      [data-testid="stHeaderActionElements"], .stMarkdown a.anchor-link, h1 a[href^="#"], h2 a[href^="#"],
      h3 a[href^="#"], h4 a[href^="#"] {{ display: none !important; }}
      [data-testid="stPageLink"] a {{ background: #E3ECF8; border-radius: 10px; padding: 6px 12px;
                                       font-weight: 600; }}
    </style>
    """, unsafe_allow_html=True)


def header(title: str, subtitle: str = ""):
    st.title(title)
    if subtitle:
        st.markdown(f"<div style='color:#4a5563;font-size:1.05rem;margin-top:-6px'>{subtitle}</div>",
                    unsafe_allow_html=True)
        st.write("")


def style(fig: go.Figure, height: int = 420, y_title: str | None = None, x_title: str | None = None):
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=50, b=10),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="top", y=-0.22 if x_title else -0.1, x=0),
        template="plotly_white", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=CARD,
        font=dict(family=FONT, color=TEXT), title_font=dict(color=PRIMARY, size=16),
    )
    fig.update_xaxes(showgrid=False, title=x_title)
    fig.update_yaxes(gridcolor="rgba(128,128,128,0.15)", title=y_title)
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
