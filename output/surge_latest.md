# Surge V2.0

- 완료 캔들 기준 2026-12-01T17:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 78개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-SOON | 35.42 | 362.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-BEAM | 30.65 | 4.59 | 관찰 | m15:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-DOS | 28.05 | 98.5 | 관찰 | h1:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-JUP | 27.66 | 331.0 | 관찰 | h1:relative_volume, h4:bb_squeeze_release | — |
| KRW-SAND | 25.22 | 46.4 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-SUI | 24.01 | 918.0 | 관찰 | h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-ENSO | 23.95 | 525.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-STX | 23.86 | 367.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-TAO | 23.30 | 250600.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-B3 | 22.66 | 0.594 | 관찰 | h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-XPL | 22.52 | 63.8 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CT | 22.41 | 179.0 | 관찰 | m15:btc_outperformance, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-UNI | 22.07 | 6650.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-BCH | 21.83 | 288600.0 | 관찰 | h1:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-NEAR | 21.57 | 4442.0 | 관찰 | h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-SOON, KRW-O, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-STX, KRW-SOON, KRW-NEAR
- 24시간 +10% 후보 KRW-STX, KRW-XPL, KRW-CT
- 24시간 +20% 후보 KRW-SOON, KRW-STX, KRW-CT
- 24시간 +30% 후보 KRW-SOON, KRW-O, KRW-CASHCAT
- 24시간 +50% 후보 KRW-O, KRW-PIEVERSE, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
