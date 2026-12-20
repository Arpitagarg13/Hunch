"""
Company Profile — what the company does, key numbers, price history,
10-year fundamentals (where collected) and the latest news.
"""
import os
from urllib.parse import quote_plus

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from modules.common import (_clean_ticker, color, data_or_stop, get_data, download_csv, footer, header, ink, is_dark, name, PRIMARY,
                            show_technical, stocks, style)
from utils import company as co

FUND_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "fundamentals.csv")
RANGES = {"1M": 21, "6M": 126, "1Y": 252, "3Y": 756, "5Y": 1260, "Max": None}


@st.cache_data(ttl=6 * 3600, show_spinner="Loading company details…")
def get_info(ticker: str) -> dict:
    return co.fetch_info(ticker)


@st.cache_data(ttl=7 * 24 * 3600, show_spinner="Looking up the company on Wikipedia…")
def get_wiki(company: str) -> dict:
    return co.fetch_wikipedia(company)


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def get_mcap(ticker: str):
    return co.fetch_market_cap(ticker)


def bloomberg_latest(ticker: str) -> dict:
    """Latest-year Bloomberg figures for the 11 banks in our dataset (empty for other stocks)."""
    if not os.path.exists(FUND_FILE):
        return {}
    f = pd.read_csv(FUND_FILE)
    f = f[f["Ticker"] == ticker]
    if f.empty:
        return {}
    row = f.sort_values("Fiscal Year").iloc[-1]
    return {"year": row["Fiscal Year"], "pb": row.get("P/B (x)"), "roe": row.get("ROE (%)"),
            "mcap_cr": row.get("Market Cap (₹ Cr)")}


@st.cache_data(ttl=6 * 3600, show_spinner="Loading financial statements…")
def get_track_record(ticker: str):
    return co.fetch_track_record(ticker)


@st.cache_data(ttl=1800, show_spinner="Loading latest news…")
def get_news(ticker: str) -> list:
    return co.fetch_news(ticker)


NA = "N/A"


def _num(x):
    return isinstance(x, (int, float, np.floating)) and not np.isnan(x)


def _fmt_cr(x):
    if not _num(x):
        return NA
    cr = x / 1e7
    return f"₹{cr / 1e5:,.2f}L cr" if cr >= 1e5 else f"₹{cr:,.0f} cr"


def render():
    header("Company Profile", "Everything you need to know about a company before investing.")
    close, volume = data_or_stop()
    S = stocks()
    offline = st.session_state.get("offline_mode", False)
    # Arriving from a clicked name (Home or Market Indices): preselect that company, even if it isn't in the list
    goto = st.session_state.pop("goto_company", None)
    if not goto and "co_ticker" not in st.session_state and st.query_params.get("co"):
        goto = _clean_ticker(st.query_params.get("co"))          # reload: reopen the last company viewed
    if goto:
        if goto not in S:
            st.session_state["co_extra"] = goto
        st.session_state["co_ticker"] = goto
    extra = st.session_state.get("co_extra")
    options = list(S) + ([extra] if extra and extra not in S else [])
    if st.session_state.get("co_ticker") not in options:
        st.session_state.pop("co_ticker", None)
    t = st.selectbox("Choose a company", options, format_func=name, key="co_ticker")
    if st.query_params.get("co") != t.replace(".NS", ""):
        st.query_params["co"] = t.replace(".NS", "")
    if t not in close or close[t].dropna().size < 2:
        try:
            c2, v2, _, miss = get_data((t,), prefer_live=not offline)
        except Exception:
            c2, miss = None, [t]
        if miss or c2 is None or t not in c2:
            st.warning(f"No price data for {name(t)} right now"
                       + (" — switch off Offline mode to load it live." if offline else ". Please try again later."))
            st.stop()
        close, volume = c2, v2
    if t not in S:
        st.caption(f":material/info: {name(t)} isn't in your watchlist, so the other pages won't include it. "
                   "Add it from **Add any NSE stock** to analyse it everywhere.")
    info = {} if offline else get_info(t)
    prof = co.profile(t, info)
    px = close[t].dropna()
    vol = volume[t].reindex(px.index) if t in volume else None

    # ---------- Header card ----------
    last, prev = px.iloc[-1], px.iloc[-2]
    yr = px.tail(252)
    st.markdown(
        f"<div class='ss-card'><div style='display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px'>"
        f"<div><div style='font-family:var(--ss-head);font-size:1.7rem;font-weight:800;letter-spacing:-.02em;color:{PRIMARY}'>{prof['name'] or name(t)}</div>"
        f"<span class='ss-pill'>{t}</span>"
        + (f"<span class='ss-pill'>{prof['sector']}</span>" if prof['sector'] else "")
        + (f"<span class='ss-pill'>{prof['industry']}</span>" if prof['industry'] else "")
        + f"</div><div style='text-align:right'><div style='font-family:var(--ss-head);font-size:2rem;font-weight:800;letter-spacing:-.02em'>₹{last:,.2f}</div>"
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
    # Fallbacks when Yahoo's full company details are blocked: Yahoo's lighter market-cap feed, then Bloomberg (banks)
    bb = bloomberg_latest(t)
    bb_note = f"Bloomberg, {bb.get('year')}" if bb else ""
    mcap, mcap_src = info.get("marketCap"), "Yahoo Finance (live)"
    if not _num(mcap) and not offline:
        mcap = get_mcap(t)
    if not _num(mcap) and _num(bb.get("mcap_cr")):
        mcap, mcap_src = bb["mcap_cr"] * 1e7, bb_note
    k[4].metric("Market cap", _fmt_cr(mcap), help=f"Source: {mcap_src}" if _num(mcap) else None)
    pe = info.get("trailingPE")
    k[5].metric("P/E ratio", f"{pe:.1f}" if _num(pe) else NA)
    k2 = st.columns(6)
    pb, pb_src = info.get("priceToBook"), "Yahoo Finance (live)"
    if not _num(pb) and _num(bb.get("pb")):
        pb, pb_src = bb["pb"], bb_note
    k2[0].metric("Price / Book", f"{pb:.2f}" if _num(pb) else NA, help=f"Source: {pb_src}" if _num(pb) else None)
    dy = info.get("trailingAnnualDividendYield")
    k2[1].metric("Dividend yield", f"{dy:.2%}" if _num(dy) else NA)
    roe, roe_src = info.get("returnOnEquity"), "Yahoo Finance (live)"
    if not _num(roe) and _num(bb.get("roe")):
        roe, roe_src = bb["roe"] / 100, bb_note
    k2[2].metric("Return on equity", f"{roe:.1%}" if _num(roe) else NA, help=f"Source: {roe_src}" if _num(roe) else None)
    eps = info.get("trailingEps")
    k2[3].metric("EPS (TTM)", f"₹{eps:.2f}" if _num(eps) else NA)
    bv = info.get("bookValue")
    k2[4].metric("Book value", f"₹{bv:,.1f}" if _num(bv) else NA)
    k2[5].metric("Beta (5Y)", f"{info['beta']:.2f}" if _num(info.get("beta")) else NA)
    if not info:
        used = [x for x, src in [("market cap", mcap_src if _num(mcap) else ""), ("P/B", pb_src if _num(pb) else ""),
                                 ("ROE", roe_src if _num(roe) else "")] if src.startswith("Bloomberg")]
        st.caption("Yahoo Finance didn't share full valuation details for this stock right now."
                   + (f" {', '.join(used)[:1].upper() + ', '.join(used)[1:]} shown from our {bb_note} data." if used else "")
                   + " N/A = not available. Hover over the ? next to a number to see its source.")

    # ---------- About ----------
    a1, a2 = st.columns([3, 2])
    with a1:
        st.subheader("About the company")
        about, src, url = prof["about"], prof["about_source"], None
        if not about and not offline:
            wk = get_wiki(prof["name"] or name(t))
            if wk:
                about, src, url = wk["about"], "Wikipedia", wk.get("url")
        if about:
            st.write(about)
            st.caption(f"Source: [{src}]({url})" if url else f"Source: {src}")
        else:
            st.write(f"We couldn't find a description for {name(t)} right now"
                     + (" — switch off Offline mode to look it up online." if offline else "."))
            st.markdown(f":material/search: [Search {name(t)} on Wikipedia](https://en.wikipedia.org/w/index.php?search="
                        f"{quote_plus(name(t))})")
        facts = [f":material/location_on: **Headquarters:** {prof['hq']}" if prof["hq"] else None,
                 f":material/groups: **Employees:** {prof['employees']:,}" if isinstance(prof.get("employees"), (int, float)) else None]
        facts = [f for f in facts if f]
        if facts:
            st.markdown("  \n".join(facts))
        if prof["website"]:
            st.markdown(f":material/language: [{prof['website']}]({prof['website']})")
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
                             fill="tozeroy", fillcolor="rgba(37,125,224,0.12)", hovertemplate="₹%{y:,.2f}"), 1, 1)
    if len(p) > 50:
        fig.add_trace(go.Scatter(x=p.index, y=px.rolling(50).mean().reindex(p.index), mode="lines",
                                 name="50-day average", line=dict(color=ink(), width=1.3, dash="dot")), 1, 1)
    if vol is not None:
        fig.add_trace(go.Bar(x=p.index, y=vol.reindex(p.index), name="Volume", marker_color="#9db8d9"), 2, 1)
    fig.update_yaxes(range=[p.min() * 0.95, p.max() * 1.03], row=1, col=1)
    fig.update_layout(title=f"{name(t)} — share price ({rng})")
    st.plotly_chart(style(fig, 480, "₹"), width="stretch")

    # ---------- Financial track record ----------
    fund = pd.read_csv(FUND_FILE) if os.path.exists(FUND_FILE) else pd.DataFrame()
    f = fund[fund["Ticker"] == t] if "Ticker" in fund else pd.DataFrame()
    explain = ("- **ROA / ROE** – profit earned on assets / on shareholders' money (higher is better)\n"
               "- **Net margin** – profit kept from every ₹100 of revenue\n"
               "- **NIM** – a bank's margin between interest earned and interest paid\n"
               "- **GNPA / NNPA** – share of bad loans before / after provisions (lower is better)\n"
               "- **CRAR** – capital cushion against losses (RBI minimum 9% plus buffers)\n"
               "- **Cost-to-Income** – operating cost per ₹ of income (lower is better)\n"
               "- **Debt / Equity** – borrowing relative to shareholders' money (lower = less leverage)")
    if not f.empty:
        st.subheader("10-year financial track record (Bloomberg, FY17–FY26)")
        metrics = ["ROA (%)", "ROE (%)", "NIM (%)", "GNPA (%)", "NNPA (%)", "CRAR (%)", "Cost-to-Income (%)",
                   "Net Profit (₹ Cr)", "Total Assets (₹ Cr)", "Total Deposits (₹ Cr)", "P/B (x)"]
        metrics = [m for m in metrics if m in f and f[m].notna().any()]
        m = st.radio("Metric", metrics, horizontal=True, key="co_fund_metric")
        c1, c2 = st.columns([3, 2])
        fig = go.Figure(go.Bar(x=f["Fiscal Year"], y=f[m], marker_color=color(t),
                               text=f[m].round(2), textposition="outside"))
        fig.update_layout(title=f"{name(t)} — {m}", hovermode="closest")
        c1.plotly_chart(style(fig, 380, m), width="stretch")
        latest_fy = f.dropna(subset=[m])["Fiscal Year"].max()
        peers = fund[fund["Fiscal Year"] == latest_fy][["Ticker", "Bank", m]].dropna().sort_values(m)
        if len(peers) > 1:
            fig = go.Figure(go.Bar(x=peers[m], y=peers["Bank"], orientation="h",
                                   marker_color=[color(t) if x == t else ("#3A4B63" if is_dark() else "#C9D6E8") for x in peers["Ticker"]],
                                   text=peers[m].round(2), textposition="outside"))
            lo, hi = min(0, peers[m].min()), peers[m].max()
            fig.update_xaxes(range=[lo * 1.25, hi * 1.25 if hi > 0 else 1])
            fig.update_layout(title=f"Peer comparison — {m}, {latest_fy}", hovermode="closest")
            c2.plotly_chart(style(fig, 380), width="stretch")
        st.caption("Source: Bloomberg Terminal (NMIMS Bengaluru Division B data collection, 11 banks). "
                   "Unit errors in the raw sheets were corrected — see data_collection/build_fundamentals.py.")
        with st.expander("What do these mean?"):
            st.markdown(explain)
        if show_technical():
            st.dataframe(f.set_index("Fiscal Year").drop(columns=["Ticker", "Bank"]), width="stretch")
        download_csv(f.set_index("Fiscal Year"), f"fundamentals_{name(t).replace(' ', '_')}.csv")
    else:
        tr = None if offline else get_track_record(t)
        if tr is not None:
            st.subheader(f"Financial track record (last {len(tr)} years, Yahoo Finance)")
            m = st.radio("Metric", list(tr.columns), horizontal=True, key="co_tr_metric")
            fig = go.Figure(go.Bar(x=tr.index, y=tr[m], marker_color=color(t),
                                   text=tr[m].round(2), textposition="outside"))
            fig.update_layout(title=f"{name(t)} — {m}", hovermode="closest")
            st.plotly_chart(style(fig, 380, m), width="stretch")
            st.caption("Calculated from annual income statements and balance sheets on Yahoo Finance, which "
                       "publishes about the last 4–5 years. Ten-year histories are available for the 11 banks "
                       "with Bloomberg data.")
            with st.expander("What do these mean?"):
                st.markdown(explain)
            if show_technical():
                st.dataframe(tr.round(2), width="stretch")
            download_csv(tr, f"track_record_{name(t).replace(' ', '_')}.csv")
        else:
            st.subheader("Financial track record")
            st.info("Annual financial statements for this company aren't available right now (Yahoo Finance did "
                    "not return them, or Offline mode is on). Ten-year Bloomberg histories are available for 11 banks: "
                    + ", ".join(sorted(fund["Bank"].unique())) + "." if not fund.empty else
                    "Annual financial statements aren't available right now.")

    # ---------- News ----------
    st.subheader("Latest news")
    news = [] if offline else get_news(t)
    if news:
        for item in news:
            meta = " · ".join(x for x in [item["publisher"], item["date"]] if x)
            st.markdown(f"**[{item['title']}]({item['url']})**  \n<span style='color:var(--ss-muted);font-size:.85rem'>{meta}</span>",
                        unsafe_allow_html=True)
    else:
        st.write("Live headlines are not available right now.")
    links = co.news_search_links(prof["name"] or name(t), t)
    st.markdown("More news: " + " · ".join(f"[{k}]({v})" for k, v in links.items()))
    footer()
