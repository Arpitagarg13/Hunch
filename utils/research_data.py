"""
Free research data saved next to the price snapshot (refreshed by fetch_data.py / the daily GitHub Action):

- data/factors.csv  Indian Fama-French + momentum factors (daily), IIM Ahmedabad data library.
                    Cite: Agarwalla, S. K., Jacob, J. and Varma, J. R. (2013), Four factor model in Indian
                    equities market, W.P. No. 2013-09-05, Indian Institute of Management, Ahmedabad.
- data/macro.csv    India's interest rates and consumer prices (monthly), from the OECD Key Economic Indicators
                    (free SDMX API); FRED, which republishes the same OECD series, is the backup.

The app only reads these files; it never calls IIM Ahmedabad or FRED while someone is using it.
"""
import io
import os
import re
import time
import urllib.request

import numpy as np
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
FACTORS_CSV = os.path.join(DATA_DIR, "factors.csv")
MACRO_CSV = os.path.join(DATA_DIR, "macro.csv")

IIMA_PAGE = "https://faculty.iima.ac.in/iffm/Indian-Fama-French-Momentum/"
IIMA_CITATION = ("Agarwalla, S. K., Jacob, J. and Varma, J. R. (2013), Four factor model in Indian equities market, "
                 "W.P. No. 2013-09-05, IIM Ahmedabad")
OECD_URL = ("https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_KEI@DF_KEI,/IND.M.IRSTCI+IRLT+CP..._Z._Z."
            "?startPeriod={start}&format=csv")
OECD_MEASURES = {"IRSTCI": "call_rate", "IRLT": "gsec_10y", "CP": "cpi"}
MACRO_SOURCE = "OECD Key Economic Indicators for India (via the OECD data API)"
FRED_SERIES = {                       # FRED id -> our column (all monthly, percent or index)
    "IRSTCI01INM156N": "call_rate",   # overnight call money rate: moves with the RBI repo rate
    "INDIRLTLT01STM": "gsec_10y",     # 10-year government bond yield
    "CCRETT01INM661N": "cpi",         # consumer price index (2015 = 100)
}
FACTOR_COLS = ["MKT_RF", "SMB", "HML", "WML", "RF"]
_UA = {"User-Agent": "Mozilla/5.0 (research data refresh; educational project)"}


def _get(url: str, timeout: int = 90, tries: int = 3) -> bytes:
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=_UA), timeout=timeout) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(10 * (i + 1))


def _norm(c: str) -> str:
    return re.sub(r"[^a-z]", "", str(c).lower())


def parse_factor_csv(raw: bytes) -> pd.DataFrame:
    """Turn an IIM Ahmedabad daily factor file into Date-indexed decimal daily returns: MKT_RF, SMB, HML, WML, RF."""
    df = pd.read_csv(io.BytesIO(raw))
    df.columns = [str(c).strip() for c in df.columns]
    names = {_norm(c): c for c in df.columns}
    date_col = next((names[k] for k in names if "date" in k), df.columns[0])
    txt = df[date_col].astype(str).str.strip()

    def _score(d):                     # daily data: the right reading gives ~1-day steps between rows
        gaps = d.dropna().diff().dt.days.abs()
        return (d.isna().mean(), gaps.median() if len(gaps) else 1e9)
    dates = min((pd.to_datetime(txt, errors="coerce", dayfirst=df_, format="mixed") for df_ in (False, True)),
                key=_score)

    def pick(*keys):
        for k in keys:
            if k in names:
                return pd.to_numeric(df[names[k]], errors="coerce")
        return None

    rf = pick("rf", "riskfree", "rfr", "riskfreerate")
    prem = pick("mf", "mktrf", "rmrf", "marketpremium", "mktpremium", "premium", "excessmarketreturn")
    if prem is None:
        mkt = pick("mkt", "market", "rm", "marketreturn")
        prem = mkt - rf if (mkt is not None and rf is not None) else None
    smb, hml, wml = pick("smb"), pick("hml"), pick("wml", "mom", "umd")
    if any(x is None for x in (rf, prem, smb, hml, wml)):
        raise ValueError(f"Unrecognised factor columns: {list(df.columns)}")
    out = pd.DataFrame({"MKT_RF": prem, "SMB": smb, "HML": hml, "WML": wml, "RF": rf})
    out.index = pd.DatetimeIndex(dates, name="Date")
    out = out[out.index.notna()].dropna(how="all").sort_index()
    if out["MKT_RF"].std() > 0.1:          # file in percent -> decimals
        out = out / 100
    return out


def fetch_factors(since: str = "2018-01-01") -> pd.DataFrame:
    page = _get(IIMA_PAGE).decode("utf-8", "ignore")
    files = sorted(set(re.findall(r"DATA/(\d{4}-\d{2})_FourFactors_and_Market_Returns_Daily_SurvivorshipBiasAdjusted\.csv",
                                  page)))
    if not files:
        raise ValueError("No daily factor file listed on the IIM Ahmedabad page")
    release = files[-1]
    raw = _get(f"{IIMA_PAGE}DATA/{release}_FourFactors_and_Market_Returns_Daily_SurvivorshipBiasAdjusted.csv")
    f = parse_factor_csv(raw)
    f = f[f.index >= since]
    f.attrs["release"] = release
    return f


def parse_oecd_csv(raw: bytes) -> pd.DataFrame:
    """OECD SDMX CSV (one row per observation) -> monthly columns call_rate, gsec_10y, cpi."""
    d = pd.read_csv(io.BytesIO(raw))
    d = d[d["MEASURE"].isin(OECD_MEASURES) & ((d["MEASURE"] != "CP") | (d["UNIT_MEASURE"] == "IX"))]
    d = d.assign(Date=pd.to_datetime(d["TIME_PERIOD"].astype(str) + "-01"),
                 value=pd.to_numeric(d["OBS_VALUE"], errors="coerce"))
    m = d.pivot_table(index="Date", columns="MEASURE", values="value", aggfunc="last").rename(columns=OECD_MEASURES)
    missing = set(OECD_MEASURES.values()) - set(m.columns)
    if missing:
        raise ValueError(f"OECD file lacks {missing}")
    m.columns.name = None
    return m[list(OECD_MEASURES.values())].sort_index()


def _fetch_fred(since: str) -> pd.DataFrame:
    # one request for all three series (FRED can be slow, so fewer and retried requests)
    raw = pd.read_csv(io.BytesIO(_get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + ",".join(FRED_SERIES))))
    raw = raw.rename(columns={raw.columns[0]: "Date", **FRED_SERIES})
    raw["Date"] = pd.to_datetime(raw["Date"])
    return raw.set_index("Date")[list(FRED_SERIES.values())].apply(pd.to_numeric, errors="coerce").sort_index()


def fetch_macro(since: str = "2015-01-01") -> pd.DataFrame:
    try:
        m = parse_oecd_csv(_get(OECD_URL.format(start=str(pd.Timestamp(since) - pd.DateOffset(years=1))[:7])))
        source = "OECD"
    except Exception as e:
        print(f"OECD download failed ({type(e).__name__}: {e}); trying FRED")
        m, source = _fetch_fred(since), "FRED"
    m["inflation"] = m["cpi"].pct_change(12, fill_method=None) * 100        # year-on-year CPI inflation, %
    m = m[m.index >= since]
    m.index.name = "Date"
    m.attrs["release"] = source
    return m


def refresh_research_data() -> None:
    """Called by fetch_data.py. Each source is independent: a failure keeps that source's saved file."""
    os.makedirs(DATA_DIR, exist_ok=True)
    for label, fn, path in (("Fama-French factors (IIM Ahmedabad)", fetch_factors, FACTORS_CSV),
                            ("India macro series", fetch_macro, MACRO_CSV)):
        try:
            d = fn()
            if len(d) < 24:
                raise ValueError(f"only {len(d)} rows")
            d.to_csv(path, float_format="%.8g")
            extra = f", source/release {d.attrs['release']}" if "release" in d.attrs else ""
            print(f"Saved {label}: {len(d)} rows, {d.index.min():%b-%Y} → {d.index.max():%b-%Y}{extra}")
            print(d.tail(2))
        except Exception as e:                               # never let this block the price refresh
            print(f"Kept the saved {label}: {type(e).__name__}: {e}")


def load_factors() -> pd.DataFrame:
    if not os.path.exists(FACTORS_CSV):
        return pd.DataFrame(columns=FACTOR_COLS)
    return pd.read_csv(FACTORS_CSV, index_col=0, parse_dates=True)


def load_macro() -> pd.DataFrame:
    if not os.path.exists(MACRO_CSV):
        return pd.DataFrame()
    return pd.read_csv(MACRO_CSV, index_col=0, parse_dates=True)
