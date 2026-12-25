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
PERSONAL_EMAILS = {          # roll no. -> personal email, shown under the NMIMS email on About
    "G012": "arpigarg13@gmail.com",
    "G002": "chand_aarushi@yahoo.com",
    "G038": "preethipjain135@gmail.com",
    "G054": "sunayanakanzal@gmail.com",
    "G021": "gayathriprakash7302@gmail.com",
}
GITHUB_URL = "https://github.com/<your-username>/<your-repo>"   # <-- paste your repo link

# ----------------------------------------------------------------------------
# STOCKS  (Yahoo Finance NSE tickers)
# ----------------------------------------------------------------------------
# Default selection when the app opens: the Nifty heavyweights (the largest companies in the Nifty 50)
DEFAULT_STOCKS = {
    "RELIANCE.NS": "Reliance Industries",
    "HDFCBANK.NS": "HDFC Bank",
    "TCS.NS": "Tata Consultancy Services",
    "INFY.NS": "Infosys",
    "ICICIBANK.NS": "ICICI Bank",
    "BHARTIARTL.NS": "Bharti Airtel",
    "ITC.NS": "ITC",
    "LT.NS": "Larsen & Toubro",
}
# The four banks of the Group 10 project: still in the offline snapshot and one click away as a basket
PROJECT_BANKS = {
    "BANDHANBNK.NS": "Bandhan Bank",
    "ICICIBANK.NS": "ICICI Bank",
    "KOTAKBANK.NS": "Kotak Mahindra Bank",
    "AXISBANK.NS": "Axis Bank",
}
BANKS = PROJECT_BANKS             # kept for backward compatibility

# Popular NSE stocks users can add with one click (any other NSE ticker can be typed in)
STOCK_UNIVERSE = {
    **PROJECT_BANKS,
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

# ============================================================
# ########## MAKE CHANGES HERE: SECTOR BASKETS ##########
# One-click baskets in the sidebar (max 8 stocks each = MAX_STOCKS).
# Large / mid / small splits by market size, as of December 2026.
# ============================================================
BASKET_NAMES = {
    # Banks & finance
    "CANBK.NS": "Canara Bank", "UNIONBANK.NS": "Union Bank of India", "INDIANB.NS": "Indian Bank",
    "BANKINDIA.NS": "Bank of India", "MAHABANK.NS": "Bank of Maharashtra",
    "UJJIVANSFB.NS": "Ujjivan Small Finance Bank", "EQUITASBNK.NS": "Equitas Small Finance Bank",
    "JSFB.NS": "Jana Small Finance Bank", "SURYODAY.NS": "Suryoday Small Finance Bank",
    "UTKARSHBNK.NS": "Utkarsh Small Finance Bank",
    "BAJAJFINSV.NS": "Bajaj Finserv", "SHRIRAMFIN.NS": "Shriram Finance", "CHOLAFIN.NS": "Cholamandalam Finance",
    "MUTHOOTFIN.NS": "Muthoot Finance", "JIOFIN.NS": "Jio Financial Services", "SBICARD.NS": "SBI Cards",
    "LICHSGFIN.NS": "LIC Housing Finance",
    "SBILIFE.NS": "SBI Life Insurance", "HDFCLIFE.NS": "HDFC Life Insurance", "ICICIPRULI.NS": "ICICI Prudential Life",
    "LICI.NS": "Life Insurance Corporation", "ICICIGI.NS": "ICICI Lombard General", "STARHEALTH.NS": "Star Health Insurance",
    "NIACL.NS": "New India Assurance", "GICRE.NS": "General Insurance Corp (GIC Re)",
    "BSE.NS": "BSE Ltd", "MCX.NS": "Multi Commodity Exchange", "CDSL.NS": "CDSL", "CAMS.NS": "CAMS",
    "ANGELONE.NS": "Angel One", "HDFCAMC.NS": "HDFC AMC", "NAM-INDIA.NS": "Nippon Life India AMC",
    "KFINTECH.NS": "KFin Technologies",
    # Technology
    "TECHM.NS": "Tech Mahindra", "LTM.NS": "LTM (LTIMindtree)", "PERSISTENT.NS": "Persistent Systems",
    "COFORGE.NS": "Coforge", "MPHASIS.NS": "Mphasis", "KPITTECH.NS": "KPIT Technologies",
    "OFSS.NS": "Oracle Financial Services", "TATAELXSI.NS": "Tata Elxsi", "LTTS.NS": "L&T Technology Services",
    "HEXT.NS": "Hexaware Technologies", "CYIENT.NS": "Cyient", "SONATSOFTW.NS": "Sonata Software",
    "BSOFT.NS": "Birlasoft", "ZENSARTECH.NS": "Zensar Technologies", "MASTEK.NS": "Mastek",
    "INTELLECT.NS": "Intellect Design Arena", "HAPPSTMNDS.NS": "Happiest Minds", "NEWGEN.NS": "Newgen Software",
    "ETERNAL.NS": "Eternal (Zomato)", "SWIGGY.NS": "Swiggy", "NYKAA.NS": "Nykaa (FSN E-Commerce)",
    "PAYTM.NS": "Paytm (One 97)", "POLICYBZR.NS": "PB Fintech (Policybazaar)", "NAUKRI.NS": "Info Edge (Naukri)",
    "IDEA.NS": "Vodafone Idea", "INDUSTOWER.NS": "Indus Towers", "TATACOMM.NS": "Tata Communications",
    "HFCL.NS": "HFCL", "TEJASNET.NS": "Tejas Networks",
    # Consumer
    "NESTLEIND.NS": "Nestle India", "BRITANNIA.NS": "Britannia Industries", "TATACONSUM.NS": "Tata Consumer Products",
    "GODREJCP.NS": "Godrej Consumer Products", "VBL.NS": "Varun Beverages", "MARICO.NS": "Marico",
    "COLPAL.NS": "Colgate-Palmolive India", "EMAMILTD.NS": "Emami", "PATANJALI.NS": "Patanjali Foods",
    "RADICO.NS": "Radico Khaitan", "UBL.NS": "United Breweries", "JYOTHYLAB.NS": "Jyothy Labs",
    "BIKAJI.NS": "Bikaji Foods", "HAVELLS.NS": "Havells India", "VOLTAS.NS": "Voltas", "DIXON.NS": "Dixon Technologies",
    "CROMPTON.NS": "Crompton Greaves Consumer", "BLUESTARCO.NS": "Blue Star", "WHIRLPOOL.NS": "Whirlpool of India",
    "POLYCAB.NS": "Polycab India", "TRENT.NS": "Trent", "DMART.NS": "Avenue Supermarts (DMart)",
    "KALYANKJIL.NS": "Kalyan Jewellers", "PAGEIND.NS": "Page Industries", "BATAINDIA.NS": "Bata India",
    "METROBRAND.NS": "Metro Brands", "VMART.NS": "V-Mart Retail",
    # Healthcare
    "CIPLA.NS": "Cipla", "DRREDDY.NS": "Dr. Reddy's", "DIVISLAB.NS": "Divi's Laboratories",
    "TORNTPHARM.NS": "Torrent Pharma", "ZYDUSLIFE.NS": "Zydus Lifesciences", "LUPIN.NS": "Lupin",
    "MANKIND.NS": "Mankind Pharma", "AUROPHARMA.NS": "Aurobindo Pharma", "ALKEM.NS": "Alkem Laboratories",
    "GLENMARK.NS": "Glenmark Pharma", "BIOCON.NS": "Biocon", "IPCALAB.NS": "Ipca Laboratories",
    "LAURUSLABS.NS": "Laurus Labs", "AJANTPHARM.NS": "Ajanta Pharma", "GRANULES.NS": "Granules India",
    "APOLLOHOSP.NS": "Apollo Hospitals", "MAXHEALTH.NS": "Max Healthcare", "FORTIS.NS": "Fortis Healthcare",
    "NH.NS": "Narayana Hrudayalaya", "MEDANTA.NS": "Global Health (Medanta)", "KIMS.NS": "KIMS Hospitals",
    "RAINBOW.NS": "Rainbow Children's Medicare", "METROPOLIS.NS": "Metropolis Healthcare",
    # Industry
    "M&M.NS": "Mahindra & Mahindra", "TMPV.NS": "Tata Motors Passenger Vehicles", "TMCV.NS": "Tata Motors (Commercial Vehicles)",
    "BAJAJ-AUTO.NS": "Bajaj Auto", "EICHERMOT.NS": "Eicher Motors", "HEROMOTOCO.NS": "Hero MotoCorp",
    "TVSMOTOR.NS": "TVS Motor", "BOSCHLTD.NS": "Bosch", "MOTHERSON.NS": "Samvardhana Motherson",
    "BHARATFORG.NS": "Bharat Forge", "UNOMINDA.NS": "Uno Minda", "SONACOMS.NS": "Sona BLW Precision",
    "EXIDEIND.NS": "Exide Industries", "MRF.NS": "MRF", "APOLLOTYRE.NS": "Apollo Tyres",
    "BEL.NS": "Bharat Electronics", "HAL.NS": "Hindustan Aeronautics", "SIEMENS.NS": "Siemens",
    "ABB.NS": "ABB India", "BHEL.NS": "BHEL", "CGPOWER.NS": "CG Power", "MAZDOCK.NS": "Mazagon Dock",
    "DLF.NS": "DLF", "LODHA.NS": "Lodha Developers", "GODREJPROP.NS": "Godrej Properties",
    "OBEROIRLTY.NS": "Oberoi Realty", "PRESTIGE.NS": "Prestige Estates", "PHOENIXLTD.NS": "Phoenix Mills",
    "BRIGADE.NS": "Brigade Enterprises", "SOBHA.NS": "Sobha", "SUNTECK.NS": "Sunteck Realty",
    "MAHLIFE.NS": "Mahindra Lifespace", "ANANTRAJ.NS": "Anant Raj", "KOLTEPATIL.NS": "Kolte-Patil Developers",
    "SHREECEM.NS": "Shree Cement", "AMBUJACEM.NS": "Ambuja Cements", "ACC.NS": "ACC",
    "DALBHARAT.NS": "Dalmia Bharat", "JKCEMENT.NS": "JK Cement", "RAMCOCEM.NS": "The Ramco Cements",
    "GRASIM.NS": "Grasim Industries", "TATASTEEL.NS": "Tata Steel", "JSWSTEEL.NS": "JSW Steel",
    "HINDALCO.NS": "Hindalco", "VEDL.NS": "Vedanta", "JINDALSTEL.NS": "Jindal Steel", "SAIL.NS": "SAIL",
    "NMDC.NS": "NMDC", "HINDZINC.NS": "Hindustan Zinc", "PIDILITIND.NS": "Pidilite Industries", "SRF.NS": "SRF",
    "DEEPAKNTR.NS": "Deepak Nitrite", "AARTIIND.NS": "Aarti Industries", "NAVINFLUOR.NS": "Navin Fluorine",
    "TATACHEM.NS": "Tata Chemicals", "PIIND.NS": "PI Industries", "UPL.NS": "UPL",
    # Energy
    "IOC.NS": "Indian Oil", "BPCL.NS": "BPCL", "HINDPETRO.NS": "HPCL", "GAIL.NS": "GAIL", "OIL.NS": "Oil India",
    "PETRONET.NS": "Petronet LNG", "TATAPOWER.NS": "Tata Power", "ADANIPOWER.NS": "Adani Power",
    "ADANIGREEN.NS": "Adani Green Energy", "JSWENERGY.NS": "JSW Energy", "NHPC.NS": "NHPC",
    "TORNTPOWER.NS": "Torrent Power",
}
STOCK_UNIVERSE.update({k: v for k, v in BASKET_NAMES.items() if k not in STOCK_UNIVERSE})

_B = lambda *s: [f"{x}.NS" for x in s]
PRESETS = {
    "Group 10 · Project banks": list(PROJECT_BANKS),
    # Banks & finance
    "Banks · Large private": _B("HDFCBANK", "ICICIBANK", "KOTAKBANK", "AXISBANK", "INDUSINDBK"),
    "Banks · Mid-size private": _B("BANDHANBNK", "FEDERALBNK", "IDFCFIRSTB", "RBLBANK", "YESBANK", "CUB"),
    "Banks · Public sector": _B("SBIN", "BANKBARODA", "PNB", "CANBK", "UNIONBANK", "INDIANB", "BANKINDIA", "MAHABANK"),
    "Banks · Small finance": _B("AUBANK", "UJJIVANSFB", "EQUITASBNK", "JSFB", "SURYODAY", "UTKARSHBNK"),
    "Finance · NBFCs": _B("BAJFINANCE", "BAJAJFINSV", "SHRIRAMFIN", "CHOLAFIN", "MUTHOOTFIN", "JIOFIN", "SBICARD", "LICHSGFIN"),
    "Finance · Insurance": _B("SBILIFE", "HDFCLIFE", "ICICIPRULI", "LICI", "ICICIGI", "STARHEALTH", "NIACL", "GICRE"),
    "Finance · Exchanges & AMCs": _B("BSE", "MCX", "CDSL", "CAMS", "ANGELONE", "HDFCAMC", "NAM-INDIA", "KFINTECH"),
    # Technology
    "IT · Large caps": _B("TCS", "INFY", "HCLTECH", "WIPRO", "TECHM", "LTM"),
    "IT · Mid caps": _B("PERSISTENT", "COFORGE", "MPHASIS", "KPITTECH", "OFSS", "TATAELXSI", "LTTS", "HEXT"),
    "IT · Small caps": _B("CYIENT", "SONATSOFTW", "BSOFT", "ZENSARTECH", "MASTEK", "INTELLECT", "HAPPSTMNDS", "NEWGEN"),
    "Internet & new-age": _B("ETERNAL", "SWIGGY", "NYKAA", "PAYTM", "POLICYBZR", "NAUKRI"),
    "Telecom": _B("BHARTIARTL", "IDEA", "INDUSTOWER", "TATACOMM", "HFCL", "TEJASNET"),
    # Consumer
    "FMCG · Large caps": _B("HINDUNILVR", "ITC", "NESTLEIND", "BRITANNIA", "TATACONSUM", "GODREJCP", "DABUR", "VBL"),
    "FMCG · Mid caps": _B("MARICO", "COLPAL", "EMAMILTD", "PATANJALI", "RADICO", "UBL", "JYOTHYLAB", "BIKAJI"),
    "Consumer durables": _B("HAVELLS", "VOLTAS", "DIXON", "CROMPTON", "BLUESTARCO", "WHIRLPOOL", "POLYCAB"),
    "Retail & lifestyle": _B("TRENT", "DMART", "TITAN", "KALYANKJIL", "PAGEIND", "BATAINDIA", "METROBRAND", "VMART"),
    # Healthcare
    "Pharma · Large caps": _B("SUNPHARMA", "CIPLA", "DRREDDY", "DIVISLAB", "TORNTPHARM", "ZYDUSLIFE", "LUPIN", "MANKIND"),
    "Pharma · Mid caps": _B("AUROPHARMA", "ALKEM", "GLENMARK", "BIOCON", "IPCALAB", "LAURUSLABS", "AJANTPHARM", "GRANULES"),
    "Hospitals & diagnostics": _B("APOLLOHOSP", "MAXHEALTH", "FORTIS", "NH", "MEDANTA", "KIMS", "RAINBOW", "METROPOLIS"),
    # Industry
    "Auto · Vehicle makers": _B("MARUTI", "M&M", "TMPV", "TMCV", "BAJAJ-AUTO", "EICHERMOT", "HEROMOTOCO", "TVSMOTOR"),
    "Auto · Components": _B("BOSCHLTD", "MOTHERSON", "BHARATFORG", "UNOMINDA", "SONACOMS", "EXIDEIND", "MRF", "APOLLOTYRE"),
    "Capital goods & defence": _B("LT", "BEL", "HAL", "SIEMENS", "ABB", "BHEL", "CGPOWER", "MAZDOCK"),
    "Real estate · Large caps": _B("DLF", "LODHA", "GODREJPROP", "OBEROIRLTY", "PRESTIGE", "PHOENIXLTD"),
    "Real estate · Mid & small caps": _B("BRIGADE", "SOBHA", "SUNTECK", "MAHLIFE", "ANANTRAJ", "KOLTEPATIL"),
    "Cement": _B("ULTRACEMCO", "SHREECEM", "AMBUJACEM", "ACC", "DALBHARAT", "JKCEMENT", "RAMCOCEM", "GRASIM"),
    "Metals & mining": _B("TATASTEEL", "JSWSTEEL", "HINDALCO", "VEDL", "JINDALSTEL", "SAIL", "NMDC", "HINDZINC"),
    "Chemicals": _B("PIDILITIND", "SRF", "DEEPAKNTR", "AARTIIND", "NAVINFLUOR", "TATACHEM", "PIIND", "UPL"),
    # Energy
    "Oil & gas": _B("RELIANCE", "ONGC", "IOC", "BPCL", "HINDPETRO", "GAIL", "OIL", "PETRONET"),
    "Power & utilities": _B("NTPC", "POWERGRID", "TATAPOWER", "ADANIPOWER", "ADANIGREEN", "JSWENERGY", "NHPC", "TORNTPOWER"),
    # Market
    "Nifty heavyweights": _B("RELIANCE", "HDFCBANK", "TCS", "INFY", "ICICIBANK", "BHARTIARTL", "ITC", "LT"),
}
assert all(len(v) <= MAX_STOCKS for v in PRESETS.values()), "A basket has more stocks than MAX_STOCKS"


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
