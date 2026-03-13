"""
Flare EVM indexer client — Phase 2.
Requires: pip install web3
"""

# Placeholder — implemented in Phase 2
# from web3 import AsyncWeb3
# from web3.providers import AsyncHTTPProvider

ERC20_ABI = [
    {"name": "totalSupply", "type": "function", "stateMutability": "view",
     "outputs": [{"type": "uint256"}], "inputs": []},
    {"name": "decimals",    "type": "function", "stateMutability": "view",
     "outputs": [{"type": "uint8"}],   "inputs": []},
    {"name": "name",        "type": "function", "stateMutability": "view",
     "outputs": [{"type": "string"}],  "inputs": []},
    {"name": "symbol",      "type": "function", "stateMutability": "view",
     "outputs": [{"type": "string"}],  "inputs": []},
    {
        "name": "Transfer", "type": "event",
        "inputs": [
            {"name": "from",  "type": "address", "indexed": True},
            {"name": "to",    "type": "address", "indexed": True},
            {"name": "value", "type": "uint256", "indexed": False},
        ],
    },
]


class FlareClient:
    """
    Async EVM client for Flare Network.
    Uncomment web3 imports and implement when Phase 2 begins.
    """

    def __init__(self, rpc_url: str):
        self.rpc_url = rpc_url
        # self.w3 = AsyncWeb3(AsyncHTTPProvider(rpc_url))

    async def get_token_info(self, contract_address: str) -> dict:
        raise NotImplementedError("Flare indexer is Phase 2")

    async def get_transfer_events(
        self, contract_address: str, from_block: int, to_block: int
    ) -> list:
        raise NotImplementedError("Flare indexer is Phase 2")
