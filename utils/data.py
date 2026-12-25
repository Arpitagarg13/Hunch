"""
Data layer: downloads daily prices from Yahoo Finance and falls back to the
CSV snapshot committed in /data (created by fetch_data.py), so the app still
runs during the viva even if Yahoo Finance is slow or unreachable.
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

from utils.config import DEFAULT_STOCKS, FACTORS, PROJECT_BANKS, START_DATE

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
PRICES_CSV = os.path.join(DATA_DIR, "prices.csv")
VOLUME_CSV = os.path.join(DATA_DIR, "volume.csv")
SNAPSHOT_STOCKS = list(dict.fromkeys(list(DEFAULT_STOCKS) + list(PROJECT_BANKS)))   # what the offline backup holds
ALL_TICKERS = SNAPSHOT_STOCKS + list(FACTORS)


def download_live(tickers=None, start: str = START_DATE, end: str | None = None):
    """Download adjusted close prices and volume for the chosen stocks plus the macro factors."""
    import yfinance as yf

    tickers = list(tickers or DEFAULT_STOCKS)
    raw = yf.download(
        tickers + list(FACTORS), start=start, end=end, auto_adjust=True,
        progress=False, group_by="column", threads=True,
    )
    if raw is None or raw.empty:
        raise RuntimeError("Yahoo Finance returned no data.")
    close = raw["Close"].copy()
    volume = raw["Volume"].copy()
    close.index = pd.to_datetime(close.index).tz_localize(None)
    volume.index = pd.to_datetime(volume.index).tz_localize(None)
    close = close.dropna(axis=1, how="all")
    if not any(t in close for t in tickers):
        raise RuntimeError("No stock data returned.")
    return close, volume


def market_clock(now=None):
    """(market_open, slot) in Indian time. While NSE trades (Mon-Fri 09:15-15:30, plus a short
    margin for the closing price to settle) the slot changes every 15 minutes, otherwise once a day.
    Cached loaders take the slot as an argument, so every page refreshes at the same moments."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    now = now or datetime.now(ZoneInfo("Asia/Kolkata"))
    mins = now.hour * 60 + now.minute
    trading = now.weekday() < 5 and 9 * 60 + 15 <= mins < 15 * 60 + 30
    if now.weekday() < 5 and 9 * 60 + 15 <= mins < 16 * 60:
        return trading, f"{now:%Y-%m-%d} {now.hour:02d}:{now.minute // 15 * 15:02d}"
    return False, f"{now:%Y-%m-%d} {'pre' if mins < 9 * 60 + 15 else 'post'}"


def save_snapshot(close: pd.DataFrame, volume: pd.DataFrame) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    close.to_csv(PRICES_CSV)
    volume.to_csv(VOLUME_CSV)


def load_snapshot():
    close = pd.read_csv(PRICES_CSV, index_col=0, parse_dates=True)
    volume = pd.read_csv(VOLUME_CSV, index_col=0, parse_dates=True)
    return close, volume


def _last_trading_day(close: pd.DataFrame, tickers) -> pd.Timestamp:
    """Newest date with a stock price (currency factors trade on weekends, so the last row can be a Sunday)."""
    cols = [t for t in tickers if t in close]
    rows = close[cols].dropna(how="all") if cols else close
    return rows.index.max() if len(rows) else close.index.max()


def load_data(tickers=None, prefer_live: bool = True):
    """
    Returns (close, volume, source_label, missing_tickers).
    Order: live Yahoo Finance -> committed CSV snapshot. Stocks the live
    download misses are filled from the snapshot when it has them.
    """
    tickers = list(tickers or DEFAULT_STOCKS)
    close = volume = None
    source = ""
    if prefer_live:
        try:
            close, volume = download_live(tickers)
            source = f"Live · Yahoo Finance (as of {_last_trading_day(close, tickers):%d-%b-%Y})"
        except Exception:
            close = None
    if os.path.exists(PRICES_CSV):
        snap_c, snap_v = load_snapshot()
        if close is None:
            close, volume = snap_c, snap_v
            source = f"Saved snapshot · data/prices.csv (as of {_last_trading_day(close, tickers):%d-%b-%Y})"
        else:   # top up anything the live call missed (e.g. a factor) from the snapshot
            for col in snap_c.columns:
                if col not in close or close[col].dropna().empty:
                    close[col] = snap_c[col].reindex(close.index)
                    if col in snap_v:
                        volume[col] = snap_v[col].reindex(volume.index)
    if close is None:
        raise RuntimeError("Could not download data and no snapshot found. "
                           "Run `python fetch_data.py` and commit data/.")
    missing = [t for t in tickers if t not in close or close[t].dropna().empty]
    return close, volume, source, missing


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def bank_prices(close: pd.DataFrame, tickers=None) -> pd.DataFrame:
    """Closes of the chosen stocks on days when all of them traded."""
    tickers = [t for t in (tickers or DEFAULT_STOCKS) if t in close]
    return close[tickers].dropna(how="any")


def slice_window(df: pd.DataFrame, years: int | None) -> pd.DataFrame:
    """Keep the last `years` years of data (None = full sample)."""
    if years is None:
        return df
    end = df.index.max()
    return df.loc[df.index >= end - pd.DateOffset(years=years)]


def log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    return np.log(prices / prices.shift(1)).dropna(how="all")


def simple_returns(prices: pd.DataFrame) -> pd.DataFrame:
    return prices.pct_change().dropna(how="all")


def aligned_factors(close: pd.DataFrame, tickers=None) -> pd.DataFrame:
    """
    Banks + factors on NSE trading days. Factors trading on other calendars
    (Brent, USD/INR) are forward-filled to the NSE calendar.
    """
    banks = bank_prices(close, tickers)
    factors = close[[f for f in FACTORS if f in close]].reindex(banks.index.union(close.index)).ffill()
    out = banks.join(factors.reindex(banks.index))
    return out.dropna(how="any")
