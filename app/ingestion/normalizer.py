from app.ingestion.classifier import classify_asset


def normalize_xrpl_trust_line(issuer: dict, currency: str, supply_raw: str) -> dict:
    """
    Produce a chain-agnostic asset dict from XRPL trust line data.
    issuer: parsed issuer dict with keys: address, domain, display_name
    """
    symbol = decode_xrpl_currency(currency)
    asset_id = f"xrpl:{issuer['address']}:{currency}"

    asset = {
        "asset_id": asset_id,
        "chain": "xrpl",
        "standard": "trust_line_token",
        "asset_name": symbol,
        "symbol": symbol,
        "issuer_address": issuer["address"],
        "supply_current": supply_raw,
        "metadata": {"domain": issuer.get("domain"), "currency_raw": currency},
        "raw_data": {"currency": currency, "supply_raw": supply_raw, "issuer": issuer},
    }

    classification = classify_asset(asset)
    asset["asset_type"] = classification.asset_type
    asset["classification_score"] = classification.score

    return asset


def normalize_xrpl_mpt(issuer: dict, mpt_id: str, metadata: dict) -> dict:
    """
    Produce a chain-agnostic asset dict from XRPL MPT (Multi-Purpose Token) data.
    """
    symbol = metadata.get("symbol") or mpt_id[:8]
    asset_id = f"xrpl:mpt:{mpt_id}"

    asset = {
        "asset_id": asset_id,
        "chain": "xrpl",
        "standard": "mpt",
        "asset_name": metadata.get("name") or symbol,
        "symbol": symbol,
        "issuer_address": issuer["address"],
        "supply_current": metadata.get("maximum_amount"),
        "supply_max": metadata.get("maximum_amount"),
        "metadata": {"domain": issuer.get("domain"), "mpt_id": mpt_id, **metadata},
        "raw_data": {"mpt_id": mpt_id, "issuer": issuer, "metadata": metadata},
    }

    classification = classify_asset(asset)
    asset["asset_type"] = classification.asset_type
    asset["classification_score"] = classification.score

    return asset


def decode_xrpl_currency(currency: str) -> str:
    """Decode 3-letter ASCII or 20-byte hex currency codes."""
    if len(currency) == 3:
        return currency
    try:
        decoded = bytes.fromhex(currency).rstrip(b"\x00").decode("ascii")
        return decoded if decoded.isprintable() else currency
    except Exception:
        return currency
