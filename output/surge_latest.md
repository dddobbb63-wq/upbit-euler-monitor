# Surge V2.0

- 완료 캔들 기준 2026-12-10T07:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 67개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-AAVE | 45.80 | 126400.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-POL | 42.61 | 85.5 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDC | 38.71 | 1347.0 | 관찰 | h1:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume | — |
| KRW-UNI | 34.94 | 5325.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TAO | 32.50 | 206400.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence | long_trend:downtrend |
| KRW-AXIS | 31.22 | 91.2 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-SAHARA | 30.49 | 5.14 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:rsi_bullish_divergence, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PIEVERSE | 30.39 | 5895.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-BERA | 29.08 | 87.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-ATOM | 28.09 | 1374.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-QUID | 28.00 | 47.7 | 관찰 | m15:bb_squeeze_release, m15:spring_reclaim, h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-CT | 27.77 | 185.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-SAND | 27.41 | 39.3 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-TRX | 26.93 | 366.0 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-SEI | 26.33 | 42.2 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PIEVERSE, KRW-AXIS, KRW-AAVE
- 4시간 비용 차감 후 상승 후보 KRW-PIEVERSE, KRW-AAVE, KRW-POL
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-POL, KRW-AAVE
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-AAVE, KRW-POL
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-AXIS, KRW-AAVE
- 24시간 +50% 후보 KRW-O, KRW-AXIS, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BEAM, KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
