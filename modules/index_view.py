"""
Market Indices — how the Nifty 50 / Nifty Bank did today, and every company inside it:
breadth, a heatmap, top gainers and losers, and a full table that links to each Company Profile.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import t as _t

from modules.common import explain, empty_state, index_levels, market_clock, T, download_csv, footer, go_company, header, is_dark, style
from utils import index_data
from utils.config import INDICES

# Diverging scale: red (falling) → neutral grey → green (rising)
UP, DOWN = "#008a17", "#d03b3b"


@st.cache_data(ttl=24 * 3600, show_spinner="Fetching today's prices for every company in the index…")
def _get_day(index_ticker: str, slot: str):
    return index_data.fetch_day(index_ticker, INDICES[index_ticker][1])


def get_day(index_ticker: str):
    return _get_day(index_ticker, market_clock()[1])     # same refresh schedule as every other page


@st.cache_data(ttl=24 * 3600, show_spinner="Loading company sizes…")
def get_caps(tickers: tuple):
    return index_data.fetch_market_caps(tickers)


def _scale():
    mid = "#3a4250" if is_dark() else "#e6e6e6"
    return [[0, DOWN], [0.5, mid], [1, UP]]


def _link_list(df: pd.DataFrame, key: str):
    for _, r in df.iterrows():
        c1, c2 = st.columns([3, 1.3])
        with c1.container(key=f"lnk_{key}_{r['Ticker']}"):
            if st.button(r["Company"], key=f"b_{key}_{r['Ticker']}", type="tertiary",
                         help=f"Open {r['Company']}'s company profile"):
                go_company(r["Ticker"])
        clr = UP if r["Change %"] >= 0 else DOWN
        c2.markdown(f"<div style='text-align:right;font-weight:600;color:{clr}'>{r['Change %']:+.2f}%</div>",
                    unsafe_allow_html=True)


def render():
    header("Market Indices", "How the market's big indices did today — and every company inside them.")

    goto = st.session_state.pop("goto_index", None)
    if goto in INDICES:
        st.session_state["idx_pick"] = goto
    idx = st.radio(_t("Index"), list(INDICES), format_func=lambda k: INDICES[k][0], horizontal=True, key="idx_pick")
    idx_name, members = INDICES[idx]

    if st.session_state.get("offline_mode", False):
        empty_state("This page needs live prices", "Switch off Offline mode in Settings (bottom of the sidebar) to load "
                    "today's prices for every company in the index.", "cloud_off")
        footer()
        return
    try:
        day = get_day(idx)
    except Exception as exc:
        st.error(f"Live index data could not be loaded right now ({exc}). Please try again in a minute.")
        footer()
        return
    tbl, lvl, intra = day["table"], day["index"], day["intraday"]
    shared = index_levels().get(idx)
    if shared is not None and len(shared) >= 2:
        lvl = shared                      # same Nifty numbers as the Home page
    if tbl.empty:
        st.warning(_t("Yahoo Finance didn't return prices for the index companies right now. Please try again shortly."))
        footer()
        return

    # ---------- Headline numbers ----------
    up, down = int((tbl["Change %"] > 0).sum()), int((tbl["Change %"] < 0).sum())
    flat = len(tbl) - up - down
    k = st.columns(4)
    if len(lvl) >= 2:
        k[0].metric(f"{idx_name} level", f"{lvl.iloc[-1]:,.2f}", f"{lvl.iloc[-1] / lvl.iloc[-2] - 1:+.2%} today")
    k[1].metric(_t("Companies up"), f"{up} of {len(tbl)}")
    k[2].metric(_t("Companies down"), f"{down} of {len(tbl)}")
    best = tbl.loc[tbl["Change %"].idxmax()]
    with k[3].container(key="snap_topgain"):
        st.markdown(f"<div style='font-size:.875rem;font-weight:600;color:var(--ss-muted)'>Top gainer</div>"
                    f"<div style='font-size:1.15rem;font-weight:700;line-height:1.25;margin:4px 0 6px'>{best['Company']}</div>"
                    f"<span style='background:rgba(0,138,23,.12);color:{UP};border-radius:6px;padding:1px 8px;"
                    f"font-size:.85rem;font-weight:600'>{best['Change %']:+.2f}%</span>", unsafe_allow_html=True)
    mood = ("🟢 A broad rally — most companies rose." if up >= 0.65 * len(tbl) else
            "🔴 A broad sell-off — most companies fell." if down >= 0.65 * len(tbl) else
            "🟡 A mixed day — gains and losses were spread out.")
    st.markdown(f"**{mood}** {up} up · {down} down" + (f" · {flat} unchanged" if flat else "")
                + (f" · as of {lvl.index[-1]:%A, %d %B %Y}" if len(lvl) else ""))

    # ---------- Intraday ----------
    if len(intra) > 5:
        t_ = T()
        up_day = intra.iloc[-1] >= (lvl.iloc[-2] if len(lvl) >= 2 else intra.iloc[0])
        fig = go.Figure(go.Scatter(x=intra.index, y=intra.values, mode="lines", name=idx_name,
                                   line=dict(width=2, color=UP if up_day else DOWN),
                                   fill="tozeroy", fillcolor=("rgba(0,138,23,0.08)" if up_day else "rgba(208,59,59,0.08)"),
                                   hovertemplate="%{y:,.2f}"))
        if len(lvl) >= 2:
            fig.add_hline(y=lvl.iloc[-2], line=dict(color="#9aa3ad", dash="dot", width=1),
                          annotation_text="Previous close", annotation_font_color=t_["muted"])
        lo, hi = intra.min(), intra.max()
        pad = (hi - lo) * 0.15 or hi * 0.002
        fig.update_layout(title=f"{idx_name} during the day ({intra.index[-1]:%d %b %Y}, 5-minute prices)",
                          yaxis=dict(range=[lo - pad, hi + pad]), showlegend=False)
        fig = style(fig, 320, movable=False)
        fig.update_layout(dragmode="pan")
        st.plotly_chart(fig, width="stretch")
        explain("index_intraday")

    # ---------- Heatmap ----------
    st.subheader(f"Every {idx_name} company today")
    caps = get_caps(tuple(tbl["Ticker"]))
    tbl["Market cap"] = tbl["Ticker"].map(caps)
    sized = tbl["Market cap"].notna().sum() >= 0.8 * len(tbl)
    tbl["Size"] = tbl["Market cap"].fillna(tbl["Market cap"].median()) if sized else 1.0
    t_ = T()
    sectors = sorted(tbl["Sector"].unique())
    sec_size = tbl.groupby("Sector")["Size"].sum()
    sec_chg = tbl.groupby("Sector").apply(lambda g: np.average(g["Change %"], weights=g["Size"]), include_groups=False)
    all_chg = float(np.average(tbl["Change %"], weights=tbl["Size"]))
    ids = ["__all__"] + list(sectors) + list(tbl["Ticker"])
    labels = [idx_name] + list(sectors) + list(tbl["Company"])
    parents = [""] + ["__all__"] * len(sectors) + list(tbl["Sector"])
    values = [float(sec_size.sum())] + [sec_size[s] for s in sectors] + list(tbl["Size"])
    colors = [all_chg] + [sec_chg[s] for s in sectors] + list(tbl["Change %"])
    text = [f"{all_chg:+.2f}%"] + [f"{sec_chg[s]:+.2f}%" for s in sectors] + [f"{c:+.2f}%" for c in tbl["Change %"]]
    cmax = max(2.0, float(np.nanpercentile(tbl["Change %"].abs(), 90)))
    fig = go.Figure(go.Treemap(
        ids=ids, labels=labels, parents=parents, values=values, branchvalues="total", text=text,
        texttemplate="<b>%{label}</b><br>%{text}", textfont=dict(family="Inter, sans-serif"),
        hovertemplate="<b>%{label}</b><br>%{text} today<extra></extra>",
        marker=dict(colors=colors, colorscale=_scale(), cmid=0, cmin=-cmax, cmax=cmax,
                    line=dict(color=t_["bg"], width=2),
                    colorbar=dict(title="% today", ticksuffix="%", thickness=12)),
        tiling=dict(pad=2), pathbar=dict(visible=False)))
    fig = style(fig, 560 if len(tbl) > 20 else 420, movable=False)
    fig.update_layout(margin=dict(l=4, r=4, t=10, b=4), hovermode="closest")
    st.plotly_chart(fig, width="stretch")
    explain("index_heatmap")
    st.caption(("Tile size = company size (market cap). " if sized else "")
               + "Green = up today, red = down, darker = bigger move. Grouped by sector — click a sector to zoom in, "
                 "click the top bar to zoom back out.")

    # ---------- Gainers / losers ----------
    g, l = st.columns(2)
    with g:
        st.markdown(_t("#### Top 5 gainers"))
        _link_list(tbl.nlargest(5, "Change %"), "gain")
    with l:
        st.markdown(_t("#### Top 5 losers"))
        _link_list(tbl.nsmallest(5, "Change %"), "lose")

    # ---------- Full table ----------
    st.subheader(_t("All companies"))
    show = tbl.sort_values("Change %", ascending=False)[["Company", "Sector", "Price", "Change", "Change %", "Ticker"]]
    show = show.reset_index(drop=True)
    ev = st.dataframe(
        show.style.format({"Price": "₹{:,.2f}", "Change": "{:+,.2f}", "Change %": "{:+.2f}%"})
        .map(lambda v: f"color:{UP if v > 0 else DOWN if v < 0 else 'inherit'};font-weight:600",
             subset=["Change", "Change %"]),
        width="stretch", hide_index=True, on_select="rerun", selection_mode="single-row",
        column_config={"Ticker": None, "Company": st.column_config.TextColumn("Company", pinned=True)}, key=f"idx_table_{idx}")
    st.caption(_t(":material/touch_app: Click any row to open that company's profile."))
    rows = ev.selection.rows if ev and hasattr(ev, "selection") else []
    if rows:
        go_company(show.iloc[rows[0]]["Ticker"])
    download_csv(show.set_index("Company").drop(columns="Ticker"), f"{idx_name.replace(' ', '_')}_today.csv")
    st.caption(f"Index members as of December 2026 (NSE rebalances in March and September). Prices: Yahoo Finance, "
               f"refreshed every 15 minutes.")
    footer()
