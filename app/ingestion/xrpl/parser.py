from decimal import Decimal


def parse_issuer(account_info: dict) -> dict:
    """Extract normalized issuer fields from account_info result."""
    acc = account_info.get("account_data", {})
    domain_hex = acc.get("Domain", "")
    domain: str | None = None
    if domain_hex:
        try:
            domain = bytes.fromhex(domain_hex).decode("utf-8")
        except Exception:
            domain = None

    email_hash = acc.get("EmailHash")
    return {
        "address": acc["Account"],
        "domain": domain,
        "display_name": None,  # enriched later from domain TOML
        "metadata": {
            "flags": acc.get("Flags"),
            "email_hash": email_hash,
            "transfer_rate": acc.get("TransferRate"),
        },
    }


def parse_payment(tx: dict) -> dict | None:
    """
    Parse a Payment transaction. Returns event dict for IOU payments only.
    Returns None for XRP (drop) payments.
    """
    t = tx.get("transaction", tx)
    amount = t.get("Amount")
    if not isinstance(amount, dict):
        return None  # XRP payment — skip

    return {
        "tx_hash": t.get("hash", ""),
        "event_type": "transfer",
        "from_address": t.get("Account"),
        "to_address": t.get("Destination"),
        "amount": Decimal(amount["value"]),
        "currency": amount["currency"],
        "issuer": amount["issuer"],
        "ledger_index": tx.get("ledger_index"),
        "occurred_at": None,  # resolve from ledger close_time separately
        "raw_data": t,
    }


def parse_trust_set(tx: dict) -> dict | None:
    """Parse a TrustSet transaction into an event dict."""
    t = tx.get("transaction", tx)
    limit_amount = t.get("LimitAmount")
    if not isinstance(limit_amount, dict):
        return None

    return {
        "tx_hash": t.get("hash", ""),
        "event_type": "trust_set",
        "from_address": t.get("Account"),
        "to_address": limit_amount.get("issuer"),
        "amount": Decimal(limit_amount.get("value", "0")),
        "currency": limit_amount.get("currency"),
        "issuer": limit_amount.get("issuer"),
        "ledger_index": tx.get("ledger_index"),
        "occurred_at": None,
        "raw_data": t,
    }


def parse_transaction(tx: dict) -> dict | None:
    """Dispatch to the correct parser based on TransactionType."""
    t = tx.get("transaction", tx)
    tx_type = t.get("TransactionType")
    if tx_type == "Payment":
        return parse_payment(tx)
    if tx_type == "TrustSet":
        return parse_trust_set(tx)
    return None
