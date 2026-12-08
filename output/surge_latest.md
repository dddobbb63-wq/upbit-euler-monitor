# Surge V2.0

- 완료 캔들 기준 2026-12-08T20:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 50개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PIEVERSE | 25.60 | 5660.0 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | market_alert:TRADING_VOLUME_SOARING |
| KRW-CT | 24.33 | 201.0 | 관찰 | h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-LIT | 21.42 | 2489.0 | 관찰 | m15:relative_volume, h4:spring_reclaim, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-O | 21.38 | 1162.0 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PEPE | 21.27 | 0.00507 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-UP2 | 19.96 | 47.5 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-POL | 19.88 | 83.2 | 관찰 | m15:breakout20, h1:breakout20, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-AAVE | 18.85 | 121200.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-TRX | 18.45 | 362.0 | 관찰 | h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CASHCAT | 17.93 | 62.2 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-NEAR | 17.45 | 4022.0 | 관찰 | h4:btc_outperformance | long_trend:downtrend |
| KRW-AXIS | 15.61 | 75.7 | 관찰 | m15:breakout20, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-HYPE | 15.50 | 80250.0 | 관찰 | h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-INJ | 14.24 | 6895.0 | 관찰 | h1:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-USDT | 14.23 | 1348.0 | 관찰 | h1:rsi_bullish_divergence | trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PIEVERSE, KRW-O, KRW-ELSA
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-PEPE, KRW-PIEVERSE
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-O, KRW-CT
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-O, KRW-CT
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-O, KRW-CT
- 24시간 +50% 후보 KRW-PIEVERSE, KRW-ELSA, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
