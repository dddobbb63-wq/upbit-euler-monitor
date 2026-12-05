# Surge V2.0

- 완료 캔들 기준 2026-12-05T07:00:00+00:00
- 신규 신호 1개 / 분석 대상 304개 / 적격 104개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDC | 56.14 | 1382.0 | 탐지 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-VVV | 44.34 | 31250.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-POD | 35.77 | 416.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDT | 35.30 | 1379.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-ELSA | 27.61 | 114.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-ALGO | 26.57 | 147.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-PROM | 24.79 | 5020.0 | 관찰 | m15:relative_volume, h1:spring_reclaim, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-KITE | 23.74 | 135.0 | 관찰 | h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-AKT | 22.98 | 532.0 | 관찰 | h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-DRV | 22.18 | 463.0 | 관찰 | h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-TAO | 22.08 | 203300.0 | 관찰 | m15:relative_volume, h1:spring_reclaim, h4:relative_volume, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-CASHCAT | 21.39 | 63.4 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-KAIA | 21.19 | 32.9 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-CC | 21.05 | 94.3 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-MPLX | 21.05 | 53.8 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:spring_reclaim, h4:relative_volume | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-POD, KRW-VVV, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-ALGO, KRW-USDC, KRW-USDT
- 24시간 +10% 후보 KRW-USDC, KRW-ALGO, KRW-CT
- 24시간 +20% 후보 KRW-CASHCAT, KRW-USDC, KRW-ELSA
- 24시간 +30% 후보 KRW-POD, KRW-CASHCAT, KRW-VVV
- 24시간 +50% 후보 KRW-POD, KRW-CFG, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
