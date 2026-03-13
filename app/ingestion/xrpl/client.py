import asyncio
import json
import logging
from typing import AsyncGenerator

import httpx
import websockets
from websockets.exceptions import ConnectionClosed

logger = logging.getLogger(__name__)


class XRPLClient:
    def __init__(self, http_url: str, ws_url: str):
        self.http_url = http_url
        self.ws_url = ws_url

    async def _call(self, method: str, params: dict) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                self.http_url,
                json={"method": method, "params": [params]},
            )
            resp.raise_for_status()
            data = resp.json()
            result = data.get("result", data)
            if result.get("status") == "error":
                raise ValueError(f"XRPL RPC error [{method}]: {result.get('error_message', result)}")
            return result

    async def account_info(self, address: str) -> dict:
        return await self._call("account_info", {
            "account": address,
            "ledger_index": "validated",
        })

    async def gateway_balances(self, address: str) -> dict:
        return await self._call("gateway_balances", {
            "account": address,
            "ledger_index": "validated",
        })

    async def account_lines(self, address: str, marker: str | None = None) -> dict:
        params: dict = {"account": address, "ledger_index": "validated", "limit": 400}
        if marker:
            params["marker"] = marker
        return await self._call("account_lines", params)

    async def get_all_trust_lines(self, address: str) -> list[dict]:
        """Paginate through all trust lines for a given account."""
        lines: list[dict] = []
        marker = None
        while True:
            resp = await self.account_lines(address, marker)
            lines.extend(resp.get("lines", []))
            marker = resp.get("marker")
            if not marker:
                break
        return lines

    async def account_tx(
        self, address: str, limit: int = 200, marker: dict | None = None
    ) -> dict:
        params: dict = {"account": address, "limit": limit, "ledger_index_min": -1}
        if marker:
            params["marker"] = marker
        return await self._call("account_tx", params)

    async def server_info(self) -> dict:
        return await self._call("server_info", {})

    async def subscribe_transactions(self) -> AsyncGenerator[dict, None]:
        """Yield live validated transactions from the XRPL WebSocket stream."""
        while True:
            try:
                logger.info("Connecting to XRPL WebSocket: %s", self.ws_url)
                async with websockets.connect(self.ws_url, ping_interval=20) as ws:
                    await ws.send(json.dumps({
                        "command": "subscribe",
                        "streams": ["transactions"],
                    }))
                    async for raw in ws:
                        msg = json.loads(raw)
                        if msg.get("type") == "transaction" and msg.get("validated"):
                            yield msg
            except ConnectionClosed as e:
                logger.warning("XRPL WebSocket closed: %s — reconnecting in 5s", e)
                await asyncio.sleep(5)
            except Exception as e:
                logger.error("XRPL WebSocket error: %s — reconnecting in 10s", e)
                await asyncio.sleep(10)
