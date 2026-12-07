# Surge V2.0

- 완료 캔들 기준 2026-12-07T19:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 63개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PROM | 22.58 | 6495.0 | 관찰 | h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-PEPE | 21.40 | 0.00491 | 관찰 | h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-NCT | 21.04 | 8.72 | 관찰 | h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-DOS | 20.19 | 68.5 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence | long_trend:insufficient |
| KRW-CASHCAT | 19.97 | 67.7 | 관찰 | h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-O | 19.54 | 1193.0 | 관찰 | m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-CT | 19.08 | 193.0 | 관찰 | h1:btc_outperformance | long_trend:insufficient |
| KRW-STX | 18.17 | 288.0 | 관찰 | h4:relative_volume | long_trend:downtrend |
| KRW-CAP | 18.05 | 116.0 | 관찰 | m15:relative_volume | long_trend:insufficient |
| KRW-UP2 | 17.99 | 43.8 | 관찰 | m15:breakout20, h1:breakout20, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-VVV | 17.71 | 33480.0 | 관찰 | m15:btc_outperformance | — |
| KRW-TRUMP | 16.00 | 1032.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDT | 16.00 | 1352.0 | 관찰 | m15:bb_squeeze_release, m15:spring_reclaim, h1:spring_reclaim | trade_flow:missing |
| KRW-TRX | 15.86 | 361.0 | 관찰 | — | long_trend:downtrend, trade_flow:missing |
| KRW-ERA | 15.47 | 68.8 | 관찰 | m15:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-PROM, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-O, KRW-VVV
- 24시간 +10% 후보 KRW-CT, KRW-O, KRW-VVV
- 24시간 +20% 후보 KRW-CT, KRW-O, KRW-VVV
- 24시간 +30% 후보 KRW-O, KRW-CT, KRW-VVV
- 24시간 +50% 후보 KRW-O, KRW-NCT, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
