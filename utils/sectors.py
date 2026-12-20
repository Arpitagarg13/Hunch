"""
Sector of each stock and the NSE sector index it is compared with (Sector View page).
Sector comes from, in order: the Nifty 50 / Nifty Bank lists, the sidebar baskets, Yahoo Finance.
"""
from utils.config import NIFTY50, NIFTY_BANK, PRESETS

# ============================================================
# ########## MAKE CHANGES HERE: SECTOR INDICES ##########
# ============================================================
# Sector name -> (Yahoo Finance ticker of the NSE sector index, display name)
SECTOR_INDEX = {
    "Banks": ("^NSEBANK", "Nifty Bank"),
    "Finance": ("NIFTY_FIN_SERVICE.NS", "Nifty Financial Services"),
    "Insurance": ("NIFTY_FIN_SERVICE.NS", "Nifty Financial Services"),
    "IT": ("^CNXIT", "Nifty IT"),
    "Internet": ("^CNXIT", "Nifty IT"),
    "FMCG": ("^CNXFMCG", "Nifty FMCG"),
    "Consumer": ("^CNXFMCG", "Nifty FMCG"),
    "Retail": ("^CNXFMCG", "Nifty FMCG"),
    "Pharma": ("^CNXPHARMA", "Nifty Pharma"),
    "Healthcare": ("^CNXPHARMA", "Nifty Pharma"),
    "Auto": ("^CNXAUTO", "Nifty Auto"),
    "Metals": ("^CNXMETAL", "Nifty Metal"),
    "Real estate": ("^CNXREALTY", "Nifty Realty"),
    "Energy": ("^CNXENERGY", "Nifty Energy"),
    "Power": ("^CNXENERGY", "Nifty Energy"),
    "Infrastructure": ("^CNXINFRA", "Nifty Infrastructure"),
    "Cement": ("^CNXINFRA", "Nifty Infrastructure"),
    "Capital goods": ("^CNXINFRA", "Nifty Infrastructure"),
    "Defence": ("^CNXINFRA", "Nifty Infrastructure"),
}
FALLBACK_INDEX = ("^NSEI", "Nifty 50")
# ============================================================
# ########## END CUSTOMIZATION ZONE ##########
# ============================================================

# Basket name (before " · ") -> sector name used above
_BASKET_SECTOR = {
    "Banks": "Banks", "Finance": "Finance", "IT": "IT", "Internet & new-age": "Internet", "Telecom": "Telecom",
    "FMCG": "FMCG", "Consumer durables": "Consumer", "Retail & lifestyle": "Retail", "Pharma": "Pharma",
    "Hospitals & diagnostics": "Healthcare", "Auto": "Auto", "Capital goods & defence": "Capital goods",
    "Real estate": "Real estate", "Cement": "Cement", "Metals & mining": "Metals", "Chemicals": "Chemicals",
    "Oil & gas": "Energy", "Power & utilities": "Power",
}
# Yahoo Finance sector -> sector name used above
_YAHOO_SECTOR = {
    "Financial Services": "Finance", "Technology": "IT", "Consumer Defensive": "FMCG", "Healthcare": "Healthcare",
    "Consumer Cyclical": "Consumer", "Basic Materials": "Metals", "Real Estate": "Real estate", "Energy": "Energy",
    "Utilities": "Power", "Industrials": "Capital goods", "Communication Services": "Telecom",
}


def sector_of(ticker: str, yahoo_sector: str | None = None) -> str:
    sym = ticker.replace(".NS", "").replace(".BO", "")
    if sym in NIFTY_BANK:
        return "Banks"
    if sym in NIFTY50:
        return NIFTY50[sym][1]
    for basket, members in PRESETS.items():
        if ticker in members and not basket.startswith("Nifty"):
            return _BASKET_SECTOR.get(basket.split(" · ")[0], basket.split(" · ")[0])
    if yahoo_sector:
        return _YAHOO_SECTOR.get(yahoo_sector, yahoo_sector)
    return "Other"


def index_for(sector: str) -> tuple[str, str]:
    return SECTOR_INDEX.get(sector, FALLBACK_INDEX)


def peers_of(ticker: str) -> list[str]:
    """Sector peers for the Company Profile comparison: the first sidebar basket that holds this stock."""
    for basket, members in PRESETS.items():
        if ticker in members and not basket.startswith("Nifty"):
            return list(members)
    sym = ticker.replace(".NS", "")
    if sym in NIFTY50:          # same sector within the Nifty 50
        sec = NIFTY50[sym][1]
        return [f"{s}.NS" for s, (_, sc) in NIFTY50.items() if sc == sec]
    return []
