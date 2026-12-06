# Surge V2.0

- 완료 캔들 기준 2026-12-06T12:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 70개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-AXS | 35.01 | 715.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:breakout20, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-STX | 34.77 | 282.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-VVV | 33.47 | 32750.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:rsi_bullish_divergence | — |
| KRW-AAVE | 31.28 | 115900.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PYTH | 30.09 | 59.1 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-POD | 30.05 | 411.0 | 관찰 | h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-ENS | 29.89 | 3972.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-KITE | 29.77 | 131.0 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-HYPE | 27.64 | 85750.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-QUID | 27.27 | 44.9 | 관찰 | m15:breakout20 | long_trend:insufficient |
| KRW-BIRB | 26.75 | 74.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:breakout20, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AVAX | 26.05 | 7770.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRX | 25.19 | 360.0 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-BCH | 24.80 | 239000.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-SANC | 24.65 | 65.4 | 관찰 | m15:breakout20, h1:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-VVV, KRW-STX, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-PIEVERSE, KRW-HYPE, KRW-PYTH
- 24시간 +10% 후보 KRW-HYPE, KRW-AAVE, KRW-PIEVERSE
- 24시간 +20% 후보 KRW-HYPE, KRW-AAVE, KRW-PIEVERSE
- 24시간 +30% 후보 KRW-VVV, KRW-CASHCAT, KRW-STX
- 24시간 +50% 후보 KRW-VVV, KRW-POD, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
