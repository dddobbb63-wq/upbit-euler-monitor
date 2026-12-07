# Surge V2.0

- 완료 캔들 기준 2026-12-07T05:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 50개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-ETH | 32.36 | 2016000.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ATOM | 31.40 | 1460.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-TRX | 28.33 | 361.0 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-STX | 24.45 | 286.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-BTC | 22.20 | 64812000.0 | 관찰 | m15:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-VVV | 21.91 | 33220.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | — |
| KRW-AAVE | 21.63 | 117200.0 | 관찰 | h1:relative_volume, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-O | 20.85 | 1166.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-JUP | 20.41 | 289.0 | 관찰 | h4:btc_outperformance | long_trend:downtrend |
| KRW-HYPE | 19.61 | 84200.0 | 관찰 | h1:relative_volume | long_trend:insufficient |
| KRW-USDT | 18.35 | 1360.0 | 관찰 | m15:relative_volume, h1:relative_volume | — |
| KRW-DOS | 17.61 | 69.0 | 관찰 | — | long_trend:insufficient |
| KRW-ETC | 16.48 | 6430.0 | 관찰 | m15:breakout20, h1:breakout20 | long_trend:downtrend, trade_flow:missing |
| KRW-SUI | 14.86 | 805.0 | 관찰 | — | long_trend:downtrend, trade_flow:missing |
| KRW-LINK | 14.68 | 10380.0 | 관찰 | h1:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-HYPE, KRW-ATOM
- 4시간 비용 차감 후 상승 후보 KRW-ATOM, KRW-AAVE, KRW-JUP
- 24시간 +10% 후보 KRW-ATOM, KRW-AAVE, KRW-TRX
- 24시간 +20% 후보 KRW-ATOM, KRW-O, KRW-HYPE
- 24시간 +30% 후보 KRW-O, KRW-ATOM, KRW-HYPE
- 24시간 +50% 후보 KRW-O, KRW-ALGO, KRW-CPOOL
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
