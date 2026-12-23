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

from utils.i18n import t as _t
from plotly.subplots import make_subplots

from modules.common import (explain, empty_state, _clean_ticker, color, data_or_stop, get_data, download_csv, footer, header, ink, is_dark, name, PRIMARY,
                            show_technical, stocks, style)
from utils import company as co
from utils import report as rpt
from utils import sectors as sx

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


@st.cache_data(ttl=12 * 3600, show_spinner="Loading dividends and corporate actions…")
def get_actions(ticker: str):
    return co.fetch_actions(ticker)


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def peer_table(peers: tuple, offline: bool) -> pd.DataFrame:
    """Valuation and profitability of sector peers (Yahoo Finance) plus their 1-year price return."""
    try:
        pc, _, _, _ = get_data(peers, prefer_live=not offline)
    except Exception:
        pc = pd.DataFrame()
    rows = {}
    for p in peers:
        i = get_info(p)
        r1 = np.nan
        if p in pc and pc[p].dropna().size > 250:
            s_ = pc[p].dropna()
            r1 = (s_.iloc[-1] / s_.iloc[-253] - 1) * 100
        rows[p] = {"Company": i.get("shortName") or i.get("longName") or name(p),
                   "Market cap (₹ cr)": i["marketCap"] / 1e7 if _num(i.get("marketCap")) else np.nan,
                   "P/E": i.get("trailingPE"), "P/B": i.get("priceToBook"),
                   "ROE (%)": i["returnOnEquity"] * 100 if _num(i.get("returnOnEquity")) else np.nan,
                   "Profit margin (%)": i["profitMargins"] * 100 if _num(i.get("profitMargins")) else np.nan,
                   "Dividend yield (%)": i["trailingAnnualDividendYield"] * 100
                   if _num(i.get("trailingAnnualDividendYield")) else np.nan,
                   "1-year return (%)": r1}
    return pd.DataFrame(rows).T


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
    header("Company Profile", "Everything you need to know about a company before investing.", page="company")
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
    t = st.selectbox(_t("Choose a company"), options, format_func=name, key="co_ticker")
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
    key_numbers = []                       # also printed in the PDF report

    def _m(col, label, value, **kw):
        key_numbers.append((label, value))
        col.metric(label, value, **kw)

    k = st.columns(6)
    _m(k[0], "52-week high", f"₹{yr.max():,.0f}")
    _m(k[1], "52-week low", f"₹{yr.min():,.0f}")
    _m(k[2], "1-year return", f"{px.iloc[-1] / px.iloc[-min(len(px), 253)] - 1:+.1%}")
    _m(k[3], "Volatility (1Y)", f"{px.pct_change().tail(252).std() * np.sqrt(252):.1%}")
    # Fallbacks when Yahoo's full company details are blocked: Yahoo's lighter market-cap feed, then Bloomberg (banks)
    bb = bloomberg_latest(t)
    bb_note = f"Bloomberg, {bb.get('year')}" if bb else ""
    mcap, mcap_src = info.get("marketCap"), "Yahoo Finance (live)"
    if not _num(mcap) and not offline:
        mcap = get_mcap(t)
    if not _num(mcap) and _num(bb.get("mcap_cr")):
        mcap, mcap_src = bb["mcap_cr"] * 1e7, bb_note
    _m(k[4], "Market cap", _fmt_cr(mcap), help=f"Source: {mcap_src}" if _num(mcap) else None)
    pe = info.get("trailingPE")
    _m(k[5], "P/E ratio", f"{pe:.1f}" if _num(pe) else NA)
    k2 = st.columns(6)
    pb, pb_src = info.get("priceToBook"), "Yahoo Finance (live)"
    if not _num(pb) and _num(bb.get("pb")):
        pb, pb_src = bb["pb"], bb_note
    _m(k2[0], "Price / Book", f"{pb:.2f}" if _num(pb) else NA, help=f"Source: {pb_src}" if _num(pb) else None)
    dy = info.get("trailingAnnualDividendYield")
    _m(k2[1], "Dividend yield", f"{dy:.2%}" if _num(dy) else NA)
    roe, roe_src = info.get("returnOnEquity"), "Yahoo Finance (live)"
    if not _num(roe) and _num(bb.get("roe")):
        roe, roe_src = bb["roe"] / 100, bb_note
    _m(k2[2], "Return on equity", f"{roe:.1%}" if _num(roe) else NA, help=f"Source: {roe_src}" if _num(roe) else None)
    eps = info.get("trailingEps")
    _m(k2[3], "EPS (TTM)", f"₹{eps:.2f}" if _num(eps) else NA)
    bv = info.get("bookValue")
    _m(k2[4], "Book value", f"₹{bv:,.1f}" if _num(bv) else NA)
    _m(k2[5], "Beta (5Y)", f"{info['beta']:.2f}" if _num(info.get("beta")) else NA)
    if not info:
        used = [x for x, src in [("market cap", mcap_src if _num(mcap) else ""), ("P/B", pb_src if _num(pb) else ""),
                                 ("ROE", roe_src if _num(roe) else "")] if src.startswith("Bloomberg")]
        st.caption("Yahoo Finance didn't share full valuation details for this stock right now."
                   + (f" {', '.join(used)[:1].upper() + ', '.join(used)[1:]} shown from our {bb_note} data." if used else "")
                   + " N/A = not available. Hover over the ? next to a number to see its source.")

    div_tiles = None                       # filled by the dividends section, used by the PDF report
    take_text, about_text = "", ""

    def _pdf():
        rets = {}
        for lab, n_ in [("1 Month", 21), ("6 Months", 126), ("1 Year", 252), ("3 Years", 756), ("5 Years", 1260)]:
            rets[lab] = f"{px.iloc[-1] / px.iloc[-1 - n_] - 1:+.1%}" if len(px) > n_ else "–"
        return rpt.company_report(prof["name"] or name(t), t, [prof["sector"], prof["industry"]], last,
                                  last / prev - 1, px.index[-1], key_numbers, take_text, px, rets, about_text,
                                  div_tiles)

    st.download_button(_t("Download PDF report"), _pdf, file_name=f"Hunch_{name(t).replace(' ', '_')}_report.pdf",
                       mime="application/pdf", icon=":material/picture_as_pdf:", on_click="ignore",
                       key=f"pdf_{t}", help="A 2-page summary of this company: price, key numbers, returns and our take.")

    # ---------- About ----------
    a1, a2 = st.columns([3, 2])
    with a1:
        st.subheader(_t("About the company"))
        about, src, url = prof["about"], prof["about_source"], None
        if not about and not offline:
            wk = get_wiki(prof["name"] or name(t))
            if wk:
                about, src, url = wk["about"], "Wikipedia", wk.get("url")
        if about:
            about_text = about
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
        st.subheader(_t("Our 1-line take"))
        r1 = px.iloc[-1] / px.iloc[-min(len(px), 253)] - 1
        v1 = px.pct_change().tail(252).std() * np.sqrt(252)
        mood = ("strong" if r1 > 0.15 else "positive" if r1 > 0 else "weak")
        risk = ("high" if v1 > 0.35 else "moderate" if v1 > 0.22 else "low")
        take_text = (f"Over the past year {name(t)} has shown {mood} price performance ({r1:+.1%}) with {risk} "
                     f"volatility ({v1:.0%} a year).")
        st.info(f"Over the past year {name(t)} has shown **{mood}** price performance ({r1:+.1%}) with "
                f"**{risk}** volatility ({v1:.0%} a year). See *Risk & Returns* and *Investor Advice* for the full picture.")

    # ---------- Price chart ----------
    st.subheader(_t("Price history"))
    rng = st.radio(_t("Range"), list(RANGES), index=2, horizontal=True, key="co_range")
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
    explain("company_price")

    # ---------- Financial track record ----------
    fund = pd.read_csv(FUND_FILE) if os.path.exists(FUND_FILE) else pd.DataFrame()
    f = fund[fund["Ticker"] == t] if "Ticker" in fund else pd.DataFrame()
    fund_terms = ("- **ROA / ROE** – profit earned on assets / on shareholders' money (higher is better)\n"
               "- **Net margin** – profit kept from every ₹100 of revenue\n"
               "- **NIM** – a bank's margin between interest earned and interest paid\n"
               "- **GNPA / NNPA** – share of bad loans before / after provisions (lower is better)\n"
               "- **CRAR** – capital cushion against losses (RBI minimum 9% plus buffers)\n"
               "- **Cost-to-Income** – operating cost per ₹ of income (lower is better)\n"
               "- **Debt / Equity** – borrowing relative to shareholders' money (lower = less leverage)")
    if not f.empty:
        st.subheader(_t("10-year financial track record (Bloomberg, FY17–FY26)"))
        metrics = ["ROA (%)", "ROE (%)", "NIM (%)", "GNPA (%)", "NNPA (%)", "CRAR (%)", "Cost-to-Income (%)",
                   "Net Profit (₹ Cr)", "Total Assets (₹ Cr)", "Total Deposits (₹ Cr)", "P/B (x)"]
        metrics = [m for m in metrics if m in f and f[m].notna().any()]
        m = st.radio(_t("Metric"), metrics, horizontal=True, key="co_fund_metric")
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
            explain("company_fund")
        st.caption(_t("Source: Bloomberg Terminal"))
        with st.expander(_t("What do these mean?")):
            st.markdown(fund_terms)
        if show_technical():
            st.dataframe(f.set_index("Fiscal Year").drop(columns=["Ticker", "Bank"]), width="stretch")
        download_csv(f.set_index("Fiscal Year"), f"fundamentals_{name(t).replace(' ', '_')}.csv")
    else:
        tr = None if offline else get_track_record(t)
        if tr is not None:
            st.subheader(f"Financial track record (last {len(tr)} years, Yahoo Finance)")
            m = st.radio(_t("Metric"), list(tr.columns), horizontal=True, key="co_tr_metric")
            fig = go.Figure(go.Bar(x=tr.index, y=tr[m], marker_color=color(t),
                                   text=tr[m].round(2), textposition="outside"))
            fig.update_layout(title=f"{name(t)} — {m}", hovermode="closest")
            st.plotly_chart(style(fig, 380, m), width="stretch")
            explain("company_fund")
            st.caption(_t("Calculated from annual income statements and balance sheets on Yahoo Finance, which "
                       "publishes about the last 4–5 years. Ten-year histories are available for the 11 banks "
                       "with Bloomberg data."))
            with st.expander(_t("What do these mean?")):
                st.markdown(fund_terms)
            if show_technical():
                st.dataframe(tr.round(2), width="stretch")
            download_csv(tr, f"track_record_{name(t).replace(' ', '_')}.csv")
        else:
            st.subheader(_t("Financial track record"))
            st.info("Annual financial statements for this company aren't available right now (Yahoo Finance did "
                    "not return them, or Offline mode is on). Ten-year Bloomberg histories are available for 11 banks: "
                    + ", ".join(sorted(fund["Bank"].unique())) + "." if not fund.empty else
                    "Annual financial statements aren't available right now.")

    # ---------- Sector peers (stocks without Bloomberg history: banks already have the peer chart above) ----------
    peers = [p for p in sx.peers_of(t) if p != t]
    if f.empty and peers:
        st.subheader(f"How {name(t)} compares with its sector peers")
        if offline:
            empty_state("Peer comparison needs live data", "Switch off Offline mode in Settings to compare valuations "
                        "with similar companies.", "cloud_off")
        else:
            with st.spinner("Comparing with sector peers…"):
                pt = peer_table(tuple([t] + peers[:7]), offline)
            metrics_ = [c for c in pt.columns if c != "Company" and pd.to_numeric(pt[c], errors="coerce").notna().sum() >= 2]
            if not metrics_:
                empty_state("Peer figures aren't available right now", "Yahoo Finance didn't return valuation data "
                            "for the peer companies. Please try again later.", "query_stats")
            else:
                pm = st.segmented_control(_t("Compare on"), metrics_, default=metrics_[0], key="co_peer_metric") or metrics_[0]
                d_ = pt[["Company", pm]].copy()
                d_[pm] = pd.to_numeric(d_[pm], errors="coerce")
                d_ = d_.dropna().sort_values(pm)
                hi_c = color(t) if t in S else "#257de0"
                fig = go.Figure(go.Bar(x=d_[pm], y=d_["Company"], orientation="h",
                                       marker=dict(color=[hi_c if i_ == t else ("#3A4B63" if is_dark() else "#C9D6E8")
                                                          for i_ in d_.index], cornerradius=4),
                                       text=[f"{v:,.0f}" if "cap" in pm else f"{v:,.1f}" for v in d_[pm]],
                                       textposition="outside", cliponaxis=False,
                                       hovertemplate="%{y}: %{x:,.2f}<extra></extra>"))
                med = d_[pm].median()
                fig.add_vline(x=med, line=dict(color="#9aa3ad", dash="dot", width=1),
                              annotation_text="peer median", annotation_font_size=10)
                fig.update_layout(title=f"{pm} — {name(t)} vs sector peers", hovermode="closest", showlegend=False)
                fig = style(fig, 90 + 42 * len(d_), None, pm, movable=False)
                fig.update_xaxes(tickformat=",.0f" if "cap" in pm else None)
                st.plotly_chart(fig, width="stretch")
                explain("company_peers")
                if t in d_.index:
                    v_ = d_.loc[t, pm]
                    fmt_ = "{:,.0f}" if "cap" in pm else "{:,.2f}"
                    st.caption(f"{name(t)}: {fmt_.format(v_)} vs a peer median of {fmt_.format(med)}. Peers = the "
                               f"“{next((b for b, m in sx.PRESETS.items() if t in m and not b.startswith('Nifty')), 'same sector')}” basket.")
                show_p = pt.set_index("Company")
                st.dataframe(show_p.apply(pd.to_numeric, errors="coerce").style
                             .format("{:,.2f}", na_rep="–").format("{:,.0f}", na_rep="–", subset=["Market cap (₹ cr)"]),
                             width="stretch", column_config={"Company": st.column_config.Column(pinned=True)})

    # ---------- Dividends & corporate actions ----------
    st.subheader(_t("Dividends & corporate actions"))
    acts = None if offline else get_actions(t)
    if acts is None or acts.empty:
        empty_state("No dividend or split history to show",
                    "Switch off Offline mode to load it." if offline else
                    f"Yahoo Finance has no dividends or stock splits on record for {name(t)} right now.", "payments")
    else:
        divs = acts["Dividends"][acts["Dividends"] > 0] if "Dividends" in acts else pd.Series(dtype=float)
        splits = acts["Stock Splits"][acts["Stock Splits"] > 0] if "Stock Splits" in acts else pd.Series(dtype=float)
        last12 = divs[divs.index >= px.index[-1] - pd.DateOffset(years=1)].sum()
        d1, d2, d3, d4 = st.columns(4)
        d1.metric(_t("Dividends, last 12 months"), f"₹{last12:,.2f}" if last12 else "None")
        d2.metric(_t("Yield on today's price"), f"{last12 / last:.2%}" if last12 else "–")
        d3.metric(_t("Payouts in 5 years"), f"{(divs.index >= px.index[-1] - pd.DateOffset(years=5)).sum()}")
        d4.metric(_t("Last split"), f"{splits.index[-1]:%b %Y} (1:{splits.iloc[-1]:g})" if len(splits) else "None")
        div_tiles = [("Dividends, last 12 months", f"₹{last12:,.2f}" if last12 else "None"),
                     ("Dividend yield", f"{last12 / last:.2%}" if last12 else "–"),
                     ("Payouts in 5 years", f"{(divs.index >= px.index[-1] - pd.DateOffset(years=5)).sum()}"),
                     ("Last split", f"{splits.index[-1]:%b %Y}" if len(splits) else "None")]
        recent = divs[divs.index >= px.index[0] - pd.DateOffset(years=1)]
        if len(recent) or len(splits):
            yearly = recent.groupby(recent.index.year).sum()
            fig = go.Figure()
            split_years = {d_.year: r_ for d_, r_ in splits.items()}
            xlab = [f"{y_}<br><span style='font-size:10px'>split 1:{split_years[y_]:g}</span>" if y_ in split_years
                    else str(y_) for y_ in yearly.index]          # stock splits shown under their year
            fig.add_trace(go.Bar(x=xlab, y=yearly.values, name="Dividend per share (₹)",
                                 marker=dict(color=color(t) if t in S else "#257de0", cornerradius=4),
                                 text=[f"₹{v:,.2f}" for v in yearly.values], textposition="outside",
                                 hovertemplate="%{x}: ₹%{y:,.2f} per share<extra></extra>"))
            fig.update_layout(title=f"{name(t)} — dividends paid per share, by calendar year", hovermode="closest",
                              showlegend=False)
            fig = style(fig, 320, "₹ per share", movable=False)
            fig.update_xaxes(type="category")                  # years as labels, not dates
            fig.update_yaxes(range=[0, float(yearly.max()) * 1.25 if len(yearly) else 1])
            st.plotly_chart(fig, width="stretch")
            explain("company_actions")
        ev = pd.concat([pd.DataFrame({"Event": "Dividend", "Detail": [f"₹{v:,.2f} per share" for v in divs]}, index=divs.index),
                        pd.DataFrame({"Event": "Stock split", "Detail": [f"1 share → {v:g}" for v in splits]}, index=splits.index)]
                       ).sort_index(ascending=False).head(12)
        ev.index = ev.index.strftime("%d %b %Y")
        ev.index.name = "Date"
        with st.expander(f"Latest {len(ev)} events", icon=":material/event:"):
            st.dataframe(ev, width="stretch")

    # ---------- News ----------
    st.subheader(_t("Latest news"))
    news = [] if offline else get_news(t)
    if news:
        for item in news:
            meta = " · ".join(x for x in [item["publisher"], item["date"]] if x)
            st.markdown(f"**[{item['title']}]({item['url']})**  \n<span style='color:var(--ss-muted);font-size:.85rem'>{meta}</span>",
                        unsafe_allow_html=True)
    else:
        empty_state("No live headlines right now", "Switch off Offline mode to load news." if offline else
                    "Yahoo Finance didn't return news for this company. Try the links below.", "newspaper")
    links = co.news_search_links(prof["name"] or name(t), t)
    st.markdown("More news: " + " · ".join(f"[{k}]({v})" for k, v in links.items()))
    footer()
