"""
Portfolio Builder: recommended mixes of the selected stocks (shown as pie charts),
a build-your-own portfolio, the efficient frontier, risk contribution and how each
portfolio coped with major economic events.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import t as _t

from modules.common import (explain, BANK_COLORS, data_or_stop, download_csv, footer, header, ink, line_chart, name,
                            NEUTRAL, rf_input, show_technical, stocks, style, technical, window_selector)
from utils.config import EVENTS, MARKET_INDEX
from utils.data import bank_prices, simple_returns, slice_window
from utils import portfolio_engine as pe

# Saved results: the same inputs always give the same answer, so repeat visits and slider moves are instant.
_min_variance = st.cache_data(show_spinner=False, max_entries=64)(pe.min_variance)
_max_sharpe = st.cache_data(show_spinner=False, max_entries=64)(pe.max_sharpe)
_max_return_for_risk = st.cache_data(show_spinner=False, max_entries=64)(pe.max_return_for_risk)
_efficient_frontier = st.cache_data(show_spinner=False, max_entries=64)(pe.efficient_frontier)
_random_portfolios = st.cache_data(show_spinner=False, max_entries=64)(pe.random_portfolios)


def pie(w, tickers, title, height=300):
    keep = [(t, x) for t, x in zip(tickers, w) if x > 0.005]
    fig = go.Figure(go.Pie(labels=[name(t) for t, _ in keep], values=[x * 100 for _, x in keep],
                           marker=dict(colors=[BANK_COLORS[t] for t, _ in keep], line=dict(color="white", width=2)),
                           textinfo="percent", sort=False, hovertemplate="%{label}: %{value:.1f}%<extra></extra>"))
    fig.update_layout(title=dict(text=title, x=0.5, xanchor="center"))
    fig = style(fig, height)
    fig.update_layout(legend=dict(orientation="h", y=-0.05, x=0.5, xanchor="center"), margin=dict(t=50, b=10))
    return fig


def render():
    header("Portfolio Builder",
           "How should you split your money across your chosen stocks? Compare the safest mix, the best "
           "risk-reward mix and your own.", page="portfolio")
    close, _ = data_or_stop()
    S = stocks()

    # ============================================================
    # ########## MAKE CHANGES HERE: PORTFOLIO SETTINGS ##########
    # ============================================================
    c1, c2, c3 = st.columns([3, 1, 1])
    with c1:
        label, years = window_selector("pf_win")
    with c2:
        rf = rf_input("pf_rf")
    with c3:
        max_w = st.slider(_t("Max share in one stock"), 0.25, 1.0, 1.0, 0.05, key="pf_maxw",
                          help="Lower this to force a more diversified portfolio")
    n_random = 5000
    # ============================================================
    # ########## END CUSTOMIZATION ZONE ##########
    # ============================================================

    prices = slice_window(bank_prices(close, S), years)
    rets = simple_returns(prices)
    tickers = list(rets.columns)
    if max_w * len(tickers) < 1:
        max_w = 1 / len(tickers)
    mu, cov = rets.mean().values, rets.cov().values

    w_min = _min_variance(mu, cov, max_w)
    w_sharpe = _max_sharpe(mu, cov, rf, max_w)
    v_floor = float(np.ceil(pe.port_stats(w_min, mu, cov, rf)[1] * 100))
    with st.expander(_t("Advanced: target risk for the 'Highest return' portfolio"), icon=":material/tune:"):
        target_vol = st.slider(_t("Maximum yearly volatility (%)"), v_floor, max(80.0, v_floor + 5),
                               v_floor + 5, 0.5, key="pf_tvol") / 100
    w_maxret = _max_return_for_risk(mu, cov, target_vol, max_w)
    w_eq = np.full(len(tickers), 1 / len(tickers))

    ports = {"Minimum Risk": w_min, "Maximum Sharpe": w_sharpe,
             f"Max Return (σ ≤ {target_vol:.0%})": w_maxret, "Equal Weight": w_eq}
    friendly = {"Minimum Risk": "Safest mix", "Maximum Sharpe": "Best risk-reward",
                f"Max Return (σ ≤ {target_vol:.0%})": f"Highest return (risk ≤ {target_vol:.0%})",
                "Equal Weight": "Equal split"}

    # --- Recommended mixes as pies ---
    st.subheader(_t("Recommended portfolios"))
    cols = st.columns(4)
    for col, (k, w) in zip(cols, ports.items()):
        r_, v_, s_ = pe.port_stats(w, mu, cov, rf)
        col.plotly_chart(pie(w, tickers, friendly[k]), width="stretch", key=f"pie_{k}")
        col.markdown(f"<div style='text-align:center'>Return <b>{r_:.1%}</b> · Risk <b>{v_:.1%}</b><br>"
                     f"Sharpe <b>{s_:.2f}</b></div>", unsafe_allow_html=True)
    st.caption(f"Based on {label.lower()} of daily prices. Return and risk are per year; Sharpe = return per unit of risk.")
    explain("portfolio_pies")

    weights = pd.DataFrame(ports, index=[name(t) for t in tickers]).T * 100
    stats = pd.DataFrame({k: dict(zip(["Annual Return (%)", "Annual Volatility (%)", "Sharpe"],
                                      [x * (100 if i < 2 else 1) for i, x in enumerate(pe.port_stats(w, mu, cov, rf))]))
                          for k, w in ports.items()}).T
    opt_table = pd.concat([weights.add_suffix(" weight (%)"), stats], axis=1)
    if show_technical():
        with technical("Exact weights and statistics"):
            st.dataframe(opt_table.style.format(precision=2), width="stretch")
    download_csv(opt_table, f"optimal_portfolios_{label.split()[0]}.csv")

    # --- Build your own portfolio ---
    st.subheader(_t("Build your own portfolio"))
    st.caption(_t("Move the sliders to set how much of your money goes into each stock (rescaled to 100%)."))
    sc = st.columns(len(tickers))
    default = int(round(100 / len(tickers)))
    raw_w = np.array([sc[i].slider(name(t), 0, 100, default, 1, key=f"pf_user_{t}") for i, t in enumerate(tickers)],
                     dtype=float)
    if raw_w.sum() == 0:
        st.warning(_t("All weights are zero — set at least one stock above 0%."))
        w_user = w_eq
    else:
        w_user = raw_w / raw_w.sum()
    compare = {"Your portfolio": w_user, "Minimum Risk": w_min, "Maximum Sharpe": w_sharpe}
    user_rets = pd.DataFrame({k: rets.values @ w for k, w in compare.items()}, index=rets.index)
    user_tab = pe.metrics_table(user_rets, rf)[["Annualised Return (%)", "Annualised Volatility (%)", "Sharpe Ratio",
                                                "Sortino Ratio", "Max Drawdown (%)", "Daily VaR 95% (%)",
                                                "Daily CVaR/ES 95% (%)"]]
    b0, b1, b2 = st.columns([1, 1.2, 1.6])
    with b0:
        st.plotly_chart(pie(w_user, tickers, "Your mix", 320), width="stretch", key="pie_user")
    with b1:
        r_u, v_u, s_u = pe.port_stats(w_user, mu, cov, rf)
        st.metric(_t("Expected return / year"), f"{r_u:.1%}",
                  f"{r_u - pe.port_stats(w_sharpe, mu, cov, rf)[0]:+.1%} vs best risk-reward")
        st.metric(_t("Risk (volatility)"), f"{v_u:.1%}", f"{v_u - pe.port_stats(w_min, mu, cov, rf)[1]:+.1%} vs safest mix",
                  delta_color="inverse")
        st.metric(_t("Sharpe ratio"), f"{s_u:.2f}", f"{s_u - pe.port_stats(w_sharpe, mu, cov, rf)[2]:+.2f} vs best risk-reward")
    with b2:
        uw = (1 + user_rets).cumprod()
        fig = go.Figure()
        for col_, colr in zip(uw.columns, ["#6a4ce2", NEUTRAL, ink()]):
            fig.add_trace(go.Scatter(x=uw.index, y=uw[col_], name=col_, mode="lines",
                                     line=dict(color=colr, width=2.5 if col_ == "Your portfolio" else 1.5,
                                               dash=None if col_ == "Your portfolio" else "dot")))
        fig.update_layout(title="Growth of ₹1 — your mix vs recommended")
        st.plotly_chart(style(fig, 340, "Value of ₹1"), width="stretch")
    if show_technical():
        with technical("Your portfolio — full risk statistics"):
            st.dataframe(user_tab.style.format(precision=2), width="stretch")
    download_csv(user_tab, "your_portfolio_comparison.csv")

    st.subheader(_t("The efficient frontier — the best possible risk–return trade-offs"))
    rand, _ = _random_portfolios(mu, cov, rf, n_random)
    ef = _efficient_frontier(mu, cov, 40, max_w)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=rand["Volatility"] * 100, y=rand["Return"] * 100, mode="markers",
                             marker=dict(size=4, color=rand["Sharpe"], colorscale="Blues", showscale=True,
                                         colorbar=dict(title="Sharpe")),
                             name="Random portfolios", hovertemplate="σ %{x:.1f}% · r %{y:.1f}%"))
    fig.add_trace(go.Scatter(x=ef["Volatility"] * 100, y=ef["Return"] * 100, mode="lines",
                             line=dict(color=ink(), width=2), name="Efficient frontier"))
    for t in tickers:
        i = tickers.index(t)
        fig.add_trace(go.Scatter(x=[np.sqrt(cov[i, i] * 252) * 100], y=[mu[i] * 252 * 100], mode="markers+text",
                                 text=[name(t)], textposition="top center",
                                 marker=dict(size=11, color=BANK_COLORS[t], line=dict(color="white", width=2)),
                                 name=name(t)))
    for k, sym in zip(["Minimum Risk", "Maximum Sharpe"], ["diamond", "star"]):
        r_, v_, _ = pe.port_stats(ports[k], mu, cov, rf)
        fig.add_trace(go.Scatter(x=[v_ * 100], y=[r_ * 100], mode="markers", name=k,
                                 marker=dict(symbol=sym, size=16, color=ink(), line=dict(color="white", width=2))))
    fig.update_layout(title="Risk–return space and efficient frontier", hovermode="closest")
    st.plotly_chart(style(fig, 520, "Annual return (%)", "Annual volatility (%)"), width="stretch")
    explain("portfolio_frontier")

    # --- Weights & risk contribution ---
    st.subheader(_t("Where does the risk come from?"))
    sel = st.selectbox(_t("Portfolio"), list(ports), index=1, key="pf_sel", format_func=lambda k: friendly[k])
    w = ports[sel]
    rc = pe.risk_contribution(w, cov)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=[name(t) for t in tickers], y=w * 100, name="Share of money",
                         marker_color=[BANK_COLORS[t] for t in tickers]))
    fig.add_trace(go.Bar(x=[name(t) for t in tickers], y=rc * 100, name="Share of risk", marker_color=NEUTRAL))
    fig.update_layout(title=f"{friendly[sel]}: share of money vs share of risk", barmode="group", bargap=0.3)
    st.plotly_chart(style(fig, 380, "%"), width="stretch")
    explain("portfolio_risk")
    st.caption(_t("A stock whose grey bar is taller than its coloured bar adds more risk than its share of money."))

    # --- Backtest of the portfolios ---
    st.subheader(_t("How would these portfolios have done?"))
    port_rets = pd.DataFrame({k: rets.values @ w for k, w in ports.items()}, index=rets.index)
    if MARKET_INDEX in close:
        port_rets["Nifty 50"] = simple_returns(close[MARKET_INDEX].dropna()).reindex(rets.index)
    wealth = (1 + port_rets.fillna(0)).cumprod()
    fig = go.Figure()
    for i, col in enumerate(wealth):
        fig.add_trace(go.Scatter(x=wealth.index, y=wealth[col], name=friendly.get(col, col), mode="lines",
                                 line=dict(width=2, dash="dot" if col == "Nifty 50" else None,
                                           color=[ink(), "#6a4ce2", "#ee7fac", NEUTRAL, "#008a17"][i % 5])))
    for d, lab in EVENTS:
        if wealth.index.min() <= pd.Timestamp(d) <= wealth.index.max():
            fig.add_vline(x=pd.Timestamp(d), line=dict(color="rgba(128,128,128,0.4)", dash="dash"))
    fig.update_layout(title="Growth of ₹1 (dashed lines = economic events)")
    st.plotly_chart(style(fig, 420, "Value of ₹1"), width="stretch")
    explain("portfolio_history")
    hist_tab = pe.metrics_table(port_rets.dropna(), rf)
    hist_tab.index = [friendly.get(i, i) for i in hist_tab.index]
    st.dataframe(hist_tab[["Annualised Return (%)", "Annualised Volatility (%)", "Sharpe Ratio",
                           "Max Drawdown (%)"]].style.format(precision=2), width="stretch")
    download_csv(hist_tab, f"portfolio_performance_{label.split()[0]}.csv")

    if show_technical():
        with technical("Drawdowns of each stock"):
            st.plotly_chart(line_chart(pe.drawdown_series(rets), "", "Drawdown (%)", pct=True), width="stretch")

    # --- Event analysis ---
    st.subheader(_t("How did big news events hit these stocks? (return over ±5 trading days)"))
    ev = pe.event_returns(pd.concat([rets, port_rets[["Maximum Sharpe", "Equal Weight"]]], axis=1), EVENTS, 5)
    if ev.empty:
        st.info(_t("No events fall inside this window — choose 5 Years or Full sample."))
    else:
        ev = ev.rename(columns=lambda c: friendly.get(c, name(c)))
        st.dataframe(ev.style.format("{:+.2f}%").background_gradient(cmap="RdBu", vmin=-10, vmax=10),
                     width="stretch")
        download_csv(ev, "event_impact.csv")
    footer()
