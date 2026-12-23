"""Interface language: English (default), Hindi, Kannada.

t("English text") returns the text in the chosen language, or the English text when there is no
translation yet, so an untranslated string never breaks a page. Translations live in
utils/translations/ as (English, Hindi, Kannada) rows. Numbers, company names, chart data and
news stay as they are.
"""
from __future__ import annotations

import streamlit as st

LANGS = {"en": "English", "hi": "हिन्दी", "kn": "ಕನ್ನಡ"}
_COL = {"hi": 1, "kn": 2}


def _build() -> dict:
    from utils.translations import ROWS
    table = {"hi": {}, "kn": {}}
    for row in ROWS:
        en = row[0]
        for code, i in _COL.items():
            if len(row) > i and row[i]:
                table[code][en] = row[i]
    return table


_TABLE = None


def table() -> dict:
    global _TABLE
    if _TABLE is None:
        _TABLE = _build()
    return _TABLE


def lang() -> str:
    """Current language code. Read from the ?lang= link the first time, then from the session."""
    if "ui_lang" not in st.session_state:
        # a page switch drops widget values: fall back to the saved copy, then to the link
        q = st.session_state.get("_lang_prev") or st.query_params.get("lang", "en")
        st.session_state["ui_lang"] = q if q in LANGS else "en"
    code = st.session_state.get("ui_lang") or st.session_state.get("_lang_prev", "en")
    return code if code in LANGS else "en"


def t(text: str) -> str:
    """Translate one piece of interface text (exact match), falling back to English."""
    code = lang()
    if code == "en" or not isinstance(text, str):
        return text
    return table()[code].get(text, text)


def tf(text: str, **kw) -> str:
    """Translate a template, then fill it: tf("Added {names}.", names="TCS")."""
    return t(text).format(**kw)
