"""
ML Stock Predictor: can machine learning predict tomorrow's direction of
Bandhan, ICICI, Kotak and Axis Bank? Three models compared against a naive
benchmark, with a chronological train/test split and a trading backtest.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import t as _t

from modules.common import (learning_notice, explain, BANK_COLORS, data_or_stop, download_csv, footer, header, ink, name, NEUTRAL,
                            rf_input, show_technical, stocks, style, technical)
from utils import stock_ml_engine as sme

MODEL_COLORS = {"Logistic Regression": "#257de0", "Decision Tree": "#f47230", "Random Forest": "#00b894"}


_ML_FACTORS = ["^NSEI", "INR=X", "BZ=F", "^INDIAVIX"]


@st.cache_data(show_spinner=False, max_entries=64)
def run_one(close_t, volume_t, t, test_share, rf, cost):
    """Train and test the models for one stock. Cached per stock, so adding a stock trains only that one."""
    r = sme.run(close_t, volume_t, t, test_share, rf, cost)
    out = {k: v for k, v in r.items() if k != "models"}
    out["models"] = {m: {k: v for k, v in d.items() if k != "model"} for m, d in r["models"].items()}
    return out


def run_all(close, volume, tickers, test_share, rf, cost):
    """Same results as training every stock in one go: each stock only uses its own prices and the market factors."""
    out = {}
    bar = None
    for i, t in enumerate(tickers):
        cols = [t] + [c for c in _ML_FACTORS if c in close]
        args = (close[cols], volume[[t]] if t in volume else volume[[]], t, test_share, rf, cost)
        if bar is None:
            bar = st.progress(0.0, text=f"Training models for {name(t)} (1 of {len(tickers)})…")
        bar.progress(i / len(tickers), text=f"Training models for {name(t)} ({i + 1} of {len(tickers)})…")
        out[t] = run_one(*args)
    if bar is not None:
        bar.empty()
    return out


def render():
    header("ML Experiment",
           "Can machine learning predict whether a share price will rise **tomorrow**? "
           "Logistic Regression, Decision Tree and Random Forest, tested on unseen recent data.", page="ml")
    learning_notice()
    close, volume = data_or_stop()

    # ============================================================
    # ########## MAKE CHANGES HERE: ML SETTINGS ##########
    # ============================================================
    c1, c2, c3 = st.columns(3)
    test_share = c1.slider("Test period (share of most recent data)", 0.1, 0.4, 0.2, 0.05)
    rf = rf_input("sml_rf")
    cost = c3.number_input(_t("Cost per trade (bps)"), 0.0, 100.0, 10.0, 1.0, key="sml_cost")
    # ============================================================
    # ########## END CUSTOMIZATION ZONE ##########
    # ============================================================

    BANKS = stocks()
    res = run_all(close, volume, tuple(BANKS), test_share, rf, cost)
    any_r = next(iter(res.values()))
    st.caption(f"Training: {any_r['train_period'][0]:%d-%b-%Y} → {any_r['train_period'][1]:%d-%b-%Y} "
               f"({any_r['n_train']} days) · Test: {any_r['test_period'][0]:%d-%b-%Y} → "
               f"{any_r['test_period'][1]:%d-%b-%Y} ({any_r['n_test']} days). Chronological split — no shuffling, "
               "so the models never see the future.")

    with st.expander(_t("Features used (all known at today's close)")):
        st.write(", ".join(sme.FEATURE_LABELS.values()))
        st.markdown(_t("**Target:** 1 if tomorrow's return > 0, else 0. **Trading rule:** hold the stock tomorrow "
                    "if the model's P(up) ≥ 50%, otherwise stay in cash."))

    # --- Summary across banks ---
    st.subheader(_t("1 · Do the models beat a coin toss?"))
    rows = []
    for t, r in res.items():
        tab = r["table"]
        ml = tab.drop("Naive: always predict 'up'")
        best = ml["AUC"].astype(float).idxmax()
        rows.append({"Stock": name(t), "Best model (by AUC)": best,
                     "Test AUC": tab.loc[best, "AUC"], "Time-series CV AUC": tab.loc[best, "Time-series CV AUC"],
                     "Test accuracy": tab.loc[best, "Accuracy"],
                     "'Up' days in test": r["up_share_test"],
                     "ML strategy return (%)": tab.loc[best, "Strategy return (%)"],
                     "Buy & hold return (%)": tab.loc["Naive: always predict 'up'", "Strategy return (%)"],
                     "Verdict": "Weak edge" if tab.loc[best, "AUC"] >= 0.55 else "≈ Coin toss"})
    summary = pd.DataFrame(rows).set_index("Stock")
    st.dataframe(summary.style.format({c: "{:.3f}" for c in ["Test AUC", "Time-series CV AUC", "Test accuracy", "'Up' days in test"]}
                                      | {c: "{:.1f}" for c in ["ML strategy return (%)", "Buy & hold return (%)"]}),
                 width="stretch")
    download_csv(summary, "ml_stock_predictor_summary.csv")
    st.info(_t("**How to read this:** an AUC of 0.50 means no better than random guessing. Daily stock direction is very "
            "hard to predict because prices quickly absorb public information (the *efficient market hypothesis*). "
            "An AUC that is high on the test set but near 0.50 in time-series cross-validation is likely luck, not skill."))

    # --- Deep dive ---
    st.subheader(_t("2 · Stock deep-dive"))
    bank = st.selectbox(_t("Stock"), list(BANKS), format_func=name, key="sml_bank")
    r = res[bank]
    st.dataframe(r["table"].drop(columns=["TP", "FN", "FP", "TN"], errors="ignore").style.format(precision=3)
                 .highlight_max(subset=["AUC"], color="#d6ecff"), width="stretch")
    download_csv(r["table"], f"ml_predictor_{name(bank).replace(' ', '_')}.csv")

    c1, c2 = st.columns(2)
    fig = go.Figure()
    for m, d in r["models"].items():
        fig.add_trace(go.Scatter(x=d["wealth"].index, y=d["wealth"], name=m, mode="lines",
                                 line=dict(color=MODEL_COLORS[m], width=2)))
    fig.add_trace(go.Scatter(x=r["bh_wealth"].index, y=r["bh_wealth"], name="Buy & hold", mode="lines",
                             line=dict(color=ink(), width=2, dash="dot")))
    fig.update_layout(title=f"{name(bank)} — ML rule vs buy & hold")
    c1.plotly_chart(style(fig, 400, "Value of ₹1"), width="stretch")

    imp = r["importance"].sort_values().tail(10)
    fig = go.Figure(go.Bar(x=imp.values, y=imp.index, orientation="h", marker_color=BANK_COLORS[bank]))
    fig.update_layout(title="Random Forest — most useful features", hovermode="closest")
    c2.plotly_chart(style(fig, 400), width="stretch")
    explain("ml_equity")
    explain("ml_features")

    # --- Tomorrow's call ---
    st.subheader(_t("3 · Model view for the next trading day"))
    st.caption(f"Based on features at the close of {r['latest_date']:%d-%b-%Y}.")
    cols = st.columns(3)
    for col, (m, d) in zip(cols, r["models"].items()):
        p = d["p_up_tomorrow"]
        col.metric(f"{m} — probability of a rise", f"{p:.0%}")
        if p >= 0.55:
            col.markdown(_t(":green-background[▲ Bullish]"))
        elif p <= 0.45:
            col.markdown(_t(":red-background[▼ Bearish]"))
        else:
            col.markdown(_t(":gray-background[● Neutral (45–55%)]"))
    st.warning(_t("Given the near-random test AUCs above, treat these probabilities as weak signals, not forecasts."))

    st.subheader(_t("4 · What this means for investors"))
    st.markdown(
        _t("- **Short-term timing with ML adds little:** for most stocks the models do not beat a coin toss out of "
        "sample, and after costs the ML trading rule usually trails buy-and-hold.\n"
        "- **Why:** prices react to new information within minutes, so yesterday's numbers carry very little "
        "about tomorrow (the *efficient market hypothesis*).\n"
        "- **So:** use this app to choose *which* stocks to own and how to mix them (Risk & Returns, Portfolio "
        "Builder, Forecasts), and treat daily ML signals as one input, not a decision."))
    footer()
