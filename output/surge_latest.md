# Surge V2.0

- 완료 캔들 기준 2026-12-08T16:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 79개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CT | 47.90 | 201.0 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-IN | 38.36 | 22.6 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-BIGTIME | 28.99 | 5.92 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 28.29 | 1352.0 | 관찰 | m15:btc_outperformance, h1:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-META2 | 27.23 | 2697.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-PEPE | 27.13 | 0.005 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-VANA | 26.96 | 838.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 25.73 | 74.4 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-GRVT | 24.89 | 162.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS, market_alert:TRADING_VOLUME_SOARING |
| KRW-O | 24.46 | 1187.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-SANC | 23.90 | 67.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-AAVE | 22.45 | 122700.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PONS | 21.71 | 146.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS, trade_flow:missing |
| KRW-PRL | 20.50 | 76.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-IRYS | 19.94 | 17.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CT, KRW-ELSA, KRW-IN
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-CFG, KRW-O
- 24시간 +10% 후보 KRW-CT, KRW-DOS, KRW-USDT
- 24시간 +20% 후보 KRW-CT, KRW-O, KRW-DOS
- 24시간 +30% 후보 KRW-CT, KRW-O, KRW-META2
- 24시간 +50% 후보 KRW-CP, KRW-GRVT, KRW-CT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
