"""Explicit surge universe exclusions; price feeds still retain these markets."""

# Reviewed exact KRW market identifiers, not a ticker substring or volatility
# guess. Pegged gold is out of scope along with fiat stablecoins.
PEGGED_MARKETS = frozenset(
    'KRW-' + symbol for symbol in (
        'USDT', 'USDC', 'USD1', 'DAI', 'USDS', 'USDE', 'USDG', 'PYUSD',
        'RLUSD', 'EURC', 'JPYC', 'TUSD', 'USDP', 'XAUT',
    )
)
RESEARCH_EXCLUDED = PEGGED_MARKETS | {'KRW-BTC', 'KRW-EUL'}
