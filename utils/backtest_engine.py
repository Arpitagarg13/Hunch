"""
"Backtest your own rule": turn simple user-chosen entry / exit conditions into a long/flat
position, then reuse the app's existing lag-correct backtest and performance metrics
(utils.algo_engine) so the numbers are comparable with the Trading Signals page.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from utils import algo_engine as ae

# Each condition: label -> (needs parameter?, parameter label, default, min, max)
ENTRY_RULES = {
    "Price crosses above its N-day average": ("N (days)", 50, 5, 250),
    "Fast average crosses above slow average": ("Fast / slow (days)", (20, 50), 2, 250),
    "RSI drops below a level (buy the dip)": ("RSI level", 30, 5, 50),
    "MACD crosses above its signal line": (None, None, None, None),
    "Price breaks its N-day high (breakout)": ("N (days)", 20, 5, 250),
}
EXIT_RULES = {
    "Price falls below its N-day average": ("N (days)", 50, 5, 250),
    "Fast average crosses below slow average": ("Fast / slow (days)", (20, 50), 2, 250),
    "RSI rises above a level (take profit)": ("RSI level", 70, 50, 95),
    "MACD crosses below its signal line": (None, None, None, None),
    "Price breaks its N-day low": ("N (days)", 20, 5, 250),
    "Never (only stops / holding period)": (None, None, None, None),
}


def _cross_up(a: pd.Series, b: pd.Series) -> pd.Series:
    return (a > b) & (a.shift(1) <= b.shift(1))


def _signal(close: pd.Series, rule: str, p) -> pd.Series:
    if rule.startswith("Price crosses above"):
        return _cross_up(close, close.rolling(int(p)).mean())
    if rule.startswith("Price falls below"):
        return _cross_up(close.rolling(int(p)).mean(), close)
    if rule.startswith("Fast average crosses above"):
        f, s = p
        return _cross_up(close.rolling(int(f)).mean(), close.rolling(int(s)).mean())
    if rule.startswith("Fast average crosses below"):
        f, s = p
        return _cross_up(close.rolling(int(s)).mean(), close.rolling(int(f)).mean())
    if rule.startswith("RSI drops below"):
        return ae.rsi(close) < p
    if rule.startswith("RSI rises above"):
        return ae.rsi(close) > p
    if rule.startswith("MACD"):
        ema_f, ema_s = close.ewm(span=12, adjust=False).mean(), close.ewm(span=26, adjust=False).mean()
        macd = ema_f - ema_s
        sig = macd.ewm(span=9, adjust=False).mean()
        return _cross_up(macd, sig) if "above" in rule else _cross_up(sig, macd)
    if rule.startswith("Price breaks its N-day high"):
        return close > close.rolling(int(p)).max().shift(1)
    if rule.startswith("Price breaks its N-day low"):
        return close < close.rolling(int(p)).min().shift(1)
    return pd.Series(False, index=close.index)


def positions(close: pd.Series, entry: str, entry_p, exit_: str, exit_p,
              stop_loss: float | None = None, take_profit: float | None = None, max_days: int | None = None):
    """Long (1) / flat (0) position decided at each close, plus the list of completed trades."""
    ent = _signal(close, entry, entry_p).fillna(False).to_numpy()
    ext = _signal(close, exit_, exit_p).fillna(False).to_numpy()
    px = close.to_numpy()
    pos = np.zeros(len(px))
    trades, holding, entry_i = [], False, None
    for i in range(len(px)):
        if not holding:
            if ent[i]:
                holding, entry_i = True, i
        else:
            ret = px[i] / px[entry_i] - 1
            reason = None
            if stop_loss and ret <= -stop_loss:
                reason = "Stop loss"
            elif take_profit and ret >= take_profit:
                reason = "Take profit"
            elif max_days and i - entry_i >= max_days:
                reason = "Holding period"
            elif ext[i]:
                reason = "Exit rule"
            if reason:
                trades.append((entry_i, i, reason))
                holding = False
        pos[i] = 1.0 if holding else 0.0
    if holding:
        trades.append((entry_i, len(px) - 1, "Still open"))
    idx = close.index
    # the position is taken at the next day's close-to-close move (handled by ae.backtest), so a trade
    # entered at close i earns from i to the exit close
    tl = pd.DataFrame([{"Entry date": idx[a], "Exit date": idx[b], "Entry price (₹)": px[a], "Exit price (₹)": px[b],
                        "Return (%)": (px[b] / px[a] - 1) * 100, "Days held": (idx[b] - idx[a]).days, "Exit reason": r}
                       for a, b, r in trades])
    return pd.Series(pos, index=idx), tl


def run(close: pd.Series, rf: float, cost_bps: float, **rule):
    pos, trades = positions(close, **rule)
    bt = ae.backtest(close, pos, cost_bps)
    perf = ae.performance(bt["strategy"], bt["position"], rf)
    bh = ae.performance(bt["ret"], pd.Series(1, index=bt.index), rf)
    if len(trades):
        closed = trades[trades["Exit reason"] != "Still open"]
        perf["Trades"] = len(trades)
        perf["Winning trades (%)"] = (closed["Return (%)"] > 0).mean() * 100 if len(closed) else np.nan
        perf["Average trade (%)"] = trades["Return (%)"].mean()
    else:
        perf["Winning trades (%)"] = perf["Average trade (%)"] = np.nan
    bh["Winning trades (%)"] = bh["Average trade (%)"] = np.nan
    bh["Trades"] = 1
    table = pd.DataFrame({"Your rule": perf, "Buy & hold": bh})
    return bt, trades, table
