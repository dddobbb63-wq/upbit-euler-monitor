# Surge V2.0

- 완료 캔들 기준 2026-12-05T05:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 90개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-AKT | 38.12 | 525.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-POD | 35.03 | 422.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDC | 34.93 | 1378.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-USDT | 31.67 | 1378.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-LSK | 27.84 | 145.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence | long_trend:downtrend |
| KRW-VVV | 26.10 | 30710.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-PROM | 25.37 | 5060.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-CT | 24.00 | 178.0 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-INJ | 23.02 | 6890.0 | 관찰 | m15:rsi_bullish_divergence, h1:relative_volume, h1:spring_reclaim, h4:relative_volume, h4:rsi_bullish_divergence | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-DOS | 22.08 | 67.4 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-CASHCAT | 21.05 | 62.4 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-ELSA | 19.65 | 112.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-UNI | 18.22 | 5195.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS, trade_flow:missing |
| KRW-CFG | 17.69 | 53.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-QUID | 17.47 | 44.0 | 관찰 | m15:rsi_bullish_divergence, h1:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-POD, KRW-AKT, KRW-ELSA
- 4시간 비용 차감 후 상승 후보 KRW-USDC, KRW-USDT, KRW-CT
- 24시간 +10% 후보 KRW-USDC, KRW-CT, KRW-CASHCAT
- 24시간 +20% 후보 KRW-CASHCAT, KRW-CT, KRW-ELSA
- 24시간 +30% 후보 KRW-POD, KRW-CASHCAT, KRW-CT
- 24시간 +50% 후보 KRW-POD, KRW-CFG, KRW-DOS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
