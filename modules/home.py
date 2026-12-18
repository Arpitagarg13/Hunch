"""
Home / Market Overview — the first thing a user sees: live prices,
recent performance and a simple guide to the app.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from modules.common import (color, data_or_stop, download_csv, footer, name, PRIMARY, stocks, style)
from utils.config import APP_NAME, GROUP_MEMBERS

PERIODS = {"1 Month": 21, "3 Months": 63, "6 Months": 126, "1 Year": 252, "3 Years": 756, "5 Years": 1260}


def _ret(s: pd.Series, n: int):
    s = s.dropna()
    return s.iloc[-1] / s.iloc[-1 - n] - 1 if len(s) > n else np.nan


def render():
    names = " · ".join(nm for _, nm, _ in GROUP_MEMBERS)
    st.markdown(f"""
    <div style="text-align:center;padding:1.6rem 0 .6rem">
      <div style="display:inline-flex;align-items:center;gap:1rem">
        <svg width="78" height="78" viewBox="4 4 48 48" xmlns="http://www.w3.org/2000/svg" style="filter:drop-shadow(0 6px 14px rgba(0,0,0,.18))">
          <rect x="4" y="4" width="48" height="48" rx="12" fill="var(--ss-primary2)"/>
          <polyline points="13,40 23,30 31,35 43,18" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
          <polyline points="35,18 43,18 43,26" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <span style="font-family:Poppins,Inter,sans-serif;font-size:3.6rem;font-weight:800;line-height:1;color:var(--ss-primary);letter-spacing:-.02em">{APP_NAME}</span>
      </div>
      <div style="margin-top:1rem;font-size:1.02rem;font-weight:500;color:var(--ss-text);opacity:.85">{names}</div>
    </div>""", unsafe_allow_html=True)
    st.write("")

    close, volume = data_or_stop()
    S = stocks()

    # ---------- Today's prices ----------
    st.subheader("📈 Market snapshot")
    strip = {**S, "^NSEI": "Nifty 50", "^NSEBANK": "Nifty Bank"}
    items = [(t, n) for t, n in strip.items() if t in close and close[t].dropna().size > 1]
    for row in range(0, len(items), 5):
        cols = st.columns(5)
        for col, (t, n) in zip(cols, items[row:row + 5]):
            s = close[t].dropna()
            chg = s.iloc[-1] / s.iloc[-2] - 1
            col.metric(n, f"{'₹' if t in S else ''}{s.iloc[-1]:,.2f}", f"{chg:+.2%} today")
    st.caption(f"Prices as of the close on {close.index.max():%A, %d %B %Y}.")

    # ---------- Performance table ----------
    perf = pd.DataFrame({p: {t: _ret(close[t], n) * 100 for t in S} for p, n in PERIODS.items()})
    vol = pd.Series({t: close[t].pct_change().dropna().tail(252).std() * np.sqrt(252) * 100 for t in S})
    c1, c2, c3 = st.columns(3)
    best = perf["1 Year"].idxmax()
    worst = perf["1 Year"].idxmin()
    calm = vol.idxmin()
    c1.markdown(f"<div class='ss-card'><h4>🏆 Best performer (1 year)</h4><b>{name(best)}</b><br>"
                f"{perf.loc[best, '1 Year']:+.1f}%</div>", unsafe_allow_html=True)
    c2.markdown(f"<div class='ss-card'><h4>📉 Weakest performer (1 year)</h4><b>{name(worst)}</b><br>"
                f"{perf.loc[worst, '1 Year']:+.1f}%</div>", unsafe_allow_html=True)
    c3.markdown(f"<div class='ss-card'><h4>🛡️ Most stable (1-year volatility)</h4><b>{name(calm)}</b><br>"
                f"{vol[calm]:.1f}% a year</div>", unsafe_allow_html=True)
    st.write("")

    st.subheader("How have these stocks done?")
    period = st.radio("Show", list(PERIODS), index=3, horizontal=True, key="home_period")
    n = PERIODS[period]
    px = close[list(S)].dropna(how="all").ffill().iloc[-(n + 1):]
    rebased = px / px.bfill().iloc[0] * 100
    fig = go.Figure()
    for t in S:
        fig.add_trace(go.Scatter(x=rebased.index, y=rebased[t], name=name(t), mode="lines",
                                 line=dict(width=2.2, color=color(t)), hovertemplate="%{y:.1f}"))
    fig.add_hline(y=100, line=dict(color="#9aa3ad", dash="dot", width=1))
    fig.update_layout(title=f"Value of ₹100 invested {period.lower()} ago")
    st.plotly_chart(style(fig, 430, "₹"), width="stretch")

    show = perf.copy()
    show["Volatility, 1Y (%)"] = vol
    show.index = [name(t) for t in show.index]
    st.dataframe(show.style.format("{:+.1f}%", na_rep="–", subset=list(PERIODS))
                 .format("{:.1f}%", subset=["Volatility, 1Y (%)"])
                 .background_gradient(cmap="RdYlGn", subset=list(PERIODS), vmin=-40, vmax=40),
                 width="stretch")
    st.caption("Returns over each period (price change). Green = gained, red = lost.")
    download_csv(show, "market_snapshot_returns.csv")

    # ---------- Guide ----------
    st.subheader("🧭 How to use this app")
    g = st.columns(4)
    guide = [
        ("1 · Pick your stocks", "Use <b>Your stocks</b> in the sidebar. We start with four banks — add any NSE "
                                 "company or pick a ready-made basket.", None, None),
        ("2 · Learn about a company", "What it does, key numbers, price history, financial track record and the "
                                      "latest news.", "company", "Open Company Profile"),
        ("3 · Check risk & build a portfolio", "How risky each stock is and the best way to mix them.",
         "portfolio", "Open Portfolio Builder"),
        ("4 · See forecasts & advice", "Price and volatility forecasts, today's trading signals and our overall "
                                       "view.", "advice", "Open Investor Advice"),
    ]
    page_objs = st.session_state.get("_pages", {})
    for col, (h, t, target, label) in zip(g, guide):
        with col:
            st.markdown(f"<div class='ss-card' style='min-height:200px;margin-bottom:8px'><div style='font-family:Poppins,Inter,sans-serif;font-weight:600;"
                        f"font-size:1.05rem;color:{PRIMARY};margin-bottom:6px'>{h}</div>{t}</div>",
                        unsafe_allow_html=True)
            if target and target in page_objs:
                st.page_link(page_objs[target], label=label + " →")
            elif target is None:
                st.caption("👈 Open the sidebar (top-left arrow on mobile)")
    footer()
