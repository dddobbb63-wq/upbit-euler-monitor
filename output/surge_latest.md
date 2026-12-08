# Surge V2.0

- 완료 캔들 기준 2026-12-08T15:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 82개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CT | 38.53 | 200.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-CFG | 36.29 | 63.9 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-IRYS | 34.93 | 17.1 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-GRVT | 33.91 | 164.0 | 관찰 | m15:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS, market_alert:TRADING_VOLUME_SOARING |
| KRW-AAVE | 33.28 | 123900.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 32.55 | 1351.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:rsi_bullish_divergence, h1:verified_trade_buy_pressure | — |
| KRW-SAND | 31.33 | 39.6 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-NEAR | 30.16 | 3952.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-QUID | 29.47 | 47.1 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-IN | 28.65 | 22.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-PRL | 28.20 | 76.2 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PROM | 27.87 | 6590.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-LIT | 26.94 | 2439.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:insufficient, trade_flow:missing |
| KRW-STX | 26.88 | 289.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-PONS | 25.47 | 146.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-CT, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-CFG, KRW-QUID
- 24시간 +10% 후보 KRW-AAVE, KRW-IRYS, KRW-CT
- 24시간 +20% 후보 KRW-IRYS, KRW-AAVE, KRW-CT
- 24시간 +30% 후보 KRW-IRYS, KRW-AAVE, KRW-CT
- 24시간 +50% 후보 KRW-CASHCAT, KRW-ELSA, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
