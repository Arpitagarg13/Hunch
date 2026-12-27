import os

import streamlit as st

from modules import (about, algorithmic_trading, ardl, backtester, company, compare, forecast, home, index_view,
                     investor_advice, sectors, what_if,
                     portfolio, risk_returns, stock_ml)
from modules.chat import apply_pending_navigation, chat_launcher
from modules.common import THEMES, inject_css, mode_watch, theme_init, language_picker, settings_menu, share_menu, stock_picker
from utils.i18n import t as _t
from utils.config import APP_NAME, GROUP_NAME, SCHOOL


# ============================================================
# ########## MAKE CHANGES HERE: APPLICATION CONFIGURATION ##########
# ============================================================

st.set_page_config(
    page_title=f"{APP_NAME} | Stock analysis made simple",
    page_icon=":material/trending_up:",
    layout="wide",
    initial_sidebar_state="auto",            # open on desktop, tucked away on phones
)

# ============================================================
# ########## END CUSTOMIZATION ZONE ##########
# ============================================================

theme_init()                              # backup copy, then ?theme= in the link, then Hunch Classic
# "Explain charts" and "Show technical details" start switched on; visitors can turn them off in Settings.
st.session_state.setdefault("explain_charts", True)
st.session_state.setdefault("show_technical", True)
inject_css()
_assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
_slug = st.session_state["ui_theme"].lower().replace(" ", "_")
_logo = os.path.join(_assets, f"logo_{_slug}.svg")
_icon = os.path.join(_assets, f"icon_{_slug}.svg")
if not os.path.exists(_logo):
    _logo, _icon = os.path.join(_assets, "logo.svg"), os.path.join(_assets, "icon.svg")
st.logo(_logo, size="large", icon_image=_icon)

# ============================================================
# ########## MAKE CHANGES HERE: PAGE NAVIGATION ##########
# ============================================================

pages = {
    # Beginners follow "Start here" top to bottom; the other groups go deeper.
    _t("Start here"): [
        st.Page(home.render, title=_t("Home"), icon=":material/home:", url_path="home", default=True),
        st.Page(company.render, title=_t("Company Profile"), icon=":material/apartment:", url_path="company"),
        st.Page(what_if.render, title=_t("What If I Had Invested"), icon=":material/savings:", url_path="what-if"),
        st.Page(compare.render, title=_t("Compare Two Stocks"), icon=":material/compare_arrows:", url_path="compare"),
    ],
    _t("Go deeper"): [
        st.Page(index_view.render, title=_t("Market Indices"), icon=":material/monitoring:", url_path="indices"),
        st.Page(risk_returns.render, title=_t("Risk & Returns"), icon=":material/balance:", url_path="risk"),
        st.Page(portfolio.render, title=_t("Portfolio Builder"), icon=":material/pie_chart:", url_path="portfolio"),
        st.Page(sectors.render, title=_t("Sector View"), icon=":material/category:", url_path="sectors"),
        st.Page(ardl.render, title=_t("Macro Impact"), icon=":material/public:", url_path="macro"),
    ],
    _t("Advanced labs"): [
        st.Page(forecast.render, title=_t("Forecasts"), icon=":material/insights:", url_path="forecasts"),
        st.Page(algorithmic_trading.render, title=_t("Signal Lab"), icon=":material/candlestick_chart:", url_path="signals"),
        st.Page(backtester.render, title=_t("Rule Backtester"), icon=":material/science:", url_path="backtest"),
        st.Page(stock_ml.render, title=_t("ML Experiment"), icon=":material/smart_toy:", url_path="ml"),
        st.Page(investor_advice.render, title=_t("Learning Insights"), icon=":material/lightbulb:", url_path="advice"),
    ],
    _t("About"): [
        st.Page(about.render, title=_t("About Us"), icon=":material/groups:", url_path="about"),
    ],
}

# ============================================================
# ########## END CUSTOMIZATION ZONE ##########
# ============================================================

nav = st.navigation(pages, position="sidebar", expanded=True)
st.session_state["_pages"] = {pg.url_path: pg for group in pages.values() for pg in group}

st.session_state["_current_page"] = nav.url_path
language_picker()
stock_picker()
share_slot = st.sidebar.container()          # filled after the page runs, so the link includes its choices
settings_menu(THEMES)
mode_watch()
apply_pending_navigation(st.session_state["_pages"], nav.url_path)   # the assistant asked to open a page

chat_launcher()                              # floating "Ask Hunch" button (fixed position, any page)
nav.run()
share_menu(share_slot)
