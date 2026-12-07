# Surge V2.0

- 완료 캔들 기준 2026-12-07T09:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 80개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-VVV | 42.87 | 33750.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:relative_volume, h4:breakout20, h1:verified_trade_buy_pressure | — |
| KRW-PROM | 36.44 | 6675.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-XRP | 34.71 | 1103.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-ADA | 33.54 | 179.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume | long_trend:downtrend |
| KRW-BARD | 29.64 | 79.6 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-QUID | 27.25 | 45.5 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-DOS | 26.41 | 69.4 | 관찰 | h1:relative_volume | long_trend:insufficient |
| KRW-CASHCAT | 26.19 | 70.6 | 관찰 | h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-TRX | 26.09 | 362.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-UNI | 23.90 | 5545.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-KAIA | 23.56 | 33.4 | 관찰 | h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-DOGE | 23.55 | 68.5 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:breakout20, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-SUI | 22.62 | 816.0 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-SHIB | 22.54 | 0.00454 | 관찰 | m15:relative_volume, h1:breakout20, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-PENGU | 22.52 | 4.85 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PROM, KRW-VVV, KRW-QUID
- 4시간 비용 차감 후 상승 후보 KRW-PROM, KRW-VVV, KRW-CASHCAT
- 24시간 +10% 후보 KRW-VVV, KRW-PROM, KRW-CASHCAT
- 24시간 +20% 후보 KRW-PROM, KRW-VVV, KRW-CASHCAT
- 24시간 +30% 후보 KRW-PROM, KRW-VVV, KRW-CASHCAT
- 24시간 +50% 후보 KRW-PROM, KRW-O, KRW-META2
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
