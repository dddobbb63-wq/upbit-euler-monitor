# Surge V2.0

- 완료 캔들 기준 2026-12-05T14:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 101개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CASHCAT | 43.45 | 63.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-PROM | 38.99 | 5350.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDT | 32.20 | 1381.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | trade_flow:missing |
| KRW-PEPE | 30.95 | 0.00392 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-BIRB | 30.88 | 69.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDC | 29.68 | 1380.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-PONS | 27.06 | 108.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-CT | 26.80 | 182.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-JUP | 26.79 | 245.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-CAP | 25.02 | 118.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-HYPE | 24.68 | 79500.0 | 관찰 | m15:rsi_bullish_divergence, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-PIEVERSE | 23.36 | 3916.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-ALGO | 23.32 | 146.0 | 관찰 | m15:spring_reclaim, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-CPOOL | 22.90 | 19.6 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-DRV | 21.93 | 431.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-CASHCAT, KRW-JUP
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-ALGO, KRW-PIEVERSE
- 24시간 +10% 후보 KRW-CT, KRW-PIEVERSE, KRW-ALGO
- 24시간 +20% 후보 KRW-CASHCAT, KRW-CT, KRW-PONS
- 24시간 +30% 후보 KRW-CASHCAT, KRW-PONS, KRW-CT
- 24시간 +50% 후보 KRW-CASHCAT, KRW-PONS, KRW-JUP
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
