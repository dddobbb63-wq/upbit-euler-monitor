# Surge V2.0

- 완료 캔들 기준 2026-12-07T08:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 72개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-VVV | 41.31 | 33380.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20 | — |
| KRW-CASHCAT | 40.63 | 69.8 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-PROM | 39.95 | 6545.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-CAP | 34.54 | 116.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-ATOM | 34.15 | 1493.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend |
| KRW-QUID | 33.70 | 45.7 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume | long_trend:insufficient |
| KRW-MPLX | 33.58 | 56.2 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-ZK | 27.89 | 8.4 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-POD | 25.64 | 392.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume | long_trend:insufficient |
| KRW-PROS | 25.47 | 789.0 | 관찰 | m15:relative_volume, h1:relative_volume | — |
| KRW-USDT | 25.23 | 1359.0 | 관찰 | m15:relative_volume, h1:relative_volume | trade_flow:missing |
| KRW-ADA | 24.22 | 179.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-SHIB | 23.94 | 0.00455 | 관찰 | m15:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-AXIS | 23.67 | 75.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-BARD | 23.08 | 79.9 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PROM, KRW-CASHCAT, KRW-AXIS
- 4시간 비용 차감 후 상승 후보 KRW-PROM, KRW-VVV, KRW-ATOM
- 24시간 +10% 후보 KRW-VVV, KRW-PROM, KRW-CASHCAT
- 24시간 +20% 후보 KRW-PROM, KRW-VVV, KRW-CASHCAT
- 24시간 +30% 후보 KRW-PROM, KRW-VVV, KRW-CASHCAT
- 24시간 +50% 후보 KRW-CASHCAT, KRW-AXIS, KRW-PROM
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
