"""
India's economy at a glance (interest rates and inflation, from FRED) and how stocks fared as rates moved;
then the short-run and long-run dependency of stock prices on economic factors:
ARDL with error-correction (bounds test), estimated separately on
1-year and 5-year data, plus the Koyck distributed-lag model and Granger causality.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import t as _t

from modules.common import (explain, BANK_COLORS, data_or_stop, download_csv, empty_state, footer, header, name,
                            show_technical, stocks, style, technical, T)
from utils.research_data import load_macro
from utils.config import FACTORS
from utils.data import aligned_factors, simple_returns, slice_window
from utils import ardl_engine as ae


@st.cache_data(show_spinner="Estimating ARDL models (lag selection by AIC)…")
def run_ardl(data: pd.DataFrame, bank: str, factors: tuple, years: int, maxlag: int, maxorder: int):
    d = np.log(slice_window(data, years))
    ardl_res, uecm_res = ae.fit_ardl(d[bank], d[list(factors)], maxlag, maxorder)
    s = ae.summarise_ardl(ardl_res, uecm_res, name(bank))
    s["ardl_summary"] = str(ardl_res.summary())
    s["uecm_summary"] = str(uecm_res.summary())
    s["n"] = int(ardl_res.nobs)
    return s


def render():
    header("Macro Impact",
           "How does a company's share price react to the market, the rupee, oil prices and investor fear? "
           "Measured with an ARDL (Autoregressive Distributed Lag) model on **1-year** and **5-year** data.", page="macro")
    close, _ = data_or_stop()
    S = stocks()
    _economy_section(close, S)
    st.subheader(_t("How each stock reacts to the market, rupee, oil and fear"))
    data = aligned_factors(close, S)

    # ============================================================
    # ########## MAKE CHANGES HERE: ARDL SETTINGS ##########
    # ============================================================
    c1, c2, c3, c4 = st.columns([1.3, 2.5, 0.8, 0.8])
    bank = c1.selectbox(_t("Company"), list(S), format_func=name, key="ardl_bank")
    default_f = ["^NSEI", "INR=X", "BZ=F", "^INDIAVIX"]
    factors = c2.multiselect(_t("Explanatory factors"), list(FACTORS), default=default_f,
                             format_func=lambda f: FACTORS[f], key="ardl_f")
    maxlag = c3.number_input(_t("Max lag of price"), 1, 10, 4, key="ardl_p")
    maxorder = c4.number_input(_t("Max lag of factors"), 1, 6, 3, key="ardl_q")
    # ============================================================
    # ########## END CUSTOMIZATION ZONE ##########
    # ============================================================
    if not factors:
        st.warning(_t("Select at least one factor."))
        st.stop()
    st.caption(_t("Nifty Bank is left out by default: large banks are part of that index, so using it would "
               "partly explain a stock with itself."))

    if show_technical():
      with technical("Model specification"):
        st.latex(r"\ln P_t = c + \sum_{i=1}^{p}\phi_i \ln P_{t-i} + \sum_{k}\sum_{j=0}^{q_k}\beta_{kj}\ln X_{k,t-j} + \varepsilon_t")
        st.latex(r"\Delta\ln P_t = c + \alpha\,(\ln P_{t-1} - \theta' \ln X_{t-1}) + \sum \gamma_i \Delta\ln P_{t-i} + \sum \delta_{kj}\Delta\ln X_{k,t-j} + \varepsilon_t")
        st.markdown(_t("- **δ** (short-run): immediate elasticity of the stock price to a factor change.\n"
                    "- **θ** (long-run): equilibrium elasticity.\n"
                    "- **α** (speed of adjustment): must be negative and significant; "
                    "share of a deviation from equilibrium corrected each day.\n"
                    "- **Bounds test** (Pesaran–Shin–Smith, case 3): F above the I(1) bound ⇒ cointegration."))

    # --- Unit roots (technical) ---
    adf = ae.adf_table(np.log(slice_window(data, 5)[[bank, *factors]]))
    adf.index = [name(i) if i in S else FACTORS[i] for i in adf.index]
    if (adf["Order of integration"] == "I(2)?").any():
        st.warning(_t("A series looks I(2) — ARDL bounds testing is not valid for it; drop that factor."))
    if show_technical():
        with technical("Stationarity check (ADF unit-root tests)"):
            st.dataframe(adf.style.format({c: "{:.3f}" for c in adf.columns if c != "Order of integration"}),
                         width="stretch")
            st.caption(_t("ARDL bounds testing needs every series to be I(0) or I(1), never I(2)."))

    # --- 1Y vs 5Y ---
    st.subheader(_t("Results: last 1 year vs last 5 years"))
    res = {lab: run_ardl(data, bank, tuple(factors), yrs, int(maxlag), int(maxorder))
           for lab, yrs in [("1 Year", 1), ("5 Years", 5)]}

    # ---------- Plain-language sensitivity ----------
    rows = []
    for lab, r in res.items():
        sr_ = r["short_run"]
        for f in factors:
            key = f"D.{f}.L0"
            if key in sr_.index:
                rows.append({"Window": lab, "Factor": FACTORS[f], "Effect of a 1% move (%)": sr_.loc[key, "Coefficient"],
                             "p-value": sr_.loc[key, "p-value"]})
    sens = pd.DataFrame(rows)
    if not sens.empty:
        fig = go.Figure()
        for lab, colr in zip(["1 Year", "5 Years"], ["#9ec5f0", BANK_COLORS[bank]]):
            d_ = sens[sens["Window"] == lab]
            fig.add_trace(go.Bar(x=d_["Factor"], y=d_["Effect of a 1% move (%)"], name=lab, marker_color=colr,
                                 text=["✓" if p < 0.05 else "" for p in d_["p-value"]], textposition="outside",
                                 hovertemplate="%{x}: %{y:.3f}%<extra>" + lab + "</extra>"))
        fig.update_layout(title=f"Same-day reaction of {name(bank)} to a 1% move in each factor (✓ = statistically significant)",
                          barmode="group", bargap=0.3, hovermode="closest")
        fig.add_hline(y=0, line=dict(color="#9aa3ad", width=1))
        st.plotly_chart(style(fig, 400, "% change in share price"), width="stretch")
        explain("macro_bars")
        five = sens[(sens["Window"] == "5 Years") & (sens["p-value"] < 0.05)]
        if not five.empty:
            lines = [f"- When **{r['Factor']}** moves 1%, {name(bank)} typically moves **{r['Effect of a 1% move (%)']:+.2f}%** the same day."
                     for _, r in five.iterrows()]
            st.markdown("**In plain words (5-year data):**\n" + "\n".join(lines))
        download_csv(sens.set_index(["Window", "Factor"]), f"macro_sensitivity_{name(bank).replace(' ', '_')}.csv")

    r5 = res["5 Years"]
    lr_note = ("a stable long-run link with these factors" if "Cointegrated" in r5["verdict"] else
               "no stable long-run link with these factors — over time the price is driven more by the company itself"
               if "No long-run" in r5["verdict"] else "only weak evidence of a long-run link with these factors")
    st.info(f"**Long run:** on 5-year data {name(bank)} shows {lr_note}. "
            f"When the price drifts away from what the factors imply, about {abs(r5['ect']) * 100:.1f}% of the gap "
            f"closes each day.")

    summary = pd.DataFrame({
        lab: {"Observations": s["n"], "ARDL order (p, q…)": str(s["order"]), "AIC": round(s["aic"], 1),
              "Speed of adjustment α": round(s["ect"], 4), "α p-value": round(s["ect_p"], 4),
              "Half-life of deviation (days)": round(s["half_life"], 1) if np.isfinite(s["half_life"]) else "–",
              "Bounds F-stat": round(s["bounds_F"], 2),
              "5% critical I(0) / I(1)": f"{s['bounds_I0']:.2f} / {s['bounds_I1']:.2f}",
              "Conclusion": s["verdict"]}
        for lab, s in res.items()}).astype(str)
    download_csv(summary, f"ardl_summary_{name(bank).replace(' ', '_')}.csv", "Download ARDL summary (CSV)")

    if show_technical():
        with technical("ARDL bounds test, long-run and short-run coefficients"):
            st.dataframe(summary, width="stretch")
            c1, c2 = st.columns(2)
            lr = pd.DataFrame({lab: s["long_run"] for lab, s in res.items()})
            lr.index = [FACTORS.get(i, i) for i in lr.index]
            fig = go.Figure()
            for lab, colr in zip(lr.columns, ["#9ec5f0", BANK_COLORS[bank]]):
                fig.add_trace(go.Bar(x=lr.index, y=lr[lab], name=lab, marker_color=colr))
            fig.update_layout(title="Long-run elasticities θ", barmode="group", bargap=0.3)
            c1.plotly_chart(style(fig, 360, "Elasticity"), width="stretch")
            sr = pd.concat({lab: s["short_run"] for lab, s in res.items()}, axis=1)
            sr.index = [i.replace("D.", "Δ ") for i in sr.index]
            for f, lab in FACTORS.items():
                sr.index = [i.replace(f, lab) for i in sr.index]
            c2.markdown(_t("**Short-run coefficients δ (Δ log factor)**"))
            c2.dataframe(sr.style.format(precision=4), width="stretch")
            for lab, s in res.items():
                st.markdown(f"**Full regression output — {lab}**")
                st.text(s["ardl_summary"])
                st.text(s["uecm_summary"])

    # --- Koyck ---
    st.subheader(_t("How long does a market move take to fully show up in the price? (Koyck model)"))
    kc1, kc2 = st.columns([1, 3])
    kx = kc1.selectbox(_t("Factor"), list(FACTORS), format_func=lambda f: FACTORS[f],
                       index=list(FACTORS).index("^NSEBANK"), key="koyck_x")
    kwin = kc1.radio(_t("Window"), ["1 Year", "5 Years"], index=1, key="koyck_win")
    d = np.log(slice_window(data, 1 if kwin == "1 Year" else 5))
    k = ae.koyck(d[bank], d[kx])
    kc1.metric(_t("λ (decay)"), f"{k['lambda']:.4f}")
    kc1.metric(_t("Mean lag"), f"{k['mean_lag']:.1f} days" if np.isfinite(k["mean_lag"]) else "–")
    kc1.metric(_t("Median lag"), f"{k['median_lag']:.1f} days" if np.isfinite(k["median_lag"]) else "–")
    kc1.metric(_t("Long-run multiplier"), f"{k['long_run_multiplier']:.3f}")
    fig = go.Figure(go.Bar(x=[f"t-{i}" for i in range(len(k["weights"]))], y=k["weights"],
                           marker_color=BANK_COLORS[bank]))
    fig.update_layout(title=f"Geometrically declining lag weights β₀·λᵏ  (β₀ = {k['b0']:.3f}, R² = {k['r2']:.3f}, DW = {k['dw']:.2f})")
    kc2.plotly_chart(style(fig, 360, "Weight"), width="stretch")
    explain("ardl_koyck")
    kc2.caption(_t("Koyck: yₜ = a(1−λ) + β₀xₜ + λyₜ₋₁. Mean lag = λ/(1−λ); median lag = −ln2/lnλ. "
                "A λ near 1 means past values of X keep influencing the price for a long time. "
                "Note: DW is biased towards 2 when a lagged dependent variable is included."))

    # --- Granger ---
    st.subheader(_t("Which factors help predict the next day's move? (Granger causality)"))
    rets = simple_returns(slice_window(data, 5))
    gt = ae.granger_table(rets[bank], rets[list(FACTORS)])
    gt.index = [FACTORS[i] for i in gt.index]
    st.dataframe(gt.style.format({"p-value": "{:.4f}"}), width="stretch")
    download_csv(gt, f"granger_{name(bank).replace(' ', '_')}.csv")
    st.caption(_t("'Yes' means past moves in the factor help predict the stock's next move beyond its own past."))
    footer()


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def _macro():
    return load_macro()


def _economy_section(close: pd.DataFrame, S):
    """India's interest rates and inflation, and how the watchlist did while rates rose, held or fell."""
    st.subheader(_t("India's economy: interest rates and inflation"))
    M = _macro()
    if M.empty or not {"call_rate", "gsec_10y", "inflation"} <= set(M.columns):
        empty_state("Economy data isn't available yet", "It is added by the daily data refresh.", "query_stats")
        return
    M = M[M.index >= close.index.min() - pd.DateOffset(months=13)]
    last = M.dropna(subset=["call_rate"]).index.max()
    prev = last - pd.DateOffset(years=1)

    def tile(col, label, help_):
        s_ = M[col].dropna()
        now = s_.iloc[-1]
        before = s_[s_.index <= prev]
        delta = f"{now - before.iloc[-1]:+.2f} pts vs a year ago" if len(before) else None
        return label, f"{now:.2f}%", delta, help_
    k = st.columns(3)
    for c, (label, val, delta, help_) in zip(k, [
            tile("call_rate", "Overnight interest rate", "The call money rate banks lend to each other at overnight. "
                 "It closely follows the RBI's repo rate."),
            tile("gsec_10y", "10-year government bond yield", "What the government pays to borrow for 10 years."),
            tile("inflation", "Inflation (consumer prices, yearly)", "RBI's target is 4%, with a 2–6% band.")]):
        c.metric(_t(label), val, delta, delta_color="off", help=_t(help_))

    view = M[M.index >= close.index.min()]
    fig = go.Figure()
    fig.add_hrect(y0=2, y1=6, fillcolor="rgba(46,160,90,0.08)", line_width=0, layer="below",
                  annotation_text="RBI inflation band (2–6%)", annotation_position="top left",
                  annotation_font_size=10)
    for col, lab_, colr in (("call_rate", "Overnight rate (≈ repo rate)", T()["primary2"]),
                            ("gsec_10y", "10-year bond yield", "#E08A1E"), ("inflation", "Inflation", "#D64545")):
        fig.add_trace(go.Scatter(x=view.index, y=view[col], name=lab_, mode="lines", line=dict(width=2.2, color=colr),
                                 hovertemplate="%{y:.2f}%"))
    if "^NSEI" in close:
        nifty = close["^NSEI"].dropna().resample("MS").last()
        nifty = nifty[nifty.index >= view.index.min()]
        fig.add_trace(go.Scatter(x=nifty.index, y=nifty / nifty.iloc[0] * 100, name="Nifty 50 (start = 100, right)",
                                 yaxis="y2", mode="lines", line=dict(width=1.4, color="#8a94a6", dash="dot"),
                                 hovertemplate="%{y:.0f}"))
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, title="Nifty 50 (start = 100)"))
    fig.update_layout(title="Interest rates and inflation in India (monthly)")
    st.plotly_chart(style(fig, 400, "%", movable=False), width="stretch")
    explain("macro_economy")

    # How did stocks do while rates were rising / steady / falling?
    chg = M["call_rate"].diff(3)
    regime = pd.Series(np.where(chg > 0.25, "Rates rising", np.where(chg < -0.25, "Rates falling", "Rates steady")),
                       index=M.index)[chg.notna()]
    cols = [t for t in list(S) + ["^NSEI"] if t in close]
    monthly = close[cols].resample("MS").last().pct_change(fill_method=None)
    joined = monthly.join(regime.rename("regime"), how="inner").dropna(subset=["regime"])
    if len(joined) >= 12:
        st.markdown("**" + _t("How did your stocks do while rates were rising, steady or falling?") + "**")
        groups = [g for g in ("Rates rising", "Rates steady", "Rates falling") if (joined["regime"] == g).any()]
        tab = pd.DataFrame({g: joined[joined["regime"] == g][cols].mean() * 100 for g in groups})
        tab.index = ["Nifty 50" if t == "^NSEI" else name(t) for t in tab.index]
        counts = joined["regime"].value_counts()
        tab.columns = [f"{g} ({counts[g]} months)" for g in groups]
        st.dataframe(tab.style.format("{:+.1f}%").background_gradient(cmap="RdYlGn", axis=None, vmin=-4, vmax=4),
                     width="stretch")
        st.caption(_t("Average monthly return in each kind of month. Rates count as rising or falling when the "
                      "overnight rate moved more than 0.25 percentage points over the previous 3 months. There are "
                      "only a few months in each group, so read this as a description of the past, not a rule."))
    st.caption(_t("Source: OECD Key Economic Indicators for India.") + f" {last:%b %Y}.")

