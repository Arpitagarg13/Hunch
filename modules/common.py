"""
Shared UI helpers: stock picker, cached data loading, look & feel,
consistent Plotly styling, and the "technical details" switch that keeps
analyst-level output out of the way of everyday users.
"""
import re

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.i18n import LANGS, lang as ui_lang, t as _t, tf as _tf

from utils.data import market_clock
from utils.config import (APP_NAME, DEFAULT_STOCKS, PROJECT_BANKS, GROUP_MEMBERS, GROUP_NAME, MAX_STOCKS, PRESETS, RISK_FREE,
                          SCHOOL, STOCK_UNIVERSE, WINDOWS, INDEX_NAMES)
from utils.data import load_data
from utils.glossary import CHART_NOTES, GLOSSARY, PAGE_TERMS
from urllib.parse import quote

# ============================================================
# ########## MAKE CHANGES HERE: COLOURS ##########
# ============================================================
# Colour themes users can pick in the sidebar. Each has its own light and dark look: dark mode (device setting
# or the ⋮ menu) uses the "dark" colours below.
THEMES = {
    # cream paper and blue ink; dark: midnight blue
    "Hunch Classic": dict(primary="#1F4E8C", primary2="#2F6DB5", primary_dark="#8CB8F2", hero1="#163A6B",
                          bg="#FAF6EE", card="#FFFDF8", side="#F3ECDD", border="#ECE3D0", chip="#E3ECF8",
                          dark=dict(primary2="#4F8FE0", bg="#0D1422", card="#152036", side="#0A101C", border="#24324D",
                                    chip="#1A2C4A", text="#EAF0F8", muted="#A4B1C6")),
    # warm white and NMIMS red; dark: deep wine-charcoal with coral red
    "NMIMS Red": dict(primary="#A4161A", primary2="#D62828", primary_dark="#FF8E86", hero1="#6B0F12",
                      bg="#FFFBF7", card="#FFFFFF", side="#F7ECE6", border="#EEDFD6", chip="#F8E1E1",
                      dark=dict(primary2="#EF4444", bg="#150C0E", card="#221418", side="#100809", border="#3D2329",
                                chip="#3A1A20", text="#F8EDEE", muted="#C9AEB2")),
    # pale sage and forest green; dark: deep forest with fresh green
    "Forest Green": dict(primary="#1E5631", primary2="#2E8B57", primary_dark="#86DDA6", hero1="#123B22",
                         bg="#F7FAF5", card="#FFFFFF", side="#EAF1E6", border="#DCE6D6", chip="#E1F0E4",
                         dark=dict(primary2="#3FAE6E", bg="#0B130F", card="#132019", side="#08100B", border="#23382B",
                                   chip="#163322", text="#ECF5EF", muted="#A6BCAD")),
    # Deep Space: daylight sky with navy and mint; dark: night sky, stars, glass and mint
    "Deep Space": dict(primary="#0B3D5C", primary2="#0E9F6E", primary_dark="#5DF0A8", hero1="#04060F",
                       bg="#F3F7FB", card="#FFFFFF", side="#E9F1F7", border="#D6E2EC", chip="#D9F4E8",
                       dark=dict(primary2="#13A86B", bg="#04060F", card="#0C1226", side="#060A18", border="#1C2742",
                                 chip="#0F2A22", text="#F3F6FF", muted="#9AA6C4", ink="#F3F6FF",
                                 grid="rgba(150,175,230,0.10)")),
}
DARK = dict(bg="#0E1621", card="#162130", side="#111B27", border="#26354A", text="#E6EAF0", muted="#A3AFBF",
            ink="#E6EAF0", grid="rgba(255,255,255,0.10)")
LIGHT = dict(text="#1D2733", muted="#4a5563", ink="#191919", grid="rgba(128,128,128,0.15)")

# CSS-variable names: HTML snippets use these so they follow the active theme
PRIMARY = "var(--ss-primary)"
NEUTRAL = "#8a8a8a"
GOOD, BAD = "#008a17", "#ec4647"
# Validated categorical palette (8 slots, fixed order)
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
FONT = "Inter, 'Segoe UI', sans-serif"


def is_dark() -> bool:
    try:
        return st.context.theme.type == "dark"
    except Exception:
        return False


def is_mobile() -> bool:
    """True on phones (from the browser's user-agent): charts get shorter and lose the range slider."""
    try:
        ua = (st.context.headers.get("User-Agent") or "").lower()
    except Exception:
        return False
    return any(k in ua for k in ("iphone", "android", "mobile", "ipod", "windows phone"))


def T() -> dict:
    """Resolved colours of the active theme (for Plotly and anything that can't use CSS variables)."""
    base = dict(THEMES.get(st.session_state.get("ui_theme", "Hunch Classic"), THEMES["Hunch Classic"]))
    own_dark = base.pop("dark", {})
    if is_dark():
        base.update(DARK)
        base["primary"] = base["primary_dark"]
        base["chip"] = "#1F3550"
        base.update(own_dark)
    else:
        base.update(LIGHT)
    return base


# ---------- Theme memory ----------
# The theme is kept three ways, like the language: the widget value, a backup copy (page switches can drop
# widget values) and ?theme= in the link (survives a reload; shared links open in the same theme).
_THEME_SLUGS = {n.lower().replace(" ", "-"): n for n in THEMES}


def theme_init():
    """Choose the theme before anything is drawn: backup copy, then the link, then Hunch Classic."""
    if st.session_state.get("ui_theme") not in THEMES:
        prev = st.session_state.get("_theme_prev")        # a removed theme (e.g. Clean White) falls back to Classic
        st.session_state["ui_theme"] = (prev if prev in THEMES
                                        else _THEME_SLUGS.get(str(st.query_params.get("theme", "")).lower(), "Hunch Classic"))
    _theme_sync()


def _theme_sync():
    name = st.session_state.get("ui_theme", "Hunch Classic")
    st.session_state["_theme_prev"] = name
    slug = name.lower().replace(" ", "-")
    if name == "Hunch Classic":
        st.query_params.pop("theme", None)
    elif st.query_params.get("theme") != slug:
        st.query_params["theme"] = slug


# Light/dark watcher. Streamlit recolours its own widgets in the browser the moment dark mode changes
# (device setting or the ⋮ menu), but Hunch's colours are chosen in Python. This invisible component notices
# the change and asks for a rerun, so both always match (no white text on a light page).
_MODE_JS = """
export default function(component) {
  const { data, setTriggerValue } = component;
  const w = window;
  function read() {
    const app = document.querySelector('[data-testid="stApp"]');
    if (!app) return data.server;
    const m = (getComputedStyle(app).color.match(/[0-9.]+/g) || [0, 0, 0]).map(Number);
    return (m[0] * .299 + m[1] * .587 + m[2] * .114) > 140 ? 'dark' : 'light';
  }
  if (w.__ssModeTimer) clearInterval(w.__ssModeTimer);
  w.__ssModeTimer = setInterval(function () {
    const now = read(), pair = data.server + '>' + now;
    if (now !== data.server && w.__ssModeSent !== pair) { w.__ssModeSent = pair; setTriggerValue('mode', now); }
  }, 300);
}
"""
_mode_component = st.components.v2.component("hunch_mode_watch", js=_MODE_JS)


def mode_watch():
    with st.sidebar:
        _mode_component(key="mode_watch", data={"server": "dark" if is_dark() else "light"}, on_mode_change=lambda: None)


def is_space() -> bool:
    return st.session_state.get("ui_theme") == "Deep Space"


def _hue_shift(target_hex: str, base_hex: str = "#2F6DB5") -> float:
    """Degrees to rotate the built-in blue widget accent so it matches the theme colour."""
    import colorsys
    def hue(h):
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
        return colorsys.rgb_to_hls(r, g, b)[0] * 360
    d = hue(target_hex) - hue(base_hex)
    return (d + 180) % 360 - 180


def ink() -> str:
    """Colour for benchmark / reference lines (black in light mode, off-white in dark mode)."""
    return T()["ink"]
# ============================================================
# ########## END CUSTOMIZATION ZONE ##########
# ============================================================


# ----------------------------------------------------------------------------
# Stock selection (shared by every page through session state)
# ----------------------------------------------------------------------------
# NSE symbols that changed, so old links and typed symbols still work
_RENAMED = {"LTIM.NS": "LTM.NS", "ZOMATO.NS": "ETERNAL.NS", "TATAMOTORS.NS": "TMPV.NS"}


def _name_key(s: str) -> str:
    """'Tata Consultancy Services Ltd.' -> 'TATACONSULTANCYSERVICES' (for matching typed names)."""
    s = re.sub(r"\b(LTD|LIMITED)\b\.?", "", s.upper())
    return re.sub(r"[^A-Z0-9]", "", s)


def _names_index() -> dict:
    """Company names (and names in brackets, e.g. 'LTM (LTIMindtree)') -> ticker."""
    idx = {}
    for tk, nm in STOCK_UNIVERSE.items():
        for part in re.split(r"[()]", nm):
            if _name_key(part):
                idx.setdefault(_name_key(part), tk)
    return idx


def _clean_ticker(t: str) -> str:
    t = t.strip()
    if t and not re.search(r"[.^=]", t):
        sym = re.sub(r"\s+", "", t.upper()) + ".NS"     # plain NSE symbol -> Yahoo ticker
        sym = _RENAMED.get(sym, sym)
        if sym not in STOCK_UNIVERSE:                    # not a known symbol: try it as a company name
            sym = _names_index().get(_name_key(t), sym)
        return sym
    return _RENAMED.get(t.upper(), t.upper())


def stocks() -> dict:
    """Ordered {ticker: display name} of the stocks the user selected."""
    sel = st.session_state.get("selected_stocks") or list(DEFAULT_STOCKS)
    names = st.session_state.get("custom_names", {})
    return {t: STOCK_UNIVERSE.get(t, names.get(t, t.replace(".NS", "").replace(".BO", ""))) for t in sel}


def name(ticker: str) -> str:
    return stocks().get(ticker, STOCK_UNIVERSE.get(ticker, INDEX_NAMES.get(
        ticker, ticker.replace(".NS", "").replace(".BO", ""))))


def go_company(ticker: str):
    """Open Company Profile with this stock already selected."""
    st.session_state["goto_company"] = ticker
    pages = st.session_state.get("_pages", {})
    if "company" in pages:
        st.switch_page(pages["company"])


def go_index(index_ticker: str):
    """Open the Market Indices page on this index."""
    st.session_state["goto_index"] = index_ticker
    pages = st.session_state.get("_pages", {})
    if "indices" in pages:
        st.switch_page(pages["indices"])


def color(ticker: str) -> str:
    """Colour follows the stock's position in the user's list (max 8 stocks)."""
    keys = list(stocks())
    return SERIES[keys.index(ticker) % len(SERIES)] if ticker in keys else NEUTRAL


class _ColorMap(dict):
    def get(self, k, default=None):
        return color(k)

    def __getitem__(self, k):
        return color(k)


BANK_COLORS = _ColorMap()          # backwards-compatible name used across pages


def _add_stock_cb():
    t = _clean_ticker(st.session_state.get("custom_ticker", ""))
    cur = list(st.session_state.get("stock_multiselect", []))
    if not t:
        return
    if t in cur:
        st.session_state["_picker_msg"] = _tf("{t} is already selected.", t=t)
    elif len(cur) >= MAX_STOCKS:
        st.session_state["_picker_msg"] = _tf("Maximum {n} stocks — remove one first.", n=MAX_STOCKS)
    else:
        if t not in STOCK_UNIVERSE:
            st.session_state.setdefault("custom_names", {})[t] = t.replace(".NS", "").replace(".BO", "")
        st.session_state["stock_multiselect"] = cur + [t]
        st.session_state["_picker_msg"] = _tf("Added {t}.", t=t)
    st.session_state["custom_ticker"] = ""


def _reset_cb():
    st.session_state["stock_multiselect"] = list(DEFAULT_STOCKS)


def _preset_cb():
    choice = st.session_state.get("preset_pick")
    if choice in PRESETS:
        st.session_state["stock_multiselect"] = list(PRESETS[choice])


def _stocks_from_url() -> list:
    """Stocks saved in the page address (?stocks=DLF,LODHA,...), so a reload keeps the last pick."""
    raw = st.query_params.get("stocks", "")
    picks = []
    for sym in raw.split(","):
        t = _clean_ticker(sym)
        if t and t not in picks:
            picks.append(t)
    picks = picks[:MAX_STOCKS]
    for t in picks:
        if t not in STOCK_UNIVERSE:
            st.session_state.setdefault("custom_names", {})[t] = t.replace(".NS", "").replace(".BO", "")
    return picks if len(picks) >= 2 else []


def _stocks_to_url(chosen: list):
    """Keep the address bar in step with the current pick (plain address for the default stocks)."""
    value = ",".join(t.replace(".NS", "") for t in chosen)
    if list(chosen) == list(DEFAULT_STOCKS):
        if "stocks" in st.query_params:
            del st.query_params["stocks"]
    elif st.query_params.get("stocks") != value:
        st.query_params["stocks"] = value


def _lang_cb():
    code = st.session_state.get("ui_lang")
    if code is None:                            # clicking the selected option clears it: keep the language
        code = st.session_state["ui_lang"] = st.session_state.get("_lang_prev", "en")
    st.session_state["_lang_prev"] = code
    if code == "en":
        st.query_params.pop("lang", None)
    else:
        st.query_params["lang"] = code
    # choice widgets whose option labels are translated keep their value, but the browser only
    # redraws the selected option when the value is set again
    for k in _TRANSLATED_CHOICES:
        if k in st.session_state:
            st.session_state[k] = st.session_state[k]


_TRANSLATED_CHOICES = ("preset_pick", "home_period", "ov_win", "pf_win", "fc_win", "algo_win")


def language_picker():
    """English / हिन्दी switch at the top of the sidebar (remembered in the link as ?lang=)."""
    code = ui_lang()                            # reads ?lang= on first load
    st.session_state["_lang_prev"] = code       # survives page switches, which drop widget values
    if code == "en":
        st.query_params.pop("lang", None)
    elif st.query_params.get("lang") != code:
        st.query_params["lang"] = code          # keep it in the link, so shared links open in this language
    st.sidebar.segmented_control("Language", list(LANGS), format_func=LANGS.get, key="ui_lang",
                                 on_change=_lang_cb, label_visibility="collapsed", width="stretch")


def stock_picker():
    """Sidebar "Watchlist" card: choose which stocks the whole app analyses."""
    if "stock_multiselect" not in st.session_state:
        # Streamlit can drop a widget's value on a page switch, so fall back to our own copy before the link
        st.session_state["stock_multiselect"] = (st.session_state.get("_watchlist") or _stocks_from_url()
                                                 or list(DEFAULT_STOCKS))
    box = st.sidebar.container(key="watchlist")
    head = box.empty()
    box.selectbox(_t("Quick pick a basket"), ["—"] + list(PRESETS), key="preset_pick", on_change=_preset_cb,
                  format_func=_t)
    current = st.session_state["stock_multiselect"]
    options = list(dict.fromkeys(list(STOCK_UNIVERSE) + current))
    names = st.session_state.get("custom_names", {})
    chosen = box.multiselect(
        _tf("Choose 2–{n} stocks", n=MAX_STOCKS), options,
        format_func=lambda t: STOCK_UNIVERSE.get(t, names.get(t, t)),
        max_selections=MAX_STOCKS, key="stock_multiselect",
        help=_t("Compare any NSE-listed companies. Start from a basket above or type to search."))
    with box.expander(_t("Add any NSE stock"), icon=":material/add:"):
        st.text_input(_t("NSE symbol or company name (e.g. TATASTEEL, Infosys)"), key="custom_ticker")
        st.button(_t("Add stock"), key="add_ticker", on_click=_add_stock_cb)
        if st.session_state.get("_picker_msg"):
            st.caption(st.session_state.pop("_picker_msg"))
    if len(chosen) < 2:
        box.warning(_t("Pick at least 2 stocks — showing the default stocks for now."))
        chosen = list(DEFAULT_STOCKS)
    st.session_state["selected_stocks"] = list(chosen)
    st.session_state["_watchlist"] = list(st.session_state["stock_multiselect"])
    _stocks_to_url(chosen)
    box.button(_t("Reset to default"), key="reset_stocks", on_click=_reset_cb, icon=":material/restart_alt:")
    head.markdown(f"<div class='ss-watch-head'><b>{_t('Watchlist')}</b>"
                  f"<span>{_tf('{a} of {b}', a=len(chosen), b=MAX_STOCKS)}</span></div>",
                  unsafe_allow_html=True)


def settings_menu(themes: dict):
    """Theme, technical details, offline mode and refresh, tucked into one popover at the bottom of the sidebar."""
    with st.sidebar.popover(_t("Settings"), icon=":material/settings:", width="stretch", key="settings_pop"):
        st.selectbox(_t("Theme"), list(themes), key="ui_theme", on_change=_theme_sync,
                     help=_t("Colour style of the app. Dark mode follows your device setting, or switch it "
                             "from the ⋮ menu (top right) → Settings."))
        st.toggle(_t("Animated background"), key="anim_bg", value=st.session_state.get("anim_bg", True),
                  help=_t("Moving price lines and candles behind the pages. Turn off for a plain background."))
        st.toggle(_t("Explain charts"), key="explain_charts",
                  help=_t("Show a short plain-language note under each chart: what it shows and how to read it."))
        st.toggle(_t("Show technical details"), key="show_technical",
                  help=_t("Reveal model diagnostics, regression output and full statistics (for analysts)."))
        st.toggle(_t("Offline mode (use saved data)"), key="offline_mode",
                  help=_t("Use the saved price snapshot instead of downloading live data."))
        if st.button(_t("Refresh market data"), icon=":material/refresh:", width="stretch", key="refresh_data"):
            st.cache_data.clear()
            st.rerun()


def share_link() -> str:
    """Address of the current page, including the chosen stocks (?stocks=) and company (&co=)."""
    from urllib.parse import urlsplit
    try:
        u = urlsplit(st.context.url or "")
        origin = f"{u.scheme}://{u.netloc}" if u.netloc else ""
    except Exception:
        origin = ""
    origin = origin or "https://hunch-nmims.streamlit.app"
    base = f"{origin}/{st.session_state.get('_current_page', '')}"
    params = "&".join(f"{k}={quote(str(v), safe=',')}" for k, v in st.query_params.to_dict().items() if v)
    return base + (f"?{params}" if params else "")


def share_menu(slot=None):
    """Sidebar "Share" popover: a copyable link that reopens this exact view, plus one-tap share buttons.
    Pass a sidebar container (`slot`) reserved earlier, so it can be drawn after the page has set its address."""
    with (slot or st.sidebar).popover(_t("Share"), icon=":material/share:", width="stretch", key="share_pop"):
        url = share_link()
        st.markdown(_t("**Share this view**  \n<span class='ss-muted' style='font-size:.85rem'>The link opens this page "
                    "with the same stocks selected.</span>"), unsafe_allow_html=True)
        st.code(url, language=None, wrap_lines=True)
        text = quote(_tf("Check out these stocks on {app}: {url}", app=APP_NAME, url=url))
        with st.container(horizontal=True, gap="small"):
            st.link_button("WhatsApp", f"https://wa.me/?text={text}", icon=":material/chat:")
            st.link_button("LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={quote(url, safe='')}",
                           icon=":material/work:")
            st.link_button("X", f"https://twitter.com/intent/tweet?text={text}", icon=":material/tag:")
            st.link_button("Email", f"mailto:?subject={quote(APP_NAME + ' stock analysis')}&body={text}",
                           icon=":material/mail:")


def explain(key: str):
    """Plain-language note under a chart, shown when "Explain charts" is on in Settings."""
    note = CHART_NOTES.get(key)
    if note and st.session_state.get("explain_charts", True):
        st.markdown(f"<div class='ss-explain'><b>{_t('How to read this')}</b>{_t(note)}</div>", unsafe_allow_html=True)


def key_terms(page: str):
    """Small "Key terms" popover with plain-English meanings of the words used on this page."""
    terms = [t for t in PAGE_TERMS.get(page, []) if t in GLOSSARY]
    if not terms:
        return
    with st.popover(_t("Key terms"), icon=":material/menu_book:", key=f"terms_{page}"):
        st.markdown("\n".join(f"**{_t(t)}** — {_t(GLOSSARY[t])}  \n" for t in terms))
        st.caption(_t("Turn on **Explain charts** in Settings for a note under every chart."))


def empty_state(title: str, text: str = "", icon: str = "inbox"):
    """Friendly placeholder card for 'nothing to show here' moments."""
    st.markdown(f"<div class='ss-empty'><span class='ss-empty-ico material-symbols-rounded'>{icon}</span>"
                f"<div class='ss-empty-title'>{_t(title)}</div><div class='ss-empty-text'>{_t(text)}</div></div>",
                unsafe_allow_html=True)


def skeleton(cards: int = 4, chart: bool = True) -> str:
    """Shimmering placeholder cards. Fades in only after a short delay, so fast (cached) loads don't flicker."""
    row = "".join("<div class='ss-skel ss-skel-card'></div>" for _ in range(cards))
    return (f"<div class='ss-skel-wrap'><div class='ss-skel-row'>{row}</div>"
            + ("<div class='ss-skel ss-skel-chart'></div>" if chart else "") + "</div>")


def show_technical() -> bool:
    return bool(st.session_state.get("show_technical", True))


def technical(title: str = "Technical details (for analysts)"):
    """Expander for analyst-level output. Pages only draw it when show_technical() is True."""
    return st.expander(_t(title), expanded=False, icon=":material/science:")


# ----------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------
@st.cache_data(ttl=24 * 3600, show_spinner="Fetching the latest market data…", max_entries=200)
def _get_data(tickers: tuple, prefer_live: bool, slot: str):
    return load_data(list(tickers), prefer_live)


def get_data(tickers: tuple, prefer_live: bool = True):
    """Prices for these stocks. Refreshed on the shared market schedule (every 15 minutes while NSE is open),
    so every page shows prices from the same moment."""
    return _get_data(tuple(tickers), prefer_live, market_clock()[1] if prefer_live else "offline")


@st.cache_data(ttl=24 * 3600, show_spinner=False)
def _index_levels(slot: str):
    from utils.index_data import fetch_index_levels
    return fetch_index_levels(("^NSEI", "^NSEBANK"))


def index_levels() -> dict:
    """Nifty 50 / Nifty Bank recent closes from ONE shared download, so Home and Market Indices agree.
    Empty in offline mode or if Yahoo fails."""
    if st.session_state.get("offline_mode", False):
        return {}
    try:
        return _index_levels(market_clock()[1])
    except Exception:
        return {}


def data_or_stop():
    """Load prices for the selected stocks; stop the page cleanly on failure."""
    offline = st.session_state.get("offline_mode", False)
    sel = tuple(stocks())
    holder = st.empty()
    holder.markdown(skeleton(), unsafe_allow_html=True)
    try:
        close, volume, source, missing = get_data(sel, prefer_live=not offline)
    except Exception as exc:
        holder.empty()
        st.error(_tf("Market data could not be loaded right now: {err}", err=exc))
        st.stop()
    holder.empty()
    if missing:
        keep = [t for t in sel if t not in missing]
        backup = [t for t in PROJECT_BANKS if t in close and not close[t].dropna().empty]
        if len(keep) < 2 and len(backup) >= 2:          # e.g. the saved backup predates the new default stocks
            st.info(_t("Showing the Group 10 project banks from the saved data instead."))
            keep = backup
        else:
            st.warning(_tf("No price data found for: {names}. Check the symbol, or switch off Offline mode to fetch it live.",
                           names=", ".join(name(t) for t in missing)))
        if len(keep) < 2:
            st.error(_t("At least two stocks with price data are needed. Add another stock or reset to the default stocks."))
            st.stop()
        st.session_state["selected_stocks"] = keep      # analyse only stocks that have data
    for en in ("Live · Yahoo Finance", "Saved snapshot"):
        source = source.replace(en, _t(en))
    source = re.sub(r"as of ([^)]+)", lambda m: _tf("as of {date}", date=m.group(1)), source)
    st.caption(f":material/sensors: {source}")
    return close, volume


# ----------------------------------------------------------------------------
# Inputs
# ----------------------------------------------------------------------------
def window_selector(key: str, default: str = "5 Years"):
    labels = list(WINDOWS)
    label = st.radio(_t("Time period"), labels, index=labels.index(default), horizontal=True, key=key, format_func=_t)
    return label, WINDOWS[label]


def rf_input(key: str):
    return st.number_input(_t("Risk-free rate (annual, %)"), 0.0, 15.0, RISK_FREE * 100, 0.25,
                           key=key, help=_t("Return on a safe investment such as a 91-day T-bill")) / 100


# ----------------------------------------------------------------------------
# Look & feel
# ----------------------------------------------------------------------------
# Static part of the stylesheet (plain string, so CSS braces need no escaping).
# Everything colour-related reads the --ss-* variables set per theme in inject_css().
_BASE_CSS = """
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
  :root { --ss-radius: 18px; --ss-radius-sm: 12px;
          --ss-glass: color-mix(in srgb, var(--ss-card) 74%, transparent);
          --ss-shadow: 0 1px 2px rgba(16,24,40,.04), 0 8px 24px -12px rgba(16,24,40,.14);
          --ss-shadow-hover: 0 2px 4px rgba(16,24,40,.06), 0 18px 36px -14px rgba(16,24,40,.24);
          --ss-up: #0a9f3a; --ss-down: #e5484d; --ss-head: 'Plus Jakarta Sans', 'Inter', 'Noto Sans Devanagari', 'Nirmala UI', 'Mangal', sans-serif; }

  /* ---------- Base ---------- */
  .stApp { background-color: var(--ss-bg);
           background-image: radial-gradient(1200px 500px at 100% -10%, color-mix(in srgb, var(--ss-primary2) 9%, transparent), transparent 60%),
                             radial-gradient(900px 420px at -10% 0%, color-mix(in srgb, var(--ss-chip) 70%, transparent), transparent 60%);
           }
  html, body, .stApp, [data-testid="stMarkdownContainer"], .stMarkdown, p, li, label { font-family: 'Inter', 'Segoe UI', 'Noto Sans Devanagari', 'Nirmala UI', 'Mangal', sans-serif; }
  h1, h2, h3, h4, h5 { font-family: var(--ss-head) !important; }
  h1, h2, h3 { color: var(--ss-primary) !important; letter-spacing: -0.025em; }
  h1 { font-weight: 800 !important; }
  h2, h3 { font-weight: 700 !important; }
  [data-testid="stHeader"] { background: transparent; }
  [data-testid="stToolbarActions"], [data-testid="stAppDeployButton"] { display: none; }
  [data-testid="stHeaderActionElements"], .stMarkdown a.anchor-link, h1 a[href^="#"], h2 a[href^="#"],
  h3 a[href^="#"], h4 a[href^="#"] { display: none !important; }
  footer { visibility: hidden; }
  a { color: var(--ss-primary2); }
  .ss-muted { color: var(--ss-muted); }

  /* ---------- Glass cards ---------- */
  [data-testid="stMetric"], .ss-card, div[class*="st-key-snap_"] {
      background: var(--ss-glass); -webkit-backdrop-filter: blur(14px) saturate(140%); backdrop-filter: blur(14px) saturate(140%);
      border: 1px solid color-mix(in srgb, var(--ss-border) 85%, transparent); border-radius: var(--ss-radius);
      box-shadow: var(--ss-shadow); transition: transform .25s cubic-bezier(.2,.8,.2,1), box-shadow .25s ease, border-color .25s ease; }
  [data-testid="stMetric"] { padding: 14px 16px; }
  [data-testid="stMetricLabel"] p { font-weight: 600; color: var(--ss-muted); font-size: .82rem; }
  [data-testid="stMetricValue"] { font-family: var(--ss-head); font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em; }
  [data-testid="stMetricValue"] > div { overflow: visible; text-overflow: clip; white-space: normal; }
  [data-testid="stMetricDelta"] { font-weight: 600; max-width: 100%; }
  [data-testid="stMetricDelta"] div { overflow: visible; text-overflow: clip; white-space: normal; }
  .ss-card { padding: 18px 20px; height: 100%; color: var(--ss-text); }
  .ss-card h4 { margin: 0 0 8px 0; color: var(--ss-muted); font-size: .78rem; font-weight: 700; text-transform: uppercase;
                letter-spacing: .06em; padding: 0; }
  .ss-card .ss-big { font-family: var(--ss-head); font-size: 1.25rem; font-weight: 700; color: var(--ss-text); letter-spacing: -.01em; }
  .ss-card .ss-up { color: var(--ss-up); font-weight: 700; }
  .ss-card .ss-down { color: var(--ss-down); font-weight: 700; }
  @media (hover: hover) {
    [data-testid="stMetric"]:hover, .ss-card:hover, div[class*="st-key-snap_"]:hover {
        transform: translateY(-3px); box-shadow: var(--ss-shadow-hover);
        border-color: color-mix(in srgb, var(--ss-primary2) 35%, var(--ss-border)); }
  }
  .ss-pill { display:inline-block; padding: 3px 11px; border-radius: 999px; font-size: 0.78rem; font-weight: 600;
             background: var(--ss-chip); color: var(--ss-primary); margin: 4px 6px 0 0; }
  .ss-hero { padding: 1.6rem 1.8rem; border-radius: var(--ss-radius); color: white;
             background: linear-gradient(120deg, var(--ss-hero1) 0%, var(--ss-primary2) 100%); }
  [data-testid="stExpander"] details { background: var(--ss-glass); border-radius: var(--ss-radius-sm);
                                       border-color: color-mix(in srgb, var(--ss-border) 85%, transparent); }
  [data-testid="stExpander"] summary p { font-weight: 600; }
  [data-testid="stPageLink"] a { background: var(--ss-chip); border-radius: 999px; padding: 6px 14px; font-weight: 600;
                                 transition: transform .2s ease, background .2s ease; }
  [data-testid="stPageLink"] a:hover { transform: translateX(2px); }
  .stButton button, .stDownloadButton button { border-radius: 999px; font-weight: 600; }
  [data-testid="stAlert"] > div { border-radius: var(--ss-radius-sm); }
  [data-baseweb="select"] > div, [data-baseweb="input"] { border-radius: var(--ss-radius-sm) !important; }

  /* ---------- Pill radios (segmented control look) ---------- */
  [data-testid="stRadioGroup"][aria-orientation="horizontal"] { gap: 6px; flex-wrap: wrap; }
  [data-testid="stRadioGroup"][aria-orientation="horizontal"] [data-testid="stRadioOption"] {
      margin: 0; padding: 5px 14px; border-radius: 999px; background: var(--ss-glass);
      border: 1px solid color-mix(in srgb, var(--ss-border) 90%, transparent); cursor: pointer;
      transition: background .2s ease, color .2s ease, border-color .2s ease, transform .15s ease; }
  [data-testid="stRadioGroup"][aria-orientation="horizontal"] [data-testid="stRadioOption"] > div > div:first-child { display: none; }
  [data-testid="stRadioGroup"][aria-orientation="horizontal"] [data-testid="stRadioOption"] p { font-size: .85rem; font-weight: 600; color: var(--ss-text); }
  [data-testid="stRadioGroup"][aria-orientation="horizontal"] [data-testid="stRadioOption"]:hover { border-color: var(--ss-primary2); }
  [data-testid="stRadioGroup"][aria-orientation="horizontal"] [data-testid="stRadioOption"]:active { transform: scale(.97); }
  [data-testid="stRadioGroup"][aria-orientation="horizontal"] [data-testid="stRadioOption"]:has(input:checked) {
      background: var(--ss-primary); border-color: var(--ss-primary); box-shadow: 0 4px 12px -4px color-mix(in srgb, var(--ss-primary) 60%, transparent); }
  [data-testid="stRadioGroup"][aria-orientation="horizontal"] [data-testid="stRadioOption"]:has(input:checked) p { color: #fff; }
  [data-testid="stRadioGroup"][aria-orientation="horizontal"] [data-testid="stRadioOption"]:has(input:focus-visible) { outline: 2px solid var(--ss-primary2); outline-offset: 2px; }

  /* ---------- Tables ---------- */
  [data-testid="stDataFrame"], [data-testid="stTable"] { border-radius: var(--ss-radius-sm); overflow: hidden;
      border: 1px solid color-mix(in srgb, var(--ss-border) 85%, transparent); box-shadow: var(--ss-shadow); }
  [data-testid="stMarkdownContainer"] table, [data-testid="stTable"] table { border-collapse: separate; border-spacing: 0; }
  [data-testid="stMarkdownContainer"] table { display: block; max-width: 100%; overflow-x: auto; border-radius: var(--ss-radius-sm);
      border: 1px solid color-mix(in srgb, var(--ss-border) 85%, transparent); background: var(--ss-glass); }
  [data-testid="stMarkdownContainer"] table th { background: var(--ss-chip); color: var(--ss-primary); font-weight: 700; font-size: .82rem;
      text-transform: uppercase; letter-spacing: .04em; }
  [data-testid="stMarkdownContainer"] table th, [data-testid="stMarkdownContainer"] table td { border: none;
      border-bottom: 1px solid color-mix(in srgb, var(--ss-border) 70%, transparent); padding: 10px 14px; }
  [data-testid="stMarkdownContainer"] table tr:last-child td { border-bottom: none; }
  /* frozen first column when a table scrolls sideways */
  [data-testid="stMarkdownContainer"] table th:first-child, [data-testid="stMarkdownContainer"] table td:first-child,
  [data-testid="stTable"] th:first-child, [data-testid="stTable"] td:first-child {
      position: sticky; left: 0; z-index: 1; background: var(--ss-card); }
  [data-testid="stMarkdownContainer"] table th:first-child { background: var(--ss-chip); }
  [data-testid="stTable"] { overflow-x: auto; }

  /* ---------- Clickable stock cards (Market snapshot, index lists) ---------- */
  div[class*="st-key-snap_"] { padding: 12px 16px 14px; gap: 0 !important; }
  div[class*="st-key-snap_"] [data-testid="stMetric"] { background: transparent; border: none; box-shadow: none; padding: 0;
      -webkit-backdrop-filter: none; backdrop-filter: none; transform: none !important; }
  div[class*="st-key-snap_"] button { padding: 0 !important; min-height: 0 !important; justify-content: flex-start; border-radius: 6px; }
  div[class*="st-key-snap_"] button p, div[class*="st-key-lnk_"] button p { font-weight: 600; color: var(--ss-primary2); text-align: left; }
  div[class*="st-key-snap_"] button:hover p, div[class*="st-key-lnk_"] button:hover p { text-decoration: underline; }
  div[class*="st-key-lnk_"] button { padding: 0 !important; min-height: 0 !important; }

  /* ---------- Sidebar ---------- */
  [data-testid="stSidebar"] { background: color-mix(in srgb, var(--ss-side) 88%, transparent);
      -webkit-backdrop-filter: blur(16px); backdrop-filter: blur(16px);
      border-right: 1px solid color-mix(in srgb, var(--ss-border) 85%, transparent); }
  [data-testid="stNavSectionHeader"] p, .ss-side-label { font-size: .7rem !important; font-weight: 700 !important; letter-spacing: .12em;
      text-transform: uppercase; color: var(--ss-muted) !important; opacity: .85; }
  .ss-side-label { margin: 0 0 2px 2px; }
  [data-testid="stSidebarNavLink"] { border-radius: 10px; transition: background .2s ease; }
  [data-testid="stSidebarNavLink"][aria-current="page"] { background: color-mix(in srgb, var(--ss-primary2) 14%, transparent); }
  [data-testid="stSidebarNavLink"][aria-current="page"] p, [data-testid="stSidebarNavLink"][aria-current="page"] [data-testid="stIconMaterial"] {
      color: var(--ss-primary) !important; font-weight: 700; }
  [data-testid="stSidebarNavLink"] [data-testid="stIconMaterial"] { color: var(--ss-muted); }
  .st-key-watchlist { background: var(--ss-glass); border: 1px solid color-mix(in srgb, var(--ss-border) 90%, transparent) !important;
      border-radius: var(--ss-radius); box-shadow: var(--ss-shadow); padding: 14px 14px 10px !important; gap: .55rem !important; }
  .st-key-watchlist [data-testid="stExpander"] details { background: transparent; }
  .st-key-watchlist .stButton button { font-size: .8rem; }
  .ss-watch-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: .1rem; }
  .ss-watch-head b { font-family: var(--ss-head); font-size: 1rem; color: var(--ss-text); letter-spacing: -.01em; }
  .ss-watch-head span { font-size: .72rem; font-weight: 600; color: var(--ss-muted); }
  .st-key-settings_pop button { justify-content: flex-start; border-radius: var(--ss-radius-sm); }

  /* ---------- Explain notes, empty states, skeletons ---------- */
  .ss-explain { margin: -4px 0 10px; padding: 10px 14px; border-radius: var(--ss-radius-sm); font-size: .88rem; line-height: 1.5;
      background: color-mix(in srgb, var(--ss-chip) 70%, transparent); border-left: 3px solid var(--ss-primary2); color: var(--ss-text); }
  .ss-explain b { display: block; font-size: .72rem; text-transform: uppercase; letter-spacing: .08em; color: var(--ss-primary);
      margin-bottom: 2px; }
  .ss-empty { text-align: center; padding: 34px 20px; border-radius: var(--ss-radius); background: var(--ss-glass);
      border: 1px dashed color-mix(in srgb, var(--ss-border) 100%, transparent); }
  .ss-empty-ico { font-family: 'Material Symbols Rounded'; font-size: 40px; line-height: 1; color: var(--ss-primary2); opacity: .8;
      display: inline-block; font-weight: 400; font-style: normal; letter-spacing: normal; text-transform: none; white-space: nowrap;
      -webkit-font-feature-settings: 'liga'; font-feature-settings: 'liga'; }
  .ss-empty-title { font-family: var(--ss-head); font-weight: 700; font-size: 1.08rem; margin-top: 8px; color: var(--ss-text); }
  .ss-empty-text { color: var(--ss-muted); font-size: .9rem; margin-top: 4px; max-width: 520px; margin-inline: auto; }
  .ss-skel-wrap { opacity: 0; animation: ss-skel-in .3s ease .35s forwards; }
  .ss-skel-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 14px; }
  .ss-skel { border-radius: var(--ss-radius); border: 1px solid color-mix(in srgb, var(--ss-border) 70%, transparent);
      background: linear-gradient(100deg, var(--ss-card) 30%, color-mix(in srgb, var(--ss-chip) 80%, var(--ss-card)) 50%, var(--ss-card) 70%);
      background-size: 300% 100%; animation: ss-shimmer 1.4s linear infinite; }
  .ss-skel-card { height: 92px; }
  .ss-skel-chart { height: 300px; }
  @keyframes ss-skel-in { to { opacity: 1; } }
  @keyframes ss-shimmer { from { background-position: 100% 0; } to { background-position: -100% 0; } }
  [data-testid="stSpinner"] { border-radius: 999px; padding: 6px 14px; background: var(--ss-glass); width: fit-content;
      border: 1px solid color-mix(in srgb, var(--ss-border) 85%, transparent); }
  [data-testid="stPopover"] button { border-radius: 999px; }

  /* ---------- "Ask Hunch" floating button + chat ---------- */
  /* Ask Hunch conversation: you on the right in a coloured bubble, Hunch on the left in a light one */
  [class*="st-key-msg_"] [data-testid="stChatMessage"] { background: transparent !important; padding: 0 !important; gap: .55rem; align-items: flex-end; }
  [class*="st-key-msg_"] [data-testid="stChatMessageContent"] { flex: 0 1 auto; min-width: 0; padding: 9px 14px; line-height: 1.5; }
  [class*="st-key-msg_u_"] [data-testid="stChatMessage"] { justify-content: flex-end; }
  [class*="st-key-msg_u_"], [class*="st-key-msg_u_"] [data-testid="stLayoutWrapper"] { align-items: stretch; width: 100%; }
  [class*="st-key-msg_u_"] [data-testid^="stChatMessageAvatar"] { display: none; }
  [class*="st-key-msg_u_"] [data-testid="stChatMessageContent"] { max-width: 80%; margin-left: auto !important; margin-right: 0 !important;
      background: var(--ss-primary2); border-radius: 18px 18px 4px 18px; box-shadow: 0 4px 14px -6px color-mix(in srgb, var(--ss-primary2) 60%, transparent); }
  [class*="st-key-msg_u_"] [data-testid="stChatMessageContent"] * { color: #fff !important; }
  [class*="st-key-msg_a_"] [data-testid="stChatMessage"] { justify-content: flex-start; }
  [class*="st-key-msg_a_"] [data-testid="stChatMessageContent"] { max-width: 86%; margin-left: 0 !important; margin-right: auto !important;
      background: var(--ss-card); border: 1px solid var(--ss-border); border-radius: 18px 18px 18px 4px; }
  [class*="st-key-msg_a_"] [data-testid^="stChatMessageAvatar"] { background: var(--ss-primary2) !important; color: #fff !important;
      border-radius: 50% !important; flex: none; }
  .st-key-chat_log_box > div > [class*="st-key-msg_"]:last-child { animation: ss-msg-in .28s cubic-bezier(.22,.7,.2,1) both; }
  @keyframes ss-msg-in { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
  @media (prefers-reduced-motion: reduce) { .st-key-chat_log_box [class*="st-key-msg_"] { animation: none !important; } }
  .st-key-chatfab { position: fixed; right: 26px; bottom: 92px; z-index: 100; width: auto !important; }
  .st-key-chatfab button { border-radius: 999px !important; padding: 10px 18px !important; min-height: 0 !important;
      background: linear-gradient(135deg, var(--ss-primary), var(--ss-primary2)) !important; border: none !important;
      box-shadow: 0 10px 26px color-mix(in srgb, var(--ss-primary2) 45%, transparent), 0 2px 6px rgba(0,0,0,.12);
      transition: transform .2s ease, box-shadow .2s ease; }
  .st-key-chatfab button p { font-weight: 700; color: #fff !important; }
  @media (hover: hover) { .st-key-chatfab button:hover { transform: translateY(-2px);
      box-shadow: 0 14px 32px color-mix(in srgb, var(--ss-primary2) 55%, transparent); } }
  /* phones: Streamlit Cloud keeps its own buttons ("Manage app", "Hosted with Streamlit") in the bottom-right
     corner, so the chat button moves to the free bottom-left corner, above the iPhone home bar, and pages get
     room at the bottom so it never covers the last line */
  @media (max-width: 768px) {
      .st-key-chatfab { right: auto; left: 12px; bottom: calc(14px + env(safe-area-inset-bottom, 0px)); }
      .st-key-chatfab button { padding: 8px 14px !important; }
      .st-key-chatfab button p { font-size: .9rem; }
      /* chat window on a phone: keep the typing box and mic on screen */
      .st-key-chat_log_box { height: auto !important; max-height: 34vh !important; min-height: 120px; }
      .st-key-chat_chips { gap: .35rem !important; }
      .st-key-chat_chips button { padding: 1px 10px !important; }
      .st-key-chat_chips button p { font-size: .8rem; } }
  .st-key-chat_chips { flex-wrap: wrap !important; }
  .st-key-chat_chips button { border-radius: 999px !important; padding: 2px 12px !important; min-height: 0 !important;
      border: 1px solid color-mix(in srgb, var(--ss-primary2) 40%, var(--ss-border)) !important; }
  .st-key-chat_chips button p { font-size: .85rem; color: var(--ss-primary2); }
  [data-testid="stChatMessage"] { padding: .5rem .25rem; background: transparent; }

  /* ---------- Rows of metric cards / Home snapshot cards: every card in a row is the same height ---------- */
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] >
      :only-child:is([data-testid="stElementContainer"]:has(> [data-testid="stMetric"]), [data-testid="stLayoutWrapper"]:has(> [class*="st-key-snap_"]))) {
      align-items: stretch; }
  [data-testid="stColumn"] > [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"]:only-child > [data-testid="stMetric"]),
  [data-testid="stColumn"] > [data-testid="stVerticalBlock"]:has(> [data-testid="stLayoutWrapper"]:only-child > [class*="st-key-snap_"]) {
      height: 100%; }
  [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:only-child:has(> [data-testid="stMetric"]),
  [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:only-child:has(> [class*="st-key-snap_"]) {
      flex: 1 1 auto; }
  [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:only-child > [data-testid="stMetric"],
  [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:only-child > [class*="st-key-snap_"] {
      height: 100%; }
  /* metric labels wrap instead of being cut off with "..." */
  [data-testid="stMetricLabel"] .stMarkdownEllipsis, [data-testid="stMetricLabel"] .stMarkdownEllipsis p {
      white-space: normal !important; overflow: visible !important; text-overflow: clip !important; }
  [data-testid="stMetricLabel"] { height: auto !important; min-height: 0; }

  /* ---------- Trading Signals cards: one grid, equal heights ---------- */
  .ss-sig-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(185px, 1fr)); gap: 12px; margin-bottom: 8px; }
  .ss-sig-grid .ss-card { margin: 0 !important; height: auto !important; }

  /* ---------- Home "How to use" step cards: equal height, action pinned to the bottom ---------- */
  [data-testid="stHorizontalBlock"]:has([class*="st-key-guide_"]) { align-items: stretch; }
  [data-testid="stHorizontalBlock"]:has([class*="st-key-guide_"]) > [data-testid="stColumn"] > [data-testid="stVerticalBlock"],
  [data-testid="stHorizontalBlock"]:has([class*="st-key-guide_"]) [data-testid="stLayoutWrapper"]:has(> [class*="st-key-guide_"]) {
      height: 100%; flex: 1 1 auto; }
  div[class*="st-key-guide_"] { height: 100%; flex: 1 1 auto; padding: 20px 20px 16px; gap: 0 !important;
      background: var(--ss-glass); -webkit-backdrop-filter: blur(14px) saturate(140%); backdrop-filter: blur(14px) saturate(140%);
      border: 1px solid color-mix(in srgb, var(--ss-border) 85%, transparent); border-radius: var(--ss-radius);
      box-shadow: var(--ss-shadow); transition: transform .25s cubic-bezier(.2,.8,.2,1), box-shadow .25s ease, border-color .25s ease; }
  div[class*="st-key-guide_"] > :last-child { margin-top: auto; padding-top: 14px; }
  @media (hover: hover) { div[class*="st-key-guide_"]:hover { transform: translateY(-3px); box-shadow: var(--ss-shadow-hover);
      border-color: color-mix(in srgb, var(--ss-primary2) 35%, var(--ss-border)); } }
  .ss-step { display: inline-flex; align-items: center; justify-content: center; width: 30px; height: 30px; border-radius: 10px;
             background: var(--ss-chip); color: var(--ss-primary); font-family: var(--ss-head); font-weight: 800; font-size: .9rem; }
  .ss-guide-title { font-family: var(--ss-head); font-weight: 700; font-size: 1.05rem; line-height: 1.3; color: var(--ss-primary);
                    margin: 12px 0 6px; letter-spacing: -.01em; }
  .ss-guide-text { color: var(--ss-text); font-size: .93rem; line-height: 1.55; opacity: .9; margin-bottom: 16px; }
  .ss-guide-hint { display: inline-flex; align-items: center; height: 40px; box-sizing: border-box; margin-bottom: 12px; padding: 0 14px; border-radius: 999px; font-size: .85rem;
                   font-weight: 600; white-space: nowrap; color: var(--ss-muted); border: 1px dashed color-mix(in srgb, var(--ss-border) 100%, transparent); }
  div[class*="st-key-guide_"] [data-testid="stPageLink"] a { width: 100%; min-height: 40px; box-sizing: border-box; }
  div[class*="st-key-guide_"] [data-testid="stPageLink"] p { white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.25; }
  .st-key-startnext { margin-top: 1.6rem; padding: 16px 20px; border-radius: 16px; flex-wrap: wrap;
    background: color-mix(in srgb, var(--ss-primary) 8%, transparent); border: 1px solid color-mix(in srgb, var(--ss-primary) 28%, transparent); }
  .st-key-startnext > div:first-child { flex: 1 1 260px; }
  .ss-next { display: flex; flex-direction: column; gap: 2px; }
  .ss-next span { font-size: .78rem; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; color: var(--ss-primary); }
  .ss-next b { font-family: var(--ss-head); font-size: 1.05rem; color: var(--ss-text); }
  .st-key-startnext [data-testid="stPageLink"] a { border: 1px solid color-mix(in srgb, var(--ss-primary) 40%, transparent); border-radius: 999px; padding: 4px 14px; }
  /* not enough room for four cards in a row (window under ~1250px, or sidebar open on a small laptop): 2 x 2 grid */
  @media (min-width: 769px) and (max-width: 1250px) {
    [data-testid="stHorizontalBlock"]:has([class*="st-key-guide_"]) { flex-wrap: wrap !important; row-gap: 1rem; }
    [data-testid="stHorizontalBlock"]:has([class*="st-key-guide_"]) > [data-testid="stColumn"] {
        width: calc(50% - .5rem) !important; flex: 0 0 calc(50% - .5rem) !important; min-width: calc(50% - .5rem) !important; }
  }

  /* ---------- Home hero ---------- */
  .ss-hero2 { position: relative; text-align: center; padding: 2.4rem 1rem 1.2rem; margin: -.5rem 0 .4rem; isolation: isolate; }
  /* backdrop: faint dot grid + one soft glow; both fade to fully transparent well inside the box (no hard edges) */
  .ss-hero-bg { position: absolute; inset: 0; z-index: -1; pointer-events: none;
      background-image: radial-gradient(circle, color-mix(in srgb, var(--ss-primary2) 38%, transparent) 1.1px, transparent 1.6px);
      background-size: 22px 22px; background-position: center;
      -webkit-mask-image: radial-gradient(ellipse 46% 48% at 50% 42%, #000 0%, rgba(0,0,0,.5) 45%, transparent 100%);
              mask-image: radial-gradient(ellipse 46% 48% at 50% 42%, #000 0%, rgba(0,0,0,.5) 45%, transparent 100%); }
  .ss-hero-glow { position: absolute; z-index: -1; pointer-events: none; left: 50%; top: 34%; width: min(560px, 90%); height: 260px;
      translate: -50% -50%; border-radius: 50%;
      background: radial-gradient(closest-side, color-mix(in srgb, var(--ss-primary2) 26%, transparent), transparent);
      animation: ss-breathe 7s ease-in-out infinite alternate; }
  @keyframes ss-breathe { from { opacity: .65; transform: scale(.94); } to { opacity: 1; transform: scale(1.06); } }
  .ss-brand { display: inline-flex; align-items: center; gap: 1rem; }
  .ss-logo { width: 78px; height: 78px; filter: drop-shadow(0 10px 22px color-mix(in srgb, var(--ss-primary2) 45%, transparent)); }
  .ss-logo .ss-draw { stroke-dasharray: 1; stroke-dashoffset: 1; animation: ss-draw 1.1s cubic-bezier(.65,0,.35,1) .25s forwards; }
  .ss-logo .ss-draw.head { animation-delay: 1.15s; animation-duration: .45s; }
  /* small logo (sidebar + collapsed header): the SVG animates itself; lift a little on hover */
  img[data-testid="stSidebarLogo"], img[data-testid="stHeaderLogo"] { transition: transform .25s ease, filter .25s ease; }
  @media (hover: hover) {
    img[data-testid="stSidebarLogo"]:hover, img[data-testid="stHeaderLogo"]:hover {
      transform: translateY(-2px) scale(1.04);
      filter: drop-shadow(0 6px 12px color-mix(in srgb, var(--ss-primary2) 40%, transparent));
    }
  }
  @keyframes ss-draw { to { stroke-dashoffset: 0; } }
  .ss-wordmark { font-family: var(--ss-head); font-size: 3.8rem; font-weight: 800; line-height: 1; letter-spacing: -.045em; padding: .05em 0;
                 background: linear-gradient(100deg, var(--ss-primary) 0%, var(--ss-primary) 35%, var(--ss-primary2) 45%,
                             color-mix(in srgb, var(--ss-primary2) 45%, #fff) 50%, var(--ss-primary2) 55%, var(--ss-primary) 65%, var(--ss-primary) 100%);
                 background-size: 250% 100%; -webkit-background-clip: text; background-clip: text; color: transparent;
                 animation: ss-shine 5s linear infinite; }
  @keyframes ss-shine { 0% { background-position: 100% 0; } 100% { background-position: -150% 0; } }
  .ss-tagline { margin-top: .8rem; font-size: 1.05rem; font-weight: 600; color: var(--ss-text); }
  .ss-team { margin-top: .35rem; font-size: .9rem; color: var(--ss-muted); }
  /* About: team cards in an equal-height grid */
  .ss-team-grid { display: flex; flex-wrap: wrap; justify-content: center; gap: 12px; }
  .ss-member { flex: 1 1 155px; max-width: 280px; min-width: 0; display: flex; flex-direction: column; align-items: center;
    text-align: center; margin: 0 !important; padding: 1.1rem .6rem !important; height: auto !important; }
  .ss-avatar { width: 56px; height: 56px; border-radius: 50%; color: #fff; font-weight: 700; font-size: 1.2rem;
    display: flex; align-items: center; justify-content: center; margin-bottom: 8px; }
  .ss-member-name { font-weight: 700; white-space: nowrap; }
  .ss-member-meta { color: var(--ss-muted); font-size: .85rem; margin-bottom: 4px; }
  .ss-member-mail { line-height: 1.55; font-size: .95em; }
  .ss-member-link { margin-top: auto; }   /* LinkedIn buttons line up along the bottom */
  /* ticker tape */
  .ss-tape { position: relative; overflow: hidden; margin: 1.4rem auto 0; max-width: 980px; border-radius: 999px;
             background: var(--ss-glass); border: 1px solid color-mix(in srgb, var(--ss-border) 85%, transparent);
             -webkit-backdrop-filter: blur(10px); backdrop-filter: blur(10px);
             -webkit-mask-image: linear-gradient(90deg, transparent, #000 8%, #000 92%, transparent);
                     mask-image: linear-gradient(90deg, transparent, #000 8%, #000 92%, transparent); }
  .ss-tape-track { display: flex; width: max-content; animation: ss-marquee var(--ss-tape-dur, 30s) linear infinite; }
  .ss-tape-row { display: flex; flex: none; }
  /* pause on hover only with a real mouse: on phones a tap leaves :hover stuck and froze the tape */
  @media (hover: hover) and (pointer: fine) { .ss-tape:hover .ss-tape-track { animation-play-state: paused; } }
  .ss-tape-item { display: inline-flex; align-items: center; gap: .5rem; padding: .55rem 1.3rem; white-space: nowrap; font-size: .88rem; }
  .ss-tape-item b { font-family: var(--ss-head); font-weight: 700; color: var(--ss-text); }
  .ss-tape-item .px { color: var(--ss-muted); font-variant-numeric: tabular-nums; }
  .ss-tape-item .chg { font-weight: 700; font-variant-numeric: tabular-nums; padding: 1px 8px; border-radius: 999px; font-size: .8rem; }
  .ss-tape-item .chg.up { color: var(--ss-up); background: color-mix(in srgb, var(--ss-up) 13%, transparent); }
  .ss-tape-item .chg.down { color: var(--ss-down); background: color-mix(in srgb, var(--ss-down) 13%, transparent); }
  .ss-tape-item + .ss-tape-item { border-left: 1px solid color-mix(in srgb, var(--ss-border) 80%, transparent); }
  @keyframes ss-marquee { from { transform: translateX(0); } to { transform: translateX(-50%); } }

  /* ---------- Scroll fade: tied to the scroll position, in both directions ----------
     The script in reveal_js() marks cards, tables, charts and headings with .ss-reveal and, on every scroll frame, sets
     their opacity and offset from where they sit on screen: they fade in while rising from the bottom edge and
     fade out while sliding off the top. Nothing is hidden unless that script ran. */
  .ss-reveal { will-change: opacity, transform; transition: none !important; }

  /* Reduce Motion (OS setting): calm the purely decorative effects only. The ticker tape and the scroll
     fades are part of the design, so they keep running (the tape a little slower, the fades shorter). */
  @media (prefers-reduced-motion: reduce) {
    .ss-blob, .ss-hero-glow, .ss-wordmark { animation: none !important; }
    .ss-logo .ss-draw { animation: none !important; stroke-dashoffset: 0; }
    img[data-testid="stSidebarLogo"], img[data-testid="stHeaderLogo"] { transition: none !important; transform: none !important; }
    .ss-wordmark { background-position: 0 0; }
    .ss-tape-track { animation-duration: calc(var(--ss-tape-dur, 30s) * 1.4); }
  }

  /* ---------- Touch devices: let swipes scroll the page, not pan/zoom the chart ---------- */
  @media (hover: none) and (pointer: coarse) {
    [data-testid="stPlotlyChart"] .draglayer, [data-testid="stPlotlyChart"] .nsewdrag, [data-testid="stPlotlyChart"] .drag,
    [data-testid="stPlotlyChart"] .rangeslider-container { pointer-events: none !important; }
    [data-testid="stPlotlyChart"] .js-plotly-plot, [data-testid="stPlotlyChart"] .plot-container,
    [data-testid="stPlotlyChart"] .svg-container { touch-action: pan-y pinch-zoom !important; }
    [data-testid="stPlotlyChart"] .modebar-container { display: none; }
  }

  /* ---------- Phones and small tablets ---------- */
  @media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] { padding: 3.2rem .9rem 6rem !important; }   /* room under the chat button */
    [data-testid="stSidebar"] { background: var(--ss-side); -webkit-backdrop-filter: none; backdrop-filter: none; }
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] { gap: .7rem; }
    h1 { font-size: 1.65rem !important; line-height: 1.2 !important; }
    h2 { font-size: 1.3rem !important; }
    h3 { font-size: 1.12rem !important; }
    h4 { font-size: 1rem !important; }
    [data-testid="stHeading"] h2, [data-testid="stHeading"] h3 { padding-top: .6rem !important; }
    /* metric cards: 2 per row instead of stacking one per row */
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stMetric"]) { flex-wrap: wrap !important; gap: .6rem !important; }
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stMetric"]) > [data-testid="stColumn"] {
        width: calc(50% - .3rem) !important; flex: 0 0 calc(50% - .3rem) !important; min-width: calc(50% - .3rem) !important; }
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stMetric"]) > [data-testid="stColumn"]:not(:has([data-testid="stMetric"], .stMarkdown)) { display: none; }
    [data-testid="stMetric"] { padding: 10px 12px; }
    [data-testid="stMetricValue"] { font-size: 1.15rem; }
    [data-testid="stMetricLabel"] p { font-size: .74rem; }
    div[class*="st-key-snap_"] { padding: 10px 12px 12px; }
    .ss-card { padding: 14px 16px; }
    [data-testid="stMarkdownContainer"] table td, [data-testid="stMarkdownContainer"] table th { min-width: 10.5rem; padding: 9px 12px; font-size: .85rem; }
    [data-testid="stMarkdownContainer"] table td:first-child, [data-testid="stMarkdownContainer"] table th:first-child {
        min-width: 7.5rem; font-weight: 600; box-shadow: 1px 0 0 color-mix(in srgb, var(--ss-border) 90%, transparent); }
    /* pill rows scroll sideways like app chips */
    /* position: relative keeps the hidden radio inputs inside this scroller; without it they poke out to the
       right and make the whole page scroll sideways */
    [data-testid="stRadioGroup"][aria-orientation="horizontal"] { position: relative; flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none;
        -webkit-overflow-scrolling: touch; padding-bottom: 2px; }
    [data-testid="stRadioGroup"][aria-orientation="horizontal"]::-webkit-scrollbar { display: none; }
    [data-testid="stRadioGroup"][aria-orientation="horizontal"] [data-testid="stRadioOption"] { flex: 0 0 auto; padding: 5px 12px; }
    [data-testid="stRadioGroup"][aria-orientation="horizontal"] [data-testid="stRadioOption"] p { white-space: nowrap; }
    .ss-hero2 { padding: 1.6rem .4rem 1rem; }
    .ss-hero-glow { height: 200px; }
    .ss-logo { width: 54px; height: 54px; }
    .ss-wordmark { font-size: 2.7rem; }
    .ss-brand { gap: .7rem; }
    .ss-tagline { font-size: .95rem; }
    .ss-team { font-size: .8rem; }
    .ss-tape-item { padding: .45rem 1rem; font-size: .8rem; }
  }
"""


# ---------- Deep Space theme (only loaded when it is picked) ----------
# Inspired by premium dark SaaS pages: bold Inter headings, frosted-glass cards, mint pill buttons,
# and a glowing planet with gold "radar pings" behind the Home hero. Pure CSS: no 3D library, no extra downloads.
_SPACE_CSS = """
  :root { --ss-head: 'Inter', 'Noto Sans Devanagari', 'Nirmala UI', 'Mangal', sans-serif;
          --sp-mint: #5DF0A8; --sp-mint2: #2FD38A; --sp-ink: #032018; --sp-gold: #FFD27A; --sp-glow: #3A6CFF; }
  h1, h2, h3 { font-weight: 800 !important; letter-spacing: -.03em !important; }
  /* buttons: mint gradient pill for the main action, frosted outline for the rest */
  [data-testid="stBaseButton-primary"] { border-radius: 999px !important; border: 0 !important; color: var(--sp-ink) !important;
      background: linear-gradient(180deg, var(--sp-mint), var(--sp-mint2)) !important; font-weight: 600 !important;
      box-shadow: 0 10px 30px -10px rgba(93,240,168,.6), inset 0 1px 0 rgba(255,255,255,.4) !important;
      transition: transform .18s ease, box-shadow .25s ease !important; }
  [data-testid="stBaseButton-primary"] p { color: var(--sp-ink) !important; }
  [data-testid="stBaseButton-secondary"] { border-radius: 999px !important; transition: transform .18s ease, background .2s ease !important; }
  @media (hover: hover) {
    [data-testid="stBaseButton-primary"]:hover { transform: translateY(-2px); box-shadow: 0 16px 38px -10px rgba(93,240,168,.75) !important; }
    [data-testid="stBaseButton-secondary"]:hover { transform: translateY(-2px); }
  }
  /* cards: soft mint glint in the top-left corner on hover */
  .ss-card, [data-testid="stMetric"], div[class*="st-key-guide_"] { position: relative; }
  .ss-card::before, [data-testid="stMetric"]::before { content: ""; position: absolute; inset: 0; border-radius: inherit; pointer-events: none;
      background: radial-gradient(120% 120% at 0% 0%, rgba(93,240,168,.10), transparent 45%); opacity: 0; transition: opacity .3s ease; }
  @media (hover: hover) { .ss-card:hover::before, [data-testid="stMetric"]:hover::before { opacity: 1; } }
  [data-testid="stMetricValue"] { font-weight: 800; }

  /* Home hero: big bold wordmark with a mint gradient, a planet rising from below */
  .ss-hero2 { padding-bottom: 190px; overflow: hidden;
      -webkit-mask-image: linear-gradient(transparent, #000 7%, #000 72%, transparent); mask-image: linear-gradient(transparent, #000 7%, #000 72%, transparent); }
  .ss-hero-bg { background-image: radial-gradient(circle, color-mix(in srgb, var(--ss-primary2) 30%, transparent) 1px, transparent 1.6px); }
  .ss-hero-glow { display: none; }
  .ss-wordmark { font-family: 'Inter', sans-serif; font-weight: 900; letter-spacing: -.05em;
      background: linear-gradient(180deg, var(--ss-primary) 0%, var(--ss-primary) 40%, var(--sp-mint2) 100%);
      -webkit-background-clip: text; background-clip: text; animation: none; }
  .ss-logo rect { fill: url(#ss-mint); }
  .ss-logo polyline { stroke: var(--sp-ink); }
  .ss-team { text-transform: uppercase; letter-spacing: .16em; font-size: .74rem; font-weight: 600; }
  .ss-tagline { font-weight: 500; }
  .ss-planet { position: absolute; z-index: -1; left: 50%; bottom: -560px; width: 760px; height: 760px; translate: -50% 0;
      border-radius: 50%; pointer-events: none;
      background: radial-gradient(circle at 34% 26%, #9fd6ff 0%, #3a7bd5 22%, #163d7a 48%, #0a1d40 72%, #050b1c 100%);
      box-shadow: 0 0 0 2px rgba(193,250,255,.35), 0 0 46px 6px rgba(58,108,255,.55), 0 0 110px 18px rgba(58,108,255,.22),
                  inset -40px -30px 90px rgba(0,0,0,.65), inset 12px 10px 40px rgba(193,250,255,.35);
      animation: sp-rise 1.9s cubic-bezier(.22,.7,.2,1) both; }
  /* drifting "land and cloud" bands, clipped to the globe */
  .ss-planet { overflow: hidden; }
  .ss-planet::before { content: ""; position: absolute; inset: 0; border-radius: 50%; opacity: .5; will-change: transform;
      background:
        radial-gradient(28% 16% at 22% 40%, rgba(120,200,150,.55), transparent 70%),
        radial-gradient(22% 12% at 60% 30%, rgba(140,210,160,.45), transparent 70%),
        radial-gradient(30% 10% at 75% 55%, rgba(255,255,255,.35), transparent 70%),
        radial-gradient(40% 9% at 35% 62%, rgba(255,255,255,.28), transparent 70%),
        radial-gradient(18% 14% at 48% 48%, rgba(120,190,140,.45), transparent 70%);
      animation: sp-turn 90s linear infinite; }
  .ss-planet::after { content: ""; position: absolute; inset: -2px; border-radius: 50%;
      background: radial-gradient(circle at 50% 50%, transparent 66%, rgba(193,250,255,.45) 70%, transparent 72%); }
  .ss-ping { position: absolute; width: 7px; height: 7px; border-radius: 50%; background: var(--sp-gold);
      box-shadow: 0 0 10px 2px rgba(255,210,122,.8); }
  .ss-ping::after { content: ""; position: absolute; inset: -9px; border-radius: 50%; border: 1.5px solid var(--sp-gold);
      animation: sp-ping 2.4s ease-out infinite; animation-delay: inherit; }
  @keyframes sp-ping { from { transform: scale(.2); opacity: 1; } to { transform: scale(1.6); opacity: 0; } }
  @keyframes sp-rise { from { transform: translateY(220px); opacity: 0; } to { transform: none; opacity: 1; } }
  @keyframes sp-turn { to { transform: rotate(-360deg); } }
  .ss-hero2 .ss-brand, .ss-hero2 .ss-tagline, .ss-hero2 .ss-team { animation: sp-up .7s cubic-bezier(.22,.7,.2,1) both; }
  .ss-hero2 .ss-tagline { animation-delay: .18s; } .ss-hero2 .ss-team { animation-delay: .3s; } .ss-hero2 .ss-tape { animation: sp-up .7s .42s cubic-bezier(.22,.7,.2,1) both; }
  @keyframes sp-up { from { opacity: 0; transform: translateY(26px); } to { opacity: 1; transform: none; } }
  .ss-tape { -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px); }
  @media (max-width: 768px) { .ss-hero2 { padding-bottom: 130px; } .ss-planet { width: 480px; height: 480px; bottom: -370px; } }
  @media (prefers-reduced-motion: reduce) {
    .ss-planet, .ss-planet::before, .ss-ping::after, .ss-hero2 .ss-brand, .ss-hero2 .ss-tagline, .ss-hero2 .ss-team, .ss-hero2 .ss-tape { animation: none !important; }
  }
"""

# Deep Space in light mode: a daylight sky, navy-to-green headings and bright white cards.
_SPACE_LIGHT_CSS = """
  .stApp { background-image:
        radial-gradient(1100px 520px at 50% -14%, rgba(58,108,255,.13), transparent 62%),
        radial-gradient(800px 420px at 105% 105%, rgba(14,159,110,.10), transparent 60%),
        radial-gradient(700px 380px at -8% 40%, rgba(93,240,168,.08), transparent 60%) !important; }
  h1, h2 { background: linear-gradient(180deg, #0B3D5C 35%, #0E9F6E); -webkit-background-clip: text; background-clip: text;
           color: transparent !important; }
  .ss-wordmark { background: linear-gradient(180deg, #0B3D5C 0%, #0B3D5C 40%, #0E9F6E 100%); -webkit-background-clip: text; background-clip: text; }
  [data-testid="stMetricValue"] div { background: linear-gradient(180deg, #0B3D5C, #0E9F6E); -webkit-background-clip: text;
      background-clip: text; color: transparent; }
  .ss-card, [data-testid="stMetric"], div[class*="st-key-guide_"], div[class*="st-key-snap_"] {
      box-shadow: 0 1px 2px rgba(11,61,92,.05), 0 14px 34px -18px rgba(11,61,92,.28) !important; }
  .ss-planet { box-shadow: 0 0 0 2px rgba(255,255,255,.7), 0 0 40px 6px rgba(58,108,255,.30), 0 0 100px 16px rgba(93,240,168,.16),
                           inset -40px -30px 90px rgba(0,0,0,.45), inset 12px 10px 40px rgba(193,250,255,.5) !important; }
"""

# Dark mode, every theme: Streamlit's own boxes (inputs, dropdowns, dialogs, menus) take the theme's colours
# instead of one shared navy.
_DARK_WIDGETS_CSS = """
  [data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="input"] > div, [data-baseweb="textarea"],
  [data-baseweb="textarea"] > div, [data-testid="stNumberInputContainer"], [data-testid="stChatInput"] > div,
  [data-testid="stChatInput"] textarea {
      background-color: color-mix(in srgb, var(--ss-card) 80%, #000) !important; border-color: var(--ss-border) !important; }
  div[role="dialog"], [data-testid="stPopoverBody"], [data-baseweb="popover"] ul, [data-baseweb="menu"] {
      background-color: var(--ss-card) !important; }
  [data-testid="stBaseButton-secondary"] { background-color: color-mix(in srgb, var(--ss-card) 80%, transparent) !important;
      border-color: var(--ss-border) !important; }
  [data-testid="stExpander"] details summary:hover, [data-testid="stPageLink"] a:hover { background: var(--ss-chip) !important; }
  hr { border-color: var(--ss-border) !important; }
  /* the selected pill uses the bright dark-mode accent, so its label needs dark text to stay readable */
  [data-testid="stRadioGroup"][aria-orientation="horizontal"] [data-testid="stRadioOption"]:has(input:checked) p { color: #0A0F18 !important; }
  .st-key-chatfab button p, .st-key-chatfab button [data-testid="stIconMaterial"] { color: #0A0F18 !important; }
"""

# Extra layer for Deep Space in dark mode: starfield, glass cards, white-to-mint headings.
_SPACE_DARK_CSS = """
  .stApp { background-color: #04060F;
      background-image:
        radial-gradient(1px 1px at 12% 18%, rgba(207,224,255,.9), transparent 60%),
        radial-gradient(1px 1px at 73% 9%, rgba(207,224,255,.7), transparent 60%),
        radial-gradient(1.5px 1.5px at 38% 42%, rgba(207,224,255,.6), transparent 60%),
        radial-gradient(1px 1px at 88% 36%, rgba(207,224,255,.8), transparent 60%),
        radial-gradient(1px 1px at 57% 71%, rgba(207,224,255,.5), transparent 60%),
        radial-gradient(1.5px 1.5px at 22% 83%, rgba(207,224,255,.6), transparent 60%),
        radial-gradient(1px 1px at 93% 88%, rgba(207,224,255,.7), transparent 60%),
        radial-gradient(1200px 520px at 50% -12%, rgba(58,108,255,.20), transparent 62%),
        radial-gradient(800px 420px at 105% 110%, rgba(93,240,168,.07), transparent 60%) !important;
      background-size: 420px 420px, 380px 380px, 520px 520px, 460px 460px, 340px 340px, 480px 480px, 400px 400px, auto, auto !important;
      }
  [data-testid="stSidebar"] { background: rgba(6,10,24,.82); border-right: 1px solid rgba(150,175,230,.12); }
  .ss-card, [data-testid="stMetric"], div[class*="st-key-guide_"], div[class*="st-key-snap_"], [data-testid="stExpander"] details {
      background: rgba(12,18,38,.55) !important; border-color: rgba(150,175,230,.12) !important;
      box-shadow: 0 30px 80px -40px rgba(0,0,0,.75) !important; }
  .ss-card:hover, [data-testid="stMetric"]:hover { background: rgba(16,24,48,.65) !important; border-color: rgba(150,175,230,.22) !important; }
  h1, h2 { background: linear-gradient(180deg, #FFFFFF 30%, var(--sp-mint)); -webkit-background-clip: text; background-clip: text;
           color: transparent !important; text-shadow: none; }
  h3 { color: #F3F6FF !important; }
  [data-testid="stMetricValue"] div { background: linear-gradient(180deg, #FFFFFF, var(--sp-mint)); -webkit-background-clip: text;
      background-clip: text; color: transparent; }
  .ss-wordmark { background: linear-gradient(180deg, #FFFFFF 0%, #FFFFFF 35%, var(--sp-mint) 100%); -webkit-background-clip: text; background-clip: text; }
  .ss-hero-bg { display: none; }
  [data-testid="stBaseButton-secondary"] { background: rgba(255,255,255,.04) !important; border-color: rgba(150,175,230,.22) !important;
      -webkit-backdrop-filter: blur(10px); backdrop-filter: blur(10px); }
  [data-testid="stBaseButton-secondary"]:hover { background: rgba(255,255,255,.09) !important; }
  .ss-chip, [data-testid="stPageLink"] a { background: rgba(93,240,168,.10) !important; border: 1px solid rgba(93,240,168,.18); }
"""


# Animated market background: one canvas behind every page (price lines drawing themselves, drifting candles,
# floating ticker tags, a moving chart grid). Desktop: the lines follow the mouse a little and a chart crosshair
# reads them. Colours come from the theme's CSS variables, so it follows theme and dark-mode changes.
# Purely decorative: random walks, not real prices. Pauses in hidden tabs; still picture with reduced motion.
_BG_JS = """
<script>
(function () {
  var APP = '[data-testid="stApp"]', w = window;
  if (!document.querySelector(APP)) { try { if (window.parent.document.querySelector(APP)) w = window.parent; } catch (e) {} }
  if (w.__ssBg) return;
  w.__ssBg = true;
  var doc = w.document, cv = doc.createElement('canvas'), ctx = cv.getContext('2d');
  cv.className = 'ss-bg-canvas'; cv.setAttribute('aria-hidden', 'true');
  function mount() { var app = doc.querySelector(APP); if (app && cv.parentNode !== app) app.insertBefore(cv, app.firstChild); }
  mount(); w.setInterval(mount, 1500);
  var still = w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = w.matchMedia && w.matchMedia('(pointer: fine)').matches;
  var W = 0, H = 0, dpr = 1, STEP = 14, SPEED = 9;   // px between points, px per second
  var C = {}, dark = false;
  function rgb(v, fb) {
    v = (v || '').trim(); if (!v) return fb;
    if (v[0] === '#') { if (v.length === 4) v = '#' + v[1] + v[1] + v[2] + v[2] + v[3] + v[3];
      return [parseInt(v.substr(1, 2), 16), parseInt(v.substr(3, 2), 16), parseInt(v.substr(5, 2), 16)]; }
    var m = v.match(/[0-9.]+/g); return m ? [+m[0], +m[1], +m[2]] : fb;
  }
  function colours() {
    var cs = w.getComputedStyle(doc.documentElement);
    var bg = rgb(cs.getPropertyValue('--ss-bg'), [255, 255, 255]);
    dark = (bg[0] * .299 + bg[1] * .587 + bg[2] * .114) < 110;
    C.main = rgb(cs.getPropertyValue('--ss-primary2'), [47, 109, 181]);
    C.acc = rgb(cs.getPropertyValue('--sp-mint'), null) || rgb(cs.getPropertyValue('--ss-primary'), C.main);
    C.alt = rgb(cs.getPropertyValue('--sp-glow'), null) || C.main;
    C.up = rgb(cs.getPropertyValue('--ss-up'), [10, 159, 58]);
    C.down = rgb(cs.getPropertyValue('--ss-down'), [229, 72, 77]);
    C.text = rgb(cs.getPropertyValue('--ss-text'), [30, 40, 50]);
    C.k = dark ? 1 : .55;                                // everything softer on light backgrounds
  }
  function col(c, a) { return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (a * C.k).toFixed(3) + ')'; }
  function walk(n, v, vol) { var a = []; for (var i = 0; i < n; i++) { v += (Math.random() - .5) * vol - v * .04; a.push(v); } return a; }
  var lines = [], candles = [], tags = [], off = 0, t0 = 0, gridX = 0;
  var NAMES = ['NIFTY 50', 'SENSEX', 'HDFCBANK', 'ICICIBANK', 'TCS', 'INFY', 'RELIANCE', 'SBIN', 'AXISBANK', 'KOTAKBANK', 'ITC', 'LT', 'BANK NIFTY', 'WIPRO'];
  function newTag(y) { var ch = (Math.random() - .42) * 3.2;
    return { x: Math.random() * W, y: y == null ? H + 20 : y, v: 6 + Math.random() * 10, ch: ch,
             txt: NAMES[(Math.random() * NAMES.length) | 0] + (ch >= 0 ? '  \\u25B2 ' : '  \\u25BC ') + Math.abs(ch).toFixed(2) + '%' }; }
  function newCandle(prev) { var o = prev ? prev.c : 0, c = o + (Math.random() - .5) * 1.6 - o * .05;
    return { o: o, c: c, h: Math.max(o, c) + Math.random() * .7, l: Math.min(o, c) - Math.random() * .7 }; }
  function size() {
    dpr = 1; W = w.innerWidth; H = w.innerHeight;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var n = Math.ceil(W / STEP) + 3;
    lines = [0, 1, 2].map(function (i) { return { pts: walk(n, 0, 1.2 + i * .25), base: .30 + i * .2, amp: .07 + i * .015, seed: i }; });
    candles = []; for (var i = 0; i < Math.ceil(W / 16) + 3; i++) candles.push(newCandle(candles[i - 1]));
    tags = []; for (var j = 0; j < Math.max(6, Math.round(W / 160)); j++) tags.push(newTag(Math.random() * H));
  }
  var mx = -1, my = -1, px = 0, py = 0;
  if (fine) {
    doc.addEventListener('mousemove', function (e) { mx = e.clientX; my = e.clientY; }, { passive: true });
    doc.addEventListener('mouseleave', function () { mx = -1; }, { passive: true });
  }
  function yOf(L, i, s) { var v = L.pts[i]; return H * L.base + v * H * L.amp / 4 + s; }
  function draw(dt) {
    ctx.clearRect(0, 0, W, H);
    var tx = mx < 0 ? 0 : (mx / W - .5), ty = my < 0 ? 0 : (my / H - .5);
    px += (tx - px) * .06; py += (ty - py) * .06;
    // moving grid
    gridX = (gridX + SPEED * dt) % 64;
    ctx.lineWidth = 1; ctx.strokeStyle = col(C.text, dark ? .045 : .06); ctx.beginPath();
    for (var gx = -gridX; gx < W; gx += 64) { ctx.moveTo(gx, 0); ctx.lineTo(gx, H); }
    for (var gy = 32; gy < H; gy += 64) { ctx.moveTo(0, gy); ctx.lineTo(W, gy); }
    ctx.stroke();
    // mouse spotlight
    if (mx >= 0) { var g = ctx.createRadialGradient(mx, my, 0, mx, my, 320);
      g.addColorStop(0, col(C.main, .10)); g.addColorStop(1, col(C.main, 0)); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
    // price lines
    off += SPEED * dt;
    while (off >= STEP) { off -= STEP; lines.forEach(function (L) { var a = L.pts, v = a[a.length - 1];
      a.shift(); a.push(v + (Math.random() - .5) * (1.2 + L.seed * .25) - v * .04); }); }
    var colsL = [C.alt, C.acc, C.up];
    var cross = [];
    lines.forEach(function (L, k) {
      var shift = py * 26 * (k + 1), dx = px * 18 * (k + 1), c = colsL[k];
      ctx.beginPath();
      for (var i = 0; i < L.pts.length; i++) { var x = i * STEP - off + dx, y = yOf(L, i, shift); if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); }
      ctx.strokeStyle = col(c, dark ? .42 : .38); ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.lineTo(W + 40, H); ctx.lineTo(-40, H); ctx.closePath();
      var f = ctx.createLinearGradient(0, H * (L.base - L.amp), 0, H);
      f.addColorStop(0, col(c, dark ? .09 : .07)); f.addColorStop(1, col(c, 0)); ctx.fillStyle = f; ctx.fill();
      // live dot at the newest point
      var li = Math.min(L.pts.length - 1, Math.floor((W * .86 - dx + off) / STEP)), lx = li * STEP - off + dx, ly = yOf(L, li, shift);
      var pulse = (t0 * .6 + k * .33) % 1;
      ctx.fillStyle = col(c, .85); ctx.beginPath(); ctx.arc(lx, ly, 2.6, 0, 6.29); ctx.fill();
      ctx.strokeStyle = col(c, .5 * (1 - pulse)); ctx.lineWidth = 1.2; ctx.beginPath(); ctx.arc(lx, ly, 3 + pulse * 14, 0, 6.29); ctx.stroke();
      if (mx >= 0) { var ci = Math.round((mx - dx + off) / STEP); if (ci >= 0 && ci < L.pts.length) cross.push([mx, yOf(L, ci, shift), c, L.pts[ci]]); }
    });
    // crosshair that reads the lines under the mouse
    if (mx >= 0) {
      ctx.setLineDash([4, 5]); ctx.strokeStyle = col(C.text, .16); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(mx, 0); ctx.lineTo(mx, H); ctx.stroke(); ctx.setLineDash([]);
      ctx.font = '600 11px Inter, sans-serif';
      cross.forEach(function (p) { ctx.fillStyle = col(p[2], .9); ctx.beginPath(); ctx.arc(p[0], p[1], 3.5, 0, 6.29); ctx.fill();
        var lab = (p[3] >= 0 ? '+' : '') + (p[3] * 1.1).toFixed(2) + '%'; ctx.fillStyle = col(p[2], .75); ctx.fillText(lab, p[0] + 8, p[1] - 6); });
    }
    // candles along the bottom
    var cw = 16, baseY = H * .9, sc = H * .022;
    var coff = (t0 * SPEED) % cw;
    if (t0 * SPEED / cw > candles.__n + 1 || candles.__n == null) { candles.__n = Math.floor(t0 * SPEED / cw); candles.shift(); candles.push(newCandle(candles[candles.length - 1])); }
    for (var q = 0; q < candles.length; q++) { var cd = candles[q], x0 = q * cw - coff, cc = cd.c >= cd.o ? C.up : C.down;
      ctx.strokeStyle = col(cc, dark ? .26 : .22); ctx.fillStyle = col(cc, dark ? .20 : .16); ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(x0 + 4, baseY - cd.h * sc); ctx.lineTo(x0 + 4, baseY - cd.l * sc); ctx.stroke();
      var top = baseY - Math.max(cd.o, cd.c) * sc, hgt = Math.max(1.5, Math.abs(cd.c - cd.o) * sc); ctx.fillRect(x0 + 1, top, 6, hgt); }
    // floating ticker tags
    ctx.font = '600 11px Inter, sans-serif';
    tags.forEach(function (tg, i) { tg.y -= tg.v * dt; if (tg.y < -20) tags[i] = tg = newTag();
      var a = Math.min(1, (H - tg.y) / 160, (tg.y + 20) / 160) * (dark ? .32 : .30);
      ctx.fillStyle = col(tg.ch >= 0 ? C.up : C.down, a); ctx.fillText(tg.txt, tg.x, tg.y); });
  }
  // Scrolling always wins: stop drawing while the page moves or a finger is down, resume shortly after.
  var busyUntil = 0, touching = false;
  function busy() { busyUntil = w.performance.now() + 400; }
  ['scroll', 'wheel', 'touchmove'].forEach(function (ev) { doc.addEventListener(ev, busy, { passive: true, capture: true }); });
  doc.addEventListener('touchstart', function () { touching = true; busy(); }, { passive: true, capture: true });
  doc.addEventListener('touchend', function () { touching = false; busy(); }, { passive: true, capture: true });
  var FPS = fine ? 24 : 12;                            // phones and tablets: a calmer, cheaper backdrop
  var shown = true; w.setInterval(function () { shown = w.getComputedStyle(cv).display !== 'none'; }, 1000);
  var last = 0, acc = 0;
  function frame(ts) {
    w.requestAnimationFrame(frame);
    if (doc.hidden || touching || !shown || ts < busyUntil) { last = ts; acc = 0; return; }
    var dt = Math.min(.1, (ts - (last || ts)) / 1000); last = ts; acc += dt;
    if (acc < 1 / FPS) return;
    t0 += acc; draw(acc); acc = 0;
  }
  colours(); size(); w.setInterval(colours, 300);
  w.addEventListener('resize', function () { size(); if (still) draw(0); });
  if (still) { draw(0); w.setInterval(function () { draw(0); }, 1000); } else w.requestAnimationFrame(frame);
})();
</script>
"""


# With the moving background on, blur effects would have to be recomputed on every frame (the main cause of
# lag on phones). Drop them and give cards a nearly solid fill instead; they look the same and scroll smoothly.
_BG_ON_CSS = """
  *, *::before, *::after { -webkit-backdrop-filter: none !important; backdrop-filter: none !important; }
  [data-testid="stMetric"], .ss-card, div[class*="st-key-guide_"], div[class*="st-key-snap_"], [data-testid="stExpander"] details,
  .ss-tape { background: color-mix(in srgb, var(--ss-card) 94%, transparent) !important; }
  [data-testid="stSidebar"] { background: var(--ss-side) !important; }
"""

def inject_css():
    t = T()
    hue = _hue_shift(THEMES.get(st.session_state.get("ui_theme", "Hunch Classic"), THEMES["Hunch Classic"])["primary2"])
    st.markdown(f"""
    <style>
      :root {{ --ss-primary: {t['primary']}; --ss-primary2: {t['primary2']}; --ss-bg: {t['bg']}; --ss-card: {t['card']};
               --ss-side: {t['side']}; --ss-border: {t['border']}; --ss-text: {t['text']}; --ss-muted: {t['muted']};
               --ss-chip: {t['chip']}; --ss-hero1: {t['hero1']}; }}
      {_BASE_CSS}
      .st-key-mode_watch {{ display: none !important; }}
      .ss-bg-canvas {{ position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none;
                      display: {"block" if st.session_state.get("anim_bg", True) else "none"}; }}
      [data-testid="stAppViewContainer"] {{ z-index: 1; background: transparent; }}
      {_SPACE_CSS if is_space() else ""}
      {_SPACE_DARK_CSS if is_space() and is_dark() else ""}
      {_SPACE_LIGHT_CSS if is_space() and not is_dark() else ""}
      {_DARK_WIDGETS_CSS if is_dark() else ""}
      {_BG_ON_CSS if st.session_state.get("anim_bg", True) else ""}
      [data-testid="stSidebar"] {{ background: color-mix(in srgb, var(--ss-side) 80%, transparent) !important;
                                   border-right: 1px solid color-mix(in srgb, var(--ss-border) 70%, transparent); }}
      /* recolour Streamlit's built-in blue widget accents to the theme colour (greys and text unaffected) */
      [data-testid="stMultiSelectTagsContainer"] span[role="group"] > span {{ background-color: #2F6DB5 !important; color: #fff !important;
          border-radius: 999px !important; }}
      [data-testid="stSlider"], [data-testid="stRadioGroup"][aria-orientation="vertical"], [data-testid="stCheckbox"],
      [data-testid="stToggle"], [data-testid="stMultiSelectTagsContainer"] {{ filter: hue-rotate({hue:.0f}deg); }}
    </style>
    """, unsafe_allow_html=True)
    reveal_js()


# Scroll fade. Works on every browser (iOS Safari included): a small script marks cards, tables
# and charts and, on every scroll frame, fades them by their position: in from the bottom edge, out at the top.
# A MutationObserver picks up elements Streamlit adds on later reruns. Installed once per browser tab.
_REVEAL_JS = """
<script>
(function () {
  // Find the window that holds the app: this one (st.html), or the parent when run from a component iframe.
  // Never assume the parent: on Streamlit Cloud the whole app sits inside a frame of the streamlit.app page.
  var APP = '[data-testid="stApp"]', w = window;
  if (!document.querySelector(APP)) {
    try { if (window.parent.document.querySelector(APP)) w = window.parent; } catch (e) {}
  }
  if (w.__ssReveal) return;
  w.__ssReveal = true;
  var doc = w.document;
  var SEL = '[data-testid="stMetric"], .ss-card, div[class*="st-key-snap_"], div[class*="st-key-guide_"], ' +
            '[data-testid="stPlotlyChart"], [data-testid="stHeading"], ' +
            '[data-testid="stDataFrame"], [data-testid="stTable"], [data-testid="stMarkdownContainer"] table, ' +
            '[data-testid="stImage"], [data-testid="stExpander"], [data-testid="stAlert"]';
  var els = [];
  function clamp(x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
  function scroller() {
    var c = doc.querySelector('[data-testid="stMain"]') || doc.querySelector('[data-testid="stAppViewContainer"]');
    for (var n = c; n && n !== doc.body; n = n.parentElement) {
      if (n.scrollHeight > n.clientHeight + 1 && /(auto|scroll)/.test(w.getComputedStyle(n).overflowY)) return n;
    }
    return doc.scrollingElement || doc.documentElement;
  }
  function update() {
    var vh = w.innerHeight || doc.documentElement.clientHeight;
    var sc = scroller();
    var below = Math.max(0, sc.scrollHeight - sc.scrollTop - sc.clientHeight);   // scroll left downwards
    var above = Math.max(0, sc.scrollTop);                                         // scroll left upwards
    var zone = Math.max(90, vh * 0.28);            // how far (px) an element travels while it fades
    var top = 56;                                  // under Streamlit's top bar
    els = els.filter(function (el) { return el.isConnected; });
    els.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.height === 0) return;
      var z = Math.min(zone, Math.max(60, r.height * 0.75));
      // near the ends of the page, shrink the fade distance so everything is fully shown at the very top/bottom
      var zin = Math.min(z, vh - r.top + below), zout = Math.min(z, r.bottom - top + above);
      var pin = zin <= 0 ? 1 : clamp((vh - r.top) / zin);         // 0 = top edge at the bottom of the screen
      var pout = zout <= 0 ? 1 : clamp((r.bottom - top) / zout);  // 0 = bottom edge at the top of the screen
      var p = Math.min(pin, pout);
      var e = 1 - Math.pow(1 - p, 2);              // ease-out
      var dy = (1 - e) * (pin <= pout ? 46 : -46);
      el.style.opacity = e.toFixed(3);
      el.style.transform = p >= 1 ? '' : 'translate3d(0,' + dy.toFixed(1) + 'px,0) scale(' + (0.94 + 0.06 * e).toFixed(4) + ')';
    });
  }
  var ticking = false;
  function onScroll() {
    if (ticking) return; ticking = true;
    w.requestAnimationFrame(function () { ticking = false; update(); });
  }
  doc.addEventListener('scroll', onScroll, { capture: true, passive: true });   // catches Streamlit's inner scroller
  w.addEventListener('resize', onScroll, { passive: true });
  var ro = w.ResizeObserver ? new w.ResizeObserver(onScroll) : null;   // charts finishing drawing shift the layout
  function scan() {
    doc.querySelectorAll(SEL).forEach(function (el) {
      if (el.__ssSeen || el.closest('[data-testid="stSidebar"]')) return;
      if (el.parentElement && el.parentElement.closest('.ss-reveal')) return;   // animate the outer card only
      el.__ssSeen = true;
      el.classList.add('ss-reveal');
      els.push(el);
      if (ro) ro.observe(el);
    });
    update();
  }
  scan();
  var pending = false;
  new w.MutationObserver(function () {
    if (pending) return; pending = true;
    w.requestAnimationFrame(function () { pending = false; scan(); });
  }).observe(doc.body, { childList: true, subtree: true });
})();
</script>
"""


def reveal_js():
    for code in (_REVEAL_JS, _BG_JS):
        try:
            st.html(code, unsafe_allow_javascript=True)
        except TypeError:                     # older Streamlit: run it from a tiny component iframe instead
            import streamlit.components.v1 as components
            components.html(code, height=0)


def learning_notice():
    """SEBI-safe note for pages that show signals, predictions or scores."""
    st.info(_t("**For learning only.** Hunch is a student project. It is not registered with SEBI as an investment "
               "adviser or research analyst, and nothing on this page is a recommendation to buy or sell any stock."),
            icon=":material/school:")


def header(title: str, subtitle: str = "", page: str | None = None):
    st.title(_t(title))
    if subtitle:
        st.markdown(f"<div class='ss-muted' style='font-size:1.05rem;margin-top:-6px'>{_t(subtitle)}</div>",
                    unsafe_allow_html=True)
    if page:
        key_terms(page)
    if subtitle or page:
        st.write("")


def _is_time_axis(fig: go.Figure) -> bool:
    for tr in fig.data:
        x = getattr(tr, "x", None)
        if x is not None and len(x) > 1:
            try:
                return pd.api.types.is_datetime64_any_dtype(pd.Series(x[:5])) or isinstance(x[0], pd.Timestamp)
            except Exception:
                return False
    return False


def _span_days(fig: go.Figure) -> float:
    lo, hi = None, None
    for tr in fig.data:
        x = getattr(tr, "x", None)
        if x is None or len(x) < 2:
            continue
        xs = pd.to_datetime(pd.Series(x), errors="coerce").dropna()
        if xs.empty:
            continue
        lo = xs.min() if lo is None else min(lo, xs.min())
        hi = xs.max() if hi is None else max(hi, xs.max())
    return (hi - lo).days if lo is not None else 0


def style(fig: go.Figure, height: int = 420, y_title: str | None = None, x_title: str | None = None,
          movable: bool = True):
    """House style for every chart. Time charts become movable: drag to pan, range buttons, a slider."""
    t = T()
    mobile = is_mobile()
    if mobile:                                   # phones: shorter charts, no range slider (see end of function)
        height = max(260, int(height * 0.72))
    timey = movable and _is_time_axis(fig)
    single = not getattr(fig, "_grid_ref", None) or len(fig._grid_ref) == 1
    fig.update_layout(
        height=height + (60 if timey and single and not mobile else 0), margin=dict(l=10, r=10, t=50, b=10),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="top", y=-0.22 if x_title else -0.1, x=0),
        template="plotly_dark" if is_dark() else "plotly_white", paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=t["card"], font=dict(family=FONT, color=t["text"]),
        title_font=dict(color=t["primary"], size=14 if mobile else 16, family="'Plus Jakarta Sans', " + FONT),
        hoverlabel=dict(bgcolor=t["card"], font_color=t["text"]),
    )
    fig.update_xaxes(showgrid=False, title=x_title, linecolor=t["border"])
    fig.update_yaxes(gridcolor=t["grid"], title=y_title, zerolinecolor=t["grid"])
    if timey:
        fig.update_layout(dragmode="pan")
        fig.update_xaxes(showspikes=True, spikemode="across", spikethickness=1, spikedash="dot",
                         spikecolor=t["muted"], spikesnap="cursor")
        if single:
            span = _span_days(fig)
            opts = [("1M", 1, "month", 45), ("6M", 6, "month", 200), ("1Y", 1, "year", 400),
                    ("3Y", 3, "year", 1150)]
            buttons = [dict(count=c, label=l, step=st_, stepmode="backward") for l, c, st_, need in opts if span > need]
            fig.update_layout(
                margin=dict(l=10, r=10, t=80, b=10),
                xaxis=dict(
                    rangeslider=dict(visible=True, thickness=0.07, bgcolor=t["chip"], bordercolor=t["border"]),
                    rangeselector=dict(buttons=buttons + [dict(step="all", label="All")] if buttons else [],
                                       x=1, xanchor="right", y=1.02, yanchor="bottom",
                                       bgcolor=t["chip"], activecolor=t["primary2"],
                                       font=dict(color=t["text"], size=11)),
                ),
                legend=dict(orientation="h", yanchor="top", y=-0.32 if x_title else -0.25, x=0),
            )
    if mobile:
        # no range slider and no drag-to-pan: a swipe on a phone should scroll the page, not move the chart
        fig.update_layout(dragmode=False, margin=dict(l=4, r=4, t=70 if timey and single else 44, b=4),
                          legend=dict(orientation="h", yanchor="top", y=-0.26 if x_title else -0.16, x=0,
                                      font=dict(size=10)))
        fig.update_xaxes(rangeslider_visible=False, fixedrange=True)
        fig.update_yaxes(fixedrange=True)
    return fig


def line_chart(df: pd.DataFrame, title: str, y_title: str, pct: bool = False):
    fig = go.Figure()
    for col in df:
        fig.add_trace(go.Scatter(
            x=df.index, y=df[col] * (100 if pct else 1), name=name(col), mode="lines",
            line=dict(width=2, color=color(col)),
            hovertemplate="%{y:.2f}" + ("%" if pct else "")))
    fig.update_layout(title=title)
    return style(fig, y_title=y_title)


def download_csv(df: pd.DataFrame, filename: str, label: str = "Download as CSV"):
    """Download button for any results table (tickers replaced by names)."""
    out = df.rename(index=lambda t: name(t) if isinstance(t, str) else t)
    st.download_button(_t(label), out.to_csv().encode("utf-8"), file_name=filename,
                       mime="text/csv", key=f"dl_{filename}", icon=":material/download:")


def fmt_table(df: pd.DataFrame, digits: int = 2):
    return df.rename(index=lambda t: name(t)).style.format(precision=digits, na_rep="–")


_START_PATH = [("company", "What If I Had Invested", "what-if"),
               ("what-if", "Compare Two Stocks", "compare"),
               ("compare", None, None)]


def start_next():
    """On the three "Start here" pages: a card pointing to the next step."""
    here = st.session_state.get("_current_page")
    pages = st.session_state.get("_pages", {})
    for i, (path, nxt_title, nxt) in enumerate(_START_PATH):
        if path != here:
            continue
        with st.container(key="startnext", horizontal=True, vertical_alignment="center", gap="medium"):
            if nxt:
                st.markdown(f"<div class='ss-next'><span>{_tf('Start here · step {a} of {b}', a=i + 1, b=len(_START_PATH))}</span>"
                            f"<b>{_tf('Next: {page}', page=_t(nxt_title))}</b></div>", unsafe_allow_html=True)
                if nxt in pages:
                    st.page_link(pages[nxt], label=_t("Next step"), icon=":material/arrow_forward:")
            else:
                st.markdown(f"<div class='ss-next'><span>{_t('Start here · done')}</span>"
                            f"<b>{_t('Nice work! Go deeper with Risk & Returns or the Portfolio Builder.')}</b></div>",
                            unsafe_allow_html=True)
                for p_ in ("risk", "portfolio"):
                    if p_ in pages:
                        st.page_link(pages[p_], label=_t({"risk": "Risk & Returns", "portfolio": "Portfolio Builder"}[p_]),
                                     icon=":material/arrow_forward:")


def footer():
    start_next()
    st.divider()
    team = ", ".join(nm for _, nm, _ in GROUP_MEMBERS)
    st.caption(_tf("{app} — built by {team} ({group}, {school}). For educational purposes only — not investment advice.",
                   app=APP_NAME, team=team, group=GROUP_NAME, school=SCHOOL))
