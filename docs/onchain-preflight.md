# Candidate registry and two-provider preflight

config/onchain_registry.candidates.json contains sourced, pending entries only: LINK on Ethereum, and Etherscan-labeled Upbit 1 and Bithumb 1. No current exchange ownership or address-set completeness is established. Binance's official proof-of-reserves page (https://www.binance.com/en/proof-of-reserves) is a potential source for a separate reviewed list; no address from an unverified download is approved.

Configure ETH_RPC_URL and ETH_RPC_SECONDARY_URL through private environment variables, using two distinct hosts. Then run:

```sh
python -m surge.onchain_preflight --registry config/onchain_registry.candidates.json
```

The check compares a common finalized block, code hash, token symbol and decimals. A result of metadata_matches does not establish legitimacy or wallet ownership, and never modifies the registry. Reviewer approval, current ownership evidence and a verification timestamp remain required by the flow collector. No backdating. Do not commit provider credentials. This manual diagnostic is not yet a live RPC validation or a scheduled collector.
