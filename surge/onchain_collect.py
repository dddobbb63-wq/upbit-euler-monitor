"""Bounded, finalized ERC-20 Transfer collection; research only."""
import argparse
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
ZERO = "0x" + "0" * 40


def fixed_hex(value, digits):
    if not isinstance(value, str) or not re.fullmatch(r"0x[0-9a-fA-F]{%d}" % digits, value):
        raise ValueError("invalid fixed-width hex")
    return value.lower()


def quantity(value):
    if not isinstance(value, str) or not re.fullmatch(r"0x(?:0|[1-9a-fA-F][0-9a-fA-F]*)", value):
        raise ValueError("invalid RPC quantity")
    return int(value, 16)


def topic_address(value):
    value = fixed_hex(value, 64)
    if value[2:26] != "0" * 24:
        raise ValueError("invalid indexed address")
    return "0x" + value[26:]


class Rpc:
    def __init__(self, url, budget=300):
        if not url.startswith("https://"):
            raise ValueError("HTTPS RPC required")
        self.url, self.budget, self.calls = url, budget, 0

    def __call__(self, method, params):
        if self.calls >= self.budget:
            raise RuntimeError("RPC budget exceeded")
        self.calls += 1
        body = json.dumps(dict(jsonrpc="2.0", id=self.calls, method=method, params=params)).encode()
        try:
            req = Request(self.url, body, {"Content-Type": "application/json"})
            with urlopen(req, timeout=15) as response:
                raw = response.read(8_000_001)
            if len(raw) > 8_000_000:
                raise ValueError("response too large")
            obj = json.loads(raw)
            if obj.get("id") != self.calls or "error" in obj or "result" not in obj:
                raise ValueError("RPC error")
            return obj["result"]
        except Exception:
            # Provider URLs can contain credentials; never include raw errors.
            raise RuntimeError("RPC request failed: " + method) from None


def collect(rpc, contract, start, end, *, chain_id=1, chunk=100, max_blocks=1000, max_logs=10000, now=None):
    contract = fixed_hex(contract, 40)
    if contract == ZERO or not (0 <= start <= end) or end-start+1 > max_blocks or not 1 <= chunk <= 100:
        raise ValueError("invalid collection range")
    if quantity(rpc("eth_chainId", [])) != chain_id:
        raise ValueError("chain mismatch")
    finalized = rpc("eth_getBlockByNumber", ["finalized", False])
    if end > quantity(finalized["number"]):
        raise ValueError("range not finalized")
    rows, blocks = {}, {}
    seen = 0
    for lo in range(start, end+1, chunk):
        hi = min(lo+chunk-1, end)
        logs = rpc("eth_getLogs", [{"address": contract, "topics": [TRANSFER],
                                   "fromBlock": hex(lo), "toBlock": hex(hi)}])
        if not isinstance(logs, list):
            raise ValueError("invalid logs response")
        seen += len(logs)
        if seen > max_logs:
            raise ValueError("log budget exceeded")
        for log in logs:
            block = quantity(log["blockNumber"])
            block_hash = fixed_hex(log["blockHash"], 64)
            tx = fixed_hex(log["transactionHash"], 64)
            idx = quantity(log["logIndex"])
            topics = log["topics"]
            if (log.get("removed") is not False or fixed_hex(log["address"], 40) != contract
                    or not lo <= block <= hi or len(topics) != 3 or topics[0].lower() != TRANSFER):
                raise ValueError("unexpected or non-ERC20 log")
            if block not in blocks:
                header = rpc("eth_getBlockByNumber", [hex(block), False])
                if quantity(header["number"]) != block:
                    raise ValueError("header mismatch")
                blocks[block] = (fixed_hex(header["hash"], 64), quantity(header["timestamp"]))
            if blocks[block][0] != block_hash:
                raise ValueError("block hash mismatch")
            sender, receiver = topic_address(topics[1]), topic_address(topics[2])
            row = dict(chain_id=chain_id, contract=contract, block_number=block, block_hash=block_hash,
                       tx_hash=tx, log_index=idx, block_timestamp=blocks[block][1],
                       sender=sender, receiver=receiver,
                       amount_raw=str(int(fixed_hex(log["data"], 64), 16)),
                       kind="mint" if sender == ZERO else "burn" if receiver == ZERO else "transfer")
            key = (block_hash, tx, idx)
            if key in rows and rows[key] != row:
                raise ValueError("conflicting duplicate")
            rows[key] = row
    # Receipt time, not historical block time, governs prospective availability.
    received = (now or (lambda: datetime.now(timezone.utc)))()
    if received.tzinfo is None:
        raise ValueError("receipt time must be timezone-aware")
    return dict(schema_version=1, chain_id=chain_id, contract=contract,
                start_block=start, end_block=end, finalized_head=quantity(finalized["number"]),
                observed_at=received.astimezone(timezone.utc).isoformat(),
                coverage="rpc_reported", raw_log_count=seen,
                transfers=sorted(rows.values(), key=lambda r: (r["block_number"], r["log_index"])))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--contract", required=True)
    p.add_argument("--start", type=int, required=True)
    p.add_argument("--end", type=int, required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    rpc = Rpc(os.environ["ETH_RPC_URL"])
    result = collect(rpc, args.contract, args.start, args.end)
    result["rpc_calls"] = rpc.calls
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
            tmp = f.name
            json.dump(result, f, sort_keys=True)
        os.replace(tmp, path)
    finally:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)


if __name__ == "__main__":
    main()
