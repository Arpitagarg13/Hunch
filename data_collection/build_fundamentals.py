"""
Builds data/fundamentals.csv from the Division B Bloomberg workbook.

Run from the repository root:
    python data_collection/build_fundamentals.py

Every correction below was found by comparing each bank's values with its peers
and with publicly reported figures; they are listed explicitly so they can be
checked and changed.
"""
import os

import numpy as np
import openpyxl
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data_collection", "FA_Project_Compiled_Bank_Data_Division_B.xlsx")
OUT = os.path.join(ROOT, "data", "fundamentals.csv")

TICKERS = {
    "HDFC Bank": "HDFCBANK.NS", "ICICI Bank": "ICICIBANK.NS", "Axis Bank": "AXISBANK.NS",
    "Yes Bank": "YESBANK.NS", "Kotak Mahindra Bank": "KOTAKBANK.NS", "Indusland Bank": "INDUSINDBK.NS",
    "City Union Bank": "CUB.NS", "Federal Bank": "FEDERALBNK.NS", "RBL Bank": "RBLBANK.NS",
    "Bandhan Bank": "BANDHANBNK.NS", "IDFC First Bank": "IDFCFIRSTB.NS",
}
RENAME = {"Indusland Bank": "IndusInd Bank"}           # sheet-name typo

PCT = ["ROA (%)", "ROE (%)", "NIM (%)", "Cost-to-Income (%)", "GNPA (%)", "NNPA (%)", "CRAR (%)", "CET1 (%)",
       "Loan-to-Deposit (%)", "LCR (%)", "Annual Stock Return (%)", "Stock Volatility (%)"]
MONEY = ["Total Assets (₹ Cr)", "Total Deposits (₹ Cr)", "Gross Advances (₹ Cr)", "Net Profit (₹ Cr)",
         "Market Cap (₹ Cr)"]

# 1) Ratios entered as decimals (0.19) instead of percent (19) -> multiply by 100
DECIMAL_PCT = {
    "City Union Bank": PCT,
    "Yes Bank": PCT,
    "Kotak Mahindra Bank": ["ROA (%)", "ROE (%)", "NIM (%)", "Cost-to-Income (%)", "GNPA (%)", "CET1 (%)",
                            "Loan-to-Deposit (%)", "LCR (%)"],
    "HDFC Bank": ["Cost-to-Income (%)", "NNPA (%)", "CRAR (%)", "Loan-to-Deposit (%)", "Annual Stock Return (%)"],
}
# 2) Rupee amounts entered in ₹ million instead of ₹ crore -> divide by 10
MILLION_NOT_CRORE = {"HDFC Bank": MONEY, "RBL Bank": MONEY}
# 3) Values that are copy errors or implausible -> removed (shown as blank)
DROP = {
    ("HDFC Bank", "Gross Advances (₹ Cr)"): "all",              # duplicate of deposits
    ("HDFC Bank", "Net Profit (₹ Cr)"): ["FY17", "FY18", "FY19", "FY20", "FY21"],   # copy of total assets
    ("HDFC Bank", "Stock Volatility (%)"): "all",               # implausible (3–5%)
    ("HDFC Bank", "LCR (%)"): "all",                            # below the 100% regulatory floor
    ("Kotak Mahindra Bank", "Stock Volatility (%)"): "all",     # same placeholder in every year
    ("ICICI Bank", "LCR (%)"): ["FY22"],                        # 508%, outlier
}


def build() -> pd.DataFrame:
    wb = openpyxl.load_workbook(SRC, data_only=True)
    recs = []
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        hdr = rows[0]
        fy_cols = [(i, h) for i, h in enumerate(hdr) if isinstance(h, str) and h.startswith("FY")]
        for r in rows[1:]:
            if not r[1]:
                continue
            metric = str(r[1]).strip()
            for i, fy in fy_cols:
                v = r[i]
                recs.append((ws.title, metric, fy, float(v) if isinstance(v, (int, float)) else np.nan))
    df = pd.DataFrame(recs, columns=["Sheet", "Metric", "Fiscal Year", "Value"])

    for bank, metrics in DECIMAL_PCT.items():
        m = (df["Sheet"] == bank) & df["Metric"].isin(metrics)
        df.loc[m, "Value"] *= 100
    for bank, metrics in MILLION_NOT_CRORE.items():
        m = (df["Sheet"] == bank) & df["Metric"].isin(metrics)
        df.loc[m, "Value"] /= 10
    for (bank, metric), years in DROP.items():
        m = (df["Sheet"] == bank) & (df["Metric"] == metric)
        if years != "all":
            m &= df["Fiscal Year"].isin(years)
        df.loc[m, "Value"] = np.nan
    # Negative NPA ratios are impossible
    df.loc[df["Metric"].isin(["GNPA (%)", "NNPA (%)"]) & (df["Value"] < 0), "Value"] = np.nan

    wide = df.pivot_table(index=["Sheet", "Fiscal Year"], columns="Metric", values="Value",
                          aggfunc="first", dropna=False).reset_index()
    wide.insert(0, "Ticker", wide["Sheet"].map(TICKERS))
    wide.insert(1, "Bank", wide["Sheet"].replace(RENAME))
    wide = wide.drop(columns="Sheet")
    order = MONEY[:4] + ["ROA (%)", "ROE (%)", "NIM (%)", "Cost-to-Income (%)", "GNPA (%)", "NNPA (%)", "CRAR (%)",
                         "CET1 (%)", "Loan-to-Deposit (%)", "LCR (%)", "Market Cap (₹ Cr)", "Annual Stock Return (%)",
                         "Stock Volatility (%)", "P/B (x)", "Customer Complaints", "Fraud Cases", "Fraud Amount"]
    cols = ["Ticker", "Bank", "Fiscal Year"] + [c for c in order if c in wide]
    return wide[cols].sort_values(["Bank", "Fiscal Year"]).reset_index(drop=True)


if __name__ == "__main__":
    out = build()
    out.to_csv(OUT, index=False)
    print(f"Saved {len(out)} rows for {out['Bank'].nunique()} banks to {OUT}")
