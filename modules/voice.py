"""Mic button with live transcription for Ask Hunch.

Uses the browser's own speech recogniser (Chrome, Edge, Safari, Android), which shows the words while you
speak. When the browser has none (e.g. Firefox), it tells Python so, and the chat box falls back to
Streamlit's record-then-send mic.
"""
from __future__ import annotations

import streamlit as st

_CSS = """
.vm { display: flex; align-items: center; gap: 10px; margin: 2px 0 4px; font-family: inherit; }
.vm-btn { display: inline-flex; align-items: center; gap: 8px; cursor: pointer; border-radius: 999px;
  padding: 7px 14px; font: inherit; font-size: .9rem; font-weight: 600; color: #fff; border: none;
  background: linear-gradient(135deg, var(--ss-primary, #1f4e8c), var(--ss-primary2, #2f6fbf));
  box-shadow: 0 4px 12px rgba(0,0,0,.12); flex: none; }
.vm-btn:focus-visible { outline: 2px solid var(--ss-primary2, #2f6fbf); outline-offset: 2px; }
.vm-dot { width: 10px; height: 10px; border-radius: 50%; background: #fff; flex: none; }
.vm.on .vm-btn { background: #c62828; }
.vm.on .vm-dot { animation: vm-pulse 1s ease-in-out infinite; }
@keyframes vm-pulse { 0%, 100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.5); opacity: .5; } }
@media (prefers-reduced-motion: reduce) { .vm.on .vm-dot { animation: none; } }
.vm-live { flex: 1; min-height: 1.4em; font-size: .92rem; color: var(--ss-muted, #5b6470); line-height: 1.35;
  overflow-wrap: anywhere; }
.vm.on .vm-live { color: inherit; font-style: italic; }
"""

_JS = """
export default function(component) {
  const { data, parentElement, setTriggerValue, setStateValue } = component;
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  let root = parentElement.querySelector('.vm');
  if (!root) {
    root = document.createElement('div');
    root.className = 'vm';
    root.innerHTML = '<button type="button" class="vm-btn"><span class="vm-dot" aria-hidden="true"></span>' +
                     '<span class="vm-lbl"></span></button><div class="vm-live" aria-live="polite"></div>';
    parentElement.appendChild(root);
  }
  if (!SR) {                                   // no live recogniser: let Python switch on the fallback mic
    root.style.display = 'none';
    if (data.supported !== false) setStateValue('supported', false);
    return;
  }
  if (data.supported !== true) setStateValue('supported', true);
  const btn = root.querySelector('.vm-btn'), lbl = root.querySelector('.vm-lbl'), live = root.querySelector('.vm-live');
  const st = root._vm || (root._vm = { rec: null, on: false });
  lbl.textContent = st.on ? data.stop : data.speak;
  btn.setAttribute('aria-pressed', st.on ? 'true' : 'false');
  if (!st.on && !live.textContent) live.textContent = data.hint;

  btn.onclick = () => {
    if (st.on) { if (st.rec) st.rec.stop(); return; }
    const rec = new SR();
    rec.lang = data.lang; rec.interimResults = true; rec.continuous = false; rec.maxAlternatives = 1;
    let finalText = '';
    rec.onstart = () => { st.on = true; root.classList.add('on'); lbl.textContent = data.stop;
                          btn.setAttribute('aria-pressed', 'true'); live.textContent = data.listening; };
    rec.onresult = (e) => {
      let interim = '';
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const r = e.results[i];
        if (r.isFinal) finalText += r[0].transcript; else interim += r[0].transcript;
      }
      live.textContent = (finalText + interim).trim() || data.listening;
    };
    rec.onerror = (e) => {
      st.err = (e.error === 'not-allowed' || e.error === 'service-not-allowed') ? data.denied
             : (e.error === 'no-speech' ? data.nospeech : (e.error === 'aborted' ? '' : data.failed));
    };
    rec.onend = () => {
      st.on = false; root.classList.remove('on'); lbl.textContent = data.speak; btn.setAttribute('aria-pressed', 'false');
      const t = finalText.trim();
      if (t) { live.textContent = '“' + t + '”'; setTriggerValue('said', t); }
      else if (st.err) { live.textContent = st.err; }
      else { live.textContent = data.nospeech; }
      st.err = null; st.rec = null;
    };
    st.rec = rec;
    try { rec.start(); } catch (err) { live.textContent = data.failed; }
  };
}
"""

_voice = st.components.v2.component("hunch_voice_mic", css=_CSS, js=_JS)


def live_supported(key: str):
    """What the browser reported last time: True, False (no live recogniser) or None (not known yet)."""
    v = st.session_state.get(key)
    if v is None:
        return st.session_state.get("_voice_supported")
    sup = v.get("supported") if hasattr(v, "get") else getattr(v, "supported", None)
    return sup if sup is not None else st.session_state.get("_voice_supported")


def voice_mic(key: str, lang: str, labels: dict, on_said):
    """Draw the mic. `on_said` runs (as a callback) with the final words in st.session_state[key]["said"]."""
    data = dict(labels, lang=lang, supported=st.session_state.get("_voice_supported"))
    res = _voice(key=key, data=data, on_said_change=on_said, on_supported_change=lambda: None)
    sup = getattr(res, "supported", None)
    if sup is not None:
        st.session_state["_voice_supported"] = sup
    return res
