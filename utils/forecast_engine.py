"""
Time-series forecasting:
  * ARMA(p,q) on daily log returns and ARIMA(p,1,q) on log prices (Box–Jenkins),
    orders chosen by AIC, with Ljung–Box residual diagnostics
  * ARCH-LM test for volatility clustering
  * ARCH(1), GARCH(1,1) and GJR-GARCH(1,1) volatility models compared by AIC/BIC,
    with a volatility forecast from the best one
"""
from __future__ import annotations

import itertools
import warnings

import numpy as np
import pandas as pd
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import acf, adfuller, pacf

warnings.filterwarnings("ignore")


def stationarity(log_price: pd.Series) -> dict:
    lvl = adfuller(log_price.dropna(), autolag="AIC")
    ret = adfuller(log_price.diff().dropna(), autolag="AIC")
    return {"price_p": lvl[1], "return_p": ret[1], "d": 0 if lvl[1] < 0.05 else 1}


def select_order(y: pd.Series, d: int, max_p: int = 2, max_q: int = 2) -> pd.DataFrame:
    rows = []
    for p, q in itertools.product(range(max_p + 1), range(max_q + 1)):
        try:
            res = ARIMA(y, order=(p, d, q), trend="c" if d == 0 else "t").fit()
            rows.append({"p": p, "d": d, "q": q, "AIC": res.aic, "BIC": res.bic})
        except Exception:
            continue
    return pd.DataFrame(rows).sort_values("AIC").reset_index(drop=True)


def fit_arma_returns(log_price: pd.Series, max_p=2, max_q=2) -> dict:
    """ARMA(p,q) on daily log returns (in %)."""
    r = (log_price.diff().dropna() * 100).reset_index(drop=True)
    grid = select_order(r, 0, max_p, max_q)
    p, q = int(grid.loc[0, "p"]), int(grid.loc[0, "q"])
    res = ARIMA(r, order=(p, 0, q), trend="c").fit()
    lb = acorr_ljungbox(res.resid, lags=[10], return_df=True)
    lm_stat, lm_p, _, _ = het_arch(res.resid, nlags=5)
    return {"order": (p, 0, q), "grid": grid, "params": res.params, "pvalues": res.pvalues,
            "summary": str(res.summary()), "resid": res.resid,
            "ljungbox_p": float(lb["lb_pvalue"].iloc[0]), "arch_lm_stat": lm_stat, "arch_lm_p": lm_p,
            "acf": acf(r, nlags=20), "pacf": pacf(r, nlags=20), "n": len(r)}


def fit_arima_price(log_price: pd.Series, horizon: int = 30, max_p=2, max_q=2) -> dict:
    """ARIMA(p,1,q) on log price with drift; forecast in rupees with 80% and 95% bands."""
    y = log_price.dropna()
    idx = y.index
    y = y.reset_index(drop=True)
    grid = select_order(y, 1, max_p, max_q)
    p, q = int(grid.loc[0, "p"]), int(grid.loc[0, "q"])
    res = ARIMA(y, order=(p, 1, q), trend="t").fit()
    fc = res.get_forecast(horizon)
    mean = np.exp(fc.predicted_mean.values)
    ci95 = np.exp(fc.conf_int(alpha=0.05).values)
    ci80 = np.exp(fc.conf_int(alpha=0.20).values)
    future = pd.bdate_range(idx[-1] + pd.Timedelta(days=1), periods=horizon)
    out = pd.DataFrame({"Forecast": mean, "Low 95%": ci95[:, 0], "High 95%": ci95[:, 1],
                        "Low 80%": ci80[:, 0], "High 80%": ci80[:, 1]}, index=future)
    lb = acorr_ljungbox(res.resid[1:], lags=[10], return_df=True)
    return {"order": (p, 1, q), "grid": grid, "forecast": out, "summary": str(res.summary()),
            "ljungbox_p": float(lb["lb_pvalue"].iloc[0]), "aic": res.aic}


def fit_vol_models(log_price: pd.Series, horizon: int = 30) -> dict:
    """ARCH(1), GARCH(1,1), GJR-GARCH(1,1) with Student-t errors on daily % returns."""
    from arch import arch_model

    r = log_price.diff().dropna() * 100
    specs = {
        "ARCH(1)": dict(vol="ARCH", p=1),
        "GARCH(1,1)": dict(vol="GARCH", p=1, q=1),
        "GJR-GARCH(1,1)": dict(vol="GARCH", p=1, o=1, q=1),
    }
    fits, rows = {}, {}
    for nm, spec in specs.items():
        res = arch_model(r, mean="Constant", dist="t", **spec).fit(disp="off")
        prm = res.params
        pers = prm.get("alpha[1]", 0) + prm.get("beta[1]", 0) + 0.5 * prm.get("gamma[1]", 0)
        fits[nm] = res
        rows[nm] = {"AIC": res.aic, "BIC": res.bic, "Log-likelihood": res.loglikelihood,
                    "α (ARCH)": prm.get("alpha[1]", np.nan), "β (GARCH)": prm.get("beta[1]", np.nan),
                    "γ (leverage)": prm.get("gamma[1]", np.nan), "Persistence": pers,
                    "Shock half-life (days)": np.log(0.5) / np.log(pers) if 0 < pers < 1 else np.nan}
    table = pd.DataFrame(rows).T
    best = table["AIC"].astype(float).idxmin()
    res = fits[best]
    f = res.forecast(horizon=horizon, reindex=False)
    daily_var = f.variance.values[-1]
    future = pd.bdate_range(r.index[-1] + pd.Timedelta(days=1), periods=horizon)
    return {
        "table": table, "best": best,
        "cond_vol": {nm: fr.conditional_volatility * np.sqrt(252) for nm, fr in fits.items()},
        "forecast_vol": pd.Series(np.sqrt(daily_var * 252), index=future),
        "avg_vol": r.std() * np.sqrt(252),
        "summary": str(res.summary()),
    }
