# Surge V2.0

- 완료 캔들 기준 2026-12-02T01:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 41개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 45.25 | 1342.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:spring_reclaim | — |
| KRW-DATA | 40.40 | 103.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-AXIS | 34.93 | 94.1 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance | long_trend:insufficient |
| KRW-CAP | 33.73 | 125.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-MPLX | 30.81 | 69.7 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-ELSA | 29.02 | 141.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | — |
| KRW-O | 27.54 | 763.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-CASHCAT | 21.71 | 71.6 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-DOS | 19.01 | 94.5 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-LINK | 18.07 | 11960.0 | 관찰 | m15:spring_reclaim, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-B3 | 16.64 | 0.56 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-PEPE | 16.27 | 0.00464 | 관찰 | m15:relative_volume, h1:relative_volume, h1:spring_reclaim | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-SAHARA | 15.34 | 6.05 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-AVAX | 15.15 | 8695.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-ENSO | 15.08 | 508.0 | 관찰 | m15:bb_squeeze_release, m15:rsi_bullish_divergence, h1:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-O, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-CAP, KRW-USDT, KRW-DATA
- 24시간 +10% 후보 KRW-CAP, KRW-USDT, KRW-AXIS
- 24시간 +20% 후보 KRW-CAP, KRW-USDT, KRW-ELSA
- 24시간 +30% 후보 KRW-ELSA, KRW-O, KRW-AXIS
- 24시간 +50% 후보 KRW-CASHCAT, KRW-ELSA, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
