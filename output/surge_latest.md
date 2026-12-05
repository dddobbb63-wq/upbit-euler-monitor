# Surge V2.0

- 완료 캔들 기준 2026-12-05T04:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 87개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-DOS | 40.02 | 69.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h4:relative_volume | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-GRVT | 36.61 | 128.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-AKT | 33.17 | 525.0 | 관찰 | m15:rsi_bullish_divergence, m15:spring_reclaim, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDC | 32.30 | 1380.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-BMT | 30.83 | 17.8 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h4:relative_volume | long_trend:insufficient |
| KRW-CASHCAT | 30.83 | 62.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-CFG | 27.64 | 55.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 25.82 | 1376.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | trade_flow:missing |
| KRW-VVV | 25.42 | 29490.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-POL | 25.01 | 83.4 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-GTC | 23.96 | 132.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-ALGO | 22.20 | 141.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-INJ | 21.94 | 6895.0 | 관찰 | m15:rsi_bullish_divergence, h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS, trade_flow:missing |
| KRW-PROM | 20.91 | 5005.0 | 관찰 | m15:rsi_bullish_divergence, m15:btc_outperformance, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-TRX | 20.55 | 360.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-DOS, KRW-GRVT
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-ALGO, KRW-USDC
- 24시간 +10% 후보 KRW-USDC, KRW-CASHCAT, KRW-USDT
- 24시간 +20% 후보 KRW-CASHCAT, KRW-ELSA, KRW-ALGO
- 24시간 +30% 후보 KRW-CASHCAT, KRW-DOS, KRW-ELSA
- 24시간 +50% 후보 KRW-DOS, KRW-CASHCAT, KRW-GRVT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
