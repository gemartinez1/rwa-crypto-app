import pytest


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_list_assets_empty(registered_client):
    resp = await registered_client.get("/v1/assets")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] == 0
    assert data["items"] == []


@pytest.mark.asyncio
async def test_list_assets_with_chain_filter(registered_client):
    resp = await registered_client.get("/v1/assets?chain=xrpl")
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_list_assets_with_type_filter(registered_client):
    resp = await registered_client.get("/v1/assets?asset_type=real_estate")
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_get_asset_not_found(registered_client):
    resp = await registered_client.get("/v1/assets/nonexistent-asset-id")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_list_issuers_empty(registered_client):
    resp = await registered_client.get("/v1/issuers")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_stats_overview(registered_client):
    resp = await registered_client.get("/v1/stats/market-overview")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_assets" in data
    assert "total_issuers" in data
    assert "by_chain" in data
    assert "by_asset_type" in data


@pytest.mark.asyncio
async def test_holders_for_unknown_asset(registered_client):
    resp = await registered_client.get("/v1/assets/unknown-id/holders")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_activity_for_unknown_asset(registered_client):
    resp = await registered_client.get("/v1/assets/unknown-id/activity")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_pagination_params(registered_client):
    resp = await registered_client.get("/v1/assets?limit=10&offset=0")
    assert resp.status_code == 200
    data = resp.json()
    assert data["limit"] == 10
    assert data["offset"] == 0


@pytest.mark.asyncio
async def test_pagination_limit_too_large(registered_client):
    resp = await registered_client.get("/v1/assets?limit=999")
    assert resp.status_code == 422  # validation error
