"""
CAPM and Fama-French-Carhart four-factor regressions on Indian factor data (IIM Ahmedabad).

    r_i - rf = alpha + b_mkt (Mkt - rf) + b_smb SMB + b_hml HML + b_wml WML + e      (daily, OLS, Newey-West t-stats)
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm

FACTORS = ["MKT_RF", "SMB", "HML", "WML"]
LABELS = {"MKT_RF": "Market", "SMB": "Size (small vs big)", "HML": "Value (cheap vs pricey)",
          "WML": "Momentum (recent winners)"}


def _ols(y: pd.Series, X: pd.DataFrame):
    return sm.OLS(y, sm.add_constant(X)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})


def regress(rets: pd.DataFrame, factors: pd.DataFrame, min_days: int = 60) -> pd.DataFrame:
    """One row per stock: four-factor loadings, alpha (yearly), R², CAPM beta/alpha, t-stats and the sample."""
    rows = {}
    for t in rets.columns:
        d = rets[[t]].join(factors[FACTORS + ["RF"]], how="inner").dropna()
        if len(d) < min_days:
            continue
        y = d[t] - d["RF"]
        ff, capm = _ols(y, d[FACTORS]), _ols(y, d[["MKT_RF"]])
        row = {f: ff.params[f] for f in FACTORS}
        row.update({f"t_{f}": ff.tvalues[f] for f in FACTORS})
        row.update({
            "alpha_year": (1 + ff.params["const"]) ** 252 - 1, "t_alpha": ff.tvalues["const"], "r2": ff.rsquared,
            "capm_beta": capm.params["MKT_RF"], "capm_alpha_year": (1 + capm.params["const"]) ** 252 - 1,
            "t_capm_alpha": capm.tvalues["const"], "capm_r2": capm.rsquared,
            "days": len(d), "start": d.index.min(), "end": d.index.max(),
        })
        rows[t] = row
    return pd.DataFrame(rows).T


def plain_words(r: pd.Series) -> str:
    """A one-line reading of a stock's factor results that a beginner can follow."""
    b = r["MKT_RF"]
    parts = ["Swings more than the market" if b > 1.15 else
             "Calmer than the market" if b < 0.85 else "Moves about in line with the market"]
    if abs(r["t_SMB"]) > 2:
        parts.append("behaves like a smaller company" if r["SMB"] > 0 else "behaves like a large, established company")
    if abs(r["t_HML"]) > 2:
        parts.append("leans towards value (cheaper) stocks" if r["HML"] > 0 else "leans towards growth (pricier) stocks")
    if abs(r["t_WML"]) > 2:
        parts.append("tends to rise with recent winners" if r["WML"] > 0 else "tends to move against recent winners")
    text = "; ".join(parts) + ". "
    if r["t_alpha"] > 2:
        text += f"Earned about {r['alpha_year']:.0%} a year more than these forces explain."
    elif r["t_alpha"] < -2:
        text += f"Earned about {abs(r['alpha_year']):.0%} a year less than these forces explain."
    else:
        text += "No reliable extra return beyond these forces."
    return text
