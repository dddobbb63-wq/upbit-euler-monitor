# Surge V2.0

- 완료 캔들 기준 2026-12-11T07:00:00+00:00
- 신규 신호 1개 / 분석 대상 306개 / 적격 68개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PIEVERSE | 55.59 | 6140.0 | 탐지 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-MMT | 46.24 | 156.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-SAHARA | 38.38 | 5.26 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-O | 37.53 | 919.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-ONG | 35.93 | 70.2 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-AXIS | 35.81 | 93.1 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:insufficient |
| KRW-CASHCAT | 34.72 | 67.6 | 관찰 | h1:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-USDT | 34.61 | 1355.0 | 관찰 | m15:bb_squeeze_release, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-DOS | 34.33 | 76.7 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-XLM | 34.05 | 164.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:spring_reclaim, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-KITE | 30.95 | 159.0 | 관찰 | m15:relative_volume, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PRL | 30.02 | 84.6 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-CP | 28.77 | 5.4 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:bb_squeeze_release, h1:spring_reclaim | long_trend:insufficient, trade_flow:missing |
| KRW-PEPE | 23.43 | 0.00485 | 관찰 | m15:spring_reclaim, h1:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-TRX | 22.83 | 366.0 | 관찰 | h1:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-PIEVERSE, KRW-AXIS
- 4시간 비용 차감 후 상승 후보 KRW-PIEVERSE, KRW-MMT, KRW-AXIS
- 24시간 +10% 후보 KRW-AXIS, KRW-MMT, KRW-PIEVERSE
- 24시간 +20% 후보 KRW-AXIS, KRW-PIEVERSE, KRW-MMT
- 24시간 +30% 후보 KRW-AXIS, KRW-PIEVERSE, KRW-MMT
- 24시간 +50% 후보 KRW-AXIS, KRW-O, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-PROS, KRW-TRUMP
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
