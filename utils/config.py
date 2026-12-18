"""
Central configuration for the Hunch app.
Edit the branding block below (app name, team, mentor) — every page reads from here.
"""

# ----------------------------------------------------------------------------
# BRANDING  (shown on every page)
# ----------------------------------------------------------------------------
APP_NAME = "Hunch"
APP_TAGLINE = "Turn your stock hunch into evidence"
SCHOOL = "NMIMS Bengaluru"
COURSE = "Financial Analytics — MBA, Trimester V"
GROUP_NAME = "Group 10"
MENTOR = "Dr. Neha Chhabra Roy"
GROUP_MEMBERS = [            # (roll no., name, NMIMS email)
    ("G012", "Arpita Garg", "arpita.garg787@nmims.in"),
    ("G002", "Aarushi Chand", "aarushi.chand170@nmims.in"),
    ("G038", "Preethi Jain", "preethi.jain832@nmims.in"),
    ("G054", "Sunayana K", "SUNAYANA.K008@nmims.in"),
    ("G021", "Gayathri Prakash", "gayathri.prakash041@nmims.in"),
]
GITHUB_URL = "https://github.com/<your-username>/<your-repo>"   # <-- paste your repo link

# ----------------------------------------------------------------------------
# STOCKS  (Yahoo Finance NSE tickers)
# ----------------------------------------------------------------------------
# Default selection: the four banks of the Group 10 project
DEFAULT_STOCKS = {
    "BANDHANBNK.NS": "Bandhan Bank",
    "ICICIBANK.NS": "ICICI Bank",
    "KOTAKBANK.NS": "Kotak Mahindra Bank",
    "AXISBANK.NS": "Axis Bank",
}
BANKS = DEFAULT_STOCKS            # kept for backward compatibility

# Popular NSE stocks users can add with one click (any other NSE ticker can be typed in)
STOCK_UNIVERSE = {
    **DEFAULT_STOCKS,
    "HDFCBANK.NS": "HDFC Bank",
    "SBIN.NS": "State Bank of India",
    "INDUSINDBK.NS": "IndusInd Bank",
    "BANKBARODA.NS": "Bank of Baroda",
    "PNB.NS": "Punjab National Bank",
    "FEDERALBNK.NS": "Federal Bank",
    "IDFCFIRSTB.NS": "IDFC First Bank",
    "RBLBANK.NS": "RBL Bank",
    "YESBANK.NS": "Yes Bank",
    "CUB.NS": "City Union Bank",
    "AUBANK.NS": "AU Small Finance Bank",
    "BAJFINANCE.NS": "Bajaj Finance",
    "RELIANCE.NS": "Reliance Industries",
    "TCS.NS": "Tata Consultancy Services",
    "INFY.NS": "Infosys",
    "HCLTECH.NS": "HCL Technologies",
    "WIPRO.NS": "Wipro",
    "ITC.NS": "ITC",
    "HINDUNILVR.NS": "Hindustan Unilever",
    "DABUR.NS": "Dabur India",
    "BHARTIARTL.NS": "Bharti Airtel",
    "LT.NS": "Larsen & Toubro",
    "MARUTI.NS": "Maruti Suzuki",
    "SUNPHARMA.NS": "Sun Pharmaceutical",
    "ASIANPAINT.NS": "Asian Paints",
    "TITAN.NS": "Titan Company",
    "ULTRACEMCO.NS": "UltraTech Cement",
    "NTPC.NS": "NTPC",
    "POWERGRID.NS": "Power Grid Corporation",
    "ONGC.NS": "ONGC",
}
MAX_STOCKS = 8                    # 8 distinct chart colours; keeps the app fast

# One-click stock baskets in the sidebar
PRESETS = {
    "Our project: 4 banks": list(DEFAULT_STOCKS),
    "Large private banks": ["HDFCBANK.NS", "ICICIBANK.NS", "KOTAKBANK.NS", "AXISBANK.NS"],
    "Mid-size private banks": ["BANDHANBNK.NS", "FEDERALBNK.NS", "IDFCFIRSTB.NS", "RBLBANK.NS", "YESBANK.NS",
                               "CUB.NS", "INDUSINDBK.NS"],
    "Public sector banks": ["SBIN.NS", "BANKBARODA.NS", "PNB.NS"],
    "IT services": ["TCS.NS", "INFY.NS", "HCLTECH.NS", "WIPRO.NS"],
    "FMCG": ["ITC.NS", "HINDUNILVR.NS", "DABUR.NS"],
    "Nifty heavyweights": ["RELIANCE.NS", "HDFCBANK.NS", "TCS.NS", "INFY.NS", "ICICIBANK.NS", "BHARTIARTL.NS",
                           "ITC.NS", "LT.NS"],
}

# Economic / market factors used in the macro (ARDL) model (daily, Yahoo Finance)
FACTORS = {
    "^NSEI": "Nifty 50",
    "^NSEBANK": "Nifty Bank",
    "INR=X": "USD/INR",
    "BZ=F": "Brent Crude",
    "^INDIAVIX": "India VIX",
}
MARKET_INDEX = "^NSEI"

# ----------------------------------------------------------------------------
# ANALYSIS SETTINGS
# ----------------------------------------------------------------------------
START_DATE = "2021-01-01"        # daily data from January 2021 to present
TRADING_DAYS = 252
RISK_FREE = 0.065                # annual risk-free rate (approx. 91-day T-bill) — editable in app
WINDOWS = {"1 Year": 1, "5 Years": 5, "Full sample (Jan-2021 →)": None}

# Market / economic events for event analysis (date, label)
EVENTS = [
    ("2022-02-24", "Russia–Ukraine war begins"),
    ("2022-05-04", "RBI off-cycle repo hike (+40 bp)"),
    ("2023-03-10", "SVB collapse (US banking stress)"),
    ("2024-06-04", "Lok Sabha election results"),
    ("2025-02-07", "RBI first repo cut of the cycle"),
    ("2025-06-06", "RBI 50 bp repo cut"),
]

# Built-in company profiles (used when live company data is unavailable)
COMPANY_PROFILES = {
    "BANDHANBNK.NS": {
        "sector": "Financial Services", "industry": "Private Sector Bank", "hq": "Kolkata, West Bengal",
        "website": "https://bandhanbank.com",
        "about": "Bandhan Bank began as a microfinance institution in 2001 and started operating as a universal "
                 "bank in August 2015. It has a strong presence in East and North-East India and serves "
                 "under-banked customers with micro loans, small-business (MSME) lending, retail loans, housing "
                 "finance and deposit products.",
    },
    "ICICIBANK.NS": {
        "sector": "Financial Services", "industry": "Private Sector Bank", "hq": "Mumbai, Maharashtra",
        "website": "https://www.icicibank.com",
        "about": "ICICI Bank, incorporated in 1994, is one of India's largest private sector banks. It offers "
                 "retail, SME and corporate banking, and is known for its digital banking platforms. Its group "
                 "includes life and general insurance, asset management and securities businesses.",
    },
    "KOTAKBANK.NS": {
        "sector": "Financial Services", "industry": "Private Sector Bank", "hq": "Mumbai, Maharashtra",
        "website": "https://www.kotak.com",
        "about": "Kotak Mahindra Bank grew out of Kotak Mahindra Finance (1985) and became a bank in 2003. It "
                 "provides retail and corporate banking, and its group spans securities broking, asset "
                 "management, life and general insurance, and investment banking.",
    },
    "AXISBANK.NS": {
        "sector": "Financial Services", "industry": "Private Sector Bank", "hq": "Mumbai, Maharashtra",
        "website": "https://www.axisbank.com",
        "about": "Axis Bank was founded in 1993 as UTI Bank and renamed Axis Bank in 2007. It is one of India's "
                 "largest private sector banks, serving retail, SME, corporate and agricultural customers, and "
                 "acquired Citibank's India consumer business in 2023.",
    },
}


# ============================================================
# ########## MAKE CHANGES HERE: INDEX MEMBERS ##########
# NSE rebalances these in March and September. Lists below are as of December 2026
# (Nifty 50 after the 30 Sep 2026 rebalance; Nifty Bank with 14 banks).
# Format: "NSE symbol": ("Company name", "Sector")
# ============================================================
NIFTY50 = {
    "ADANIENT": ("Adani Enterprises", "Conglomerate"), "ADANIPORTS": ("Adani Ports", "Infrastructure"),
    "APOLLOHOSP": ("Apollo Hospitals", "Healthcare"), "ASIANPAINT": ("Asian Paints", "Consumer"),
    "AXISBANK": ("Axis Bank", "Banks"), "BAJAJ-AUTO": ("Bajaj Auto", "Auto"),
    "BAJFINANCE": ("Bajaj Finance", "Finance"), "BAJAJFINSV": ("Bajaj Finserv", "Finance"),
    "BEL": ("Bharat Electronics", "Defence"), "BHARTIARTL": ("Bharti Airtel", "Telecom"),
    "BSE": ("BSE Ltd", "Finance"), "CIPLA": ("Cipla", "Pharma"), "COALINDIA": ("Coal India", "Energy"),
    "DRREDDY": ("Dr. Reddy's", "Pharma"), "EICHERMOT": ("Eicher Motors", "Auto"),
    "ETERNAL": ("Eternal (Zomato)", "Internet"), "GRASIM": ("Grasim Industries", "Cement"),
    "HCLTECH": ("HCLTech", "IT"), "HDFCBANK": ("HDFC Bank", "Banks"), "HDFCLIFE": ("HDFC Life", "Insurance"),
    "HINDALCO": ("Hindalco", "Metals"), "HINDUNILVR": ("Hindustan Unilever", "FMCG"),
    "ICICIBANK": ("ICICI Bank", "Banks"), "INFY": ("Infosys", "IT"), "INDIGO": ("IndiGo", "Aviation"),
    "ITC": ("ITC", "FMCG"), "JIOFIN": ("Jio Financial", "Finance"), "JSWSTEEL": ("JSW Steel", "Metals"),
    "KOTAKBANK": ("Kotak Mahindra Bank", "Banks"), "LT": ("Larsen & Toubro", "Infrastructure"),
    "M&M": ("Mahindra & Mahindra", "Auto"), "MARUTI": ("Maruti Suzuki", "Auto"),
    "MAXHEALTH": ("Max Healthcare", "Healthcare"), "NESTLEIND": ("Nestle India", "FMCG"),
    "NTPC": ("NTPC", "Power"), "ONGC": ("ONGC", "Energy"), "POWERGRID": ("Power Grid", "Power"),
    "RELIANCE": ("Reliance Industries", "Energy"), "SBILIFE": ("SBI Life", "Insurance"),
    "SHRIRAMFIN": ("Shriram Finance", "Finance"), "SBIN": ("State Bank of India", "Banks"),
    "SUNPHARMA": ("Sun Pharma", "Pharma"), "TCS": ("TCS", "IT"), "TATACONSUM": ("Tata Consumer", "FMCG"),
    "TMPV": ("Tata Motors PV", "Auto"), "TATASTEEL": ("Tata Steel", "Metals"), "TECHM": ("Tech Mahindra", "IT"),
    "TITAN": ("Titan Company", "Consumer"), "TRENT": ("Trent", "Retail"), "ULTRACEMCO": ("UltraTech Cement", "Cement"),
}
NIFTY_BANK = {
    "HDFCBANK": ("HDFC Bank", "Private"), "ICICIBANK": ("ICICI Bank", "Private"), "SBIN": ("State Bank of India", "Public"),
    "KOTAKBANK": ("Kotak Mahindra Bank", "Private"), "AXISBANK": ("Axis Bank", "Private"),
    "PNB": ("Punjab National Bank", "Public"), "UNIONBANK": ("Union Bank of India", "Public"),
    "BANKBARODA": ("Bank of Baroda", "Public"), "CANBK": ("Canara Bank", "Public"),
    "FEDERALBNK": ("Federal Bank", "Private"), "AUBANK": ("AU Small Finance Bank", "Private"),
    "INDUSINDBK": ("IndusInd Bank", "Private"), "IDFCFIRSTB": ("IDFC First Bank", "Private"),
    "YESBANK": ("Yes Bank", "Private"),
}
INDICES = {"^NSEI": ("Nifty 50", NIFTY50), "^NSEBANK": ("Nifty Bank", NIFTY_BANK)}
INDEX_NAMES = {f"{s}.NS": n for d in (NIFTY50, NIFTY_BANK) for s, (n, _) in d.items()}
