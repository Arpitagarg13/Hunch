"""
Company information and news from Yahoo Finance, with built-in fallbacks
so the Company Profile page always shows something useful.
"""
from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import quote_plus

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


def profile(ticker: str, live: dict) -> dict:
    """Merge live info with the built-in profile (live wins when present)."""
    base = COMPANY_PROFILES.get(ticker, {})
    hq = ", ".join(x for x in [live.get("city"), live.get("state")] if x) or base.get("hq")
    return {
        "name": live.get("longName") or live.get("shortName"),
        "sector": live.get("sector") or base.get("sector"),
        "industry": live.get("industry") or base.get("industry"),
        "about": live.get("longBusinessSummary") or base.get("about"),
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


FIN_ROWS = {"Total Revenue": "Revenue", "Operating Income": "Operating profit", "Net Income": "Net profit",
            "Diluted EPS": "EPS (₹)"}


def fetch_financials(ticker: str):
    """Last ~4 years of annual income-statement items (₹ crore; EPS in ₹). None if unavailable."""
    try:
        import pandas as pd
        import yfinance as yf
        inc = yf.Ticker(ticker).income_stmt
        if inc is None or inc.empty:
            return None
        rows = {lab: inc.loc[k] for k, lab in FIN_ROWS.items() if k in inc.index}
        if not rows:
            return None
        df = pd.DataFrame(rows)
        df.index = [f"FY{str(pd.Timestamp(d).year)[-2:]}" for d in df.index]
        for c in df.columns:
            if c != "EPS (₹)":
                df[c] = df[c] / 1e7
        return df.iloc[::-1].dropna(how="all")
    except Exception:
        return None
