"""About: the team, contact details, methods and data sources."""
from pathlib import Path

import streamlit as st

from utils.i18n import t as _t

from modules.common import (footer, header, PRIMARY)
from utils.config import APP_NAME, COURSE, GITHUB_URL, GROUP_MEMBERS, GROUP_NAME, MENTOR, SCHOOL


# ============================================================
# ########## MAKE CHANGES HERE: LINKEDIN PROFILES ##########
# ============================================================
# Paste each full LinkedIn link between the quotes. Leave "" to hide that person's button.
LINKEDIN = {
    "Arpita Garg": "https://www.linkedin.com/in/arpitagarg/",
    "Aarushi Chand": "https://www.linkedin.com/in/aarushichand/",
    "Preethi Jain": "https://www.linkedin.com/in/preethipjain/",
    "Sunayana K": "https://www.linkedin.com/in/sunayanakanzal/",
    "Gayathri Prakash": "https://www.linkedin.com/in/gayathri-prakash-440579281/",
}
# ============================================================
# ########## END CUSTOMIZATION ZONE ##########
# ============================================================

LINKEDIN_ICON = ("<svg width='14' height='14' viewBox='0 0 24 24' fill='white' style='vertical-align:-2px'>"
                 "<path d='M4.98 3.5C4.98 4.88 3.87 6 2.5 6S0 4.88 0 3.5 1.12 1 2.5 1s2.48 1.12 2.48 2.5zM.22 8h4.56v14H.22V8zm7.5 "
                 "0h4.37v1.92h.06c.61-1.15 2.1-2.37 4.32-2.37 4.62 0 5.47 3.04 5.47 6.99V22h-4.56v-6.2c0-1.48-.03-3.38-2.06-3.38"
                 "-2.06 0-2.38 1.61-2.38 3.27V22H7.72V8z'/></svg>")


def _linkedin_button(member: str) -> str:
    url = LINKEDIN.get(member, "").strip()
    if not url:
        return ""
    if not url.startswith("http"):
        url = "https://" + url
    return (f"<div style='margin-top:10px'><a href='{url}' target='_blank' rel='noopener' "
            f"style='display:inline-block;background:#0A66C2;color:white;text-decoration:none;font-size:.85rem;"
            f"font-weight:600;padding:5px 12px;border-radius:8px'>{LINKEDIN_ICON}&nbsp; LinkedIn</a></div>")


LOGO = Path(__file__).resolve().parent.parent / "assets" / "nmims_bengaluru.png"


def render():
    if LOGO.exists():
        c1, c2, c3 = st.columns([1, 1.2, 1])
        with c2:
            st.image(str(LOGO), width="stretch")
    header(f"About {APP_NAME}", "Who built this app, how it works and where the data comes from.")

    st.markdown(f"""<div class='ss-card'>
    <h4>Our mission</h4>
    {APP_NAME} helps everyday investors research Indian stocks the way professionals do — company profiles,
    risk, portfolio construction, forecasts and trading signals — explained in plain language. We built it as
    our {COURSE} project at <b>{SCHOOL}</b> ({GROUP_NAME}).
    </div>""", unsafe_allow_html=True)
    st.write("")

    def _mail(e):
        # wrap long addresses at the @ rather than mid-word
        return (f"<a href='mailto:{e}' style='font-size:.82rem;overflow-wrap:break-word'>"
                f"{e.replace('@', '<wbr>@')}</a>")

    st.subheader(_t("The team"))
    # one CSS grid (not st.columns) so every card is the same height and wraps nicely on phones
    cards = []
    for roll, nm, email in GROUP_MEMBERS:
        initials = "".join(w[0] for w in nm.split()[:2]).upper()
        cards.append(
            "<div class='ss-card ss-member'>"
            f"<div class='ss-avatar' style='background:{PRIMARY}'>{initials}</div>"
            f"<div class='ss-member-name'>{nm}</div>"
            f"<div class='ss-member-meta'>{roll} · {SCHOOL}</div>"
            f"<div class='ss-member-mail'>{_mail(email)}</div>"
            f"<div class='ss-member-link'>{_linkedin_button(nm)}</div></div>")
    st.markdown(f"<div class='ss-team-grid'>{''.join(cards)}</div>", unsafe_allow_html=True)
    st.write("")
    st.caption(f"Faculty mentor: {MENTOR}")

    st.subheader(_t("What's inside"))
    st.markdown(
        _t("| Page | What it tells you | Methods |\n|---|---|---|\n"
        "| Home | Today's prices and recent performance | Returns, volatility |\n"
        "| Company Profile | What the company does, key numbers, price history, news | Yahoo Finance data |\n"
        "| Risk & Returns | How risky each stock is, how they move together and what drives them | Sharpe, Sortino, VaR, drawdown, beta, rolling correlation, CAPM, Fama-French four-factor model |\n"
        "| Compare Two Stocks | Two stocks head to head: is the gap real or luck, and how did they do in market falls? | Paired t-test, Levene test, drawdown episodes, normality tests |\n"
        "| Portfolio Builder | The best way to mix your stocks | Markowitz optimisation, efficient frontier, risk contribution, event study |\n"
        "| Forecasts | Where the price and volatility may go next | ARMA, ARIMA, ARCH, GARCH, GJR-GARCH |\n"
        "| Macro Impact | India's interest rates and inflation, and how stocks react to the market, rupee, oil and fear | ARDL bounds test, Koyck lag, Granger causality |\n"
        "| Signal Lab | What classic trading rules say today | SMA crossover, MACD, RSI, volume; out-of-sample test |\n"
        "| ML Experiment | Can machine learning call tomorrow's move? | Logistic regression, decision tree, random forest |\n"
        "| Learning Insights | One overall score per stock, ranked into thirds | Weighted multi-factor scorecard |\n"
        "| What If I Had Invested | What a lump sum or monthly SIP in a stock or mutual fund would be worth today | CAGR, XIRR |\n"
        "| Sector View | Your sector mix and each stock vs its sector index | Relative return, beta, correlation |\n"
        "| Rule Backtester | Test your own buy/sell rule on history | Moving averages, RSI, MACD, stops; lag-correct backtest |"))

    st.subheader(_t("Data sources"))
    st.markdown(_t("- **Prices, company details, financial statements and news:** Yahoo Finance (through the unofficial `yfinance` tool), "
                "saved once a day. Hunch is free and non-commercial.\n"
                "- **Market factors:** Nifty 50, Nifty Bank, USD/INR, Brent crude, India VIX\n"
                "- **Fama-French factors for India:** IIM Ahmedabad data library (Agarwalla, Jacob & Varma, 2013)\n"
                "- **Interest rates and inflation:** OECD Key Economic Indicators for India\n"
                "- **Mutual fund NAVs:** AMFI, through the free mfapi.in service\n"
                "- **Numbers can be late or wrong.** Check an official source such as the NSE website before relying on any figure."))

    st.subheader(_t("Your privacy"))
    st.markdown(_t("- **No accounts.** Hunch never asks for your name or email, and it does not save what you type.\n"
                "- **Your watchlist, language and theme** live in the page link, so only people you share the link with see them.\n"
                "- **Chat** stays in your browser tab and is gone when you close it.\n"
                "- **Microphone:** your speech is turned into text by Google's speech service. Don't say personal details.\n"
                "- **Hosting:** the app runs on Streamlit Community Cloud, which keeps its own usage statistics."))
    if "<your-username>" not in GITHUB_URL:
        st.markdown(f"**Source code:** [{GITHUB_URL}]({GITHUB_URL})")

    st.warning(_t("**Disclaimer:** This app is for education and research only. It is not investment advice. "
               "Stock prices can go down as well as up; past performance does not guarantee future returns."))
    footer()
