import os

import streamlit as st

from modules import (about, index_view, algorithmic_trading, ardl, company, forecast, home, investor_advice,
                     portfolio, risk_returns, stock_ml)
from modules.common import THEMES, inject_css, stock_picker
from utils.config import APP_NAME, GROUP_NAME, SCHOOL


# ============================================================
# ########## MAKE CHANGES HERE: APPLICATION CONFIGURATION ##########
# ============================================================

st.set_page_config(
    page_title=f"{APP_NAME} | Stock analysis made simple",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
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
        st.Page(home.render, title="Home", icon="🏠", url_path="home", default=True),
        st.Page(company.render, title="Company Profile", icon="🏢", url_path="company"),
        st.Page(index_view.render, title="Market Indices", icon="📊", url_path="indices"),
    ],
    "Analyse": [
        st.Page(risk_returns.render, title="Risk & Returns", icon="⚖️", url_path="risk"),
        st.Page(portfolio.render, title="Portfolio Builder", icon="🥧", url_path="portfolio"),
        st.Page(forecast.render, title="Forecasts", icon="🔮", url_path="forecasts"),
        st.Page(ardl.render, title="Macro Impact", icon="🌐", url_path="macro"),
    ],
    "Act": [
        st.Page(algorithmic_trading.render, title="Trading Signals", icon="🚦", url_path="signals"),
        st.Page(stock_ml.render, title="ML Predictor", icon="🤖", url_path="ml"),
        st.Page(investor_advice.render, title="Investor Advice", icon="💡", url_path="advice"),
    ],
    "About": [
        st.Page(about.render, title="About Us", icon="👥", url_path="about"),
    ],
}

# ============================================================
# ########## END CUSTOMIZATION ZONE ##########
# ============================================================

nav = st.navigation(pages, position="sidebar", expanded=True)
st.session_state["_pages"] = {pg.url_path: pg for group in pages.values() for pg in group}

stock_picker()
st.sidebar.divider()
st.sidebar.selectbox("🎨 Theme", list(THEMES), key="ui_theme",
                     help="Colour style of the app. Dark mode follows your device setting, or switch it "
                          "from the ⋮ menu (top right) → Settings.")
st.sidebar.toggle("Show technical details", key="show_technical",
                  help="Reveal model diagnostics, regression output and full statistics (for analysts).")
st.sidebar.toggle("Offline mode (use saved data)", key="offline_mode",
                  help="Use the saved price snapshot instead of downloading live data.")
if st.sidebar.button("🔄 Refresh market data"):
    st.cache_data.clear()
    st.rerun()

nav.run()
