"""Floating "Ask Hunch" button + chat dialog for the rule-based assistant (utils/chatbot.py)."""
import pandas as pd
import streamlit as st

from modules.common import get_data, name
from utils import chatbot
from utils.i18n import lang as _lang, t as _t, tf as _tf
from utils.speech import transcribe


def _price_answer(tk: str) -> str:
    try:
        close, _, _, _ = get_data((tk,), prefer_live=not st.session_state.get("offline_mode", False))
        s = close[tk].dropna()
    except Exception:
        s = None
    if s is None or len(s) < 2:
        return _tf("I couldn't get a price for {name} right now.", name=name(tk))
    day = s.iloc[-1] / s.iloc[-2] - 1
    year_ago = s[s.index <= s.index[-1] - pd.Timedelta(days=365)]
    yr = s.iloc[-1] / year_ago.iloc[-1] - 1 if len(year_ago) else None
    msg = _tf("**{name}** last traded at **₹{price}** ({day} on the day", name=name(tk), price=f"{s.iloc[-1]:,.2f}",
              day=f"{day:+.2%}")
    msg += (_tf(", {yr} over the past year).", yr=f"{yr:+.1%}") if yr is not None else ").")
    return msg + " " + _tf("Prices as of {date}.", date=f"{s.index[-1]:%d %b %Y}")


def _handle(message: str, shown: str | None = None):
    """Callback: answer the message and apply any action before the app reruns.
    `shown` is what appears in the chat (a suggestion button sends its English command but shows the translation)."""
    message = (message or "").strip()
    if not message:
        return
    log = st.session_state.setdefault("chat_log", [])
    current = list(st.session_state.get("stock_multiselect") or st.session_state.get("selected_stocks") or [])
    reply = chatbot.respond(message, current)
    text = _price_answer(reply.price_of) if reply.price_of else reply.text
    log.append({"role": "user", "text": shown or message})
    log.append({"role": "assistant", "text": text, "chips": reply.chips})
    acted = False
    if reply.stocks:
        st.session_state["stock_multiselect"] = list(reply.stocks)
        st.session_state["preset_pick"] = "—"
        acted = True
    if reply.state:
        # applied on the target page, just before it draws its widgets (a widget's value set now would be
        # forgotten by the runs in between)
        st.session_state["_chat_state"] = dict(reply.state)
        st.session_state["_chat_target"] = reply.goto or st.session_state.get("_current_page")
        acted = True
    if reply.goto:
        st.session_state["_chat_goto"] = reply.goto
        acted = True
    if acted:                               # close the chat so the change is visible; show the answer as a toast
        st.session_state["_chat_apply"] = True
        st.session_state["_chat_toast"] = text


def _say(text: str):
    st.session_state.setdefault("chat_log", []).append({"role": "assistant", "text": text, "chips": []})


def _on_input():
    value = st.session_state.get("chat_in")
    if value is None:
        return
    text = getattr(value, "text", value) or ""
    audio = getattr(value, "audio", None)
    if audio is not None and not text.strip():
        heard = transcribe(audio.getvalue(), _lang())
        if heard is None:
            _say(_t("Voice input isn't available right now. Please type your question."))
        elif not heard:
            _say(_t("Sorry, I couldn't hear that clearly. Try again, or type your question."))
        else:
            _handle(heard, shown=f":material/mic: {heard}")
        return
    _handle(text)


def _on_chip(cmd: str):
    _handle(cmd, shown=_t(cmd))


def _body():
    log = st.session_state.setdefault("chat_log", [])
    if not log:
        w = chatbot.welcome()
        log.append({"role": "assistant", "text": w.text, "chips": w.chips})
    box = st.container(height=380, border=False, key="chat_log_box")
    for m in log:
        with box.chat_message(m["role"], avatar=":material/person:" if m["role"] == "user" else ":material/trending_up:"):
            st.markdown(m["text"])
    chips = log[-1].get("chips") if log[-1]["role"] == "assistant" else None
    if chips:
        with st.container(horizontal=True, gap="small", key="chat_chips"):
            for i, c in enumerate(chips):
                st.button(_t(c), key=f"chip_{len(log)}_{i}", on_click=_on_chip, args=(c,), type="secondary")
    st.chat_input(_t("Ask me anything…"), key="chat_in", on_submit=_on_input, accept_audio=True)
    st.caption(_t("A simple built-in helper: type or tap the mic to speak. It follows commands and explains terms. For education, not advice."))
    if st.session_state.pop("_chat_apply", False):
        st.rerun()                          # full rerun: apply the new watchlist / open the page


def chat_launcher():
    """Draw the floating button; open the dialog when it is clicked."""
    toast = st.session_state.pop("_chat_toast", None)   # the assistant's last answer, after it changed something
    if toast:
        st.toast(toast, icon=":material/trending_up:")
    with st.container(key="chatfab"):
        if st.button(_t("Ask Hunch"), icon=":material/forum:", key="chat_open", type="primary"):
            st.dialog(_t("Ask Hunch"), width="medium")(_body)()


def apply_pending_navigation(page_map: dict, current_path: str):
    """Called from app.py after the sidebar widgets and before the page runs: follow a page change the
    assistant asked for, then hand the target page its settings (e.g. which portfolio to show)."""
    goto = st.session_state.pop("_chat_goto", None)
    if goto and goto in page_map and goto != current_path:
        st.switch_page(page_map[goto])
    if st.session_state.get("_chat_target") == current_path:
        for k, v in st.session_state.pop("_chat_state", {}).items():
            st.session_state[k] = v
        st.session_state.pop("_chat_target", None)
