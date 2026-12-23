"""Sector View — which industries your watchlist is in, and how each stock did against its sector index."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import t as _t

from modules.common import (SERIES, color, data_or_stop, download_csv, empty_state, explain, footer, get_data,
                            header, ink, name, stocks, style)
from utils import sectors as sx

PERIODS = {"3 Months": 63, "6 Months": 126, "1 Year": 252, "3 Years": 756}


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def _yahoo_sector(ticker: str):
    from modules.company import get_info
    return get_info(ticker).get("sector")


def render():
    header("Sector View", "Which industries your stocks belong to — and did each one beat its own industry?",
           page="sectors")
    close, _ = data_or_stop()
    S = [t for t in stocks() if t in close]
    offline = st.session_state.get("offline_mode", False)

    # ---------- Sector of each stock ----------
    sec = {}
    for t in S:
        s = sx.sector_of(t)
        if s == "Other" and not offline:
            s = sx.sector_of(t, _yahoo_sector(t))
        sec[t] = s
    idx = {t: sx.index_for(s) for t, s in sec.items()}

    # sector index prices (live; the saved snapshot holds Nifty 50 and Nifty Bank)
    need = tuple(sorted({i for i, _ in idx.values()} | {"^NSEI"}))
    try:
        ic, _, _, missing = get_data(need, prefer_live=not offline)
    except Exception:
        ic, missing = close, list(need)
    for t, (i, nm) in list(idx.items()):
        src = ic if i in ic and ic[i].dropna().size > 30 else close
        if i not in src or src[i].dropna().size < 30:
            idx[t] = sx.FALLBACK_INDEX               # sector index not available right now: compare with Nifty 50
    fallback = [name(t) for t, (i, _) in idx.items() if i == "^NSEI" and sec[t] in sx.SECTOR_INDEX]
    allpx = close.combine_first(ic) if ic is not close else close

    # ---------- Mix ----------
    mix = pd.Series(sec).value_counts()
    c1, c2 = st.columns([1, 1.4])
    with c1:
        st.subheader(_t("Your sector mix"))
        fig = go.Figure(go.Pie(labels=mix.index, values=mix.values, hole=0.6, sort=False,
                               marker=dict(colors=SERIES[:len(mix)], line=dict(color="rgba(0,0,0,0)", width=0)),
                               textinfo="label+percent", textposition="outside",
                               hovertemplate="%{label}: %{value} stock(s)<extra></extra>"))
        fig.update_layout(showlegend=False, annotations=[dict(text=f"<b>{len(mix)}</b><br>sector{'s' if len(mix) > 1 else ''}",
                                                             showarrow=False, font=dict(size=16))])
        fig = style(fig, 320, movable=False)
        fig.update_layout(margin=dict(l=30, r=30, t=30, b=30), hovermode="closest")
        st.plotly_chart(fig, width="stretch")
        explain("sectors_mix")
        top = mix.index[0]
        if mix.iloc[0] / len(S) >= 0.75 and len(S) > 2:
            st.info(f"Most of your watchlist is in **{top}**. These stocks tend to rise and fall together, so this mix "
                    "is less diversified than it looks.")
        elif len(mix) >= 3:
            st.success(f"Your {len(S)} stocks span {len(mix)} sectors — a reasonably diversified mix.")

    # ---------- Stock vs sector ----------
    with c2:
        st.subheader(_t("Each stock vs its sector"))
        period = st.segmented_control(_t("Over the last"), list(PERIODS), default="1 Year", key="sx_period") or "1 Year"
        n = PERIODS[period]
        rows = []
        for t in S:
            i, iname = idx[t]
            pair = allpx[[t, i]].ffill().dropna()
            if len(pair) < 30:
                continue
            p = pair.iloc[-(n + 1):]
            r_s, r_i = p[t].iloc[-1] / p[t].iloc[0] - 1, p[i].iloc[-1] / p[i].iloc[0] - 1
            d = p.pct_change().dropna()
            beta = d[t].cov(d[i]) / d[i].var() if d[i].var() > 0 else np.nan
            rows.append({"Stock": name(t), "Sector": sec[t], "Compared with": iname, "Stock return (%)": r_s * 100,
                         "Sector return (%)": r_i * 100, "Beat sector by (pts)": (r_s - r_i) * 100,
                         "Beta to sector": beta, "Correlation": d[t].corr(d[i]), "_t": t, "_i": i})
        tab = pd.DataFrame(rows)
        if tab.empty:
            empty_state("No sector comparison yet", "Not enough shared price history for these stocks.", "category")
        else:
            tab = tab.sort_values("Beat sector by (pts)", ascending=False)
            fig = go.Figure(go.Bar(
                x=tab["Beat sector by (pts)"], y=tab["Stock"], orientation="h",
                marker=dict(color=["#0a9f3a" if v >= 0 else "#e5484d" for v in tab["Beat sector by (pts)"]], cornerradius=4),
                text=[f"{v:+.1f} pts" for v in tab["Beat sector by (pts)"]], textposition="outside", cliponaxis=False,
                customdata=tab[["Compared with", "Stock return (%)", "Sector return (%)"]].to_numpy(),
                hovertemplate="%{y}: %{customdata[1]:+.1f}% vs %{customdata[0]} %{customdata[2]:+.1f}%<extra></extra>"))
            fig.add_vline(x=0, line=dict(color=ink(), width=1))
            lo_, hi_ = min(0, tab["Beat sector by (pts)"].min()), max(0, tab["Beat sector by (pts)"].max())
            pad_ = (hi_ - lo_) * 0.3 or 1
            fig.update_xaxes(range=[lo_ - (pad_ if lo_ < 0 else 0), hi_ + pad_])
            fig.update_layout(title=f"Return minus sector return, {period.lower()}", hovermode="closest",
                              showlegend=False, yaxis=dict(autorange="reversed"))
            st.plotly_chart(style(fig, 90 + 46 * len(tab), None, "percentage points", movable=False), width="stretch")
            st.caption(_t("Green = beat its own sector index over the period; red = lagged it."))

    if fallback:
        st.caption(f"Sector index not available right now for {', '.join(fallback)} — compared with the Nifty 50 instead"
                   + (" (Offline mode has only the Nifty 50 and Nifty Bank)." if offline else "."))
    if tab.empty:
        footer()
        return

    # ---------- Close-up ----------
    st.subheader(_t("Close-up: one stock against its industry"))
    pick = st.selectbox(_t("Stock"), list(tab["_t"]), format_func=name, key="sx_pick")
    r = tab.set_index("_t").loc[pick]
    pair = allpx[[pick, r["_i"]]].ffill().dropna().iloc[-(n + 1):]
    reb = pair / pair.iloc[0] * 100
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=reb.index, y=reb[pick], name=name(pick), mode="lines",
                             line=dict(width=2.4, color=color(pick)), hovertemplate="%{y:.1f}"))
    fig.add_trace(go.Scatter(x=reb.index, y=reb[r["_i"]], name=r["Compared with"], mode="lines",
                             line=dict(width=1.8, color=ink(), dash="dot"), hovertemplate="%{y:.1f}"))
    fig.add_hline(y=100, line=dict(color="#9aa3ad", dash="dot", width=1))
    fig.update_layout(title=f"{name(pick)} vs {r['Compared with']} — both start at 100 ({period.lower()})")
    st.plotly_chart(style(fig, 400, "Value of 100"), width="stretch")
    explain("sectors_vs")
    k = st.columns(4)
    k[0].metric(f"{name(pick)}", f"{r['Stock return (%)']:+.1f}%")
    k[1].metric(r["Compared with"], f"{r['Sector return (%)']:+.1f}%")
    k[2].metric(_t("Beta to sector"), f"{r['Beta to sector']:.2f}",
                help="1.2 = tends to move 1.2% when its sector index moves 1%.")
    k[3].metric(_t("Correlation"), f"{r['Correlation']:.2f}", help="1 = moves exactly with its sector; 0 = unrelated.")

    show = tab.drop(columns=["_t", "_i"]).set_index("Stock")
    st.dataframe(show.style.format({"Stock return (%)": "{:+.1f}%", "Sector return (%)": "{:+.1f}%",
                                    "Beat sector by (pts)": "{:+.1f}", "Beta to sector": "{:.2f}", "Correlation": "{:.2f}"}),
                 width="stretch")
    download_csv(show, "sector_view.csv")
    footer()
