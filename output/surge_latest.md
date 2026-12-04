# Surge V2.0

- 완료 캔들 기준 2026-12-04T15:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 94개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDC | 39.12 | 1365.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-USDT | 36.14 | 1362.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | trade_flow:missing |
| KRW-ENSO | 32.74 | 490.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-QUID | 31.60 | 49.7 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-MEGA | 30.11 | 50.8 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-INJ | 28.86 | 8490.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-PIEVERSE | 26.14 | 3740.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-CAP | 24.85 | 123.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-ARB | 21.46 | 162.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-PROM | 20.96 | 5045.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:rsi_bullish_divergence | long_trend:insufficient |
| KRW-STX | 20.00 | 309.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:spring_reclaim | long_trend:downtrend |
| KRW-CP | 19.24 | 7.01 | 관찰 | m15:relative_volume | long_trend:insufficient |
| KRW-PEPE | 19.19 | 0.00439 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-SNT | 18.92 | 7.46 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-PROS | 18.38 | 837.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h1:verified_trade_buy_pressure | — |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PIEVERSE, KRW-PROS, KRW-SANC
- 4시간 비용 차감 후 상승 후보 KRW-PIEVERSE, KRW-USDT, KRW-ALGO
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-USDT, KRW-PROS
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-PROS, KRW-ALGO
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-PROS, KRW-ALGO
- 24시간 +50% 후보 KRW-SANC, KRW-PIEVERSE, KRW-CASHCAT
- 장기 하락 후 급반등 후보 KRW-XPL
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
