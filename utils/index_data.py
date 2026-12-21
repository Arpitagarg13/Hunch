"""Live data for the Index view: today's move of every company in Nifty 50 / Nifty Bank."""
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import yfinance as yf


def _close_table(raw: pd.DataFrame, tickers: list) -> pd.DataFrame:
    if isinstance(raw.columns, pd.MultiIndex):
        lvl0 = raw.columns.get_level_values(0)
        close = raw["Close"] if "Close" in lvl0 else raw.xs("Close", axis=1, level=1)
    else:
        close = raw[["Close"]].rename(columns={"Close": tickers[0]})
    return close.dropna(how="all")


def fetch_day(index_ticker: str, members: dict) -> dict:
    """Last two closes for the index and each member, plus intraday 5-minute index prices."""
    tickers = [f"{s}.NS" for s in members]
    raw = yf.download(tickers + [index_ticker], period="10d", interval="1d", auto_adjust=True,
                      progress=False, threads=True)
    close = _close_table(raw, tickers + [index_ticker])

    rows = []
    for sym, (nm, sector) in members.items():
        t = f"{sym}.NS"
        if t not in close:
            continue
        s = close[t].dropna()
        if len(s) < 2:
            continue
        rows.append({"Ticker": t, "Company": nm, "Sector": sector, "Price": s.iloc[-1],
                     "Change": s.iloc[-1] - s.iloc[-2], "Change %": (s.iloc[-1] / s.iloc[-2] - 1) * 100})
    table = pd.DataFrame(rows)

    idx = close[index_ticker].dropna() if index_ticker in close else pd.Series(dtype=float)

    intraday = pd.Series(dtype=float)
    try:
        intra = yf.download(index_ticker, period="5d", interval="5m", auto_adjust=True, progress=False)
        if not intra.empty:
            ic = _close_table(intra, [index_ticker]).iloc[:, 0].dropna()
            if ic.index.tz is not None:
                ic.index = ic.index.tz_convert("Asia/Kolkata").tz_localize(None)
            intraday = ic[ic.index.date == ic.index[-1].date()]
    except Exception:
        pass
    return {"table": table, "index": idx, "intraday": intraday}


def _mcap(t: str):
    try:
        return float(yf.Ticker(t).fast_info["marketCap"])
    except Exception:
        return None


def fetch_market_caps(tickers: tuple) -> dict:
    with ThreadPoolExecutor(max_workers=8) as ex:
        return dict(zip(tickers, ex.map(_mcap, tickers)))


def fetch_index_levels(index_tickers: tuple) -> dict:
    """Recent daily closes (today's latest price last) for each index, from one download."""
    raw = yf.download(list(index_tickers), period="10d", interval="1d", auto_adjust=True,
                      progress=False, threads=True)
    close = _close_table(raw, list(index_tickers))
    return {t: close[t].dropna() for t in index_tickers if t in close}
