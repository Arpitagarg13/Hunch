"""
What if I had invested? — lump sum or monthly SIP in any watchlist stock (or the Nifty),
what it would be worth today, and how it compares with the index and your other stocks.
"""
from datetime import date

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import t as _t
from scipy.optimize import brentq

from modules.common import (color, data_or_stop, download_csv, empty_state, explain, footer, header, ink, name,
                            stocks, style)

INDEXES = {"^NSEI": "Nifty 50", "^NSEBANK": "Nifty Bank"}


def _xirr(flows: list[tuple[pd.Timestamp, float]]) -> float:
    """Yearly return for cash flows on different dates (investments negative, final value positive)."""
    t0 = flows[0][0]
    yrs = np.array([(d - t0).days / 365.25 for d, _ in flows])
    amt = np.array([a for _, a in flows])

    def npv(r):
        return (amt / (1 + r) ** yrs).sum()
    try:
        return brentq(npv, -0.99, 10)
    except ValueError:
        return np.nan


def simulate(px: pd.Series, start, amount: float, mode: str) -> pd.DataFrame:
    """Daily invested amount and market value for a lump sum or a monthly SIP from `start`."""
    px = px.dropna()
    px = px[px.index >= pd.Timestamp(start)]
    if px.empty:
        return pd.DataFrame()
    if mode == "Lump sum":
        buys = px.iloc[[0]]
    else:   # SIP: first trading day of every month
        buys = px.groupby([px.index.year, px.index.month]).head(1)
    units = (amount / buys).reindex(px.index).fillna(0).cumsum()
    invested = pd.Series(amount, index=buys.index).reindex(px.index).fillna(0).cumsum()
    out = pd.DataFrame({"Invested": invested, "Value": units * px, "Price": px})
    out.attrs["buys"] = buys
    return out


def summary(sim: pd.DataFrame, amount: float, mode: str) -> dict:
    buys = sim.attrs["buys"]
    inv, val = sim["Invested"].iloc[-1], sim["Value"].iloc[-1]
    flows = [(d, -amount) for d in buys.index] + [(sim.index[-1], val)]
    yrs = (sim.index[-1] - sim.index[0]).days / 365.25
    yearly = (val / inv) ** (1 / yrs) - 1 if mode == "Lump sum" and yrs > 0 else _xirr(flows)
    gain = sim["Value"] - sim["Invested"]
    return {"invested": inv, "value": val, "gain": val - inv, "gain_pct": val / inv - 1, "yearly": yearly,
            "worst_gap": (gain / sim["Invested"]).min(), "instalments": len(buys)}


def _inr(x: float) -> str:
    if abs(x) >= 1e7:
        return f"₹{x / 1e7:,.2f} cr"
    if abs(x) >= 1e5:
        return f"₹{x / 1e5:,.2f} L"
    return f"₹{x:,.0f}"


def render():
    header("What If I Had Invested?",
           "Pick a stock, an amount and a start date — see what it would be worth today.", page="whatif")
    close, _ = data_or_stop()
    S = stocks()
    options = [t for t in list(S) + list(INDEXES) if t in close and close[t].dropna().size > 30]
    if not options:
        empty_state("No price history yet", "Add a stock to your watchlist to try the calculator.", "savings")
        footer()
        return

    first = max(close[options].apply(lambda s: s.first_valid_index()).min().date(), date(2000, 1, 1))
    last = close.index.max().date()
    c1, c2, c3, c4 = st.columns([1.3, 1.25, 1, 1])
    t = c1.selectbox(_t("Invest in"), options, format_func=lambda x: INDEXES.get(x, name(x)), key="wi_stock")
    mode = c2.segmented_control(_t("How"), ["Lump sum", "Monthly SIP"], default="Monthly SIP", key="wi_mode") or "Monthly SIP"
    amount = c3.number_input("Amount (₹)" if mode == "Lump sum" else "Every month (₹)", 500, 10_000_000,
                             100_000 if mode == "Lump sum" else 10_000, 500, key=f"wi_amt_{mode}")
    default_start = max(first, date(last.year - 3, last.month, 1))
    start = c4.date_input(_t("Starting from"), default_start, min_value=first, max_value=last, key="wi_start",
                          format="DD/MM/YYYY")

    sim = simulate(close[t], start, amount, mode)
    if len(sim) < 2:
        empty_state("Pick an earlier start date", "There isn't enough price history after that date yet.", "event")
        footer()
        return
    r = summary(sim, amount, mode)

    # ---------- Headline ----------
    good = r["gain"] >= 0
    st.markdown(
        f"<div class='ss-card' style='margin:6px 0 14px'><h4>Your result</h4><div class='ss-big' style='font-size:1.5rem'>"
        f"{_inr(r['invested'])} would be worth <span class='{'ss-up' if good else 'ss-down'}'>{_inr(r['value'])}</span> today"
        f"</div><div class='ss-muted' style='margin-top:4px'>{'Investing ' + _inr(amount) + ' every month' if mode != 'Lump sum' else 'A one-time investment'} "
        f"in {INDEXES.get(t, name(t))} from {sim.index[0]:%d %b %Y} to {sim.index[-1]:%d %b %Y}.</div></div>",
        unsafe_allow_html=True)
    k = st.columns(4)
    k[0].metric(_t("Money put in"), _inr(r["invested"]), f"{r['instalments']} instalment{'s' if r['instalments'] > 1 else ''}",
                delta_color="off", delta_arrow="off")
    k[1].metric(_t("Worth today"), _inr(r["value"]), f"{r['gain_pct']:+.1%}")
    k[2].metric(_t("Profit / loss"), ("+" if good else "−") + _inr(abs(r["gain"])))
    k[3].metric(_t("Return per year"), f"{r['yearly']:+.1%}" if np.isfinite(r["yearly"]) else "–",
                help="Lump sum: compound yearly growth (CAGR). SIP: XIRR, which accounts for when each instalment went in.")

    # ---------- Growth chart ----------
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=sim.index, y=sim["Value"], name="Worth", mode="lines",
                             line=dict(width=2.4, color=color(t) if t in S else "#257de0"),
                             hovertemplate="₹%{y:,.0f}"))
    fig.add_trace(go.Scatter(x=sim.index, y=sim["Invested"], name="Money put in", mode="lines",
                             line=dict(width=1.6, color=ink(), dash="dash", shape="hv"), hovertemplate="₹%{y:,.0f}"))
    fig.update_layout(title=f"Your investment in {INDEXES.get(t, name(t))} over time")
    st.plotly_chart(style(fig, 420, "₹"), width="stretch")
    explain("whatif_value")
    if r["worst_gap"] < 0:
        st.caption(f"At the worst point the investment was {r['worst_gap']:.1%} below the money put in — "
                   "the dips you would have had to sit through.")

    # ---------- Compare ----------
    st.subheader(_t("Same plan, other choices"))
    rows = {}
    for o in options:
        so = simulate(close[o], start, amount, mode)
        if len(so) > 1:
            ro = summary(so, amount, mode)
            rows[INDEXES.get(o, name(o))] = {"Money put in (₹)": ro["invested"], "Worth today (₹)": ro["value"],
                                              "Profit (%)": ro["gain_pct"] * 100, "Return per year (%)": ro["yearly"] * 100}
    comp = pd.DataFrame(rows).T.sort_values("Worth today (₹)", ascending=False)
    if len(comp) > 1:
        fig = go.Figure(go.Bar(
            x=comp["Worth today (₹)"], y=comp.index, orientation="h",
            marker=dict(color=["#257de0" if i == INDEXES.get(t, name(t)) else "#9db8d9" for i in comp.index], cornerradius=4),
            text=[_inr(v) for v in comp["Worth today (₹)"]], textposition="outside", cliponaxis=False,
            hovertemplate="%{y}: ₹%{x:,.0f}<extra></extra>"))
        fig.add_vline(x=r["invested"], line=dict(color="#9aa3ad", dash="dot", width=1))
        fig.update_layout(title="What the same plan would be worth in each choice (dotted = money put in)",
                          hovermode="closest", showlegend=False, yaxis=dict(autorange="reversed"))
        st.plotly_chart(style(fig, 90 + 42 * len(comp), None, "₹", movable=False), width="stretch")
        st.dataframe(comp.style.format({"Money put in (₹)": "₹{:,.0f}", "Worth today (₹)": "₹{:,.0f}",
                                        "Profit (%)": "{:+.1f}%", "Return per year (%)": "{:+.1f}%"}), width="stretch")
        download_csv(comp, "what_if_comparison.csv")
    st.caption(_t("Uses daily closing prices adjusted for dividends and splits, so dividends are treated as reinvested. "
               "Ignores brokerage and taxes. Past returns don't guarantee future ones."))
    footer()
