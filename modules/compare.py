"""
Compare Two Stocks: a head-to-head between two watchlist stocks (or a stock and an index) —
growth, risk, whether the gap is real or just luck (paired t-test, Levene test), how each held up
when the market fell hard, and (for analysts) whether daily moves follow a normal bell curve.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from utils.i18n import t as _t

from modules.common import (color, data_or_stop, download_csv, empty_state, explain, footer, header, ink, name,
                            rf_input, show_technical, stocks, style, technical, window_selector)
from utils.data import slice_window

INDEXES = {"^NSEI": "Nifty 50", "^NSEBANK": "Nifty Bank"}


def _lab(t):
    return INDEXES.get(t, name(t))


def _col(t, S, fallback):
    return color(t) if t in S else fallback


def stress_periods(nifty: pd.Series, threshold: float = 0.08, limit: int = 5) -> list[tuple]:
    """Market falls of at least `threshold` from a peak: (peak date, trough date, fall), biggest first."""
    px = nifty.dropna()
    out, peak_d, peak_v, trough_d, trough_v = [], px.index[0], px.iloc[0], None, None
    for d, v in px.items():
        if v >= peak_v:                                   # new high: close any open episode
            if trough_d is not None and trough_v / peak_v - 1 <= -threshold:
                out.append((peak_d, trough_d, trough_v / peak_v - 1))
            peak_d, peak_v, trough_d, trough_v = d, v, None, None
        elif trough_v is None or v < trough_v:
            trough_d, trough_v = d, v
    if trough_d is not None and trough_v / peak_v - 1 <= -threshold:
        out.append((peak_d, trough_d, trough_v / peak_v - 1))
    return sorted(out, key=lambda e: e[2])[:limit]


def _metrics(r: pd.Series, px: pd.Series, rf: float) -> dict:
    yrs = max((px.index[-1] - px.index[0]).days / 365.25, 1e-9)
    ann = (px.iloc[-1] / px.iloc[0]) ** (1 / yrs) - 1
    vol = r.std() * np.sqrt(252)
    return {"Return per year": ann, "Risk (volatility)": vol, "Worst fall from a peak": (px / px.cummax() - 1).min(),
            "Return per unit of risk (Sharpe)": (ann - rf) / vol if vol > 0 else np.nan,
            "Best day": r.max(), "Worst day": r.min(), "Days up": (r > 0).mean()}


def render():
    header("Compare Two Stocks",
           "Put two stocks (or a stock and the Nifty) side by side — and check whether the difference is real "
           "or just luck.", page="compare")
    close, _ = data_or_stop()
    S = stocks()
    options = [t for t in list(S) + list(INDEXES) if t in close and close[t].dropna().size > 60]
    if len(options) < 2:
        empty_state("Add another stock", "You need at least two stocks with price history to compare.", "compare_arrows")
        footer()
        return
    c1, c2 = st.columns(2)
    a = c1.selectbox(_t("First stock"), options, index=0, format_func=_lab, key="cmp_a")
    b_opts = [o for o in options if o != a]
    b = c2.selectbox(_t("Second stock"), b_opts, index=0, format_func=_lab, key="cmp_b")
    c3, c4 = st.columns([3, 1])
    with c3:
        label, years = window_selector("cmp_win", "5 Years")
    with c4:
        rf = rf_input("cmp_rf")

    px = slice_window(close[[a, b]].dropna(), years)
    if len(px) < 60:
        empty_state("Not enough shared history", "Pick a longer time period or other stocks.", "event")
        footer()
        return
    r = px.pct_change().dropna()
    A, B = _lab(a), _lab(b)
    ca, cb = _col(a, S, "#257de0"), _col(b, S, "#E08A1E")
    if ca == cb:
        cb = "#E08A1E"

    # ---------- Headline + side-by-side numbers ----------
    grow = px.iloc[-1] / px.iloc[0] * 100
    lead, lag = (a, b) if grow[a] >= grow[b] else (b, a)
    corr = r[a].corr(r[b])
    together = "move closely together" if corr > 0.7 else ("often move together" if corr > 0.4 else
                                                            "move fairly independently")
    st.markdown(
        f"<div class='ss-card' style='margin:6px 0 14px'><h4>{_t('Head to head')}</h4><div class='ss-big' "
        f"style='font-size:1.35rem'>₹100 in {A} became <b>₹{grow[a]:,.0f}</b>; in {B}, <b>₹{grow[b]:,.0f}</b></div>"
        f"<div class='ss-muted' style='margin-top:4px'>{px.index[0]:%d %b %Y} to {px.index[-1]:%d %b %Y} · "
        f"{_lab(lead)} came out ahead · they {together} (correlation {corr:.2f}).</div></div>",
        unsafe_allow_html=True)
    ma, mb = _metrics(r[a], px[a], rf), _metrics(r[b], px[b], rf)
    higher_better = {"Return per year": True, "Risk (volatility)": False, "Worst fall from a peak": True,
                     "Return per unit of risk (Sharpe)": True, "Best day": True, "Worst day": True, "Days up": True}
    pct = {"Return per year", "Risk (volatility)", "Worst fall from a peak", "Best day", "Worst day", "Days up"}
    rows = []
    for k_ in ma:
        va, vb = ma[k_], mb[k_]
        edge = "–" if np.isclose(va, vb) else (A if (va > vb) == higher_better[k_] else B)
        f_ = (lambda v: f"{v:+.1%}" if k_ not in ("Risk (volatility)", "Days up") else f"{v:.1%}") if k_ in pct \
            else (lambda v: f"{v:.2f}")
        rows.append({"Measure": _t(k_), A: f_(va), B: f_(vb), "Better": edge})
    tab = pd.DataFrame(rows).set_index("Measure")
    st.dataframe(tab, width="stretch")

    # ---------- Growth chart ----------
    g = px / px.iloc[0] * 100
    fig = go.Figure()
    for t_, c_ in ((a, ca), (b, cb)):
        fig.add_trace(go.Scatter(x=g.index, y=g[t_], name=_lab(t_), mode="lines", line=dict(width=2.3, color=c_),
                                 hovertemplate="₹%{y:,.0f}"))
    fig.add_hline(y=100, line=dict(color=ink(), dash="dot", width=1))
    fig.update_layout(title=f"₹100 in each, {label.lower()}")
    st.plotly_chart(style(fig, 400, "₹"), width="stretch")
    explain("compare_growth")

    # ---------- Is the difference real? ----------
    st.subheader(_t("Is the difference real or just luck?"))
    d = r[a] - r[b]
    t_stat, p_mean = stats.ttest_1samp(d, 0.0)
    gap_year = (1 + r[a].mean()) ** 252 - (1 + r[b].mean()) ** 252
    better, worse = (A, B) if gap_year > 0 else (B, A)
    k1, k2 = st.columns(2)
    if p_mean < 0.05:
        verdict = (f"<b>Probably real.</b> {better} earned about {abs(gap_year):.0%} a year more than {worse} on average, "
                   f"and a gap this consistent would be unlikely by luck alone (p = {p_mean:.3f}).")
    else:
        need = (1.96 * d.std() / abs(d.mean())) ** 2 / 252 if d.mean() != 0 else np.inf
        need_txt = (f" Telling them apart reliably would take roughly {need:,.0f} years of data like this."
                    if np.isfinite(need) and need < 500 else "")
        verdict = (f"<b>Not proven.</b> {better} did better by about {abs(gap_year):.0%} a year, but daily moves are so "
                   f"noisy that a gap this size could easily be luck (p = {p_mean:.2f}).{need_txt}")
    k1.markdown(f"<div class='ss-card'><h4>{_t('Returns')}</h4>{verdict}</div>", unsafe_allow_html=True)
    lev_stat, p_var = stats.levene(r[a], r[b])
    bumpier, calmer = (A, B) if r[a].std() > r[b].std() else (B, A)
    risk_txt = (f"<b>Yes.</b> {bumpier} has been reliably bumpier than {calmer} (p = {p_var:.3f})." if p_var < 0.05 else
                f"<b>Not clearly.</b> {bumpier} looks a little bumpier, but the difference could be chance "
                f"(p = {p_var:.2f}).")
    k2.markdown(f"<div class='ss-card'><h4>{_t('Is one really riskier?')}</h4>{risk_txt}</div>",
                unsafe_allow_html=True)
    st.caption(_t("The p-value is the chance of seeing a gap this big if the two stocks were really the same. "
                  "Below 5% (0.05) we call the difference real. Returns: paired t-test on daily returns; "
                  "risk: Levene's test on daily returns."))

    # ---------- Tough times ----------
    if "^NSEI" in close:
        eps = stress_periods(close["^NSEI"][close.index >= px.index[0]])
        if eps:
            st.subheader(_t("How did they do when the market fell hard?"))
            labs, va, vb = [], [], []
            for p0, p1, fall in sorted(eps):
                seg = close[[a, b]].loc[p0:p1].dropna()
                if len(seg) < 2:
                    continue
                labs.append(f"{p0:%b %Y} → {p1:%b %Y}<br>Nifty {fall:.0%}")
                va.append(seg[a].iloc[-1] / seg[a].iloc[0] - 1)
                vb.append(seg[b].iloc[-1] / seg[b].iloc[0] - 1)
            if labs:
                fig = go.Figure()
                for nm, vals, c_ in ((A, va, ca), (B, vb, cb)):
                    fig.add_trace(go.Bar(x=labs, y=np.array(vals) * 100, name=nm, marker_color=c_,
                                         text=[f"{v:+.0%}" for v in vals], textposition="outside",
                                         hovertemplate="%{y:.1f}%<extra>" + nm + "</extra>"))
                fig.update_layout(title="Change during each market fall of 8% or more", barmode="group",
                                  hovermode="closest")
                st.plotly_chart(style(fig, 380, "%", movable=False), width="stretch")
                explain("compare_stress")
                held = sum(x > y for x, y in zip(va, vb))
                st.caption(f"{A} held up better in {held} of {len(labs)} falls; {B} in {len(labs) - held}.")

    # ---------- Analyst corner: distribution ----------
    if show_technical():
        with technical("Do daily moves follow a normal bell curve?"):
            fig = go.Figure()
            for t_, c_ in ((a, ca), (b, cb)):
                fig.add_trace(go.Histogram(x=r[t_] * 100, name=_lab(t_), opacity=0.55, marker_color=c_, nbinsx=80,
                                           histnorm="probability density"))
            fig.update_layout(barmode="overlay", title="How often each size of daily move happened", hovermode="closest")
            st.plotly_chart(style(fig, 340, "Density", "Daily move (%)", movable=False), width="stretch")
            explain("compare_hist")
            rows = {}
            for t_ in (a, b):
                jb = stats.jarque_bera(r[t_])
                rows[_lab(t_)] = {"Mean daily %": r[t_].mean() * 100, "Std daily %": r[t_].std() * 100,
                                  "Skewness": stats.skew(r[t_]), "Excess kurtosis": stats.kurtosis(r[t_]),
                                  "Jarque-Bera": jb.statistic, "JB p-value": jb.pvalue}
            st.dataframe(pd.DataFrame(rows).T.style.format(precision=3), width="stretch")
            st.caption(_t("Excess kurtosis above 0 = more extreme days than a bell curve predicts (fat tails). "
                          "JB p-value below 0.05 = daily moves are not normally distributed, as is usual for stocks.")
                       + f" Paired t = {t_stat:.2f}; Levene W = {lev_stat:.2f}.")
    download_csv(tab, f"compare_{A}_vs_{B}.csv".replace(" ", "_"))
    footer()
