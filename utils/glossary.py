"""
Plain-language help text: the glossary (shown in "Key terms" popovers) and the
"Explain this chart" notes (shown under charts when the Settings toggle is on).
Edit the wording here; every page reads from these two dictionaries.
"""

# ============================================================
# ########## MAKE CHANGES HERE: GLOSSARY ##########
# ============================================================
GLOSSARY = {
    "Return": "How much the price went up or down over a period, in %. +20% means ₹100 became ₹120.",
    "Annualised return": "The average yearly growth rate that would turn the starting value into the ending value "
                         "(also called CAGR).",
    "Volatility": "How much the price jumps around, as a yearly %. Higher = a bumpier ride and more risk.",
    "Sharpe ratio": "Return earned per unit of risk, after subtracting a safe (risk-free) return. Above 1 is good; "
                    "below 0 means a fixed deposit would have done better.",
    "Sortino ratio": "Like Sharpe, but only counts the bad (downward) swings as risk.",
    "Max drawdown": "The biggest fall from a peak to a later low. -30% means at the worst point you were down 30% "
                    "from the high.",
    "VaR (Value at Risk)": "A bad-day estimate: with 95% VaR of 3%, on 95 days out of 100 you would lose less than 3%.",
    "Beta": "How much a stock moves when the market moves 1%. Beta 1.2 ≈ moves 1.2%; below 1 = calmer than the market.",
    "Correlation": "How closely two stocks move together, from -1 (opposite) to +1 (in lockstep). Low correlation "
                   "helps diversification.",
    "Risk-free rate": "The return on a near-safe investment such as a 91-day Treasury bill. Used as the bar a risky "
                      "investment should beat.",
    "Efficient frontier": "The set of portfolios that give the highest return for each level of risk.",
    "Diversification": "Spreading money over several investments so one bad stock hurts less.",
    "Moving average (SMA)": "The average closing price over the last N days. It smooths out daily noise to show "
                            "the trend.",
    "RSI": "Relative Strength Index, 0–100. Above 70 is often read as overbought, below 30 as oversold.",
    "MACD": "The gap between a fast and a slow moving average. Crossing above its signal line hints at rising "
            "momentum.",
    "Backtest": "Testing a trading rule on past prices to see how it would have done. Past results don't guarantee "
                "future ones.",
    "Transaction cost": "Brokerage, taxes and slippage paid on every buy or sell, in basis points (1 bp = 0.01%).",
    "Buy & hold": "Buying once and holding throughout — the simple benchmark every trading rule should beat.",
    "SIP": "Systematic Investment Plan: investing a fixed amount every month instead of all at once.",
    "XIRR": "The yearly return on investments made at different dates (like a SIP), counting when each rupee went in.",
    "P/E ratio": "Price ÷ earnings per share. How many rupees investors pay for ₹1 of yearly profit.",
    "P/B ratio": "Price ÷ book value per share. Below 1 means the market values the company below its net assets.",
    "ROE": "Return on equity: yearly profit as a % of shareholders' money.",
    "Dividend yield": "Yearly dividends as a % of the share price.",
    "Market cap": "Share price × number of shares — the market's value of the whole company.",
    "Stock split": "One share becomes several cheaper ones (e.g. 1:2). Your total value doesn't change.",
    "ARIMA": "A forecasting model that predicts the next value from recent values and recent forecast errors.",
    "GARCH": "A model for volatility: calm periods tend to follow calm ones, and storms follow storms.",
    "ARDL": "A regression that measures how a stock reacts to factors (market, rupee, oil) today and over the "
            "following days.",
    "Granger causality": "A test of whether one series helps predict another — about prediction, not true cause.",
    "Logistic regression": "A simple model that turns inputs into a probability of up vs down.",
    "Random forest": "Many decision trees voting together; usually steadier than a single tree.",
    "Accuracy": "Share of days the model called the direction correctly. 50% is a coin toss.",
    "Sector index": "An index of the companies in one industry, e.g. Nifty IT or Nifty Bank.",
    "Fama-French factors": "Common forces that move many stocks together: the market, company size (small vs big), "
                           "value (cheap vs pricey) and momentum (recent winners).",
    "Alpha": "Return a stock earned beyond what the market and other common forces explain. Usually close to zero.",
    "CAPM": "Capital Asset Pricing Model: a stock's expected return depends only on its beta to the market.",
    "Repo rate": "The interest rate at which the RBI lends to banks. When it rises, loans get dearer across the economy.",
    "Inflation": "How fast prices of everyday goods rise, as a yearly %. India's target is 4% (range 2–6%).",
    "Bond yield": "The yearly return on a government bond. Higher yields make safe investments more attractive than shares.",
    "Statistical significance": "Whether a difference is big and consistent enough that it is unlikely to be just luck.",
    "p-value": "The chance of seeing a gap this big if there were really no difference. Below 5% = probably a real "
               "difference.",
    "NAV": "Net asset value: the price of one unit of a mutual fund, published every business day.",
}

# Which terms each page's "Key terms" popover lists
PAGE_TERMS = {
    "home": ["Return", "Volatility", "Market cap"],
    "company": ["P/E ratio", "P/B ratio", "ROE", "Dividend yield", "Market cap", "Stock split", "Beta"],
    "risk": ["Annualised return", "Volatility", "Sharpe ratio", "Sortino ratio", "Max drawdown",
             "VaR (Value at Risk)", "Beta", "Correlation", "Risk-free rate", "CAPM", "Fama-French factors", "Alpha"],
    "portfolio": ["Diversification", "Efficient frontier", "Sharpe ratio", "Volatility", "Correlation",
                  "Max drawdown"],
    "forecasts": ["ARIMA", "GARCH", "Volatility"],
    "macro": ["Repo rate", "Inflation", "Bond yield", "ARDL", "Granger causality", "Beta"],
    "signals": ["Moving average (SMA)", "MACD", "RSI", "Backtest", "Buy & hold", "Transaction cost",
                "Sharpe ratio"],
    "ml": ["Logistic regression", "Random forest", "Accuracy", "Backtest"],
    "advice": ["Sharpe ratio", "Max drawdown", "Volatility", "Buy & hold"],
    "whatif": ["SIP", "XIRR", "NAV", "Annualised return", "Max drawdown"],
    "compare": ["Annualised return", "Volatility", "Max drawdown", "Correlation", "Statistical significance", "p-value"],
    "backtest": ["Backtest", "Moving average (SMA)", "RSI", "MACD", "Transaction cost", "Buy & hold",
                 "Sharpe ratio", "Max drawdown"],
    "sectors": ["Sector index", "Return", "Beta", "Diversification"],
}

# ============================================================
# ########## MAKE CHANGES HERE: "EXPLAIN THIS CHART" NOTES ##########
# ============================================================
CHART_NOTES = {
    "home_growth": "Every line starts at ₹100. A line ending at 130 means ₹100 grew to ₹130. Lines crossing show "
                   "one stock overtaking another; the dotted line at 100 is break-even.",
    "home_race": "Each bar is what ₹100 invested on day one is worth that month. Watch which bars pull ahead and "
                 "when — big jumps line up with results days and market news.",
    "company_price": "The shaded line is the share price; the dotted line is the 50-day average. Price above its "
                     "average usually means an uptrend. Bars at the bottom show how many shares changed hands.",
    "company_fund": "Each bar is one financial year. Look for a steady direction: rising ROE and falling bad loans "
                    "are healthy signs.",
    "company_peers": "The highlighted bar is this company; the others are its sector peers. It shows whether the "
                     "company is cheap or expensive, and more or less profitable, than similar firms.",
    "company_actions": "Dots mark dividend payments (₹ per share) and stock splits. Regular, growing dividends "
                       "suggest steady cash generation.",
    "risk_rolling": "Each point is the volatility of the past few months. Spikes are stressful periods; a stock "
                    "whose line sits lower has been the calmer ride.",
    "risk_corr": "Each cell shows how closely two stocks move together. Dark = they move as one (less "
                 "diversification); light = they move more independently.",
    "portfolio_pies": "Each pie is a suggested way to split ₹100 across your stocks. Bigger slice = bigger share "
                      "of your money.",
    "portfolio_frontier": "Every dot is a possible mix. Up = more return, right = more risk. The curved edge is the "
                          "best you can do for each risk level; the stars mark the recommended mixes.",
    "portfolio_risk": "Shows how much of the portfolio's total risk comes from each stock — sometimes a small "
                      "holding adds a lot of risk.",
    "portfolio_history": "What ₹1 in each portfolio would have grown to. The steadier line is less risky even if "
                         "it ends lower.",
    "forecast_price": "The line after today is the model's best guess; the shaded band is where the price will "
                      "probably land. A wide band means a lot of uncertainty.",
    "forecast_vol": "The model's estimate of how bumpy each day is. Rising volatility ahead means bigger daily "
                    "swings are expected, not necessarily a fall.",
    "macro_bars": "Each bar is how much the stock moved, on average, the same day a factor moved 1%. Ticks mark "
                  "effects that are statistically reliable.",
    "signals_rule": "Arrows mark where the rule would have bought (up) and sold (down). Compare the strategy line "
                    "with buy & hold: above = the rule added value.",
    "signals_equity": "Growth of ₹1 under each rule versus simply holding the stock.",
    "ml_accuracy": "Accuracy above 50% means the model called the direction better than a coin toss on days it "
                   "had never seen.",
    "advice_score": "Each stock's overall score from 0 to 100, combining return, risk, momentum and trading "
                    "signals. Higher = more attractive on these measures.",
    "whatif_value": "The solid line is what your investment is worth; the dashed line is the money you put in. "
                    "The gap between them is your profit or loss.",
    "backtest_equity": "Growth of ₹1 following your rule versus simply buying and holding. The shaded strips are "
                       "the periods your rule held the stock.",
    "backtest_drawdown": "How far each approach was below its own previous peak. Shallower dips = an easier ride.",
    "sectors_mix": "How your watchlist is spread across industries. One big slice means your picks rise and fall "
                   "together.",
    "sectors_vs": "Each stock against its industry index over the same period, both starting at 100. Above its "
                  "sector line = it beat its industry.",
    "index_heatmap": "Every tile is a company: size = company value, colour = today's move (green up, red down).",
    "risk_growth": "Every line starts at 100, so you can compare stocks with very different prices. Higher at the "
                   "end = more growth over the period.",
    "risk_scatter": "Each dot is a stock. Up = more return per year, right = more risk. The best place to be is "
                    "top-left: high return for little risk.",
    "risk_factors": "Each row is a stock, each column a common market force. Red = the stock rises when that force "
                    "rises; blue = it moves the other way. Market near 1 = moves with the market; the other columns "
                    "near 0 = that force barely matters.",
    "macro_economy": "Lines show India's interest rates and inflation over time. When the RBI raises rates (the call "
                     "rate climbs), borrowing gets dearer, which tends to weigh on shares, especially banks and "
                     "borrowers.",
    "compare_growth": "Both lines start at ₹100 on the same day. The gap at the end is how far one pulled ahead.",
    "compare_stress": "Each bar is how much each stock fell or rose during a tough period for the market. "
                      "Smaller falls = more resilient.",
    "compare_hist": "How often each size of daily move happened. A wider, flatter shape = a bumpier stock; long "
                    "tails = more surprise days than a normal bell curve would suggest.",
    "risk_beta": "Beta compares each stock with the Nifty 50. Above 1 = swings more than the market; below 1 = calmer.",
    "risk_rollcorr": "How closely your stocks moved together over time. It usually jumps during market shocks "
                     "(dashed lines) — exactly when diversification is needed most.",
    "ardl_koyck": "Bars show how a market move feeds into the price over the next days. Fast-shrinking bars = the "
                  "stock absorbs news quickly.",
    "ml_equity": "Growth of ₹1 if you followed the model's up/down calls on unseen days, versus simply holding.",
    "ml_features": "Which inputs the Random Forest leaned on most. Longer bar = more useful for its predictions.",
    "signals_portfolio": "₹1 split equally across your stocks, each traded with its own best rule, versus holding them.",
    "signals_oos": "The rule was picked using older data, then tested on later data it had never seen — a fairer "
                   "test than judging on the same data.",
    "index_intraday": "The index level through today, in 5-minute steps. The dotted line is yesterday's close: "
                      "above it = up for the day.",
}
