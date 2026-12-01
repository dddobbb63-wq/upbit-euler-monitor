# Surge V2.0

- 완료 캔들 기준 2026-12-01T00:00:00+00:00
- 신규 신호 1개 / 분석 대상 301개 / 적격 60개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-DRV | 55.78 | 559.0 | 탐지 | m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-NEAR | 51.73 | 4198.0 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-UNI | 45.54 | 6460.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-BEAM | 45.37 | 4.42 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-DOGE | 44.85 | 79.7 | 관찰 | m15:relative_volume, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PROS | 38.61 | 871.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-SHIB | 37.32 | 0.00499 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-ZRO | 36.80 | 1513.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-ELSA | 36.46 | 156.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-AXIS | 36.37 | 92.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-AVAX | 35.52 | 8840.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PENGU | 34.73 | 6.02 | 관찰 | m15:relative_volume, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-GTC | 34.29 | 161.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-CT | 34.07 | 179.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-FIL | 32.80 | 705.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-AXIS, KRW-BEAM
- 4시간 비용 차감 후 상승 후보 KRW-DRV, KRW-NEAR, KRW-UNI
- 24시간 +10% 후보 KRW-DRV, KRW-NEAR, KRW-O
- 24시간 +20% 후보 KRW-DRV, KRW-NEAR, KRW-O
- 24시간 +30% 후보 KRW-DRV, KRW-ELSA, KRW-O
- 24시간 +50% 후보 KRW-BEAM, KRW-MMT, KRW-PONS
- 장기 하락 후 급반등 후보 KRW-XPL
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
