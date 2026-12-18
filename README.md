# 📈 Hunch — turn your stock hunch into evidence

**Hunch** is a free, easy-to-use stock analysis app for Indian (NSE) stocks. Pick any companies and Hunch shows
what they do, how risky they are, the best way to combine them, where prices and volatility may head, what
classic trading rules say today, and a plain-language recommendation.

**Live app:** https://bankpulseanalytics-nmims.streamlit.app/

Built by **Arpita Garg, Aarushi Chand, Preethi Jain, Sunayana K and Gayathri Prakash** — Group 10, NMIMS Bengaluru (Financial Analytics).

| Team member | Email | LinkedIn |
|---|---|---|
| Arpita Garg (G012) | arpita.garg787@nmims.in | [arpitagarg](https://www.linkedin.com/in/arpitagarg/) |
| Aarushi Chand (G002) | aarushi.chand170@nmims.in | [aarushichand](https://www.linkedin.com/in/aarushichand/) |
| Preethi Jain (G038) | preethi.jain832@nmims.in | [preethipjain](https://www.linkedin.com/in/preethipjain/) |
| Sunayana K (G054) | SUNAYANA.K008@nmims.in | [sunayanakanzal](https://www.linkedin.com/in/sunayanakanzal/) |
| Gayathri Prakash (G021) | gayathri.prakash041@nmims.in | [gayathri-prakash](https://www.linkedin.com/in/gayathri-prakash-440579281/) |

Faculty mentor: Dr. Neha Chhabra Roy

---

## What you can do

| Section | Page | What it tells you | Methods |
|---|---|---|---|
| Explore | 🏠 Home | Today's prices, best/worst performers, returns over 1M–5Y | Returns, volatility |
| Explore | 🏢 Company Profile | What the company does, key numbers, price history, financials, latest news | Yahoo Finance, Bloomberg fundamentals |
| Analyse | ⚖️ Risk & Returns | Risk level, Sharpe, worst fall, bad-day loss, beta, rolling correlation | Sharpe, Sortino, VaR/CVaR, drawdown, rolling beta |
| Analyse | 🥧 Portfolio Builder | Safest / best risk-reward / highest-return mixes as pie charts; build your own | Markowitz optimisation, efficient frontier, risk contribution, event study |
| Analyse | 🔮 Forecasts | 30-day price range and expected volatility | ARMA, ARIMA, ARCH, GARCH, GJR-GARCH, ARCH-LM, Ljung–Box |
| Analyse | 🌐 Macro Impact | How a stock reacts to the Nifty, rupee, oil and India VIX | ARDL bounds test (1Y vs 5Y), Koyck lag, Granger causality |
| Act | 🚦 Trading Signals | Today's signal per stock; which rule works; out-of-sample test | SMA 12/26, MACD, RSI, volume rules, walk-forward backtest |
| Act | 🤖 ML Predictor | Can ML predict tomorrow's direction? | Logistic regression, decision tree, random forest, time-series CV |
| Act | 💡 Investor Advice | One 0–100 score and a recommendation per stock | Weighted multi-factor scorecard |
| About | 👥 About Us | Team, contacts, methods, data sources | — |

- **Any stocks:** choose 2–8 NSE companies in the sidebar, use a quick-pick basket (banks, IT, FMCG, Nifty
  heavyweights) or type any NSE symbol. Default: Bandhan, ICICI, Kotak Mahindra and Axis Bank.
- **Simple by default:** analyst output (regressions, diagnostics, full statistics) appears only when
  **Show technical details** is switched on in the sidebar.
- **Every table** has a **Download as CSV** button.

## Repository structure

```
app.py                     ← Streamlit entry point (grouped navigation, sidebar)
.streamlit/config.toml     ← theme (blue on beige, Inter/Poppins fonts) and viewer settings
assets/                    ← logo
modules/                   ← one file per page (home, company, risk_returns, portfolio, forecast,
                             ardl, algorithmic_trading, stock_ml, investor_advice, about) + common.py
utils/
  config.py                ← ★ app name, team, default stocks, presets, factors, events
  data.py                  ← Yahoo Finance download + saved-snapshot fallback
  company.py               ← company profile, financials and news
  portfolio_engine.py      ← metrics, optimisation, frontier, event study
  forecast_engine.py       ← ARMA/ARIMA and ARCH/GARCH models
  ardl_engine.py           ← ADF, ARDL/UECM, bounds test, Koyck, Granger
  algo_engine.py           ← indicators, strategies, backtester, out-of-sample test
  stock_ml_engine.py       ← next-day direction predictor
  ml_engine.py             ← German Credit 3-model pipeline (used by the notebook)
fetch_data.py              ← saves a price snapshot to data/ (backup if Yahoo Finance is down)
data/                      ← prices.csv, volume.csv, fundamentals.csv (Bloomberg, FY17–FY26)
ml/German_Credit_3_Model_Comparison.ipynb ← German Credit: LR vs Decision Tree vs Random Forest
class_work/                ← earlier class exercises
data_collection/           ← Bloomberg bank-data templates
```

## Run locally

```bash
pip install -r requirements.txt
python fetch_data.py        # optional: refresh the saved price snapshot
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)

Push to GitHub → <https://share.streamlit.io> → **Create app** → repository, branch `main`, main file `app.py` → **Deploy**.
Every push to `main` updates the live app.

## Data sources

Yahoo Finance (prices, company details, financials, news) · Bloomberg Terminal (10-year bank fundamentals) ·
Nifty 50, Nifty Bank, USD/INR, Brent crude, India VIX.

## References

- Brooks, C. (2019). *Introductory Econometrics for Finance*, 4th ed., Cambridge University Press.
- Gujarati, D. N., Porter, D. & Gunasekar, S. (2017). *Basic Econometrics*, 5th ed., McGraw Hill.
- U. Dinesh Kumar (2022). *Business Analytics*, 2nd ed., Wiley.
- Pesaran, M. H., Shin, Y. & Smith, R. J. (2001). Bounds testing approaches to the analysis of level relationships. *Journal of Applied Econometrics*, 16(3), 289–326.
- Bollerslev, T. (1986). Generalized autoregressive conditional heteroskedasticity. *Journal of Econometrics*, 31(3), 307–327.

*For education and research only — not investment advice.*
