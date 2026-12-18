"""
Company Profile — what the company does, key numbers, price history,
10-year fundamentals (where collected) and the latest news.
"""
import os

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from modules.common import (PRIMARY, color, data_or_stop, download_csv, footer, header, name,
                            show_technical, stocks, style)
from utils import company as co

FUND_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "fundamentals.csv")
RANGES = {"1M": 21, "6M": 126, "1Y": 252, "3Y": 756, "5Y": 1260, "Max": None}


@st.cache_data(ttl=6 * 3600, show_spinner="Loading company details…")
def get_info(ticker: str) -> dict:
    return co.fetch_info(ticker)


@st.cache_data(ttl=6 * 3600, show_spinner="Loading financial statements…")
def get_financials(ticker: str):
    return co.fetch_financials(ticker)


@st.cache_data(ttl=1800, show_spinner="Loading latest news…")
def get_news(ticker: str) -> list:
    return co.fetch_news(ticker)


def _fmt_cr(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "–"
    cr = x / 1e7
    return f"₹{cr / 1e5:,.2f} lakh cr" if cr >= 1e5 else f"₹{cr:,.0f} cr"


def render():
    header("🏢 Company Profile", "Everything you need to know about a company before investing.")
    close, volume = data_or_stop()
    S = stocks()
    t = st.selectbox("Choose a company", list(S), format_func=name, key="co_ticker")
    offline = st.session_state.get("offline_mode", False)
    info = {} if offline else get_info(t)
    prof = co.profile(t, info)
    px = close[t].dropna()
    vol = volume[t].reindex(px.index) if t in volume else None

    # ---------- Header card ----------
    last, prev = px.iloc[-1], px.iloc[-2]
    yr = px.tail(252)
    st.markdown(
        f"<div class='ss-card'><div style='display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px'>"
        f"<div><div style='font-size:1.7rem;font-weight:700;color:{PRIMARY}'>{prof['name'] or name(t)}</div>"
        f"<span class='ss-pill'>{t}</span>"
        + (f"<span class='ss-pill'>{prof['sector']}</span>" if prof['sector'] else "")
        + (f"<span class='ss-pill'>{prof['industry']}</span>" if prof['industry'] else "")
        + f"</div><div style='text-align:right'><div style='font-size:2rem;font-weight:700'>₹{last:,.2f}</div>"
        f"<div style='color:{'#008a17' if last >= prev else '#c0392b'};font-weight:600'>"
        f"{'▲' if last >= prev else '▼'} {last - prev:+,.2f} ({last / prev - 1:+.2%}) on {px.index[-1]:%d %b %Y}</div>"
        f"</div></div></div>", unsafe_allow_html=True)
    st.write("")

    # ---------- Key numbers ----------
    k = st.columns(6)
    k[0].metric("52-week high", f"₹{yr.max():,.0f}")
    k[1].metric("52-week low", f"₹{yr.min():,.0f}")
    k[2].metric("1-year return", f"{px.iloc[-1] / px.iloc[-min(len(px), 253)] - 1:+.1%}")
    k[3].metric("Volatility (1Y)", f"{px.pct_change().tail(252).std() * np.sqrt(252):.1%}")
    k[4].metric("Market cap", _fmt_cr(info.get("marketCap")))
    pe = info.get("trailingPE")
    k[5].metric("P/E ratio", f"{pe:.1f}" if isinstance(pe, (int, float)) else "–")
    k2 = st.columns(6)
    pb = info.get("priceToBook")
    k2[0].metric("Price / Book", f"{pb:.2f}" if isinstance(pb, (int, float)) else "–")
    dy = info.get("trailingAnnualDividendYield")
    k2[1].metric("Dividend yield", f"{dy:.2%}" if isinstance(dy, (int, float)) else "–")
    roe = info.get("returnOnEquity")
    k2[2].metric("Return on equity", f"{roe:.1%}" if isinstance(roe, (int, float)) else "–")
    eps = info.get("trailingEps")
    k2[3].metric("EPS (TTM)", f"₹{eps:.2f}" if isinstance(eps, (int, float)) else "–")
    bv = info.get("bookValue")
    k2[4].metric("Book value", f"₹{bv:,.1f}" if isinstance(bv, (int, float)) else "–")
    k2[5].metric("Beta (5Y)", f"{info['beta']:.2f}" if isinstance(info.get("beta"), (int, float)) else "–")
    if not info:
        st.caption("Live valuation figures (market cap, P/E, P/B…) appear when the app can reach Yahoo Finance.")

    # ---------- About ----------
    a1, a2 = st.columns([3, 2])
    with a1:
        st.subheader("About the company")
        st.write(prof["about"] or "A company description is not available for this stock right now.")
        facts = [f"📍 **Headquarters:** {prof['hq']}" if prof["hq"] else None,
                 f"👥 **Employees:** {prof['employees']:,}" if isinstance(prof.get("employees"), (int, float)) else None]
        facts = [f for f in facts if f]
        if facts:
            st.markdown("  \n".join(facts))
        if prof["website"]:
            st.markdown(f"🌐 [{prof['website']}]({prof['website']})")
    with a2:
        st.subheader("Our 1-line take")
        r1 = px.iloc[-1] / px.iloc[-min(len(px), 253)] - 1
        v1 = px.pct_change().tail(252).std() * np.sqrt(252)
        mood = ("strong" if r1 > 0.15 else "positive" if r1 > 0 else "weak")
        risk = ("high" if v1 > 0.35 else "moderate" if v1 > 0.22 else "low")
        st.info(f"Over the past year {name(t)} has shown **{mood}** price performance ({r1:+.1%}) with "
                f"**{risk}** volatility ({v1:.0%} a year). See *Risk & Returns* and *Investor Advice* for the full picture.")

    # ---------- Price chart ----------
    st.subheader("Price history")
    rng = st.radio("Range", list(RANGES), index=2, horizontal=True, key="co_range")
    n = RANGES[rng]
    p = px if n is None else px.iloc[-(n + 1):]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.75, 0.25], vertical_spacing=0.04)
    fig.add_trace(go.Scatter(x=p.index, y=p, mode="lines", name="Price", line=dict(color=color(t), width=2.2),
                             fill="tozeroy", fillcolor="rgba(37,125,224,0.08)", hovertemplate="₹%{y:,.2f}"), 1, 1)
    if len(p) > 50:
        fig.add_trace(go.Scatter(x=p.index, y=px.rolling(50).mean().reindex(p.index), mode="lines",
                                 name="50-day average", line=dict(color="#191919", width=1.3, dash="dot")), 1, 1)
    if vol is not None:
        fig.add_trace(go.Bar(x=p.index, y=vol.reindex(p.index), name="Volume", marker_color="#9db8d9"), 2, 1)
    fig.update_yaxes(range=[p.min() * 0.95, p.max() * 1.03], row=1, col=1)
    fig.update_layout(title=f"{name(t)} — share price ({rng})")
    st.plotly_chart(style(fig, 480, "₹"), width="stretch")

    # ---------- Live financial statements (any company) ----------
    fin = None if offline else get_financials(t)
    if fin is not None and not fin.empty:
        st.subheader("Financial performance (annual, ₹ crore)")
        fig = go.Figure()
        for c, colr in zip([c for c in ["Revenue", "Operating profit", "Net profit"] if c in fin],
                           ["#9ec5f0", "#257de0", PRIMARY]):
            fig.add_trace(go.Bar(x=fin.index, y=fin[c], name=c, marker_color=colr,
                                 hovertemplate="₹%{y:,.0f} cr<extra>" + c + "</extra>"))
        fig.update_layout(title=f"{name(t)} — revenue and profit", barmode="group", bargap=0.25, hovermode="closest")
        st.plotly_chart(style(fig, 380, "₹ crore"), width="stretch")
        if "Revenue" in fin and "Net profit" in fin and len(fin) >= 2:
            g = fin["Net profit"].iloc[-1] / fin["Net profit"].iloc[0] - 1 if fin["Net profit"].iloc[0] > 0 else np.nan
            margin = fin["Net profit"].iloc[-1] / fin["Revenue"].iloc[-1] if fin["Revenue"].iloc[-1] else np.nan
            st.caption(f"Latest net profit margin: {margin:.1%}" + (f" · Profit growth {fin.index[0]}→{fin.index[-1]}: {g:+.0%}"
                                                                     if pd.notna(g) else ""))
        download_csv(fin, f"financials_{name(t).replace(' ', '_')}.csv")

    # ---------- Fundamentals (Bloomberg, where collected) ----------
    if os.path.exists(FUND_FILE):
        fund = pd.read_csv(FUND_FILE)
        f = fund[fund["Bank"] == name(t)]
        if not f.empty:
            st.subheader("10-year financial track record (Bloomberg)")
            metrics = ["ROA (%)", "ROE (%)", "NIM (%)", "GNPA (%)", "NNPA (%)", "CRAR (%)", "Cost-to-Income (%)",
                       "Net Profit (₹ Cr)", "Total Assets (₹ Cr)", "P/B (x)"]
            metrics = [m for m in metrics if m in f]
            m = st.radio("Metric", metrics, horizontal=True, key="co_fund_metric")
            fig = go.Figure(go.Bar(x=f["Fiscal Year"], y=f[m], marker_color=color(t),
                                   text=f[m].round(2), textposition="outside"))
            fig.update_layout(title=f"{name(t)} — {m}", hovermode="closest")
            st.plotly_chart(style(fig, 360, m), width="stretch")
            with st.expander("What do these mean?"):
                st.markdown("- **ROA / ROE** – profit earned on assets / on shareholders' money (higher is better)\n"
                            "- **NIM** – margin between interest earned and paid\n"
                            "- **GNPA / NNPA** – share of bad loans before / after provisions (lower is better)\n"
                            "- **CRAR** – capital cushion against losses (RBI minimum 9% + buffer)\n"
                            "- **Cost-to-Income** – operating cost per ₹ of income (lower is better)")
            if show_technical():
                st.dataframe(f.set_index("Fiscal Year").drop(columns=["Bank"]), width="stretch")
            download_csv(f.set_index("Fiscal Year"), f"fundamentals_{name(t).replace(' ', '_')}.csv")

    # ---------- News ----------
    st.subheader("📰 Latest news")
    news = [] if offline else get_news(t)
    if news:
        for item in news:
            meta = " · ".join(x for x in [item["publisher"], item["date"]] if x)
            st.markdown(f"**[{item['title']}]({item['url']})**  \n<span style='color:#6b7280;font-size:.85rem'>{meta}</span>",
                        unsafe_allow_html=True)
    else:
        st.write("Live headlines are not available right now.")
    links = co.news_search_links(prof["name"] or name(t), t)
    st.markdown("More news: " + " · ".join(f"[{k}]({v})" for k, v in links.items()))
    footer()
