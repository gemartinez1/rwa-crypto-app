import re
from dataclasses import dataclass


RULES: list[tuple[str, str, str, int]] = [
    # (regex_pattern, field, asset_type, confidence_score)
    # Real estate signals
    (r"REAL.?ESTATE|PROPERTY|REIT|REALTY|HOUSING|LAND", "name",   "real_estate", 80),
    (r"REAL|ESTATE|PROPERTY|REIT",                        "symbol", "real_estate", 60),
    (r"realt|property|estate|reit",                       "domain", "real_estate", 50),
    # Treasury / bond signals
    (r"TREASURY|T.?BILL|TBILL|GOVT|GOV.?BOND|BOND",      "name",   "treasury",    80),
    (r"TBILL|TREAS|GOVB|BOND",                            "symbol", "treasury",    60),
    (r"treasury|bonds|govbond",                           "domain", "treasury",    50),
    # Fund signals
    (r"FUND|ETF|INDEX.?FUND|MUTUAL",                      "name",   "fund",        70),
    (r"FUND|ETF",                                          "symbol", "fund",        55),
    # Commodity signals
    (r"GOLD|SILVER|OIL|GAS|PLATINUM|COPPER|COMMODITY",   "name",   "commodity",   75),
    (r"GOLD|SLVR|PLAT|COPPER",                            "symbol", "commodity",   60),
    # Stablecoin signals
    (r"STABLE.?COIN|STABLECOIN|PEGGED",                   "name",   "stablecoin",  75),
    (r"USD[CT]?|USDC|USDT|EUR[S]?|GBP[S]?|STBL|DAI",     "symbol", "stablecoin",  80),
]


@dataclass
class ClassificationResult:
    asset_type: str
    score: int  # 0–100 confidence


def classify_asset(asset: dict) -> ClassificationResult:
    """
    Apply rule-based classification to determine asset type.
    Returns the best match or ('other', 0) if nothing matches.
    """
    scores: dict[str, int] = {}

    name = (asset.get("asset_name") or asset.get("symbol") or "").upper()
    symbol = (asset.get("symbol") or "").upper()
    domain = (asset.get("metadata", {}) or {}).get("domain", "") or ""
    domain = domain.lower()

    field_values = {"name": name, "symbol": symbol, "domain": domain}

    for pattern, field, asset_type, weight in RULES:
        value = field_values.get(field, "")
        if value and re.search(pattern, value):
            scores[asset_type] = max(scores.get(asset_type, 0), weight)

    if not scores:
        return ClassificationResult(asset_type="other", score=0)

    best_type = max(scores, key=lambda k: scores[k])
    return ClassificationResult(asset_type=best_type, score=scores[best_type])
