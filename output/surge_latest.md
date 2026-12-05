# Surge V2.0

- 완료 캔들 기준 2026-12-05T11:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 103개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-VVV | 44.56 | 31690.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-POD | 40.48 | 392.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-SENT | 40.06 | 29.2 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | — |
| KRW-USDC | 39.33 | 1383.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-CT | 39.07 | 183.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:spring_reclaim | long_trend:insufficient |
| KRW-USDT | 36.25 | 1381.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | trade_flow:missing |
| KRW-PEPE | 34.55 | 0.00383 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-DRV | 33.58 | 434.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-QUID | 32.22 | 43.3 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-BEAM | 31.65 | 4.08 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume | — |
| KRW-JUP | 29.13 | 250.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:spring_reclaim, h4:relative_volume | market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-TAO | 28.38 | 198000.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-PYTH | 28.17 | 52.7 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS, trade_flow:missing |
| KRW-BIRB | 28.12 | 67.6 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-CASHCAT | 28.12 | 65.7 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CT, KRW-POD, KRW-VVV
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-VVV, KRW-PIEVERSE
- 24시간 +10% 후보 KRW-CT, KRW-PIEVERSE, KRW-VVV
- 24시간 +20% 후보 KRW-CT, KRW-CASHCAT, KRW-VVV
- 24시간 +30% 후보 KRW-CT, KRW-CASHCAT, KRW-POD
- 24시간 +50% 후보 KRW-SANC, KRW-POD, KRW-CP
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
