# Surge V2.0

- 완료 캔들 기준 2026-12-08T18:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 62개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CT | 32.61 | 201.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-SANC | 31.07 | 67.5 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PEPE | 27.66 | 0.00507 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRX | 25.40 | 361.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-CP | 23.98 | 5.94 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-O | 23.61 | 1189.0 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-GRVT | 23.48 | 163.0 | 관찰 | h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS, market_alert:TRADING_VOLUME_SOARING |
| KRW-LIT | 23.39 | 2555.0 | 관찰 | m15:rsi_bullish_divergence, m15:btc_outperformance, h1:rsi_bullish_divergence, h1:spring_reclaim, h4:relative_volume, h4:spring_reclaim | long_trend:insufficient |
| KRW-NEAR | 23.34 | 4028.0 | 관찰 | m15:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 22.59 | 1348.0 | 관찰 | h1:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-AXIS | 22.31 | 75.4 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:spring_reclaim, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-DOS | 17.83 | 72.3 | 관찰 | m15:spring_reclaim, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-INJ | 17.60 | 6865.0 | 관찰 | m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:spring_reclaim, h4:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-VVV | 16.39 | 31020.0 | 관찰 | m15:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release | trade_flow:missing |
| KRW-AAVE | 15.63 | 123500.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-SANC, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-PEPE, KRW-O
- 24시간 +10% 후보 KRW-CT, KRW-PEPE, KRW-O
- 24시간 +20% 후보 KRW-CT, KRW-O, KRW-PEPE
- 24시간 +30% 후보 KRW-CT, KRW-O, KRW-CP
- 24시간 +50% 후보 KRW-CP, KRW-GRVT, KRW-SANC
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
