import unittest
from datetime import datetime, timezone
from surge.onchain_collect import collect, TRANSFER

CONTRACT = "0x" + "12"*20
BLOCK = "0x" + "ab"*32
TX = "0x" + "cd"*32
SENDER = "0x" + "0"*24 + "34"*20
RECEIVER = "0x" + "0"*24 + "56"*20
NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


def event(**overrides):
    row = dict(address=CONTRACT, blockNumber="0xa", blockHash=BLOCK,
               transactionHash=TX, logIndex="0x0", removed=False,
               topics=[TRANSFER, SENDER, RECEIVER], data="0x"+format(2**100, "064x"))
    row.update(overrides)
    return row


class Fake:
    def __init__(self, logs=None, chain="0x1"):
        self.logs = [event()] if logs is None else logs
        self.chain = chain
    def __call__(self, method, params):
        if method == "eth_chainId":
            return self.chain
        if method == "eth_getBlockByNumber":
            return dict(number="0xa", hash=BLOCK, timestamp="0x123")
        if method == "eth_getLogs":
            return self.logs
        raise AssertionError(method)


class OnchainTests(unittest.TestCase):
    def collect(self, fake):
        return collect(fake, CONTRACT, 10, 10, now=lambda: NOW)

    def test_exact_units_and_dedup(self):
        result = self.collect(Fake([event(), event()]))
        self.assertEqual(result["raw_log_count"], 2)
        self.assertEqual(len(result["transfers"]), 1)
        self.assertEqual(result["transfers"][0]["amount_raw"], str(2**100))
        self.assertEqual(result["observed_at"], NOW.isoformat())
        self.assertEqual(result["coverage"], "rpc_reported")

    def test_mint_burn(self):
        zero = "0x" + "0"*64
        rows = self.collect(Fake([event(topics=[TRANSFER, zero, RECEIVER]),
                                  event(logIndex="0x1", topics=[TRANSFER, SENDER, zero])]))["transfers"]
        self.assertEqual([r["kind"] for r in rows], ["mint", "burn"])

    def test_empty_is_not_error(self):
        self.assertEqual(self.collect(Fake([]))["transfers"], [])

    def test_chain_and_finality(self):
        with self.assertRaises(ValueError):
            self.collect(Fake(chain="0x2"))
        with self.assertRaises(ValueError):
            collect(Fake(), CONTRACT, 10, 11)

    def test_reject_wrong_hash_removed_and_nft(self):
        for log in (event(blockHash="0x"+"ee"*32), event(removed=True),
                    event(topics=[TRANSFER, SENDER, RECEIVER, "0x"+"0"*64])):
            with self.subTest(log=log), self.assertRaises(ValueError):
                self.collect(Fake([log]))

    def test_conflicting_duplicate(self):
        with self.assertRaises(ValueError):
            self.collect(Fake([event(), event(data="0x"+"0"*64)]))

    def test_provider_error_is_not_empty(self):
        def broken(method, params):
            if method == "eth_getLogs":
                raise RuntimeError("provider limit")
            return Fake()(method, params)
        with self.assertRaises(RuntimeError):
            self.collect(broken)


if __name__ == "__main__":
    unittest.main()
