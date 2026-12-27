"""Hunch assistant: a free, rule-based helper (no AI service, no API key).

It reads a short message in English, Hindi or Kannada and either answers it (glossary terms, how-to
questions, a stock's latest price) or acts on the app: opens a page, adds / removes / compares stocks,
loads a sector basket, or sets up the Portfolio Builder. respond() is pure logic; modules/chat.py
draws the chat window and applies the actions.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from utils.config import MAX_STOCKS, PRESETS, STOCK_UNIVERSE
from utils.glossary import GLOSSARY
from utils.i18n import t, tf


@dataclass
class Reply:
    text: str
    goto: str | None = None                       # page url_path to open
    stocks: list | None = None                    # new watchlist
    state: dict = field(default_factory=dict)     # extra session_state values (e.g. pf_sel, goto_company)
    chips: list = field(default_factory=list)     # suggested follow-ups (English commands; shown translated)
    price_of: str | None = None                   # ticker whose price the UI should look up
    calc: dict | None = None                      # numbers the UI should work out from prices (see parse_calc)


# ----------------------------------------------------------------------------
# Vocabulary (lower case; Hindi and Kannada words included)
# ----------------------------------------------------------------------------
PAGES = {   # url_path: (English title, words that point to it)
    "home": ("Home", ["home", "home page", "main page", "होम", "मुख्य पेज", "ಮುಖಪುಟ", "ಹೋಮ್"]),
    "company": ("Company Profile", ["company profile", "profile", "company page", "कंपनी प्रोफाइल", "ಕಂಪನಿ ಪ್ರೊಫೈಲ್"]),
    "indices": ("Market Indices", ["market indices", "indices", "index page", "nifty 50 page", "market today", "nifty", "nifty 50",
                                   "bank nifty", "nifty bank", "index", "निफ्टी", "ನಿಫ್ಟಿ",
                                   "सूचकांक", "ಸೂಚ್ಯಂಕ", "ಮಾರುಕಟ್ಟೆ ಸೂಚ್ಯಂಕ"]),
    "what-if": ("What If I Had Invested", ["what if", "invested", "sip calculator", "calculator", "lump sum",
                                           "अगर मैंने", "निवेश किया होता", "ಹೂಡಿಕೆ ಮಾಡಿದ್ದರೆ", "ಕ್ಯಾಲ್ಕುಲೇಟರ್"]),
    "compare": ("Compare Two Stocks", ["compare two stocks", "compare page", "head to head", "two stocks",
                                       "दो शेयरों की तुलना", "ಎರಡು ಷೇರುಗಳ ಹೋಲಿಕೆ"]),
    "risk": ("Risk & Returns", ["risk and returns", "risk & returns", "risk page", "returns page", "जोखिम और रिटर्न",
                                "ಅಪಾಯ ಮತ್ತು ಆದಾಯ"]),
    "portfolio": ("Portfolio Builder", ["portfolio builder", "portfolio", "पोर्टफोलियो", "ಪೋರ್ಟ್‌ಫೋಲಿಯೊ", "ಪೋರ್ಟ್ಫೋಲಿಯೋ"]),
    "forecasts": ("Forecasts", ["forecast", "forecasts", "future price", "price prediction", "पूर्वानुमान",
                                "ಮುನ್ಸೂಚನೆ"]),
    "macro": ("Macro Impact", ["macro", "macro impact", "interest rate", "crude oil", "inflation", "मैक्रो",
                               "ಸ್ಥೂಲ"]),
    "sectors": ("Sector View", ["sector view", "sector page", "sectors", "सेक्टर", "ವಲಯ ನೋಟ"]),
    "signals": ("Signal Lab", ["signal lab", "trading signals", "signals", "signal", "buy sell signal", "सिग्नल",
                                    "ಟ್ರೇಡಿಂಗ್ ಸಂಕೇತ", "ಸಂಕೇತ"]),
    "backtest": ("Rule Backtester", ["backtester", "backtest", "my own rule", "test a rule", "test my rule",
                                     "बैकटेस्ट", "ಬ್ಯಾಕ್‌ಟೆಸ್ಟ್"]),
    "ml": ("ML Experiment", ["ml experiment", "experiment", "ml predictor", "machine learning", "ml", "ai prediction", "predictor",
                            "मशीन लर्निंग", "ಯಂತ್ರ ಕಲಿಕೆ"]),
    "advice": ("Learning Insights", ["learning insights", "insights", "investor advice", "advice", "should i buy", "recommendation", "सलाह",
                                   "ಸಲಹೆ"]),
    "about": ("About Us", ["about us", "team", "who built", "who made", "टीम", "हमारे बारे में", "ನಮ್ಮ ಬಗ್ಗೆ", "ತಂಡ"]),
}

OPEN = ["open", "go to", "goto", "show me the", "take me", "navigate", "visit", "switch to", "page",
        "खोलो", "खोलें", "दिखाओ", "ले चलो", "ತೆರೆ", "ತೋರಿಸು", "ಹೋಗು"]
ADD = ["add", "include", "put", "जोड़ो", "जोड़ें", "जोड़", "शामिल", "ಸೇರಿಸು", "ಸೇರಿಸಿ"]
REMOVE = ["remove", "delete", "drop", "take out", "हटाओ", "हटाएं", "हटा", "निकालो", "ತೆಗೆ", "ತೆಗೆದುಹಾಕು"]
COMPARE = ["compare", " vs ", "versus", "तुलना", "ಹೋಲಿಸು", "ಹೋಲಿಕೆ"]
BUILD = ["build", "make", "create", "suggest", "design", "construct", "बनाओ", "बनाएं", "बना", "ಮಾಡು", "ರಚಿಸು",
         "ಮಾಡಿ"]
PORTFOLIO = ["portfolio", "पोर्टफोलियो", "ಪೋರ್ಟ್‌ಫೋಲಿಯೊ", "ಪೋರ್ಟ್ಫೋಲಿಯೋ", "mix of", "allocation"]
DEFINE = ["what is", "what's", "whats", "what are", "meaning", "define", "explain", "means", "क्या है",
          "क्या होता", "मतलब", "अर्थ", "ಏನು", "ಅರ್ಥ"]
PICK = ["help me pick", "help me choose", "which stocks", "which stock", "suggest stocks", "suggest some",
        "recommend stocks", "good stocks", "best stocks", "pick stocks", "choose stocks", "select stocks",
        "कौन से शेयर", "कौनसे शेयर", "शेयर चुन", "ಯಾವ ಷೇರು", "ಷೇರು ಆಯ್ಕೆ"]
PRICE = ["price of", "price", "share price", "how is", "how's", "doing", "trading at", "भाव", "कीमत", "दाम",
         "ಬೆಲೆ"]
ABOUT_CO = ["tell me about", "about", "details", "profile of", "info on", "information", "के बारे में",
            "ಬಗ್ಗೆ ಹೇಳು", "ಬಗ್ಗೆ"]
GREET = ["hi", "hello", "hey", "namaste", "नमस्ते", "ನಮಸ್ಕಾರ", "good morning", "good evening", "hii"]
THANKS = ["thanks", "thank you", "thx", "धन्यवाद", "शुक्रिया", "ಧನ್ಯವಾದ"]
LOW_RISK = ["low risk", "low-risk", "safe", "safest", "conservative", "minimum risk", "stable", "कम जोखिम",
            "सुरक्षित", "ಕಡಿಮೆ ಅಪಾಯ", "ಸುರಕ್ಷಿತ"]
BALANCED = ["balanced", "best", "sharpe", "risk-reward", "risk reward", "optimal", "संतुलित", "ಸಮತೋಲಿತ"]
EQUAL = ["equal", "equally", "same amount", "बराबर", "ಸಮಾನ"]
DIVERSIFY = ["diversified", "diversify", "spread", "विविध", "ವೈವಿಧ್ಯ"]

# Sector words -> basket in PRESETS
SECTORS = [
    (["psu bank", "public sector bank", "government bank", "sarkari bank", "सरकारी बैंक", "ಸರ್ಕಾರಿ ಬ್ಯಾಂಕ್"], "Banks · Public sector"),
    (["small finance bank"], "Banks · Small finance"),
    (["mid size bank", "midsize bank", "mid-size bank"], "Banks · Mid-size private"),
    (["bank", "banks", "banking", "बैंक", "ಬ್ಯಾಂಕ್"], "Banks · Large private"),
    (["nbfc", "nbfcs", "lending", "finance company", "finance companies"], "Finance · NBFCs"),
    (["insurance", "insurer", "बीमा", "ವಿಮೆ"], "Finance · Insurance"),
    (["exchange", "amc", "broker"], "Finance · Exchanges & AMCs"),
    (["mid cap it", "midcap it", "it mid"], "IT · Mid caps"),
    (["it stock", "it stocks", "it sector", "it company", "it companies", "it shares", "tech", "tech stocks", "software", "आईटी", "ಐಟಿ", "ತಂತ್ರಜ್ಞಾನ"], "IT · Large caps"),
    (["internet", "new age", "new-age", "startup"], "Internet & new-age"),
    (["telecom", "टेलीकॉम", "ಟೆಲಿಕಾಂ"], "Telecom"),
    (["fmcg", "consumer goods", "daily use", "एफएमसीजी", "ಎಫ್‌ಎಂಸಿಜಿ"], "FMCG · Large caps"),
    (["durable", "electronics", "appliance"], "Consumer durables"),
    (["retail", "lifestyle", "fashion"], "Retail & lifestyle"),
    (["pharma", "medicine", "drug", "फार्मा", "दवा", "ಫಾರ್ಮಾ", "ಔಷಧ"], "Pharma · Large caps"),
    (["hospital", "healthcare", "diagnostic", "अस्पताल", "ಆಸ್ಪತ್ರೆ"], "Hospitals & diagnostics"),
    (["auto component", "auto parts", "tyre"], "Auto · Components"),
    (["auto", "car", "vehicle", "ऑटो", "गाड़ी", "ಆಟೋ", "ವಾಹನ"], "Auto · Vehicle makers"),
    (["defence", "defense", "capital goods", "engineering", "रक्षा", "ರಕ್ಷಣಾ"], "Capital goods & defence"),
    (["real estate", "realty", "property", "housing", "रियल एस्टेट", "ರಿಯಲ್ ಎಸ್ಟೇಟ್"], "Real estate · Large caps"),
    (["cement", "सीमेंट", "ಸಿಮೆಂಟ್"], "Cement"),
    (["metal", "steel", "mining", "धातु", "स्टील", "ಲೋಹ", "ಉಕ್ಕು"], "Metals & mining"),
    (["chemical", "केमिकल", "ರಾಸಾಯನಿಕ"], "Chemicals"),
    (["oil", "gas", "energy", "petrol", "तेल", "ತೈಲ"], "Oil & gas"),
    (["power", "electricity", "utilities", "बिजली", "ವಿದ್ಯುತ್"], "Power & utilities"),
]

# Example mixes for "help me pick" (for exploring, not advice)
EXAMPLES = {
    "Nifty heavyweights": ["RELIANCE.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS", "TCS.NS", "BHARTIARTL.NS",
                           "ITC.NS", "LT.NS"],
    "Steady large caps": ["HINDUNILVR.NS", "ITC.NS", "NESTLEIND.NS", "TCS.NS", "HDFCBANK.NS", "SUNPHARMA.NS"],
    "One from each sector": ["HDFCBANK.NS", "TCS.NS", "HINDUNILVR.NS", "SUNPHARMA.NS", "MARUTI.NS", "RELIANCE.NS",
                             "BHARTIARTL.NS", "LT.NS"],
}

# Short names people type -> ticker (where the company name alone is ambiguous or different)
ALIASES = {
    "hdfc": "HDFCBANK.NS", "hdfc bank": "HDFCBANK.NS", "icici": "ICICIBANK.NS", "sbi": "SBIN.NS",
    "state bank": "SBIN.NS", "kotak": "KOTAKBANK.NS", "axis": "AXISBANK.NS", "indusind": "INDUSINDBK.NS",
    "infosys": "INFY.NS", "infy": "INFY.NS", "tcs": "TCS.NS", "wipro": "WIPRO.NS", "hcl": "HCLTECH.NS",
    "tech mahindra": "TECHM.NS", "ltimindtree": "LTM.NS", "l&t": "LT.NS", "larsen": "LT.NS",
    "reliance": "RELIANCE.NS", "ril": "RELIANCE.NS", "airtel": "BHARTIARTL.NS", "bharti airtel": "BHARTIARTL.NS",
    "zomato": "ETERNAL.NS", "eternal": "ETERNAL.NS", "swiggy": "SWIGGY.NS", "paytm": "PAYTM.NS",
    "nykaa": "NYKAA.NS", "maruti": "MARUTI.NS", "mahindra": "M&M.NS", "m&m": "M&M.NS",
    "tata motors": "TMPV.NS", "tata steel": "TATASTEEL.NS", "tata power": "TATAPOWER.NS",
    "tata consumer": "TATACONSUM.NS", "titan": "TITAN.NS", "hul": "HINDUNILVR.NS",
    "hindustan unilever": "HINDUNILVR.NS", "itc": "ITC.NS", "nestle": "NESTLEIND.NS", "asian paints": "ASIANPAINT.NS",
    "bajaj finance": "BAJFINANCE.NS", "bajaj finserv": "BAJAJFINSV.NS", "bajaj auto": "BAJAJ-AUTO.NS",
    "sun pharma": "SUNPHARMA.NS", "cipla": "CIPLA.NS", "dr reddy": "DRREDDY.NS", "adani green": "ADANIGREEN.NS",
    "adani power": "ADANIPOWER.NS", "ongc": "ONGC.NS", "ntpc": "NTPC.NS", "dmart": "DMART.NS", "trent": "TRENT.NS",
    "hal": "HAL.NS", "bel": "BEL.NS", "irctc": "IRCTC.NS", "lic": "LICI.NS", "dlf": "DLF.NS",
    "एचडीएफसी": "HDFCBANK.NS", "आईसीआईसीआई": "ICICIBANK.NS", "इन्फोसिस": "INFY.NS", "रिलायंस": "RELIANCE.NS",
    "टीसीएस": "TCS.NS", "ಇನ್ಫೋಸಿಸ್": "INFY.NS", "ರಿಲಯನ್ಸ್": "RELIANCE.NS", "ಟಿಸಿಎಸ್": "TCS.NS",
    # spellings speech recognition tends to produce
    "इंफोसिस": "INFY.NS", "विप्रो": "WIPRO.NS", "एसबीआई": "SBIN.NS", "स्टेट बैंक": "SBIN.NS", "कोटक": "KOTAKBANK.NS",
    "एक्सिस बैंक": "AXISBANK.NS", "आईसीआईसीआई बैंक": "ICICIBANK.NS", "एचसीएल": "HCLTECH.NS", "टेक महिंद्रा": "TECHM.NS",
    "एयरटेल": "BHARTIARTL.NS", "आईटीसी": "ITC.NS", "मारुति": "MARUTI.NS", "टाटा मोटर्स": "TATAMOTORS.NS",
    "ವಿಪ್ರೋ": "WIPRO.NS", "ವಿಪ್ರೊ": "WIPRO.NS", "ಎಸ್‌ಬಿಐ": "SBIN.NS", "ಎಸ್ಬಿಐ": "SBIN.NS", "ಕೋಟಕ್": "KOTAKBANK.NS",
    "ಆಕ್ಸಿಸ್ ಬ್ಯಾಂಕ್": "AXISBANK.NS", "ಎಚ್‌ಡಿಎಫ್‌ಸಿ": "HDFCBANK.NS", "ಎಚ್ಡಿಎಫ್ಸಿ": "HDFCBANK.NS", "ಐಸಿಐಸಿಐ": "ICICIBANK.NS",
    "ಎಚ್‌ಸಿಎಲ್": "HCLTECH.NS", "ಏರ್‌ಟೆಲ್": "BHARTIARTL.NS", "ಐಟಿಸಿ": "ITC.NS", "ಮಾರುತಿ": "MARUTI.NS",
}
# Symbols that are also everyday words: only matched when typed in capitals
_WORDY = {"OIL", "IDEA", "NH", "LT", "BEL", "ACC", "UBL", "CUB", "SAIL", "HAL", "BSE", "MCX", "GAIL", "UPL", "VBL",
          "SRF", "MRF", "ABB", "IOC", "PNB", "KIMS", "TITAN", "TRENT", "LUPIN", "CIPLA", "DABUR", "SOBHA"}

GLOSS_ALIASES = {
    "sharpe": "Sharpe ratio", "sortino": "Sortino ratio", "drawdown": "Max drawdown", "var": "VaR (Value at Risk)",
    "value at risk": "VaR (Value at Risk)", "beta": "Beta", "correlation": "Correlation", "risk free": "Risk-free rate",
    "risk-free": "Risk-free rate", "frontier": "Efficient frontier", "diversification": "Diversification",
    "diversify": "Diversification", "moving average": "Moving average (SMA)", "sma": "Moving average (SMA)",
    "rsi": "RSI", "macd": "MACD", "backtest": "Backtest", "brokerage": "Transaction cost",
    "transaction cost": "Transaction cost", "buy and hold": "Buy & hold", "buy & hold": "Buy & hold", "sip": "SIP",
    "xirr": "XIRR", "p/e": "P/E ratio", "pe ratio": "P/E ratio", "price to earnings": "P/E ratio",
    "p/b": "P/B ratio", "pb ratio": "P/B ratio", "price to book": "P/B ratio", "roe": "ROE",
    "return on equity": "ROE", "dividend": "Dividend yield", "market cap": "Market cap", "split": "Stock split",
    "arima": "ARIMA", "garch": "GARCH", "ardl": "ARDL", "granger": "Granger causality",
    "logistic": "Logistic regression", "random forest": "Random forest", "accuracy": "Accuracy",
    "sector index": "Sector index", "volatility": "Volatility", "annualised return": "Annualised return",
    "annualized return": "Annualised return", "return": "Return", "returns": "Return",
    "शार्प": "Sharpe ratio", "अस्थिरता": "Volatility", "बीटा": "Beta", "लाभांश": "Dividend yield",
    "एसआईपी": "SIP", "ಎಸ್‌ಐಪಿ": "SIP", "ಲಾಭಾಂಶ": "Dividend yield", "ಏರಿಳಿತ": "Volatility",
}

FAQ = [   # (trigger words, English answer)
    (["how many stock", "maximum stock", "max stock", "limit", "कितने शेयर", "ಎಷ್ಟು ಷೇರು"],
     "You can compare 2 to 8 stocks at a time. Pick them in the Watchlist card in the sidebar, or ask me, e.g. *add TCS*."),
    (["how do i add", "how to add", "add a stock", "search stock", "शेयर कैसे जोड़", "ಷೇರು ಹೇಗೆ ಸೇರಿಸ"],
     "Type a company in the Watchlist card (sidebar), pick a ready-made basket, or use **Add any NSE stock** for "
     "anything else. Or just tell me: *add Infosys and Wipro*."),
    (["offline", "no internet", "saved data", "ऑफलाइन", "ಆಫ್‌ಲೈನ್"],
     "**Offline mode** (Settings, bottom of the sidebar) uses the saved price snapshot instead of downloading live "
     "prices. The snapshot is refreshed automatically every weekday evening."),
    (["data source", "where does the data", "where is the data", "source of data", "yahoo",
      "डेटा कहाँ", "ಡೇಟಾ ಎಲ್ಲಿಂದ"],
     "Prices, company details, financial statements and news all come from Yahoo Finance."),
    (["is this advice", "investment advice", "can i trust", "guarantee", "should i invest", "निवेश सलाह",
      "ಹೂಡಿಕೆ ಸಲಹೆ"],
     "Hunch is an educational project. Its numbers describe the past and models can be wrong, so treat them as "
     "a starting point for your own research, not as advice."),
    (["download", "pdf", "report", "csv", "excel", "डाउनलोड", "ಡೌನ್‌ಲೋಡ್"],
     "Use **Download PDF report** on Home (your watchlist) or Company Profile (one company). Tables have a "
     "**Download as CSV** button too."),
    (["share", "send link", "whatsapp", "शेयर करें", "लिंक", "ಹಂಚಿ"],
     "Open **Share** in the sidebar: it gives a link that reopens this page with the same stocks, plus WhatsApp, "
     "LinkedIn, X and email buttons."),
    (["theme", "dark mode", "colour", "color", "थीम", "ಥೀಮ್"],
     "Change the colour theme in **Settings** (bottom of the sidebar). Dark mode follows your device, or switch it "
     "from the ⋮ menu (top right) → Settings."),
    (["language", "hindi", "kannada", "english", "भाषा", "ಭಾಷೆ"],
     "Switch between English, हिन्दी and ಕನ್ನಡ with the buttons at the top of the sidebar."),
    (["explain chart", "how to read", "understand chart", "चार्ट कैसे", "ಚಾರ್ಟ್ ಹೇಗೆ"],
     "Turn on **Explain charts** in Settings: a short note appears under every chart saying what it shows and how "
     "to read it. Each page also has a **Key terms** button."),
    (["refresh", "update the data", "updated", "how often", "अपडेट", "ಅಪ್‌ಡೇಟ್"],
     "While the market is open, prices refresh every 15 minutes. Use **Refresh market data** in Settings to "
     "fetch them right now."),
]


# ----------------------------------------------------------------------------
# Matching helpers
# ----------------------------------------------------------------------------
def _norm(s: str) -> str:
    s = s.lower().replace("’", "'")
    s = re.sub(r"[?!,.;:()\"]", " ", s)
    return " " + re.sub(r"\s+", " ", s).strip() + " "


def _has(text: str, words) -> bool:
    for w in words:
        w = w.lower()
        if re.fullmatch(r"[a-z0-9 &'/-]+", w):        # latin: match whole words
            if re.search(r"(?<![a-z0-9])" + re.escape(w.strip()) + r"(?![a-z0-9])", text):
                return True
        elif w in text:                               # Hindi / Kannada: plain substring
            return True
    return False


def _alias_index() -> list:
    """(alias, ticker) pairs, longest first, built from the stock list + ALIASES."""
    pairs = dict(ALIASES)
    first = {}
    for tk, nm in STOCK_UNIVERSE.items():
        for part in re.split(r"[()]", nm):
            part = part.strip().lower()
            if len(part) >= 3:
                pairs.setdefault(part, tk)
            w = part.split(" ")[0] if part else ""
            if len(w) >= 4:
                first.setdefault(w, set()).add(tk)
        sym = tk.replace(".NS", "")
        if sym not in _WORDY and len(sym) >= 3:
            pairs.setdefault(sym.lower(), tk)
    for w, tks in first.items():          # a first word that names exactly one company ("kotak", "dixon")
        if len(tks) == 1 and w not in {"bank", "india", "indian", "state", "national", "united", "global"}:
            pairs.setdefault(w, next(iter(tks)))
    return sorted(((a, tk) for a, tk in pairs.items() if tk in STOCK_UNIVERSE), key=lambda kv: -len(kv[0]))


_ALIASES = None


def find_stocks(raw: str) -> list:
    """Tickers mentioned in a message, in the order they appear."""
    global _ALIASES
    if _ALIASES is None:
        _ALIASES = _alias_index()
    text = _norm(raw)
    found = []
    taken = [False] * len(text)
    for alias, tk in _ALIASES:
        if re.fullmatch(r"[a-z0-9 &'.-]+", alias):
            pat = r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])"
        else:
            pat = re.escape(alias)
        for m in re.finditer(pat, text):
            if not any(taken[m.start():m.end()]):
                found.append((m.start(), tk))
                for i in range(m.start(), m.end()):
                    taken[i] = True
    for sym in _WORDY:                    # capitalised symbols such as "LT" or "HAL"
        for m in re.finditer(r"(?<![A-Za-z])" + sym + r"(?![A-Za-z])", raw):
            tk = f"{sym}.NS"
            if tk in STOCK_UNIVERSE:
                found.append((10_000 + m.start(), tk))
    out = []
    for _, tk in sorted(found):
        if tk not in out:
            out.append(tk)
    return out


def find_sector(text: str) -> str | None:
    for words, basket in SECTORS:
        if _has(text, words):
            if " mid" in text and basket.endswith("Large caps"):
                mid = basket.replace("Large caps", "Mid caps")
                if mid in PRESETS:
                    return mid
            return basket if basket in PRESETS else None
    return None


def find_term(text: str) -> str | None:
    from utils.i18n import table
    names = {k.lower(): k for k in GLOSSARY}
    for code in ("hi", "kn"):                       # translated term names
        for k in GLOSSARY:
            tr = table()[code].get(k)
            if tr:
                names.setdefault(tr.lower(), k)
    names.update({a: k for a, k in GLOSS_ALIASES.items() if k in GLOSSARY})
    for alias in sorted(names, key=len, reverse=True):
        if _has(text, [alias]):
            return names[alias]
    return None


def find_page(text: str) -> str | None:
    best, best_len = None, 0
    for path, (_, words) in PAGES.items():
        for w in words:
            if _has(text, [w]) and len(w) > best_len:
                best, best_len = path, len(w)
    return best


def _names(tickers) -> str:
    return ", ".join(STOCK_UNIVERSE.get(tk, tk.replace(".NS", "")) for tk in tickers)


DEFAULT_CHIPS = ["Help me pick stocks", "Build a low-risk portfolio", "Average return of my stocks", "Show IT stocks",
                 "What is Sharpe ratio?"]


# ----------------------------------------------------------------------------
# The assistant
# ----------------------------------------------------------------------------
def welcome() -> Reply:
    return Reply(t("Hi! I'm the Hunch assistant. I can open pages, pick stocks, build a portfolio and explain "
                   "terms. Try one of these, or type your own question."), chips=DEFAULT_CHIPS)


# ----------------------------------------------------------------------------
# Calculations ("average return of my stocks over 6 months", "volatility of TCS")
# ----------------------------------------------------------------------------
METRIC_WORDS = {
    "avgprice": ["average price", "average prices", "avg price", "avg prices", "mean price", "mean prices",
                 "average share price", "average share prices", "average stock price", "average stock prices",
                 "average closing price", "average closing prices", "average cost", "औसत भाव", "औसत कीमत",
                 "औसत दाम", "ಸರಾಸರಿ ಬೆಲೆ"],
    "sharpe": ["sharpe", "शार्प", "ಶಾರ್ಪ್"],
    "beta": ["beta", "बीटा", "ಬೀಟಾ"],
    "drawdown": ["drawdown", "draw down", "worst fall", "biggest fall", "biggest drop", "max fall", "गिरावट",
                 "ಕುಸಿತ"],
    "volatility": ["volatility", "volatile", "risky", "riskiest", "how risky", "risk", "अस्थिरता", "जोखिम",
                   "ಏರಿಳಿತ", "ಅಪಾಯ"],
    "return": ["return", "returns", "gain", "gains", "growth", "grown", "grew", "performance", "performed", "perform",
               "earned", "profit", "रिटर्न", "मुनाफ़ा", "मुनाफा", "लाभ", "कमाई", "बढ़त", "ಆದಾಯ", "ರಿಟರ್ನ್", "ಲಾಭ",
               "ಗಳಿಕೆ"],
}
DAILY = ["daily", "per day", "a day", "each day", "रोज़", "रोज", "दैनिक", "ದೈನಂದಿನ", "ಪ್ರತಿದಿನ"]
CALC_CUES = ["average", "avg", "mean", "calculate", "compute", "how much", "what was", "what's the", "what is the",
             "tell me the", "show me the", "give me the", "my", "watchlist", "these", "each", "all", "best", "worst",
             "highest", "lowest", "top", "most", "least", "over", "last", "past", "this year", "since", "ytd",
             "which", "औसत", "कितना", "कितनी", "कितने", "मेरे", "मेरी", "सबसे", "पिछले", "इस साल", "ಸರಾಸರಿ", "ಎಷ್ಟು",
             "ನನ್ನ", "ಅತ್ಯುತ್ತಮ", "ಕಳೆದ", "ಯಾವ"]
_NUM = {"one": 1, "a": 1, "an": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "ten": 10,
        "एक": 1, "दो": 2, "तीन": 3, "पाँच": 5, "पांच": 5, "छह": 6, "ಒಂದು": 1, "ಎರಡು": 2, "ಮೂರು": 3, "ಐದು": 5,
        "ಆರು": 6}
_UNITS = [(r"days?|दिन|ದಿನ\S*", 1 / 365.25), (r"weeks?|हफ़्ते|हफ्ते|सप्ताह|ವಾರ\S*", 7 / 365.25),
          (r"months?|महीन\S*|ತಿಂಗಳ\S*", 1 / 12), (r"years?|yrs?|साल|वर्ष\S*|ವರ್ಷ\S*", 1.0)]


def parse_period(text: str):
    """(years, English label) from 'last 6 months', '5 years', 'this year'...; years None = whole history."""
    if _has(text, ["this year", "ytd", "year to date", "इस साल", "ಈ ವರ್ಷ"]):
        return "ytd", "This year so far", None
    if _has(text, ["all time", "full history", "whole history", "since 2021", "full sample", "पूरा", "ಪೂರ್ಣ"]):
        return None, "Full history (since Jan-2021)", None
    num = r"(\d+(?:\.\d+)?|" + "|".join(map(re.escape, _NUM)) + r")"
    for unit, scale in _UNITS:
        m = re.search(num + r"\s*(?:" + unit + r")(?![a-z])", text)
        if m:
            n = float(m.group(1)) if m.group(1)[0].isdigit() else _NUM[m.group(1)]
            word = {1 / 365.25: "day", 7 / 365.25: "week", 1 / 12: "month", 1.0: "year"}[scale]
            return n * scale, "Last {n} " + word + ("s" if n != 1 else ""), n
    if re.search(r"(?<![a-z])(year|yearly|annual)(?![a-z])|साल|ವರ್ಷ", text):
        return 1.0, "Last {n} year", 1
    if re.search(r"(?<![a-z])month(?![a-z])|महीने|ತಿಂಗಳ", text):
        return 1 / 12, "Last {n} month", 1
    return 1.0, "Last {n} year", 1


def parse_calc(text: str, stocks: list, sector: str | None, term: str | None):
    """Return a calc request, or None when the message isn't asking for numbers."""
    metric = next((m for m, words in METRIC_WORDS.items() if _has(text, words)), None)
    if metric == "avgprice" and _has(text, METRIC_WORDS["return"]):
        metric = "return"                       # "average price returns" asks about returns
    if metric is None:
        return None
    has_period = bool(re.search(r"\d", text)) or _has(text, ["this year", "ytd", "all time", "इस साल", "ಈ ವರ್ಷ"])
    cue = _has(text, CALC_CUES) or has_period or stocks or sector
    if not cue:
        return None
    # "what is volatility?" with nothing else is a definition, not a calculation
    if term and not (stocks or sector or has_period or _has(text, ["my", "average", "avg", "mean", "calculate",
                                                                    "watchlist", "मेरे", "औसत", "ನನ್ನ", "ಸರಾಸರಿ"])):
        return None
    years, label, n = parse_period(text)
    tickers = list(stocks) or (list(PRESETS[sector]) if sector else None)
    return {"metric": "daily" if metric == "return" and _has(text, DAILY) else metric,
            "tickers": tickers[:12] if tickers else None, "years": years, "period": label, "n": n,
            "sector": sector}


def respond(message: str, current: list) -> Reply:
    """Answer one message. `current` is the watchlist (list of tickers)."""
    raw = (message or "").strip()
    text = _norm(raw)
    if not raw:
        return welcome()

    stocks = find_stocks(raw)
    sector = find_sector(text)
    page = find_page(text)
    term = find_term(text)
    wants_open = _has(text, OPEN)

    # --- small talk ---
    if _has(text, THANKS) and len(text) < 30:
        return Reply(t("You're welcome! Anything else?"), chips=DEFAULT_CHIPS)
    if _has(text, GREET) and len(text) < 25 and not (stocks or sector or page):
        return welcome()
    if _has(text, ["what can you do", "help", "मदद", "ಸಹಾಯ"]) and not (stocks or sector or term or _has(text, PICK)) \
            and len(text) < 40:
        return Reply(t("Here is what I can do:\n\n- **Open a page**: *open Forecasts*\n- **Pick stocks**: *add Infosys*, "
                       "*remove Axis Bank*, *show pharma stocks*\n- **Compare**: *compare TCS vs Infosys*\n- **Build a "
                       "portfolio**: *build a low-risk portfolio with IT stocks*\n- **Explain**: *what is beta?*\n- "
                       "**Prices**: *price of Reliance*"), chips=DEFAULT_CHIPS)

    # --- build a portfolio ---
    if _has(text, PORTFOLIO) and (_has(text, BUILD) or stocks or sector or _has(text, LOW_RISK + BALANCED + EQUAL)) \
            and not (wants_open and not (stocks or sector or _has(text, BUILD))):
        if len(stocks) >= 2:
            chosen = stocks[:MAX_STOCKS]
        elif sector:
            chosen = list(PRESETS[sector])[:MAX_STOCKS]
        elif stocks:
            chosen = list(dict.fromkeys(current + stocks))[:MAX_STOCKS]
        else:
            chosen = list(current)
        if _has(text, LOW_RISK):
            sel, label = "Minimum Risk", "Safest mix"
        elif _has(text, EQUAL):
            sel, label = "Equal Weight", "Equal split"
        else:
            sel, label = "Maximum Sharpe", "Best risk-reward"
        state = {"pf_sel": sel}
        extra = ""
        if _has(text, DIVERSIFY):
            state["pf_maxw"] = 0.35
            extra = " " + t("No single stock gets more than 35% of the money.")
        return Reply(tf("Done. I built a portfolio from **{names}** and opened Portfolio Builder with the **{mix}** "
                        "selected.", names=_names(chosen), mix=t(label)) + extra + " "
                     + t("Scroll down to *Where does the risk come from?* to see how much goes into each stock."),
                     goto="portfolio", stocks=chosen if chosen != current else None, state=state,
                     chips=["Make it low risk", "Split equally", "Open Risk & Returns"])

    # --- follow-ups on the portfolio page ---
    if _has(text, ["make it low risk", "lower risk", "less risk", "कम जोखिम वाला", "ಅಪಾಯ ಕಡಿಮೆ"]):
        return Reply(t("Switched the Portfolio Builder to the **Safest mix**."), goto="portfolio",
                     state={"pf_sel": "Minimum Risk"})
    if _has(text, ["split equally", "equal weight", "बराबर बाँटो", "ಸಮಾನವಾಗಿ ಹಂಚು"]):
        return Reply(t("Switched the Portfolio Builder to the **Equal split**."), goto="portfolio",
                     state={"pf_sel": "Equal Weight"})

    # --- calculations from prices ---
    if not _has(text, ADD + REMOVE):
        calc = parse_calc(text, stocks, sector, term)
        if calc:
            return Reply("", calc=calc, chips=["Volatility of my stocks", "Average return over 5 years",
                                               "Open Risk & Returns"])

    # --- remove stocks ---
    if _has(text, REMOVE) and stocks:
        gone = [tk for tk in stocks if tk in current]
        if not gone:
            return Reply(tf("{names} is not in your watchlist.", names=_names(stocks)))
        left = [tk for tk in current if tk not in gone]
        if len(left) < 2:
            return Reply(t("You need at least 2 stocks. Add another one first, then remove this one."))
        return Reply(tf("Removed {names}. Your watchlist now has {n} stocks.", names=_names(gone), n=len(left)),
                     stocks=left)

    # --- compare stocks ---
    if _has(text, COMPARE) and len(stocks) == 2:       # exactly two: the head-to-head page
        merged = (stocks + [c for c in current if c not in stocks])[:MAX_STOCKS]
        return Reply(tf("Comparing **{a}** and **{b}** head to head.", a=_names(stocks[:1]), b=_names(stocks[1:])),
                     goto="compare", stocks=merged if merged != list(current) else None,
                     state={"cmp_a": stocks[0], "cmp_b": stocks[1]}, chips=["Open Risk & Returns"])
    if _has(text, COMPARE) and len(stocks) >= 2:
        chosen = stocks[:MAX_STOCKS]
        return Reply(tf("Comparing **{names}**. I opened Risk & Returns; Home and every other page now use these "
                        "stocks too.", names=_names(chosen)), goto="risk", stocks=chosen,
                     chips=["Build a portfolio with these", "Open Forecasts"])

    # --- add stocks ---
    if _has(text, ADD) and stocks:
        new = [tk for tk in stocks if tk not in current]
        if not new:
            return Reply(tf("{names} is already in your watchlist.", names=_names(stocks)))
        room = MAX_STOCKS - len(current)
        if room <= 0:
            return Reply(tf("Your watchlist is full ({n} stocks). Remove one first, e.g. *remove {name}*.",
                            n=MAX_STOCKS, name=_names(current[:1])))
        added = new[:room]
        msg = tf("Added {names}.", names=_names(added))
        if len(new) > room:
            msg += " " + tf("Only {n} more fit (the limit is {max}).", n=room, max=MAX_STOCKS)
        return Reply(msg, stocks=current + added, chips=["Build a portfolio with these", "Open Risk & Returns"])

    # --- help choosing ---
    if _has(text, PICK) or (_has(text, ["suggest", "recommend", "सुझाव", "ಸೂಚಿಸು"]) and not term):
        if sector:
            basket = list(PRESETS[sector])[:MAX_STOCKS]
            return Reply(tf("Here are **{basket}**: {names}. I've loaded them into your watchlist.",
                            basket=t(sector), names=_names(basket)) + " " + t(
                "Compare them on Risk & Returns, then build a portfolio."), stocks=basket,
                chips=["Open Risk & Returns", "Build a low-risk portfolio"])
        return Reply(t("Start with a sector you understand, or one of these example mixes. I'll load it into your "
                       "watchlist and you can compare risk and returns. (These are examples to explore, not advice.)"),
                     chips=["Show bank stocks", "Show IT stocks", "Show pharma stocks", "Show FMCG stocks",
                            "Load Nifty heavyweights", "Load steady large caps", "Load one from each sector"])
    for ex, tickers in EXAMPLES.items():
        if _has(text, [ex.lower()]):
            chosen = [tk for tk in tickers if tk in STOCK_UNIVERSE][:MAX_STOCKS]
            return Reply(tf("Loaded **{ex}**: {names}.", ex=t(ex), names=_names(chosen)) + " " + t(
                "These are examples to explore, not advice."), stocks=chosen,
                chips=["Build a low-risk portfolio", "Open Risk & Returns"])

    # --- explain a term ---
    if term and (_has(text, DEFINE) or not (stocks or sector or page)):
        return Reply(f"**{t(term)}** — {t(GLOSSARY[term])}", chips=["Open Risk & Returns", "What is volatility?"])

    # --- price of a stock ---
    if stocks and _has(text, PRICE):
        return Reply("", price_of=stocks[0])

    # --- sector basket ---
    if sector and not stocks and not (page and (wants_open or page == "indices")):
        basket = list(PRESETS[sector])[:MAX_STOCKS]
        return Reply(tf("Loaded **{basket}** into your watchlist: {names}.", basket=t(sector), names=_names(basket)),
                     stocks=basket, chips=["Build a portfolio with these", "Open Sector View", "Open Risk & Returns"])

    # --- a company: open its profile ---
    if len(stocks) == 1 and (_has(text, ABOUT_CO) or len(text.split()) <= 3) and not page:
        tk = stocks[0]
        return Reply(tf("Opening the company profile of **{name}**.", name=_names([tk])), goto="company",
                     state={"goto_company": tk}, chips=[f"Add {tk.replace('.NS', '')}", f"Price of {tk.replace('.NS', '')}"])

    # --- how-to questions (unless they asked to open a page) ---
    if not (page and wants_open):
        for words, answer in FAQ:
            if _has(text, words):
                return Reply(t(answer))

    # --- open a page ---
    if page:
        state = {}
        if page == "company" and stocks:
            state["goto_company"] = stocks[0]
        if page == "indices" and _has(text, ["bank nifty", "nifty bank", "बैंक निफ्टी", "ಬ್ಯಾಂಕ್ ನಿಫ್ಟಿ"]):
            state["goto_index"] = "^NSEBANK"
        if state.get("goto_company"):
            return Reply(tf("Opening the company profile of **{name}**.", name=_names([state["goto_company"]])),
                         goto=page, state=state)
        return Reply(tf("Opening **{page}**.", page=t(PAGES[page][0])), goto=page, state=state)

    # --- several stocks with no verb: offer to add them ---
    if stocks:
        return Reply(tf("Found {names}. What would you like to do?", names=_names(stocks)),
                     chips=[f"Add {' and '.join(tk.replace('.NS', '') for tk in stocks[:3])}",
                            f"Compare {' vs '.join(tk.replace('.NS', '') for tk in stocks[:3])}"])

    return Reply(t("Sorry, I didn't catch that. I can open pages, add or compare stocks, build a portfolio and "
                   "explain terms. Try one of these:"), chips=DEFAULT_CHIPS)
