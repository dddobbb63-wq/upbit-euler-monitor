# Surge V2.0

- 완료 캔들 기준 2026-12-05T23:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 54개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 36.38 | 1377.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-IRYS | 34.19 | 15.1 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PEPE | 32.46 | 0.00412 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-PIEVERSE | 32.16 | 4194.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-VVV | 29.16 | 32090.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | — |
| KRW-SANC | 27.39 | 65.5 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance | long_trend:insufficient |
| KRW-PROM | 24.45 | 5415.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-CP | 20.38 | 4.96 | 관찰 | m15:relative_volume, m15:btc_outperformance | long_trend:insufficient |
| KRW-STX | 19.53 | 257.0 | 관찰 | m15:relative_volume, h4:spring_reclaim, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ARB | 18.82 | 139.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 17.63 | 64.7 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-LINK | 16.75 | 9960.0 | 관찰 | m15:relative_volume, h4:spring_reclaim | long_trend:downtrend |
| KRW-ERA | 16.22 | 55.5 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-SAND | 15.90 | 36.9 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:spring_reclaim | long_trend:downtrend, trade_flow:missing |
| KRW-TRX | 15.05 | 351.0 | 관찰 | h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-SANC, KRW-IRYS, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-PIEVERSE, KRW-VVV, KRW-PROM
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-VVV, KRW-PEPE
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-VVV, KRW-PEPE
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-SANC, KRW-VVV
- 24시간 +50% 후보 KRW-CP, KRW-SANC, KRW-ARB
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
