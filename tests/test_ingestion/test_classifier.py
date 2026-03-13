import pytest
from app.ingestion.classifier import classify_asset


def test_classify_real_estate_by_name():
    asset = {"asset_name": "Real Estate Token", "symbol": "RET", "metadata": {}}
    result = classify_asset(asset)
    assert result.asset_type == "real_estate"
    assert result.score >= 70


def test_classify_real_estate_by_symbol():
    asset = {"asset_name": "Token", "symbol": "REIT", "metadata": {}}
    result = classify_asset(asset)
    assert result.asset_type == "real_estate"


def test_classify_treasury():
    asset = {"asset_name": "US Treasury Bill Token", "symbol": "TBILL", "metadata": {}}
    result = classify_asset(asset)
    assert result.asset_type == "treasury"
    assert result.score >= 60


def test_classify_stablecoin_by_symbol():
    asset = {"asset_name": "Dollar Token", "symbol": "USDC", "metadata": {}}
    result = classify_asset(asset)
    assert result.asset_type == "stablecoin"


def test_classify_commodity():
    asset = {"asset_name": "Gold Token", "symbol": "GOLD", "metadata": {}}
    result = classify_asset(asset)
    assert result.asset_type == "commodity"


def test_classify_fund():
    asset = {"asset_name": "Index Fund Token", "symbol": "IFUND", "metadata": {}}
    result = classify_asset(asset)
    assert result.asset_type == "fund"


def test_classify_unknown_returns_other():
    asset = {"asset_name": "XYZ", "symbol": "XYZ", "metadata": {}}
    result = classify_asset(asset)
    assert result.asset_type == "other"
    assert result.score == 0


def test_classify_domain_signal():
    asset = {"asset_name": "ABC Token", "symbol": "ABC", "metadata": {"domain": "myrealty.com"}}
    result = classify_asset(asset)
    assert result.asset_type == "real_estate"
