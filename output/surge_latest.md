# Surge V2.0

- 완료 캔들 기준 2026-12-07T17:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 81개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PIEVERSE | 26.65 | 5105.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-PONS | 25.82 | 139.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-AKT | 23.01 | 542.0 | 관찰 | m15:breakout20, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDC | 22.94 | 1351.0 | 관찰 | h1:relative_volume, h4:relative_volume | — |
| KRW-CT | 21.34 | 195.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:insufficient |
| KRW-PEPE | 21.25 | 0.00488 | 관찰 | m15:bb_squeeze_release, m15:rsi_bullish_divergence, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-XPL | 16.57 | 34.7 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim | long_trend:downtrend |
| KRW-PROM | 16.39 | 6480.0 | 관찰 | h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-CASHCAT | 14.22 | 66.6 | 관찰 | m15:rsi_bullish_divergence, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-SHIB | 14.03 | 0.00444 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-VVV | 13.55 | 33040.0 | 관찰 | h1:btc_outperformance | — |
| KRW-LIT | 13.52 | 2585.0 | 관찰 | h4:relative_volume | long_trend:insufficient |
| KRW-NCT | 13.45 | 8.72 | 관찰 | h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-SANC | 13.01 | 66.4 | 관찰 | — | long_trend:insufficient, trade_flow:missing |
| KRW-O | 12.67 | 1158.0 | 관찰 | — | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PIEVERSE, KRW-PROM, KRW-CT
- 4시간 비용 차감 후 상승 후보 KRW-PONS, KRW-CT, KRW-AKT
- 24시간 +10% 후보 KRW-PONS, KRW-CT, KRW-PIEVERSE
- 24시간 +20% 후보 KRW-PONS, KRW-PIEVERSE, KRW-CT
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-PONS, KRW-CT
- 24시간 +50% 후보 KRW-PIEVERSE, KRW-NCT, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
