"""Rule Backtester — build a simple trading rule from plain-language blocks and test it on history."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import t as _t

from modules.common import (learning_notice, color, data_or_stop, download_csv, empty_state, explain, footer, header, ink, name,
                            rf_input, stocks, style)
from utils import backtest_engine as be
from utils.data import slice_window

PERIODS = {"1 Year": 1, "3 Years": 3, "5 Years": 5, "All data": None}


def _param(col, label, spec, key):
    plabel, default, lo, hi = spec
    if plabel is None:
        return None
    if isinstance(default, tuple):
        a, b = col.columns(2)
        f = a.number_input(_t("Fast (days)"), lo, hi, default[0], 1, key=f"{key}_f")
        s = b.number_input(_t("Slow (days)"), lo, hi, default[1], 1, key=f"{key}_s")
        return (min(f, s - 1), s) if f >= s else (f, s)
    return col.number_input(plabel, lo, hi, default, 1, key=key)


def render():
    header("Rule Backtester", "Build your own buy and sell rule, then see how it would have done on real prices.",
           page="backtest")
    learning_notice()
    close, _ = data_or_stop()
    S = [t for t in stocks() if t in close and close[t].dropna().size > 260]
    if not S:
        empty_state("Not enough price history", "Pick stocks with at least a year of prices.", "query_stats")
        footer()
        return

    with st.container(border=True, key="bt_builder"):
        c0, c1 = st.columns([1.2, 1])
        t = c0.selectbox(_t("Stock"), S, format_func=name, key="bt_stock")
        period = c1.segmented_control(_t("Test on the last"), list(PERIODS), default="3 Years", key="bt_period") or "3 Years"
        e1, e2 = st.columns(2)
        e1.markdown(_t("**Buy when…**"))
        entry = e1.selectbox(_t("Entry rule"), list(be.ENTRY_RULES), key="bt_entry", label_visibility="collapsed")
        entry_p = _param(e1, "", be.ENTRY_RULES[entry], "bt_entry_p")
        e2.markdown(_t("**Sell when…**"))
        exit_ = e2.selectbox(_t("Exit rule"), list(be.EXIT_RULES), key="bt_exit", label_visibility="collapsed")
        exit_p = _param(e2, "", be.EXIT_RULES[exit_], "bt_exit_p")
        with st.expander(_t("Safety exits and costs"), icon=":material/tune:"):
            s1, s2, s3, s4 = st.columns(4)
            sl = s1.number_input(_t("Stop loss (%)"), 0.0, 50.0, 8.0, 0.5, key="bt_sl",
                                 help="Sell if the trade falls this much from the buy price. 0 = off.") / 100
            tp = s2.number_input(_t("Take profit (%)"), 0.0, 200.0, 0.0, 1.0, key="bt_tp",
                                 help="Sell once the trade gains this much. 0 = off.") / 100
            md = s3.number_input(_t("Max holding (days)"), 0, 500, 0, 5, key="bt_md",
                                 help="Sell after this many trading days. 0 = no limit.")
            cost = s4.number_input(_t("Cost per trade (bps)"), 0.0, 100.0, 10.0, 1.0, key="bt_cost",
                                   help="Brokerage + taxes + slippage. 10 bps = 0.10% each time you buy or sell.")
            rf = rf_input("bt_rf")
    if exit_.startswith("Never") and not (sl or tp or md):
        st.warning(_t("With no exit rule and no stop, take-profit or holding limit, the first buy is held to the end. "
                   "Add an exit to make the test meaningful."))

    px = slice_window(close[t].dropna(), PERIODS[period])
    bt, trades, table = be.run(px, rf, cost, entry=entry, entry_p=entry_p, exit_=exit_, exit_p=exit_p,
                               stop_loss=sl or None, take_profit=tp or None, max_days=int(md) or None)
    if trades.empty:
        empty_state("Your rule never triggered", "No buy signal in this period. Try a looser entry level or a longer "
                    "test period.", "hourglass_empty")
        footer()
        return

    # ---------- Verdict ----------
    mine, bh = table["Your rule"], table["Buy & hold"]
    beat = mine["Final Value of ₹1"] > bh["Final Value of ₹1"]
    safer = mine["Max Drawdown (%)"] > bh["Max Drawdown (%)"]
    verdict = ("beat buy & hold" if beat else "trailed buy & hold") + (" with smaller dips" if safer else " with deeper dips")
    st.markdown(f"<div class='ss-card' style='margin:4px 0 12px'><h4>Verdict</h4><div class='ss-big'>Your rule "
                f"<span class='{'ss-up' if beat else 'ss-down'}'>{verdict}</span></div>"
                f"<div class='ss-muted' style='margin-top:4px'>₹1 became ₹{mine['Final Value of ₹1']:.2f} with your rule vs "
                f"₹{bh['Final Value of ₹1']:.2f} by simply holding {name(t)} ({period.lower()}).</div></div>",
                unsafe_allow_html=True)
    k = st.columns(4)
    k[0].metric(_t("Return per year"), f"{mine['Annualised Return (%)']:+.1f}%",
                f"{mine['Annualised Return (%)'] - bh['Annualised Return (%)']:+.1f} pts vs hold")
    k[1].metric(_t("Worst dip"), f"{mine['Max Drawdown (%)']:.1f}%",
                f"{mine['Max Drawdown (%)'] - bh['Max Drawdown (%)']:+.1f} pts vs hold")
    k[2].metric(_t("Trades"), f"{int(mine['Trades'])}",
                f"{mine['Winning trades (%)']:.0f}% winners" if np.isfinite(mine["Winning trades (%)"]) else None,
                delta_color="off", delta_arrow="off")
    k[3].metric(_t("Time in the market"), f"{mine['Time in Market (%)']:.0f}%")

    # ---------- Equity curve with held periods ----------
    fig = go.Figure()
    held = bt["position"] > 0
    blocks = (held != held.shift()).cumsum()[held]
    for _, g in blocks.groupby(blocks):
        fig.add_vrect(x0=g.index[0], x1=g.index[-1], fillcolor="rgba(37,125,224,0.08)", line_width=0, layer="below")
    fig.add_trace(go.Scatter(x=bt.index, y=bt["wealth"], name="Your rule", mode="lines",
                             line=dict(width=2.4, color=color(t)), hovertemplate="₹%{y:.2f}"))
    fig.add_trace(go.Scatter(x=bt.index, y=bt["bh_wealth"], name="Buy & hold", mode="lines",
                             line=dict(width=1.6, color=ink(), dash="dot"), hovertemplate="₹%{y:.2f}"))
    fig.update_layout(title=f"Growth of ₹1 — your rule vs buy & hold ({name(t)})")
    st.plotly_chart(style(fig, 420, "Value of ₹1"), width="stretch")
    explain("backtest_equity")

    dd = pd.DataFrame({"Your rule": bt["wealth"] / bt["wealth"].cummax() - 1,
                       "Buy & hold": bt["bh_wealth"] / bt["bh_wealth"].cummax() - 1}) * 100
    fig = go.Figure()
    for col, clr in [("Your rule", color(t)), ("Buy & hold", ink())]:
        fig.add_trace(go.Scatter(x=dd.index, y=dd[col], name=col, mode="lines", line=dict(width=1.6, color=clr),
                                 fill="tozeroy" if col == "Your rule" else None, fillcolor="rgba(37,125,224,0.12)",
                                 hovertemplate="%{y:.1f}%"))
    fig.update_layout(title="How far below the previous peak (drawdown)")
    st.plotly_chart(style(fig, 280, "%", movable=False), width="stretch")
    explain("backtest_drawdown")

    # ---------- Details ----------
    st.subheader(_t("Every trade"))
    st.dataframe(trades.style.format({"Entry date": "{:%d %b %Y}", "Exit date": "{:%d %b %Y}",
                                      "Entry price (₹)": "₹{:,.2f}", "Exit price (₹)": "₹{:,.2f}",
                                      "Return (%)": "{:+.2f}%"})
                 .map(lambda v: f"color:{'#0a9f3a' if v > 0 else '#e5484d'};font-weight:600", subset=["Return (%)"]),
                 width="stretch", hide_index=True,
                 column_config={"Entry date": st.column_config.Column(pinned=True)})
    download_csv(trades.set_index("Entry date"), f"backtest_trades_{name(t).replace(' ', '_')}.csv")
    with st.expander(_t("Full statistics"), icon=":material/table_chart:"):
        st.dataframe(table.style.format(precision=2, na_rep="–"), width="stretch")
    st.caption(_t("Signals use the closing price; each trade starts the next day, so the test never peeks at the future. "
               "Costs are charged on every buy and sell. Past results don't guarantee future returns."))
    footer()
