# Surge V2.0

- 완료 캔들 기준 2026-12-11T01:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 38개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CAP | 41.49 | 137.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-PEPE | 40.19 | 0.00502 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:breakout20, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-CASHCAT | 39.32 | 68.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume | long_trend:insufficient |
| KRW-USDT | 38.63 | 1355.0 | 관찰 | m15:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-PIEVERSE | 38.53 | 6015.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-PONS | 30.76 | 143.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:spring_reclaim, h4:relative_volume | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-ALGO | 29.05 | 135.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRX | 26.10 | 365.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-VVV | 20.18 | 31110.0 | 관찰 | m15:relative_volume, h1:relative_volume | — |
| KRW-SOL | 18.78 | 79250.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:rsi_bullish_divergence, h4:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-HYPE | 18.60 | 81600.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume | long_trend:insufficient |
| KRW-AVAX | 17.67 | 7645.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:spring_reclaim, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 16.60 | 73.2 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:rsi_bullish_divergence | long_trend:insufficient, trade_flow:missing |
| KRW-ETH | 15.66 | 1976000.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-ONDO | 13.45 | 301.0 | 관찰 | m15:spring_reclaim, h1:relative_volume, h1:spring_reclaim, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-ALGO, KRW-CAP
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-PIEVERSE, KRW-CAP
- 24시간 +10% 후보 KRW-USDT, KRW-CAP, KRW-PEPE
- 24시간 +20% 후보 KRW-CAP, KRW-USDT, KRW-ALGO
- 24시간 +30% 후보 KRW-ALGO, KRW-CAP, KRW-PIEVERSE
- 24시간 +50% 후보 KRW-PONS, KRW-CASHCAT, KRW-ALGO
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-PROS, KRW-TRUMP
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
