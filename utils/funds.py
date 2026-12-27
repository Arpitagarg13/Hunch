"""
Mutual fund NAV history for the What If calculator, from mfapi.in: a free public mirror of the daily NAVs that
AMFI (Association of Mutual Funds in India) publishes. No key, no personal data sent: only the search words
and the fund's scheme code.
"""
import json
import urllib.parse
import urllib.request

import pandas as pd

API = "https://api.mfapi.in/mf"
_UA = {"User-Agent": "Mozilla/5.0 (Hunch student research app)"}


def _get_json(url: str, timeout: int = 20):
    with urllib.request.urlopen(urllib.request.Request(url, headers=_UA), timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def search(query: str, limit: int = 40) -> list[tuple[int, str]]:
    """(scheme code, scheme name) for funds matching the words; growth options first, payout/IDCW options dropped."""
    query = " ".join(query.split())
    if len(query) < 3:
        return []
    rows = _get_json(f"{API}/search?q={urllib.parse.quote(query)}") or []
    out = [(int(r["schemeCode"]), str(r["schemeName"]).strip()) for r in rows
           if "schemeCode" in r and "schemeName" in r]
    out = [r for r in out if not any(w in r[1].lower() for w in ("idcw", "dividend", "bonus"))] or out
    out.sort(key=lambda r: ("growth" not in r[1].lower(), "direct" not in r[1].lower(), r[1]))
    return out[:limit]


def nav_history(code: int) -> tuple[pd.Series, dict]:
    """Daily NAV (oldest first) and the fund's details (name, fund house, category)."""
    d = _get_json(f"{API}/{int(code)}")
    data = d.get("data") or []
    if not data:
        return pd.Series(dtype=float), d.get("meta", {})
    df = pd.DataFrame(data)
    nav = pd.Series(pd.to_numeric(df["nav"], errors="coerce").values,
                    index=pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce"), name="NAV")
    nav = nav[nav.index.notna() & (nav > 0)].sort_index()
    nav = nav[~nav.index.duplicated(keep="last")]
    return nav, d.get("meta", {})
