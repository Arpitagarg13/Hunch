"""
Risk & Returns: how much each stock earned versus how much risk it carried —
return, volatility, Sharpe, worst fall, VaR, beta, rolling beta and correlation,
and what drives each stock's returns (CAPM and the Fama-French four-factor model).
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import t as _t

from modules.common import (explain, NEUTRAL, color, data_or_stop, download_csv, empty_state, fmt_table, footer, header,
                            line_chart, name, rf_input, show_technical, stocks, style, technical,
                            window_selector)
from utils.config import EVENTS, MARKET_INDEX
from utils.data import bank_prices, simple_returns, slice_window
from utils.portfolio_engine import metrics_table
from utils import factor_engine as fe
from utils.research_data import IIMA_CITATION, load_factors

# Saved results: the same inputs always give the same answer, so repeat visits and slider moves are instant.
_regress = st.cache_data(show_spinner=False, max_entries=64)(fe.regress)


def _risk_level(vol):
    return "🔴 High" if vol > 35 else ("🟠 Medium" if vol > 22 else "🟢 Low")


def render():
    header("Risk & Returns", "How much each stock has earned — and how bumpy the ride has been.", page="risk")
    close, volume = data_or_stop()
    S = stocks()

    c1, c2 = st.columns([3, 1])
    with c1:
        label, years = window_selector("ov_win")
    with c2:
        rf = rf_input("ov_rf")

    prices = slice_window(bank_prices(close, S), years)
    rets = simple_returns(prices)
    mkt = simple_returns(close[MARKET_INDEX].dropna()) if MARKET_INDEX in close else None
    m = metrics_table(rets, rf, mkt)

    # ---------- Friendly summary ----------
    st.subheader(_t("At a glance"))
    simple = pd.DataFrame({
        "Return per year": m["Annualised Return (%)"].map(lambda v: f"{v:+.1f}%"),
        "Risk level": m["Annualised Volatility (%)"].map(_risk_level),
        "Volatility": m["Annualised Volatility (%)"].map(lambda v: f"{v:.1f}%"),
        "Return per unit of risk (Sharpe)": m["Sharpe Ratio"].map(lambda v: f"{v:.2f}"),
        "Worst fall from a peak": m["Max Drawdown (%)"].map(lambda v: f"{v:.1f}%"),
        "Bad-day loss (1 in 20 days)": m["Daily VaR 95% (%)"].map(lambda v: f"{v:.1f}%"),
        "Moves vs market (beta)": m["Beta vs Nifty 50"].map(lambda v: f"{v:.2f}") if "Beta vs Nifty 50" in m else "–",
    })
    simple.index = [name(t) for t in simple.index]
    st.dataframe(simple, width="stretch")
    best = m["Sharpe Ratio"].idxmax()
    st.success(f"**Best return for the risk taken ({label.lower()}): {name(best)}** "
               f"(Sharpe {m.loc[best, 'Sharpe Ratio']:.2f}). Sharpe above 0.5 is good; below 0 means the stock "
               "did worse than a risk-free deposit.")
    download_csv(m, f"risk_return_{label.split()[0]}.csv")
    with st.expander(_t("What do these terms mean?"), icon=":material/help:"):
        st.markdown(
            _t("- **Volatility** – how much the price swings in a year. Higher = riskier.\n"
            "- **Sharpe ratio** – extra return earned for each unit of risk (above a safe deposit).\n"
            "- **Worst fall from a peak (max drawdown)** – the biggest loss an unlucky investor would have suffered.\n"
            "- **Bad-day loss (VaR 95%)** – on 1 day in 20 you could lose at least this much.\n"
            "- **Beta** – above 1 the stock moves more than the market; below 1 it moves less."))
    if show_technical():
        with technical():
            st.dataframe(fmt_table(m), width="stretch")

    # ---------- Growth chart ----------
    st.plotly_chart(line_chart(prices / prices.iloc[0] * 100,
                               f"Growth of ₹100 invested ({label.lower()})", "Value (₹)"), width="stretch")
    explain("risk_growth")

    # ---------- Risk vs return scatter ----------
    fig = go.Figure()
    for t in m.index:
        fig.add_trace(go.Scatter(x=[m.loc[t, "Annualised Volatility (%)"]], y=[m.loc[t, "Annualised Return (%)"]],
                                 mode="markers+text", text=[name(t)], textposition="top center", name=name(t),
                                 marker=dict(size=16, color=color(t), line=dict(color="white", width=2))))
    fig.update_layout(title="Risk vs return — top-left is best (more return, less risk)", hovermode="closest",
                      showlegend=False)
    st.plotly_chart(style(fig, 420, "Return per year (%)", "Volatility (%)"), width="stretch")
    explain("risk_scatter")

    # ---------- Rolling volatility ----------
    st.subheader(_t("How risky has each stock been over time?"))
    st.plotly_chart(line_chart(rets.rolling(30).std() * np.sqrt(252), "30-day volatility (annualised)",
                               "Volatility (%)", pct=True), width="stretch")
    explain("risk_rolling")

    # ---------- Rolling beta & correlation ----------
    st.subheader(_t("Do these stocks move with the market — and with each other?"))
    win = st.select_slider("Rolling window (trading days)", [30, 60, 90, 120], 60, key="ov_roll")
    rb1, rb2 = st.columns(2)
    if mkt is not None:
        joined = rets.join(mkt.rename("_mkt"), how="inner").dropna()
        mk = joined["_mkt"]
        betas = pd.DataFrame({t: joined[t].rolling(win).cov(mk) / mk.rolling(win).var() for t in rets})
        fig = line_chart(betas, f"Rolling {win}-day beta vs Nifty 50", "Beta")
        fig.add_hline(y=1, line=dict(color=NEUTRAL, dash="dash", width=1))
        rb1.plotly_chart(fig, width="stretch")
    pairs = [(a, b) for i, a in enumerate(rets.columns) for b in rets.columns[i + 1:]]
    avg_corr = sum(rets[a].rolling(win).corr(rets[b]) for a, b in pairs) / len(pairs)
    fig = go.Figure(go.Scatter(x=avg_corr.index, y=avg_corr, mode="lines", name="Average pairwise correlation",
                               line=dict(color="#6a4ce2", width=2), hovertemplate="%{y:.2f}"))
    for d, lab in EVENTS:
        if avg_corr.index.min() <= pd.Timestamp(d) <= avg_corr.index.max():
            fig.add_vline(x=pd.Timestamp(d), line=dict(color="rgba(128,128,128,0.4)", dash="dash"))
    fig.update_layout(title=f"Average {win}-day correlation between your stocks (dashed = major events)")
    rb2.plotly_chart(style(fig, 420, "Correlation"), width="stretch")
    explain("risk_rollcorr")
    st.caption(_t("Beta above 1 = the stock amplifies market moves. When correlation rises (often during shocks), "
               "owning several of these stocks protects you less, exactly when you need it most."))

    corr = rets.corr().rename(index=name, columns=name)
    fig = go.Figure(go.Heatmap(z=corr.values, x=corr.columns, y=corr.index, zmin=-1, zmax=1,
                               colorscale="RdBu_r", text=corr.round(2).values, texttemplate="%{text}"))
    fig.update_layout(title="How closely the stocks move together (1 = identical, 0 = unrelated)")
    st.plotly_chart(style(fig, 420), width="stretch")
    explain("risk_corr")
    _factor_section(rets)
    footer()


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def _factors():
    return load_factors()


def _factor_section(rets: pd.DataFrame):
    """What drives each stock's returns: market, size, value and momentum (Fama-French-Carhart, Indian data)."""
    st.subheader(_t("What drives each stock's returns?"))
    st.markdown(_t("Researchers explain a stock's returns with a few common forces: the **overall market**, "
                   "**company size**, **value vs growth** and **momentum** (recent winners keep winning). "
                   "This uses the Fama-French four-factor model with Indian data from IIM Ahmedabad."))
    F = _factors()
    if F.empty:
        empty_state("Factor data isn't available yet", "It is added by the daily data refresh.", "query_stats")
        return
    res = _regress(rets, F)
    if res.empty:
        empty_state("Not enough overlapping days", "The factor data ends on " + f"{F.index.max():%d %b %Y}. "
                    "Pick a longer time period above.", "event")
        return
    order = [t for t in rets.columns if t in res.index]
    res = res.loc[order]
    z = res[fe.FACTORS].astype(float)
    lim = max(1.2, float(np.nanmax(np.abs(z.values))))
    fig = go.Figure(go.Heatmap(
        z=z.values, x=[fe.LABELS[f] for f in fe.FACTORS], y=[name(t) for t in z.index], zmid=0, zmin=-lim, zmax=lim,
        colorscale="RdBu_r", text=z.round(2).values, texttemplate="%{text}", hovertemplate="%{y} · %{x}: %{z:.2f}<extra></extra>"))
    fig.update_layout(title="How strongly each stock is pulled by each force", yaxis=dict(autorange="reversed"))
    st.plotly_chart(style(fig, 110 + 46 * len(z), movable=False), width="stretch")
    explain("risk_factors")
    table = pd.DataFrame({
        "In plain words": [fe.plain_words(res.loc[t]) for t in res.index],
        "Extra return a year (alpha)": [f"{a:+.1%}" + ("" if abs(ta) > 2 else " (not reliable)")
                                        for a, ta in zip(res["alpha_year"], res["t_alpha"])],
        "Explained by these forces": [f"{r:.0%}" for r in res["r2"]],
    }, index=[name(t) for t in res.index])
    st.dataframe(table, width="stretch")
    if show_technical():
        with technical("Regression details (CAPM vs four-factor)"):
            st.markdown(_t("Daily excess returns (stock − risk-free) regressed on the factors, OLS with Newey-West "
                           "(5-lag) t-statistics. |t| > 2 ≈ statistically reliable at the 5% level."))
            det = res[fe.FACTORS + [f"t_{f}" for f in fe.FACTORS] + ["alpha_year", "t_alpha", "r2",
                      "capm_beta", "capm_alpha_year", "t_capm_alpha", "capm_r2", "days"]].astype(float)
            det = det.rename(index=name, columns={"MKT_RF": "β market", "SMB": "β size", "HML": "β value",
                                                  "WML": "β momentum", "t_MKT_RF": "t market", "t_SMB": "t size",
                                                  "t_HML": "t value", "t_WML": "t momentum", "alpha_year": "α / year",
                                                  "t_alpha": "t α", "r2": "R²", "capm_beta": "CAPM β",
                                                  "capm_alpha_year": "CAPM α / year", "t_capm_alpha": "t CAPM α",
                                                  "capm_r2": "CAPM R²", "days": "Days"})
            st.dataframe(det.style.format(precision=2).format({"α / year": "{:+.1%}", "CAPM α / year": "{:+.1%}",
                                                               "R²": "{:.0%}", "CAPM R²": "{:.0%}", "Days": "{:.0f}"}),
                         width="stretch")
            download_csv(det, "factor_regressions.csv")
    st.caption(f"Factors: {IIMA_CITATION}. Data from {res['start'].min():%d %b %Y} to {res['end'].max():%d %b %Y} "
               "(IIM Ahmedabad updates it three times a year).")
