"""
Home / Market Overview — the first thing a user sees: live prices,
recent performance and a simple guide to the app.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import lang as _lang, t as _t, tf as _tf
import streamlit.components.v1 as components

from modules.common import (explain, index_levels, key_terms, market_clock, T, color, data_or_stop, download_csv, footer, go_company, go_index, is_mobile, name, PRIMARY,
                            stocks, style, is_space)
from utils import report as rpt
from utils.config import APP_NAME, APP_TAGLINE, GROUP_MEMBERS

PERIODS = {"1 Month": 21, "3 Months": 63, "6 Months": 126, "1 Year": 252, "3 Years": 756, "5 Years": 1260}


def _ret(s: pd.Series, n: int):
    s = s.dropna()
    return s.iloc[-1] / s.iloc[-1 - n] - 1 if len(s) > n else np.nan


def race_chart(close: pd.DataFrame, S: dict):
    """Animated bar race: what ₹100 invested at the start became, month by month."""
    px_ = close[list(S)].ffill().dropna()
    if len(px_) < 60:
        st.info(_t("Not enough shared price history to replay."))
        return
    monthly = px_.resample("ME").last()
    monthly.iloc[-1] = px_.iloc[-1]
    monthly = pd.concat([px_.iloc[[0]], monthly])           # start the race with every bar at ₹100
    val = monthly / px_.iloc[0] * 100
    order = list(val.iloc[-1].sort_values().index)          # final winner at the top
    labels = [name(t) for t in order]
    t_ = T()
    xmax = float(val.max().max()) * 1.15

    def bars(row):
        return go.Bar(x=[row[t] for t in order], y=labels, orientation="h",
                      marker=dict(color=[color(t) for t in order], cornerradius=4),
                      text=[f"₹{row[t]:,.0f}" for t in order], textposition="outside",
                      textfont=dict(color=t_["text"]), cliponaxis=False,
                      hovertemplate="%{y}: ₹%{x:,.0f}<extra></extra>")

    frames = [go.Frame(data=[bars(r)], name=f"{d:%d %b %Y}" if i == 0 else f"{d:%b %Y}",
                       layout=go.Layout(title_text=_tf("₹100 invested on {start} — value in {month}", start=f"{px_.index[0]:%d %b %Y}", month=f"{d:%b %Y}")))
              for i, (d, r) in enumerate(val.iterrows())]
    fig = go.Figure(data=[bars(val.iloc[0])], frames=frames)
    fig.add_vline(x=100, line=dict(color="#9aa3ad", dash="dot", width=1))
    fig.update_layout(
        title=_tf("₹100 invested on {start}", start=f"{px_.index[0]:%d %b %Y}"),
        xaxis=dict(range=[0, xmax], title="Value of ₹100 (₹)"), yaxis=dict(title=None),
        sliders=[dict(active=0, x=0, len=1, y=-0.08, yanchor="top", pad=dict(t=0, b=0),
                      currentvalue=dict(visible=False), font=dict(color=t_["muted"], size=10),
                      bgcolor=t_["chip"], bordercolor=t_["border"], tickcolor=t_["muted"],
                      steps=[dict(method="animate", label=f.name[-8:] if i % 12 == 1 else "",
                                  args=[[f.name], dict(mode="immediate", frame=dict(duration=0, redraw=True),
                                                       transition=dict(duration=0))])
                             for i, f in enumerate(frames)])],
    )
    height = 140 + 46 * len(order)
    fig = style(fig, height, movable=False)
    height = int(fig.layout.height or height)            # phones get a shorter chart from style()
    # display-only animation: no drag/zoom, so a swipe over it scrolls the page on phones
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    fig.update_layout(dragmode=False, hovermode="closest", showlegend=False, margin=dict(l=10, r=30, t=50, b=90),
                      font=dict(family="Inter, 'Segoe UI', Arial, sans-serif"))
    # Rendered as its own small page so the animation starts by itself (no Play button needed)
    html = fig.to_html(full_html=False, include_plotlyjs="cdn", auto_play=True, default_width="100%",
                       default_height=f"{height}px", config={"displayModeBar": False, "responsive": True},
                       animation_opts={"frame": {"duration": 160, "redraw": True},
                                       "transition": {"duration": 120, "easing": "linear"}})
    components.html(f"<div style='margin:0'>{html}</div>", height=height + 10)
    st.caption(_t("Each bar shows what ₹100 put into that stock on the first day of our data would be worth, month by month. "
               "It plays by itself when the page opens; drag the slider to jump to any month."))


def _tape(close: pd.DataFrame, S: dict) -> str:
    """Scrolling ticker tape: the selected stocks plus the Nifty 50, with the latest day's % change."""
    items = []
    levels = index_levels()               # same Nifty numbers as the snapshot cards and Market Indices
    for t, n in {**S, "^NSEI": "Nifty 50"}.items():
        if t in levels and len(levels[t]) > 1:
            s = levels[t]
        elif t in close:
            s = close[t].dropna()
        else:
            continue
        if len(s) < 2:
            continue
        chg = s.iloc[-1] / s.iloc[-2] - 1
        cls, arrow = ("up", "▲") if chg >= 0 else ("down", "▼")
        price = f"{s.iloc[-1]:,.2f}" if t.startswith("^") else f"₹{s.iloc[-1]:,.2f}"
        items.append(f"<span class='ss-tape-item'><b>{n}</b><span class='px'>{price}</span>"
                     f"<span class='chg {cls}'>{arrow} {chg:+.2%}</span></span>")
    if not items:
        return ""
    row = "".join(items)
    # the row is drawn twice so the loop is seamless; the copy is hidden from screen readers
    return (f"<div class='ss-tape' role='marquee' aria-label='Latest prices'>"
            f"<div class='ss-tape-track' style='--ss-tape-dur:{max(18, 5 * len(items))}s'>"
            f"<div class='ss-tape-row'>{row}</div><div class='ss-tape-row ss-dup' aria-hidden='true'>{row}</div>"
            f"</div></div>")


# Deep Space theme only: a glowing planet with gold pings rising behind the title (styles in common._SPACE_CSS)
_PLANET = ('<div class="ss-planet" aria-hidden="true">'
           + "".join(f'<i class="ss-ping" style="left:{x}%;top:{y}%;animation-delay:{d}s"></i>'
                     for x, y, d in [(30, 9, 0), (44, 4, .8), (62, 6, 1.6), (72, 13, .4), (37, 15, 1.2), (54, 11, 2.0)])
           + '</div><svg width="0" height="0" style="position:absolute"><defs><linearGradient id="ss-mint" x1="0" x2="0" y1="0" y2="1">'
             '<stop offset="0" stop-color="#5DF0A8"/><stop offset="1" stop-color="#2FD38A"/></linearGradient></defs></svg>')


def hero(close: pd.DataFrame | None = None, S: dict | None = None):
    names = " · ".join(nm for _, nm, _ in GROUP_MEMBERS)
    tape = _tape(close, S) if close is not None else ""
    st.markdown(f"""
    <div class="ss-hero2">
      <div class="ss-hero-bg" aria-hidden="true"></div><div class="ss-hero-glow" aria-hidden="true"></div>
      {_PLANET if is_space() else ""}
      <div class="ss-brand">
        <svg class="ss-logo" viewBox="4 4 48 48" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{APP_NAME} logo">
          <rect x="4" y="4" width="48" height="48" rx="13" fill="var(--ss-primary2)"/>
          <polyline class="ss-draw" pathLength="1" points="13,40 23,30 31,35 43,18" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
          <polyline class="ss-draw head" pathLength="1" points="35,18 43,18 43,26" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <span class="ss-wordmark">{APP_NAME}</span>
      </div>
      <div class="ss-tagline">{_t(APP_TAGLINE)}</div>
      <div class="ss-team">{names}</div>
      {tape}
    </div>""", unsafe_allow_html=True)


def render():
    slot = st.container()                 # hero sits on top, but needs the prices for its ticker tape
    close, volume = data_or_stop()
    S = stocks()
    with slot:
        hero(close, S)

    # ---------- Today's prices ----------
    key_terms("home")
    st.subheader(_t("Market snapshot"))
    strip = {**S, "^NSEI": "Nifty 50", "^NSEBANK": "Nifty Bank"}
    levels = index_levels()               # shared with Market Indices, so both pages show the same Nifty numbers
    series = {t: (levels[t] if t in levels and len(levels[t]) > 1 else close[t].dropna())
              for t in strip if t in close or t in levels}
    items = [(t, n) for t, n in strip.items() if t in series and series[t].size > 1]
    per_row = 2 if is_mobile() else 5            # phones: two cards per row
    for row in range(0, len(items), per_row):
        cols = st.columns(per_row)
        for i, (col, (t, n)) in enumerate(zip(cols, items[row:row + per_row])):
            s = series[t]
            chg = s.iloc[-1] / s.iloc[-2] - 1
            with col.container(key=f"snap_{row + i}"):
                is_index = t not in S
                if st.button(f"{n} ›", key=f"snapbtn_{t}", type="tertiary",
                             help=_tf("See every company in the {n} today", n=n) if is_index else _tf("Open {n}'s company profile", n=n)):
                    go_index(t) if is_index else go_company(t)
                st.metric(n, f"{'' if is_index else '₹'}{s.iloc[-1]:,.2f}", _tf("{chg} today", chg=f"{chg:+.2%}"),
                          label_visibility="collapsed")
    trading, _ = market_clock()
    # newest day with stock prices (currency factors also trade on weekends, so close.index.max() can be a Sunday)
    last = close[[t for t in S if t in close]].dropna(how="all").index.max()
    day = f"{last:%A, %d %B %Y}" if _lang() == "en" else f"{last:%d-%m-%Y}"
    when = (_tf("Live prices from today's session ({date}), refreshed every 15 minutes while the market is open.", date=day)
            if trading and last.date() == pd.Timestamp.now(tz="Asia/Kolkata").date()
            else _tf("Prices as of the close on {date}.", date=day))
    st.caption(when + " " + _t("Click a name to open its company profile, or an index to see all its companies."))

    # ---------- Performance table ----------
    perf = pd.DataFrame({p: {t: _ret(close[t], n) * 100 for t in S} for p, n in PERIODS.items()})
    vol = pd.Series({t: close[t].pct_change().dropna().tail(252).std() * np.sqrt(252) * 100 for t in S})
    c1, c2, c3 = st.columns(3)
    best = perf["1 Year"].idxmax()
    worst = perf["1 Year"].idxmin()
    calm = vol.idxmin()
    def _cls(x):
        return "ss-up" if x >= 0 else "ss-down"
    c1.markdown(f"<div class='ss-card'><h4>{_t('Best performer · 1 year')}</h4><div class='ss-big'>{name(best)}</div>"
                f"<span class='{_cls(perf.loc[best, '1 Year'])}'>{perf.loc[best, '1 Year']:+.1f}%</span></div>",
                unsafe_allow_html=True)
    c2.markdown(f"<div class='ss-card'><h4>{_t('Weakest performer · 1 year')}</h4><div class='ss-big'>{name(worst)}</div>"
                f"<span class='{_cls(perf.loc[worst, '1 Year'])}'>{perf.loc[worst, '1 Year']:+.1f}%</span></div>",
                unsafe_allow_html=True)
    c3.markdown(f"<div class='ss-card'><h4>{_t('Most stable · 1-year volatility')}</h4><div class='ss-big'>{name(calm)}</div>"
                f"{_tf('{v}% a year', v=f'{vol[calm]:.1f}')}</div>", unsafe_allow_html=True)
    st.write("")

    st.subheader(_t("How have these stocks done?"))
    period = st.radio(_t("Show"), list(PERIODS), index=3, horizontal=True, key="home_period", format_func=_t)
    n = PERIODS[period]
    px = close[list(S)].dropna(how="all").ffill().iloc[-(n + 1):]
    rebased = px / px.bfill().iloc[0] * 100
    fig = go.Figure()
    for t in S:
        fig.add_trace(go.Scatter(x=rebased.index, y=rebased[t], name=name(t), mode="lines",
                                 line=dict(width=2.2, color=color(t)), hovertemplate="%{y:.1f}"))
    fig.add_hline(y=100, line=dict(color="#9aa3ad", dash="dot", width=1))
    fig.update_layout(title=_tf("Value of ₹100 invested {period} ago", period=_t(period).lower()))
    st.plotly_chart(style(fig, 430, "₹"), width="stretch")
    explain("home_growth")

    show = perf.copy()
    show["Volatility, 1Y (%)"] = vol
    show.index = [name(t) for t in show.index]
    st.dataframe(show.style.format("{:+.1f}%", na_rep="–", subset=list(PERIODS))
                 .format("{:.1f}%", subset=["Volatility, 1Y (%)"])
                 .background_gradient(cmap="RdYlGn", subset=list(PERIODS), vmin=-40, vmax=40),
                 width="stretch")
    st.caption(_t("Returns over each period (price change). Green = gained, red = lost."))
    with st.container(horizontal=True, gap="small"):
        download_csv(show, "market_snapshot_returns.csv")
        st.download_button(
            _t("Download PDF report"), lambda: rpt.watchlist_report(
                dict(S), close, perf, vol,
                [("Best performer · 1Y", f"{name(best)} {perf.loc[best, '1 Year']:+.1f}%"),
                 ("Weakest performer · 1Y", f"{name(worst)} {perf.loc[worst, '1 Year']:+.1f}%"),
                 ("Most stable", f"{name(calm)} {vol[calm]:.1f}%")]),
            file_name="Hunch_watchlist_report.pdf", mime="application/pdf", icon=":material/picture_as_pdf:",
            on_click="ignore", key="pdf_watchlist")

    # ---------- Animated replay ----------
    st.subheader(_t("Watch the race"))
    race_chart(close, S)
    explain("home_race")

    # ---------- Guide ----------
    st.subheader(_t("How to use this app"))
    g = st.columns(4)
    guide = [
        ("1 · Pick your stocks", "Use the <b>Watchlist</b> in the sidebar. We start with the Nifty heavyweights — add any NSE "
                                 "company or pick a ready-made basket.", None, None),
        ("2 · Learn about a company", "What it does, key numbers, price history, financial track record and the "
                                      "latest news.", "company", "Company Profile"),
        ("3 · Check risk & build a portfolio", "How risky each stock is and the best way to mix them.",
         "portfolio", "Portfolio Builder"),
        ("4 · See forecasts & insights", "Price and volatility forecasts, what classic trading rules say today and "
                                         "an overall score.", "advice", "Learning Insights"),
    ]
    page_objs = st.session_state.get("_pages", {})
    for i, (col, (h, t, target, label)) in enumerate(zip(g, guide)):
        # one equal-height card per step: title and text on top, the action pinned to the bottom
        with col.container(key=f"guide_{i}"):
            num, title = h.split(" · ", 1)
            title, t = _t(title), _t(t)
            st.markdown(f"<div class='ss-step'>{num}</div><div class='ss-guide-title'>{title}</div>"
                        f"<div class='ss-guide-text'>{t}</div>", unsafe_allow_html=True)
            if target and target in page_objs:
                st.page_link(page_objs[target], label=_t(label), icon=":material/arrow_forward:")
            elif target is None:
                st.markdown(f"<div class='ss-guide-hint'>{_t('Open the sidebar')}</div>",
                            unsafe_allow_html=True)
    footer()
