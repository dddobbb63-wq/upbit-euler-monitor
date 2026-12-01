# Surge V2.0

- 완료 캔들 기준 2026-12-01T02:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 59개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-VVV | 39.14 | 33760.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h4:spring_reclaim | — |
| KRW-SHIB | 36.28 | 0.00505 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-ADA | 33.21 | 203.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-ERA | 32.52 | 82.5 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-ELSA | 31.36 | 155.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-PENGU | 30.94 | 6.09 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-NEAR | 30.69 | 4355.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-PROS | 25.25 | 864.0 | 관찰 | m15:relative_volume, h4:btc_outperformance | market_alert:TRADING_VOLUME_SOARING |
| KRW-BEAM | 24.93 | 4.5 | 관찰 | h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-SYRUP | 24.37 | 99.1 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-MPLX | 22.78 | 69.1 | 관찰 | h1:relative_volume, h1:spring_reclaim, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-ENSO | 22.41 | 490.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-USDT | 22.37 | 1345.0 | 관찰 | m15:relative_volume, h1:relative_volume | trade_flow:missing |
| KRW-UNI | 21.53 | 6550.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-DOGE | 20.62 | 81.0 | 관찰 | h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ERA, KRW-O, KRW-VVV
- 4시간 비용 차감 후 상승 후보 KRW-NEAR, KRW-DOGE, KRW-PENGU
- 24시간 +10% 후보 KRW-NEAR, KRW-DOGE, KRW-ELSA
- 24시간 +20% 후보 KRW-ELSA, KRW-NEAR, KRW-O
- 24시간 +30% 후보 KRW-ELSA, KRW-O, KRW-ERA
- 24시간 +50% 후보 KRW-MMT, KRW-O, KRW-MPLX
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
