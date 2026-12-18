"""
Home / Market Overview — the first thing a user sees: live prices,
recent performance and a simple guide to the app.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from modules.common import (PRIMARY, color, data_or_stop, download_csv, footer, name, stocks, style)
from utils.config import APP_NAME, APP_TAGLINE, GROUP_NAME, SCHOOL

PERIODS = {"1 Month": 21, "3 Months": 63, "6 Months": 126, "1 Year": 252, "3 Years": 756, "5 Years": 1260}


def _ret(s: pd.Series, n: int):
    s = s.dropna()
    return s.iloc[-1] / s.iloc[-1 - n] - 1 if len(s) > n else np.nan


def render():
    st.markdown(f"""
    <div class="ss-hero">
      <div style="font-size:.8rem;letter-spacing:.1em;opacity:.85">{GROUP_NAME.upper()} · {SCHOOL.upper()}</div>
      <div style="font-size:2.3rem;font-weight:700;margin:.15rem 0">{APP_NAME}</div>
      <div style="font-size:1.1rem;opacity:.95">{APP_TAGLINE}. Research companies, compare risk,
      build a portfolio and see what the data says, all in one place.</div>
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
        ("1 · Pick your stocks", "Use <b>Your stocks</b> in the sidebar. We start with four banks — add any NSE company."),
        ("2 · Learn about a company", "<b>Company Profile</b>: what it does, key numbers, price history and the latest news."),
        ("3 · Check risk & build a portfolio", "<b>Risk & Returns</b> and <b>Portfolio Builder</b> show how risky each stock is and the best mix."),
        ("4 · See forecasts & advice", "<b>Forecasts</b>, <b>Trading Signals</b> and <b>Investor Advice</b> turn the data into a view."),
    ]
    for col, (h, t) in zip(g, guide):
        col.markdown(f"<div class='ss-card'><h4>{h}</h4>{t}</div>", unsafe_allow_html=True)
    footer()
