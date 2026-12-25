"""
Investor Advice: combines the risk, portfolio and trading evidence into a
transparent 0–100 score per stock and a plain-language recommendation.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import t as _t

from modules.common import (learning_notice, explain, color, data_or_stop, download_csv, footer, header, name, rf_input,
                            show_technical, stocks, style, technical)
from utils.data import bank_prices, simple_returns, slice_window
from utils import algo_engine as ae
from utils import portfolio_engine as pe

# ============================================================
# ########## MAKE CHANGES HERE: SCORECARD WEIGHTS ##########
# ============================================================
WEIGHTS = {
    "Sharpe (5Y)": 0.25,
    "Sharpe (1Y, momentum)": 0.20,
    "Max drawdown (5Y)": 0.15,
    "Volatility (5Y)": 0.15,
    "Max-Sharpe portfolio weight": 0.15,
    "Algo edge over buy & hold (1Y)": 0.10,
}
HIGHER_IS_BETTER = {"Sharpe (5Y)": True, "Sharpe (1Y, momentum)": True, "Max drawdown (5Y)": True,
                    "Volatility (5Y)": False, "Max-Sharpe portfolio weight": True,
                    "Algo edge over buy & hold (1Y)": True}
# ============================================================
# ########## END CUSTOMIZATION ZONE ##########
# ============================================================


@st.cache_data(show_spinner="Scoring your stocks…")
def scorecard(close, volume, tickers, rf):
    px = bank_prices(close, list(tickers))
    r5 = simple_returns(slice_window(px, 5))
    r1 = simple_returns(slice_window(px, 1))
    m5 = pe.metrics_table(r5, rf)
    m1 = pe.metrics_table(r1, rf)
    w_sharpe = pe.max_sharpe(r5.mean().values, r5.cov().values, rf)
    edge = {}
    for t in tickers:
        vol = volume[t] if t in volume else None
        _, _, _, tab = ae.evaluate_all(slice_window(close[t].dropna(), 1), vol, rf)
        edge[t] = tab.drop("Buy & Hold (benchmark)")["Sharpe Ratio"].max() - tab.loc["Buy & Hold (benchmark)", "Sharpe Ratio"]
    raw = pd.DataFrame({
        "Sharpe (5Y)": m5["Sharpe Ratio"],
        "Sharpe (1Y, momentum)": m1["Sharpe Ratio"],
        "Max drawdown (5Y)": m5["Max Drawdown (%)"],
        "Volatility (5Y)": m5["Annualised Volatility (%)"],
        "Max-Sharpe portfolio weight": pd.Series(w_sharpe * 100, index=r5.columns),
        "Algo edge over buy & hold (1Y)": pd.Series(edge),
        "Return per year (5Y, %)": m5["Annualised Return (%)"],
    })
    n = len(raw)
    pct = pd.DataFrame({c: (raw[c].rank(ascending=HIGHER_IS_BETTER[c]) - 1) / max(n - 1, 1) for c in WEIGHTS})
    raw["Score (0–100)"] = sum(pct[c] * w for c, w in WEIGHTS.items()) * 100
    return raw.sort_values("Score (0–100)", ascending=False), dict(zip(r5.columns, w_sharpe))


def render():
    header("Learning Insights",
           "We combine everything the app has measured into one score per stock — and explain it in plain words.", page="advice")
    learning_notice()
    close, volume = data_or_stop()
    S = stocks()
    rf = rf_input("adv_rf")
    raw, w_sharpe = scorecard(close, volume, tuple(S), rf)
    n = len(raw)

    def stance(rank):
        if rank < max(1, round(n / 3)):
            return "🟢 Top third on this score"
        if rank >= n - max(1, round(n / 3)):
            return "🔴 Bottom third on this score"
        return "🟡 Middle third"

    # ---------- Score chart ----------
    st.subheader(_t("Overall score"))
    fig = go.Figure(go.Bar(x=raw["Score (0–100)"], y=[name(t) for t in raw.index], orientation="h",
                           marker_color=[color(t) for t in raw.index],
                           text=[f"{v:.0f}" for v in raw["Score (0–100)"]], textposition="outside"))
    fig.update_layout(title="Higher = better balance of return, risk and momentum", hovermode="closest",
                      yaxis=dict(autorange="reversed"))
    fig.update_xaxes(range=[0, 110])
    st.plotly_chart(style(fig, 80 + 55 * n, None, "Score (0–100)"), width="stretch")
    explain("advice_score")

    # ---------- Recommendation table ----------
    rec = pd.DataFrame({
        "Where it ranks": [stance(i) for i in range(n)],
        "Why": [f"5-yr return {raw.loc[t, 'Return per year (5Y, %)']:+.1f}%/yr, risk {raw.loc[t, 'Volatility (5Y)']:.0f}%, "
                f"worst fall {raw.loc[t, 'Max drawdown (5Y)']:.0f}%, 1-yr Sharpe {raw.loc[t, 'Sharpe (1Y, momentum)']:.2f}"
                for t in raw.index]}, index=[name(t) for t in raw.index])
    st.dataframe(rec, width="stretch")
    download_csv(raw, "investor_scorecard.csv")

    top, bottom = raw.index[0], raw.index[-1]
    mix = ", ".join(f"{name(t)} {w:.0%}" for t, w in w_sharpe.items() if w > 0.005)
    st.subheader(_t("How different investors might read this"))
    c1, c2 = st.columns(2)
    c1.markdown(f"""<div class='ss-card'><h4>Long-term investor</h4>
    On past risk-adjusted performance, <b>{name(top)}</b> scores highest and <b>{name(bottom)}</b> lowest.
    A common lesson is not to rely on one stock: the Portfolio Builder's <b>best risk-reward mix</b> of these
    stocks was {mix}. Risk &amp; Returns shows how closely they move together — stocks from one sector tend to
    fall together.</div>""", unsafe_allow_html=True)
    c2.markdown(f"""<div class='ss-card'><h4>Active trader</h4>
    The <b>Signal Lab</b> shows what each classic rule says today; rules that also passed the
    <b>out-of-sample test</b> deserve more trust. The ML Experiment shows that next-day direction is close to a
    coin toss, which is why traders keep positions small and use stop-losses. Rising predicted volatility on the
    <b>Forecasts</b> page is a common reason to trade smaller.</div>""", unsafe_allow_html=True)
    st.write("")
    st.markdown(f"""<div class='ss-card'><h4>Keep an eye on the macro picture</h4>
    The <b>Macro Impact</b> page shows how each stock reacts to the Nifty 50, the rupee, crude oil and the India VIX
    (fear index). A stock that moves more than 1% for each 1% market move is a high-beta stock: it swings more than
    the market in both directions.</div>""", unsafe_allow_html=True)

    if show_technical():
        with technical("How the score is calculated"):
            st.markdown(_t("Each measure is ranked across your stocks (best = 100, worst = 0) and combined with these weights:"))
            st.dataframe(pd.Series(WEIGHTS, name="Weight").to_frame().style.format("{:.0%}"), width="stretch")
            st.dataframe(raw.rename(index=name).style.format(precision=2), width="stretch")
    st.info(_t("Educational analysis based on historical data — not investment advice. Past performance does not "
            "guarantee future returns."))
    footer()
