import os

import streamlit as st

from modules import (about, algorithmic_trading, ardl, backtester, company, forecast, home, index_view,
                     investor_advice, sectors, what_if,
                     portfolio, risk_returns, stock_ml)
from modules.common import THEMES, inject_css, settings_menu, share_menu, stock_picker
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

if "ui_theme" not in st.session_state:
    st.session_state["ui_theme"] = "Hunch Classic"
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
    "Explore": [
        st.Page(home.render, title="Home", icon=":material/home:", url_path="home", default=True),
        st.Page(company.render, title="Company Profile", icon=":material/apartment:", url_path="company"),
        st.Page(index_view.render, title="Market Indices", icon=":material/monitoring:", url_path="indices"),
        st.Page(what_if.render, title="What If I Had Invested", icon=":material/savings:", url_path="what-if"),
    ],
    "Analyse": [
        st.Page(risk_returns.render, title="Risk & Returns", icon=":material/balance:", url_path="risk"),
        st.Page(portfolio.render, title="Portfolio Builder", icon=":material/pie_chart:", url_path="portfolio"),
        st.Page(forecast.render, title="Forecasts", icon=":material/insights:", url_path="forecasts"),
        st.Page(ardl.render, title="Macro Impact", icon=":material/public:", url_path="macro"),
        st.Page(sectors.render, title="Sector View", icon=":material/category:", url_path="sectors"),
    ],
    "Act": [
        st.Page(algorithmic_trading.render, title="Trading Signals", icon=":material/candlestick_chart:", url_path="signals"),
        st.Page(backtester.render, title="Rule Backtester", icon=":material/science:", url_path="backtest"),
        st.Page(stock_ml.render, title="ML Predictor", icon=":material/smart_toy:", url_path="ml"),
        st.Page(investor_advice.render, title="Investor Advice", icon=":material/lightbulb:", url_path="advice"),
    ],
    "About": [
        st.Page(about.render, title="About Us", icon=":material/groups:", url_path="about"),
    ],
}

# ============================================================
# ########## END CUSTOMIZATION ZONE ##########
# ============================================================

nav = st.navigation(pages, position="sidebar", expanded=True)
st.session_state["_pages"] = {pg.url_path: pg for group in pages.values() for pg in group}

st.session_state["_current_page"] = nav.url_path
stock_picker()
share_slot = st.sidebar.container()          # filled after the page runs, so the link includes its choices
settings_menu(THEMES)

nav.run()
share_menu(share_slot)
