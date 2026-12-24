"""Speech to text for the Ask Hunch mic button.

Uses Google's free web speech recognizer through the SpeechRecognition package (no API key).
The recorded clip is sent to Google for recognition; nothing is stored.
"""
from __future__ import annotations

import io

# interface language -> recognizer language
SPEECH_LANG = {"en": "en-IN", "hi": "hi-IN", "kn": "kn-IN"}


def transcribe(wav: bytes, lang: str = "en") -> str | None:
    """Return the words heard, "" if nothing could be understood, or None if the service can't be reached."""
    try:
        import speech_recognition as sr
    except ImportError:
        return None
    rec = sr.Recognizer()
    rec.operation_timeout = 8           # never leave the chat waiting on a slow reply
    try:
        with sr.AudioFile(io.BytesIO(wav)) as src:
            audio = rec.record(src)
    except Exception:
        return ""
    try:
        return rec.recognize_google(audio, language=SPEECH_LANG.get(lang, "en-IN")).strip()
    except sr.UnknownValueError:
        return ""
    except Exception:          # network error, quota, service change
        return None
