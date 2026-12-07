# Surge V2.0

- 완료 캔들 기준 2026-12-07T15:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 91개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-BERA | 36.81 | 89.3 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-O | 34.62 | 1188.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-PEPE | 29.77 | 0.00499 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-UP2 | 29.30 | 42.8 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-BARD | 26.26 | 80.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-AKT | 23.60 | 543.0 | 관찰 | m15:rsi_bullish_divergence, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-MEGA | 22.09 | 54.2 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PROM | 20.18 | 6395.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-CT | 19.00 | 190.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-2Z | 18.49 | 17.8 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-KITE | 18.31 | 128.0 | 관찰 | h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-PONS | 18.12 | 137.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PROS | 17.93 | 779.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | — |
| KRW-NCT | 16.99 | 8.67 | 관찰 | m15:spring_reclaim, h1:bb_squeeze_release, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-LIT | 16.79 | 2602.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-AKT, KRW-BERA
- 4시간 비용 차감 후 상승 후보 KRW-O, KRW-PONS, KRW-CT
- 24시간 +10% 후보 KRW-O, KRW-CT, KRW-PONS
- 24시간 +20% 후보 KRW-O, KRW-PONS, KRW-CT
- 24시간 +30% 후보 KRW-O, KRW-PONS, KRW-CT
- 24시간 +50% 후보 KRW-O, KRW-NCT, KRW-PROS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
