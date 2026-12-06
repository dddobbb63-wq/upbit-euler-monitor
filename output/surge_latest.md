# Surge V2.0

- 완료 캔들 기준 2026-12-06T17:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 55개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-QUID | 34.37 | 45.3 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient |
| KRW-POD | 29.26 | 413.0 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient |
| KRW-TRX | 28.13 | 362.0 | 관찰 | h1:breakout20, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-DOS | 27.14 | 69.0 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-POL | 26.63 | 85.1 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-ETC | 23.10 | 6305.0 | 관찰 | m15:btc_outperformance, h1:breakout20, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-KITE | 22.86 | 129.0 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-ALGO | 22.69 | 183.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-KAIA | 22.25 | 33.4 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-LINK | 21.39 | 10350.0 | 관찰 | h1:bb_squeeze_release, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-O | 20.64 | 1186.0 | 관찰 | h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-AVAX | 18.41 | 7770.0 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend |
| KRW-ETH | 18.17 | 1968000.0 | 관찰 | h4:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-MMT | 17.57 | 137.0 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-SANC | 17.28 | 64.9 | 관찰 | h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-ALGO, KRW-XPL
- 4시간 비용 차감 후 상승 후보 KRW-ALGO, KRW-TRX, KRW-O
- 24시간 +10% 후보 KRW-ALGO, KRW-TRX, KRW-O
- 24시간 +20% 후보 KRW-ALGO, KRW-O, KRW-SANC
- 24시간 +30% 후보 KRW-ALGO, KRW-O, KRW-SANC
- 24시간 +50% 후보 KRW-O, KRW-CASHCAT, KRW-XPL
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
