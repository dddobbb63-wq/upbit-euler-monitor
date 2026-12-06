# Surge V2.0

- 완료 캔들 기준 2026-12-06T16:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 34개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-QUID | 31.73 | 45.5 | 관찰 | — | long_trend:insufficient |
| KRW-LINK | 26.62 | 10470.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume | long_trend:downtrend |
| KRW-POL | 24.84 | 85.8 | 관찰 | h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRX | 24.62 | 361.0 | 관찰 | h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-KITE | 24.10 | 130.0 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-POD | 23.25 | 411.0 | 관찰 | — | long_trend:insufficient |
| KRW-SOON | 22.38 | 302.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ADA | 20.88 | 178.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume | long_trend:downtrend |
| KRW-KAIA | 20.73 | 33.7 | 관찰 | m15:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-O | 19.58 | 1205.0 | 관찰 | — | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-FIL | 19.51 | 571.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume | long_trend:downtrend |
| KRW-CASHCAT | 18.02 | 65.0 | 관찰 | h1:bb_squeeze_release | long_trend:insufficient |
| KRW-B3 | 17.99 | 0.473 | 관찰 | h1:bb_squeeze_release, h4:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-CAP | 17.36 | 118.0 | 관찰 | h1:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-SANC | 17.31 | 65.5 | 관찰 | h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-KITE, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-TRX, KRW-ADA, KRW-BARD
- 24시간 +10% 후보 KRW-TRX, KRW-BARD, KRW-SANC
- 24시간 +20% 후보 KRW-SANC, KRW-TRX, KRW-SOON
- 24시간 +30% 후보 KRW-SANC, KRW-CASHCAT, KRW-O
- 24시간 +50% 후보 KRW-O, KRW-CASHCAT, KRW-KITE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
