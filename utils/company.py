"""
Company information and news from Yahoo Finance, with built-in fallbacks
so the Company Profile page always shows something useful.
"""
from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import quote_plus

from utils.company_profiles import SAVED_PROFILES
from utils.config import COMPANY_PROFILES

INFO_FIELDS = ["longName", "shortName", "sector", "industry", "longBusinessSummary", "city", "state",
               "country", "website", "fullTimeEmployees", "marketCap", "trailingPE", "forwardPE",
               "priceToBook", "trailingAnnualDividendYield", "dividendYield", "beta", "returnOnEquity",
               "profitMargins", "bookValue", "trailingEps", "fiftyTwoWeekHigh", "fiftyTwoWeekLow",
               "currency"]


def fetch_info(ticker: str) -> dict:
    """Live company details (empty dict if Yahoo Finance is unreachable)."""
    try:
        import yfinance as yf
        info = yf.Ticker(ticker).info or {}
        return {k: info.get(k) for k in INFO_FIELDS if info.get(k) not in (None, "", "N/A")}
    except Exception:
        return {}


WIKI_HEADERS = {"User-Agent": "Hunch/1.0 (NMIMS Bengaluru student project; https://hunch-nmims.streamlit.app)"}


def fetch_wikipedia(company: str) -> dict:
    """Short company summary from Wikipedia (empty dict if nothing suitable is found)."""
    import requests
    if not company:
        return {}
    try:
        r = requests.get("https://en.wikipedia.org/w/api.php", headers=WIKI_HEADERS, timeout=8, params={
            "action": "query", "list": "search", "srsearch": f"{company} company India", "srlimit": 5,
            "format": "json"})
        hits = [h["title"] for h in r.json().get("query", {}).get("search", [])]
        key = company.lower().replace("ltd", "").replace("limited", "").split()
        first = key[0] if key else ""
        for title in hits:
            if first and first not in title.lower():
                continue                                  # skip pages that aren't about this company
            sr = requests.get("https://en.wikipedia.org/api/rest_v1/page/summary/" + quote_plus(title.replace(" ", "_")),
                              headers=WIKI_HEADERS, timeout=8)
            if sr.status_code != 200:
                continue
            d = sr.json()
            text = (d.get("extract") or "").strip()
            if d.get("type") == "disambiguation" or len(text) < 120:
                continue
            return {"about": text, "url": d.get("content_urls", {}).get("desktop", {}).get("page"),
                    "title": d.get("title", title)}
    except Exception:
        pass
    return {}


def fetch_market_cap(ticker: str):
    """Market cap from Yahoo's lighter 'fast info' endpoint, which works more often than full details."""
    try:
        import yfinance as yf
        v = yf.Ticker(ticker).fast_info["marketCap"]
        return float(v) if v else None
    except Exception:
        return None


def profile(ticker: str, live: dict) -> dict:
    """Merge live info with our saved profiles. Live Yahoo data wins when present."""
    base = {**SAVED_PROFILES.get(ticker, {}), **COMPANY_PROFILES.get(ticker, {})}
    hq = ", ".join(x for x in [live.get("city"), live.get("state")] if x) or base.get("hq")
    about, source = live.get("longBusinessSummary"), "Yahoo Finance"
    if not about and base.get("about"):
        about, source = base["about"], "Hunch summary"
    return {
        "name": live.get("longName") or live.get("shortName"),
        "sector": live.get("sector") or base.get("sector"),
        "industry": live.get("industry") or base.get("industry"),
        "about": about,
        "about_source": source if about else None,
        "about_url": None,
        "hq": hq,
        "website": live.get("website") or base.get("website"),
        "employees": live.get("fullTimeEmployees"),
    }


def _parse_item(item: dict) -> dict | None:
    """Handle both the older flat and the newer nested ('content') yfinance news formats."""
    c = item.get("content", item) if isinstance(item, dict) else {}
    title = c.get("title")
    if not title:
        return None
    url = (c.get("canonicalUrl") or {}).get("url") if isinstance(c.get("canonicalUrl"), dict) else None
    url = url or (c.get("clickThroughUrl") or {}).get("url") if isinstance(c.get("clickThroughUrl"), dict) else url
    url = url or c.get("link") or item.get("link")
    provider = c.get("provider")
    publisher = provider.get("displayName") if isinstance(provider, dict) else c.get("publisher")
    when = c.get("pubDate") or c.get("displayTime")
    if when is None and c.get("providerPublishTime"):
        when = datetime.fromtimestamp(int(c["providerPublishTime"]), tz=timezone.utc).isoformat()
    try:
        when_fmt = datetime.fromisoformat(str(when).replace("Z", "+00:00")).strftime("%d %b %Y") if when else ""
    except ValueError:
        when_fmt = ""
    return {"title": title, "url": url, "publisher": publisher or "", "date": when_fmt,
            "summary": c.get("summary") or ""}


def fetch_news(ticker: str, limit: int = 8) -> list[dict]:
    try:
        import yfinance as yf
        raw = yf.Ticker(ticker).news or []
    except Exception:
        return []
    out = []
    for item in raw:
        parsed = _parse_item(item)
        if parsed and parsed["url"]:
            out.append(parsed)
        if len(out) >= limit:
            break
    return out


def news_search_links(company: str, ticker: str) -> dict:
    q = quote_plus(f"{company} share news")
    links = {"Google News": f"https://news.google.com/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en"}
    if ticker.endswith(".NS"):
        links["NSE quote page"] = f"https://www.nseindia.com/get-quotes/equity?symbol={quote_plus(ticker[:-3])}"
    return links


def _row(df, *names):
    for n in names:
        if df is not None and n in df.index:
            return df.loc[n]
    return None


def fetch_track_record(ticker: str):
    """
    Annual track record for ANY company from Yahoo Finance statements (usually the last 4–5 years):
    revenue, net profit (₹ crore), net margin, ROE, ROA, debt/equity and EPS. None if unavailable.
    """
    try:
        import pandas as pd
        import yfinance as yf
        tk = yf.Ticker(ticker)
        inc, bal = tk.income_stmt, tk.balance_sheet
        if inc is None or inc.empty:
            return None
        rev = _row(inc, "Total Revenue", "Operating Revenue")
        ni = _row(inc, "Net Income", "Net Income Common Stockholders")
        eps = _row(inc, "Diluted EPS", "Basic EPS")
        eq = _row(bal, "Stockholders Equity", "Common Stock Equity", "Total Equity Gross Minority Interest")
        ta = _row(bal, "Total Assets")
        debt = _row(bal, "Total Debt")
        out = pd.DataFrame(index=inc.columns)
        if rev is not None:
            out["Revenue (₹ Cr)"] = rev / 1e7
        if ni is not None:
            out["Net Profit (₹ Cr)"] = ni / 1e7
        if rev is not None and ni is not None:
            out["Net Margin (%)"] = ni / rev * 100
        if ni is not None and eq is not None:
            out["ROE (%)"] = ni / eq.reindex(inc.columns) * 100
        if ni is not None and ta is not None:
            out["ROA (%)"] = ni / ta.reindex(inc.columns) * 100
        if debt is not None and eq is not None:
            out["Debt / Equity (x)"] = debt.reindex(inc.columns) / eq.reindex(inc.columns)
        if eps is not None:
            out["EPS (₹)"] = eps
        out = out.apply(pd.to_numeric, errors="coerce")
        out.index = [f"FY{str(pd.Timestamp(d).year)[-2:]}" for d in out.index]
        out = out.iloc[::-1].dropna(how="all")
        out = out.loc[:, out.notna().any()]
        return out if not out.empty else None
    except Exception:
        return None


def fetch_actions(ticker: str):
    """Dividends (₹ per share) and stock splits from Yahoo Finance; None if unavailable."""
    try:
        import pandas as pd
        import yfinance as yf
        a = yf.Ticker(ticker).actions
        if a is None or a.empty:
            return None
        a = a.copy()
        a.index = pd.to_datetime(a.index).tz_localize(None)
        cols = [c for c in ("Dividends", "Stock Splits") if c in a]
        a = a[cols]
        return a[(a != 0).any(axis=1)]
    except Exception:
        return None
