# Surge V2.0

- 완료 캔들 기준 2026-12-06T14:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 58개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-ERA | 36.60 | 60.1 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-QUID | 35.25 | 44.8 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-TRX | 34.19 | 360.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-HYPE | 28.25 | 84950.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-KAIA | 26.38 | 33.8 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-KITE | 25.98 | 130.0 | 관찰 | m15:rsi_bullish_divergence, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-DOS | 25.89 | 67.5 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-POD | 25.80 | 410.0 | 관찰 | h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-BTC | 25.66 | 63066000.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-XRP | 25.09 | 1054.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-TRUMP | 24.99 | 1035.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-POL | 24.67 | 84.1 | 관찰 | h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-O | 24.46 | 1173.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-AXIS | 23.61 | 75.4 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-LINK | 23.60 | 10270.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ERA, KRW-AXIS, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-HYPE, KRW-BIRB, KRW-KAIA
- 24시간 +10% 후보 KRW-ERA, KRW-TRX, KRW-BARD
- 24시간 +20% 후보 KRW-ERA, KRW-O, KRW-HYPE
- 24시간 +30% 후보 KRW-O, KRW-ERA, KRW-CASHCAT
- 24시간 +50% 후보 KRW-O, KRW-AXIS, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
