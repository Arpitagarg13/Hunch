<p align="center">
  <img src="assets/nmims_bengaluru.png" alt="NMIMS Bengaluru" width="240">
</p>

<p align="center">
  <a href="https://hunch-nmims.streamlit.app/"><img src="assets/hunch_banner.png" alt="Hunch — Turn your stock hunch into evidence" width="100%"></a>
</p>

<p align="center">
  <a href="https://hunch-nmims.streamlit.app/"><img src="https://img.shields.io/badge/Live%20App-hunch--nmims.streamlit.app-2F6DB5?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live app"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-1F4E8C?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Built%20with-Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Market-NSE%20India-0B8A3E" alt="NSE India">
  <img src="https://img.shields.io/badge/Data-Yahoo%20Finance-6A4CE2" alt="Data">
  <img src="https://img.shields.io/badge/NMIMS-Bengaluru-A4161A" alt="NMIMS Bengaluru">
</p>

# 📈 Hunch — Stock Analytics for Everyone

**Hunch** is a free, easy-to-use web app that helps anyone research Indian (NSE) stocks the way professionals do.
Pick any companies and Hunch shows what they do, how risky they are, the best way to combine them, where prices
and volatility may head, what classic trading rules say today, and an overall score per stock — for learning, not advice.

> **Try it now → [hunch-nmims.streamlit.app](https://hunch-nmims.streamlit.app/)**

---

## 👥 Built by

| Name | Email | LinkedIn |
|---|---|---|
| **Arpita Garg** (G012) | arpita.garg787@nmims.in | [![LinkedIn](https://img.shields.io/badge/-Arpita%20Garg-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/arpitagarg/) |
| **Aarushi Chand** (G002) | aarushi.chand170@nmims.in | [![LinkedIn](https://img.shields.io/badge/-Aarushi%20Chand-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/aarushichand/) |
| **Preethi Jain** (G038) | preethi.jain832@nmims.in | [![LinkedIn](https://img.shields.io/badge/-Preethi%20Jain-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/preethipjain/) |
| **Sunayana K** (G054) | SUNAYANA.K008@nmims.in | [![LinkedIn](https://img.shields.io/badge/-Sunayana%20K-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/sunayanakanzal/) |
| **Gayathri Prakash** (G021) | gayathri.prakash041@nmims.in | [![LinkedIn](https://img.shields.io/badge/-Gayathri%20Prakash-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/gayathri-prakash-440579281/) |

Group 10 · Financial Analytics · NMIMS Bengaluru · Faculty mentor: Dr. Neha Chhabra Roy

---

## ✨ What you can do

| | Page | What it tells you | Methods |
|---|---|---|---|
| 🏠 | **Home** | Today's prices, best / worst performers, returns from 1 month to 5 years | Returns, volatility |
| 🏢 | **Company Profile** | What the company does, key numbers, price history, financial track record, peer comparison, latest news | Yahoo Finance |
| ⚖️ | **Risk & Returns** | Risk level, Sharpe, worst fall, bad-day loss, beta, rolling correlation | Sharpe, Sortino, VaR / CVaR, drawdown, rolling beta |
| 🥧 | **Portfolio Builder** | Safest, best risk-reward and highest-return mixes as pie charts; build your own | Markowitz optimisation, efficient frontier, risk contribution, event study |
| 🔮 | **Forecasts** | 30-day price range and expected volatility | ARMA, ARIMA, ARCH, GARCH, GJR-GARCH |
| 🌐 | **Macro Impact** | How a stock reacts to the Nifty, rupee, oil and India VIX | ARDL bounds test (1Y vs 5Y), Koyck lag, Granger causality |
| 🚦 | **Signal Lab** | Today's signal per stock, the best rule, an out-of-sample test | SMA 12/26, MACD, RSI, volume rules, walk-forward backtest |
| 🤖 | **ML Experiment** | Can machine learning predict tomorrow's direction? | Logistic regression, decision tree, random forest |
| 💡 | **Learning Insights** | One 0–100 score per stock, ranked into thirds | Weighted multi-factor scorecard |

**Highlights**

- **Any stock:** compare 2–8 NSE companies, pick a ready-made basket (banks, IT, FMCG, Nifty heavyweights) or type any symbol.
- **Financial track record** (last 4–5 years from Yahoo Finance) and sector-peer comparison for every company.
- **Plain language first:** analyst output appears only when *Show technical details* is switched on.
- **Themes:** Hunch Classic, NMIMS Red, Forest Green, Deep Space — plus dark mode.
- **Download any table** as CSV.

---

## 🚀 Run it yourself

```bash
git clone https://github.com/Arpitagarg13/hunch.git
cd hunch
pip install -r requirements.txt
streamlit run app.py
```

Deploy free on [Streamlit Community Cloud](https://share.streamlit.io): **Create app** → this repository → branch `main` → main file `app.py`.

Two GitHub Actions keep the live app fresh:

- **Refresh offline data snapshot** (`.github/workflows/refresh-data.yml`) saves the latest prices, factors and
  economy data every weekday evening.
- **Keep the app awake** (`.github/workflows/keep-awake.yml`) opens the app every 6 hours, and again after each
  data refresh, with `tools/keep_awake.py`. Free Streamlit apps sleep after about 12 hours without visitors; this
  wakes the app if needed and opens the slow pages once, so visitors don't wait.

---

## 🗂️ Repository structure

```
app.py                     ← entry point: navigation, sidebar, themes
.streamlit/config.toml     ← fonts, light / dark theme, viewer settings
assets/                    ← logos and banner
modules/                   ← one file per page + common.py (shared styling, stock picker)
utils/
  config.py                ← app name, team, default stocks, baskets, factors, events
  data.py                  ← Yahoo Finance download + saved-snapshot fallback
  company.py               ← company profile, financial track record, news
  portfolio_engine.py      ← risk metrics, optimisation, efficient frontier, event study
  forecast_engine.py       ← ARMA / ARIMA and ARCH / GARCH models
  ardl_engine.py           ← ADF, ARDL / UECM, bounds test, Koyck, Granger
  algo_engine.py           ← indicators, strategies, backtester, out-of-sample test
  stock_ml_engine.py       ← next-day direction predictor
  ml_engine.py             ← German Credit 3-model pipeline (used by the notebook)
data/                      ← daily price snapshot (backup when Yahoo Finance is unavailable)
ml/                        ← German Credit: Logistic Regression vs Decision Tree vs Random Forest
class_work/                ← earlier class exercises (algo trading, portfolio optimisation)
fetch_data.py              ← refresh the saved price snapshot
tools/keep_awake.py        ← visits the live app so it never sleeps (run by GitHub Actions)
```

---

## 📊 Data sources

- **Yahoo Finance** (via `yfinance`) — daily prices, company details, financial statements, news
- **Market factors** — Nifty 50, Nifty Bank, USD/INR, Brent crude, India VIX
- **Fama-French factors for India** — IIM Ahmedabad data library (Agarwalla, Jacob & Varma, 2013)
- **Interest rates and inflation** — OECD Key Economic Indicators for India
- **Mutual fund NAVs** — AMFI, through the free [mfapi.in](https://www.mfapi.in) service

## 📚 References

- Brooks, C. (2019). *Introductory Econometrics for Finance*, 4th ed., Cambridge University Press.
- Gujarati, D. N., Porter, D. & Gunasekar, S. (2017). *Basic Econometrics*, 5th ed., McGraw Hill.
- U. Dinesh Kumar (2022). *Business Analytics*, 2nd ed., Wiley.
- Pesaran, M. H., Shin, Y. & Smith, R. J. (2001). Bounds testing approaches to the analysis of level relationships. *Journal of Applied Econometrics*, 16(3), 289–326.
- Bollerslev, T. (1986). Generalized autoregressive conditional heteroskedasticity. *Journal of Econometrics*, 31(3), 307–327.

---

<p align="center"><sub>For education and research only — not investment advice. Past performance does not guarantee future returns.</sub></p>
