import pytest
from decimal import Decimal
from app.ingestion.xrpl.parser import parse_issuer, parse_payment, parse_trust_set, parse_transaction
from app.ingestion.normalizer import decode_xrpl_currency, normalize_xrpl_trust_line


def test_decode_3_letter_currency():
    assert decode_xrpl_currency("USD") == "USD"


def test_decode_hex_currency():
    # "RLUSD" hex-padded to 20 bytes
    hex_code = "524C555344000000000000000000000000000000"
    assert decode_xrpl_currency(hex_code) == "RLUSD"


def test_parse_issuer_with_domain():
    domain_hex = bytes("example.com", "utf-8").hex()
    account_info = {
        "account_data": {
            "Account": "rTestAccount",
            "Domain": domain_hex,
            "Flags": 0,
        }
    }
    result = parse_issuer(account_info)
    assert result["address"] == "rTestAccount"
    assert result["domain"] == "example.com"


def test_parse_issuer_without_domain():
    account_info = {"account_data": {"Account": "rTestAccount", "Flags": 0}}
    result = parse_issuer(account_info)
    assert result["domain"] is None


def test_normalize_trust_line_token():
    issuer = {"address": "rIssuer123", "domain": "issuer.com", "display_name": None}
    result = normalize_xrpl_trust_line(issuer, "USD", "1000000.50")
    assert result["asset_id"] == "xrpl:rIssuer123:USD"
    assert result["chain"] == "xrpl"
    assert result["standard"] == "trust_line_token"
    assert result["symbol"] == "USD"


def test_parse_payment_iou():
    tx = {
        "transaction": {
            "hash": "ABC123",
            "TransactionType": "Payment",
            "Account": "rSender",
            "Destination": "rReceiver",
            "Amount": {"currency": "USD", "issuer": "rIssuer", "value": "100.0"},
        },
        "ledger_index": 90000000,
    }
    result = parse_payment(tx)
    assert result is not None
    assert result["event_type"] == "transfer"
    assert result["from_address"] == "rSender"
    assert result["to_address"] == "rReceiver"
    assert result["amount"] == Decimal("100.0")
    assert result["currency"] == "USD"


def test_parse_payment_xrp_returns_none():
    tx = {
        "transaction": {
            "hash": "XYZ",
            "TransactionType": "Payment",
            "Account": "rSender",
            "Destination": "rReceiver",
            "Amount": "1000000",  # XRP in drops
        },
        "ledger_index": 90000001,
    }
    assert parse_payment(tx) is None


def test_parse_trust_set():
    tx = {
        "transaction": {
            "hash": "TRUSTTX",
            "TransactionType": "TrustSet",
            "Account": "rHolder",
            "LimitAmount": {"currency": "USD", "issuer": "rIssuer", "value": "10000"},
        },
        "ledger_index": 90000002,
    }
    result = parse_trust_set(tx)
    assert result is not None
    assert result["event_type"] == "trust_set"
    assert result["currency"] == "USD"


def test_parse_transaction_dispatch():
    payment_tx = {
        "transaction": {
            "hash": "T1",
            "TransactionType": "Payment",
            "Account": "rA",
            "Destination": "rB",
            "Amount": {"currency": "USD", "issuer": "rI", "value": "50"},
        }
    }
    result = parse_transaction(payment_tx)
    assert result is not None
    assert result["event_type"] == "transfer"


def test_parse_transaction_unknown_type_returns_none():
    tx = {"transaction": {"hash": "T2", "TransactionType": "EscrowCreate"}}
    assert parse_transaction(tx) is None
