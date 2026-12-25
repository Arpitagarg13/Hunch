"""Floating "Ask Hunch" button + chat dialog for the rule-based assistant (utils/chatbot.py)."""
import re
import time

import pandas as pd
import streamlit as st

import numpy as np

from modules.common import get_data, name
from utils import chatbot
from utils.config import MARKET_INDEX, RISK_FREE
from utils.data import simple_returns
from utils.portfolio_engine import max_drawdown, metrics_table
from utils.i18n import lang as _lang, t as _t, tf as _tf
from modules.voice import live_supported, voice_mic
from utils.speech import SPEECH_LANG, transcribe


def _closes(tickers: list):
    """Closing prices for these stocks. Uses the watchlist download the page already made (cached, instant)
    whenever it covers them; only other stocks trigger a new download."""
    live = not st.session_state.get("offline_mode", False)
    sel = tuple(st.session_state.get("selected_stocks") or ())
    try:
        if sel:
            close = get_data(sel, prefer_live=live)[0]
            if all(tk in close for tk in tickers):     # the watchlist download also holds the Nifty and factors
                return close
        return get_data(tuple(tickers), prefer_live=live)[0]
    except Exception:
        return None


def _price_answer(tk: str) -> str:
    close = _closes([tk])
    s = close[tk].dropna() if close is not None and tk in close else None
    if s is None or len(s) < 2:
        return _tf("I couldn't get a price for {name} right now.", name=name(tk))
    day = s.iloc[-1] / s.iloc[-2] - 1
    year_ago = s[s.index <= s.index[-1] - pd.Timedelta(days=365)]
    yr = s.iloc[-1] / year_ago.iloc[-1] - 1 if len(year_ago) else None
    msg = _tf("**{name}** last traded at **₹{price}** ({day} on the day", name=name(tk), price=f"{s.iloc[-1]:,.2f}",
              day=f"{day:+.2%}")
    msg += (_tf(", {yr} over the past year).", yr=f"{yr:+.1%}") if yr is not None else ").")
    return msg + " " + _tf("Prices as of {date}.", date=f"{s.index[-1]:%d %b %Y}")


_TITLES = {
    "return": "**Return** · {period}",
    "daily": "**Average daily return** · {period}",
    "avgprice": "**Average closing price** · {period}",
    "volatility": "**Volatility (risk, per year)** · {period}",
    "sharpe": "**Sharpe ratio (return per unit of risk)** · {period}",
    "drawdown": "**Worst fall from a peak** · {period}",
    "beta": "**Beta vs Nifty 50** · {period}",
}


def _calc_answer(calc: dict, current: list) -> str:
    """Work out the numbers a calculation question asks for, using the same formulas as the analysis pages."""
    tickers = calc.get("tickers") or list(current)
    close = _closes(tickers)
    if close is None:
        return _t("I couldn't load prices right now. Please try again in a minute.")
    have = [tk for tk in tickers if tk in close and close[tk].notna().sum() > 5]
    if not have:
        return _t("I couldn't find price history for those stocks.")
    px = close[have].dropna(how="all")
    end = px.index.max()
    years = calc.get("years", 1.0)
    if years == "ytd":
        start = pd.Timestamp(year=end.year, month=1, day=1)
    elif years is None:
        start = px.index.min()
    else:
        start = end - pd.Timedelta(days=round(years * 365.25))
    win = px.loc[px.index >= start]
    if len(win) < 3:
        return _t("That period is too short to calculate. Try a longer one, e.g. *last 3 months*.")
    metric = calc["metric"]
    span = (win.index.max() - win.index.min()).days / 365.25
    rets = simple_returns(win)
    rf = st.session_state.get("ov_rf", RISK_FREE * 100) / 100
    rows = {}                                            # ticker -> (sort value, shown text)
    if metric in ("return", "daily", "avgprice"):
        for tk in have:
            s = win[tk].dropna()
            if len(s) < 3:
                continue
            if metric == "avgprice":
                rows[tk] = (s.mean(), f"₹{s.mean():,.2f}")
            elif metric == "daily":
                d = s.pct_change().dropna().mean()
                rows[tk] = (d, f"{d:+.3%}")
            else:
                tot = s.iloc[-1] / s.iloc[0] - 1
                yrs = (s.index[-1] - s.index[0]).days / 365.25
                txt = f"{tot:+.1%}"
                if yrs > 1.05:
                    txt += " " + _tf("({v} a year)", v=f"{(1 + tot) ** (1 / yrs) - 1:+.1%}")
                rows[tk] = (tot, txt)
    else:
        bench = None
        if metric == "beta":
            mk = _closes([MARKET_INDEX])
            if mk is None or MARKET_INDEX not in mk:
                return _t("I couldn't load the Nifty 50 to work out beta right now.")
            bench = simple_returns(mk[[MARKET_INDEX]].loc[lambda d: d.index >= start])[MARKET_INDEX]
        # same data as the Risk & Returns page: days on which all these stocks traded
        m = metrics_table(simple_returns(win[have].dropna(how="any")), rf, bench)
        for tk in have:
            if tk not in m.index:
                continue
            if metric == "volatility":
                v = m.loc[tk, "Annualised Volatility (%)"]; rows[tk] = (v, f"{v:.1f}%")
            elif metric == "sharpe":
                v = m.loc[tk, "Sharpe Ratio"]; rows[tk] = (v, f"{v:.2f}")
            elif metric == "drawdown":
                v = m.loc[tk, "Max Drawdown (%)"]; rows[tk] = (v, f"{v:.1f}%")
            else:
                v = m.loc[tk, "Beta vs Nifty 50"]; rows[tk] = (v, f"{v:.2f}")
    if not rows:
        return _t("I couldn't find price history for those stocks.")
    order = sorted(rows, key=lambda tk: rows[tk][0], reverse=True)
    n = calc.get("n")
    period = _tf(calc["period"], n=f"{n:g}") if n is not None else _t(calc["period"])
    lines = [_tf(_TITLES[metric], period=period)]
    lines += [f"- {name(tk)}: **{rows[tk][1]}**" for tk in order]
    vals = np.array([rows[tk][0] for tk in order], dtype=float)
    if len(rows) > 1 and metric != "avgprice":
        fmt = {"return": "{:+.1%}", "daily": "{:+.3%}", "volatility": "{:.1f}%", "sharpe": "{:.2f}",
               "drawdown": "{:.1f}%", "beta": "{:.2f}"}[metric]
        lines.append("")
        lines.append(_tf("**Average of {n} stocks: {v}**", n=len(rows), v=fmt.format(np.nanmean(vals))))
        hi_, lo_ = name(order[0]), name(order[-1])
        if metric in ("return", "daily", "sharpe"):
            lines.append(_tf("Best: {a} · Weakest: {b}", a=hi_, b=lo_))
        elif metric == "volatility":
            lines.append(_tf("Riskiest: {a} · Calmest: {b}", a=hi_, b=lo_))
        elif metric == "drawdown":
            lines.append(_tf("Smallest fall: {a} · Biggest fall: {b}", a=hi_, b=lo_))
    lines.append("")
    lines.append(_tf("From daily closing prices, {start} to {end}. Past numbers don't predict the future.",
                     start=f"{win.index.min():%d %b %Y}", end=f"{win.index.max():%d %b %Y}"))
    return "\n".join(lines)


def _handle(message: str, shown: str | None = None):
    """Callback: answer the message and apply any action before the app reruns.
    `shown` is what appears in the chat (a suggestion button sends its English command but shows the translation)."""
    message = (message or "").strip()
    if not message:
        return
    log = st.session_state.setdefault("chat_log", [])
    current = list(st.session_state.get("stock_multiselect") or st.session_state.get("selected_stocks") or [])
    reply = chatbot.respond(message, current)
    if reply.calc:
        try:
            text = _calc_answer(reply.calc, current)
        except Exception:
            text = _t("Sorry, something went wrong with that calculation. Try asking it another way.")
    elif reply.price_of:
        text = _price_answer(reply.price_of)
    else:
        text = reply.text
    log.append({"role": "user", "text": shown or message})
    log.append({"role": "assistant", "text": text, "chips": reply.chips, "fresh": True})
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


def _on_voice():
    v = st.session_state.get("voice_mic")
    said = (v.get("said") if hasattr(v, "get") else getattr(v, "said", None)) if v is not None else None
    if said:
        _handle(said, shown=f":material/mic: {said}")


def _on_chip(cmd: str):
    _handle(cmd, shown=_t(cmd))


def _typing(text: str):
    """Yield the reply a few words at a time, like a person typing; never longer than about a second."""
    parts = re.split(r"(\s+)", text)
    pause = min(0.03, 0.9 / max(1, len(parts)))
    for j in range(0, len(parts), 2):
        yield "".join(parts[j:j + 2])
        time.sleep(pause)


def _body():
    log = st.session_state.setdefault("chat_log", [])
    if not log:
        w = chatbot.welcome()
        log.append({"role": "assistant", "text": w.text, "chips": w.chips})
    # conversation layout: you on the right in a bubble, Hunch on the left; styles in common._BASE_CSS (st-key-msg_*)
    box = st.container(height=380, border=False, key="chat_log_box", autoscroll=True)
    acting = st.session_state.get("_chat_apply", False)
    for i, m in enumerate(log):
        mine = m["role"] == "user"
        with box.container(key=f"msg_{'u' if mine else 'a'}_{i}"):
            with st.chat_message(m["role"], avatar=":material/person:" if mine else ":material/trending_up:"):
                if m.pop("fresh", False) and not acting:
                    st.write_stream(_typing(m["text"]))      # newest reply appears word by word
                else:
                    st.markdown(m["text"])
    chips = log[-1].get("chips") if log[-1]["role"] == "assistant" else None
    if chips:
        with st.container(horizontal=True, gap="small", key="chat_chips"):
            for i, c in enumerate(chips):
                st.button(_t(c), key=f"chip_{len(log)}_{i}", on_click=_on_chip, args=(c,), type="secondary")
    # live-transcription mic (browser speech recogniser); Streamlit's record-then-send mic only as a fallback
    st.chat_input(_t("Ask me anything…"), key="chat_in", on_submit=_on_input,
                  accept_audio=live_supported("voice_mic") is False)
    voice_mic("voice_mic", SPEECH_LANG.get(_lang(), "en-IN"), {
        "speak": _t("Speak"), "stop": _t("Stop"), "listening": _t("Listening… start speaking"),
        "hint": _t("Tap Speak and ask your question. Your words appear here as you talk."),
        "nospeech": _t("I didn't hear anything. Tap Speak and try again."),
        "denied": _t("The microphone is blocked. Allow it for this site in your browser settings."),
        "failed": _t("Voice input isn't available right now. Please type your question."),
    }, _on_voice)
    st.caption(_t("A simple built-in helper: type or tap the mic to speak. It follows commands and explains terms. For education, not advice."))
    st.caption(_t("Voice is turned into text by Google's speech service. Don't say personal details."))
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
