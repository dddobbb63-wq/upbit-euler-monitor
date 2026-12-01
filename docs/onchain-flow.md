# V5.6 Ethereum ERC-20 wallet flow pilot

Copy config/onchain_registry.example.json into a local registry. Each token requires address, symbol, decimals, review_status, source (HTTPS evidence URL), reviewer, verified_at_utc, and optional valid_until_utc. Each wallet requires address, kind (exchange, treasury, large_holder), entity, review_status, source, reviewer, verified_at_utc, and optional valid_until_utc. Approve only after checking chain and contract identity and ownership evidence. Evidence may include official exchange/project disclosures and explorer labels; explorer labels alone are not proof. No real wallet labels are supplied. Do not backdate verification.

Set ETH_RPC_URL in your local environment or private CI secret, never commit the URL or credentials. Then run:
```sh
python -m surge.onchain_flow --registry local-registry.json --start-block 123 --end-block 124
```
Replace the illustrative block numbers with a real finalized window (maximum 400 blocks). See https://ethereum.org/developers/docs/apis/json-rpc/ for eth_chainId, eth_getBlockByNumber and eth_getLogs. The client checks Ethereum chain ID, finalized head and boundary consistency, filters by token and reviewed wallets, and deduplicates logs. A provider error or result-limit breach fails closed. Provider responses are trusted; completeness and ownership are not independently proven. Use a second provider or receipts-based verification before relying on results.

Output uses exact integer raw token units plus decimals, and separates transfers to/from unlabeled counterparties, other labeled entities, internal transfers, and mint/burn involving labeled addresses. No entire-exchange flow claims, native ETH, balance or total supply tracking, or dollar valuations. No automatic workflow or score changes yet. Real RPC integration and actual label review are prerequisites for deployment.
