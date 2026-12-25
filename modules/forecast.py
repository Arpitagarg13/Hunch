"""
Forecasts: ARMA / ARIMA price forecasts and ARCH / GARCH volatility models,
presented in plain language first, with full diagnostics for analysts.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import t as _t

from modules.common import (learning_notice, explain, color, data_or_stop, download_csv, footer, header, ink, name, show_technical,
                            stocks, style, technical, window_selector)
from utils.data import slice_window
from utils import forecast_engine as fe


@st.cache_data(show_spinner="Fitting ARMA / ARIMA models…")
def run_arima(series: pd.Series, horizon: int):
    lp = np.log(series.dropna())
    return fe.stationarity(lp), fe.fit_arma_returns(lp), fe.fit_arima_price(lp, horizon)


@st.cache_data(show_spinner="Fitting ARCH / GARCH models…")
def run_vol(series: pd.Series, horizon: int):
    return fe.fit_vol_models(np.log(series.dropna()), horizon)


def render():
    header("Forecasts", "Where could the price go next month, and how bumpy might the ride be? "
           "Built with ARMA/ARIMA (price) and ARCH/GARCH (volatility) models.", page="forecasts")
    learning_notice()
    close, _ = data_or_stop()
    S = stocks()
    c1, c2, c3 = st.columns([1.3, 2, 1])
    t = c1.selectbox(_t("Company"), list(S), format_func=name, key="fc_ticker")
    with c2:
        label, years = window_selector("fc_win", "5 Years")
    horizon = c3.select_slider("Forecast horizon (trading days)", [10, 20, 30, 60], 30, key="fc_h")
    px = slice_window(close[t].dropna(), years)
    if len(px) < 120:
        st.warning(_t("Not enough history for reliable models — choose a longer period."))
        st.stop()

    st_res, arma, arima = run_arima(px, horizon)
    vol = run_vol(px, horizon)
    fc = arima["forecast"]
    last = px.iloc[-1]
    end = fc.iloc[-1]

    # ---------- Plain-language summary ----------
    k = st.columns(4)
    k[0].metric(_t("Price today"), f"₹{last:,.2f}")
    k[1].metric(f"Expected in {horizon} trading days", f"₹{end['Forecast']:,.2f}", f"{end['Forecast'] / last - 1:+.1%}")
    k[2].metric(_t("Likely range (80%)"), f"₹{end['Low 80%']:,.0f} – ₹{end['High 80%']:,.0f}")
    k[3].metric(_t("Expected volatility (next month)"), f"{vol['forecast_vol'].mean():.1f}%",
                f"{vol['forecast_vol'].mean() - vol['avg_vol']:+.1f} pts vs usual", delta_color="inverse")
    st.info(f"**What this means:** the ARIMA model's central estimate for {name(t)} is close to today's price "
            f"({end['Forecast'] / last - 1:+.1%}), but the 80% range is wide — from "
            f"₹{end['Low 80%']:,.0f} to ₹{end['High 80%']:,.0f}. Statistical models capture trends and noise, "
            "not news, so use the range as a guide to risk rather than a price target.")

    # ---------- Fan chart ----------
    hist = px.iloc[-min(len(px), 180):]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist.index, y=hist, name="Actual price", mode="lines",
                             line=dict(color=color(t), width=2.2)))
    fig.add_trace(go.Scatter(x=list(fc.index) + list(fc.index[::-1]),
                             y=list(fc["High 95%"]) + list(fc["Low 95%"][::-1]), fill="toself",
                             fillcolor="rgba(37,125,224,0.10)", line=dict(width=0), name="95% range",
                             hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=list(fc.index) + list(fc.index[::-1]),
                             y=list(fc["High 80%"]) + list(fc["Low 80%"][::-1]), fill="toself",
                             fillcolor="rgba(37,125,224,0.22)", line=dict(width=0), name="80% range",
                             hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=fc.index, y=fc["Forecast"], name="Forecast", mode="lines",
                             line=dict(color=ink(), width=2, dash="dash"), hovertemplate="₹%{y:,.2f}"))
    fig.update_layout(title=f"{name(t)} — ARIMA{arima['order']} price forecast")
    st.plotly_chart(style(fig, 450, "₹"), width="stretch")
    explain("forecast_price")
    download_csv(fc.round(2), f"price_forecast_{name(t).replace(' ', '_')}.csv")

    # ---------- Volatility ----------
    st.subheader(_t("How volatile is it — and is calm or storm ahead?"))
    v1, v2 = st.columns([3, 2])
    fig = go.Figure()
    cv = vol["cond_vol"][vol["best"]].iloc[-min(len(px), 500):]
    fig.add_trace(go.Scatter(x=cv.index, y=cv, name=f"{vol['best']} volatility", mode="lines",
                             line=dict(color=color(t), width=2)))
    fig.add_trace(go.Scatter(x=vol["forecast_vol"].index, y=vol["forecast_vol"], name="Forecast", mode="lines",
                             line=dict(color=ink(), width=2, dash="dash")))
    fig.add_hline(y=vol["avg_vol"], line=dict(color="#9aa3ad", dash="dot", width=1),
                  annotation_text="long-run average", annotation_position="top left")
    fig.update_layout(title="Daily volatility (annualised, %) from the best ARCH/GARCH model")
    v1.plotly_chart(style(fig, 400, "Volatility (%)"), width="stretch")
    explain("forecast_vol")
    best = vol["table"].loc[vol["best"]]
    with v2:
        st.markdown(f"**Best model (lowest AIC): {vol['best']}**")
        pers = best["Persistence"]
        hl = best["Shock half-life (days)"]
        clustering = (f"- **Volatility clustering:** "
                      f"{'yes' if arma['arch_lm_p'] < 0.05 else 'weak / not significant'} "
                      f"(ARCH-LM test p = {arma['arch_lm_p']:.3f}). Calm and stormy periods "
                      f"{'tend to bunch together' if arma['arch_lm_p'] < 0.05 else 'do not bunch strongly'}.")
        persistence = (f"- **Persistence:** {pers:.2f} — a shock to volatility fades by half in about "
                       f"**{hl:.0f} trading days**." if np.isfinite(hl) else f"- **Persistence:** {pers:.2f}.")
        st.markdown(clustering + "\n" + persistence)
        g = best.get("γ (leverage)")
        if pd.notna(g):
            st.markdown(f"- **Leverage effect (γ = {g:.3f}):** "
                        + ("bad news raises volatility more than good news." if g > 0 else
                           "no extra volatility after bad news."))

    # ---------- Model comparison ----------
    st.subheader(_t("Which volatility model fits best?"))
    st.dataframe(vol["table"].style.format(precision=3).highlight_min(subset=["AIC", "BIC"], color="#d6ecff"),
                 width="stretch")
    st.caption(_t("ARCH(1): today's volatility depends on yesterday's shock. GARCH(1,1): also on yesterday's volatility "
               "(captures persistence). GJR-GARCH: adds a leverage term for falls. Lower AIC/BIC = better fit."))
    download_csv(vol["table"], f"arch_garch_comparison_{name(t).replace(' ', '_')}.csv")

    # ---------- Technical ----------
    if show_technical():
        with technical("ARMA / ARIMA diagnostics (Box–Jenkins)"):
            st.markdown(f"**Stationarity (ADF):** log price p = {st_res['price_p']:.3f} "
                        f"({'stationary' if st_res['price_p'] < 0.05 else 'non-stationary → difference once, d = 1'}); "
                        f"returns p = {st_res['return_p']:.3f} (stationary).")
            a, b = st.columns(2)
            lags = list(range(len(arma["acf"])))
            band = 1.96 / np.sqrt(arma["n"])
            for col, series, ttl in [(a, arma["acf"], "ACF of returns"), (b, arma["pacf"], "PACF of returns")]:
                f2 = go.Figure(go.Bar(x=lags[1:], y=series[1:], marker_color="#257de0"))
                f2.add_hline(y=band, line=dict(dash="dash", color="#9aa3ad"))
                f2.add_hline(y=-band, line=dict(dash="dash", color="#9aa3ad"))
                f2.update_layout(title=ttl, hovermode="closest")
                col.plotly_chart(style(f2, 300, None, "Lag"), width="stretch")
            st.markdown(f"**ARMA on daily returns:** order {arma['order'][::2]} chosen by AIC · "
                        f"Ljung–Box(10) p on residuals = {arma['ljungbox_p']:.3f} "
                        f"({'no remaining autocorrelation ✓' if arma['ljungbox_p'] > 0.05 else 'some autocorrelation left'})")
            st.dataframe(arma["grid"].head(6).style.format(precision=2), width="stretch")
            st.markdown(f"**ARIMA on log price:** ARIMA{arima['order']} with drift · Ljung–Box(10) p = "
                        f"{arima['ljungbox_p']:.3f}")
            st.text(arima["summary"])
        with technical("Best ARCH/GARCH model output"):
            st.text(vol["summary"])
    footer()
