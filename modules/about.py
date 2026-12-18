"""About: the team, contact details, methods and data sources."""
import streamlit as st

from modules.common import PRIMARY, footer, header
from utils.config import APP_NAME, COURSE, GITHUB_URL, GROUP_MEMBERS, GROUP_NAME, MENTOR, SCHOOL


def render():
    header(f"👥 About {APP_NAME}", "Who built this app, how it works and where the data comes from.")

    st.markdown(f"""<div class='ss-card'>
    <h4>Our mission</h4>
    {APP_NAME} helps everyday investors research Indian stocks the way professionals do — company profiles,
    risk, portfolio construction, forecasts and trading signals — explained in plain language. It started as
    our {COURSE} project at <b>{SCHOOL}</b> ({GROUP_NAME}), under the mentorship of <b>{MENTOR}</b>.
    </div>""", unsafe_allow_html=True)
    st.write("")

    st.subheader("The team")
    cols = st.columns(len(GROUP_MEMBERS))
    for col, (roll, nm, email) in zip(cols, GROUP_MEMBERS):
        initials = "".join(w[0] for w in nm.split()[:2]).upper()
        col.markdown(f"""<div class='ss-card' style='text-align:center'>
        <div style='width:56px;height:56px;border-radius:50%;background:{PRIMARY};color:white;font-weight:700;
        font-size:1.2rem;display:flex;align-items:center;justify-content:center;margin:0 auto 8px'>{initials}</div>
        <b>{nm}</b><br><span style='color:#6b7280;font-size:.85rem'>{roll} · {SCHOOL}</span><br>
        <a href='mailto:{email}' style='font-size:.85rem'>{email}</a></div>""", unsafe_allow_html=True)
    st.write("")
    st.markdown(f"**Mentor:** {MENTOR} · **Institution:** {SCHOOL}")

    st.subheader("What's inside")
    st.markdown(
        "| Page | What it tells you | Methods |\n|---|---|---|\n"
        "| Home | Today's prices and recent performance | Returns, volatility |\n"
        "| Company Profile | What the company does, key numbers, price history, news | Yahoo Finance data, Bloomberg fundamentals |\n"
        "| Risk & Returns | How risky each stock is and how they move together | Sharpe, Sortino, VaR, drawdown, beta, rolling correlation |\n"
        "| Portfolio Builder | The best way to mix your stocks | Markowitz optimisation, efficient frontier, risk contribution, event study |\n"
        "| Forecasts | Where the price and volatility may go next | ARMA, ARIMA, ARCH, GARCH, GJR-GARCH |\n"
        "| Macro Impact | How stocks react to the market, rupee, oil and fear | ARDL bounds test, Koyck lag, Granger causality |\n"
        "| Trading Signals | What classic trading rules say today | SMA crossover, MACD, RSI, volume; out-of-sample test |\n"
        "| ML Predictor | Can machine learning call tomorrow's move? | Logistic regression, decision tree, random forest |\n"
        "| Investor Advice | One score and a recommendation per stock | Weighted multi-factor scorecard |")

    st.subheader("Data sources")
    st.markdown("- **Prices, company details and news:** Yahoo Finance (via `yfinance`), updated daily\n"
                "- **10-year bank fundamentals:** Bloomberg Terminal (collected by the team)\n"
                "- **Market factors:** Nifty 50, Nifty Bank, USD/INR, Brent crude, India VIX")
    if "<your-username>" not in GITHUB_URL:
        st.markdown(f"**Source code:** [{GITHUB_URL}]({GITHUB_URL})")

    st.warning("**Disclaimer:** This app is for education and research only. It is not investment advice. "
               "Stock prices can go down as well as up; past performance does not guarantee future returns.")
    footer()
