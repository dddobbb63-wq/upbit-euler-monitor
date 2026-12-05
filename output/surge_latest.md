# Surge V2.0

- 완료 캔들 기준 2026-12-05T15:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 102개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-VVV | 40.48 | 31200.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | — |
| KRW-BEAM | 38.10 | 4.22 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-PROM | 28.74 | 5295.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-PEPE | 27.03 | 0.00385 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-ZK | 26.78 | 7.09 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CPOOL | 26.22 | 19.6 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-BIRB | 24.67 | 65.7 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-CT | 24.29 | 187.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-USDC | 23.63 | 1382.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-USDT | 23.37 | 1380.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | trade_flow:missing |
| KRW-CASHCAT | 22.68 | 61.8 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-HYPE | 22.49 | 78150.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:spring_reclaim, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-LIT | 17.86 | 2741.0 | 관찰 | m15:relative_volume, h1:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-POD | 16.22 | 379.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-KITE | 15.00 | 135.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ZK, KRW-BEAM, KRW-VVV
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-VVV, KRW-BEAM
- 24시간 +10% 후보 KRW-CT, KRW-VVV, KRW-PROM
- 24시간 +20% 후보 KRW-CT, KRW-VVV, KRW-BEAM
- 24시간 +30% 후보 KRW-VVV, KRW-CT, KRW-CASHCAT
- 24시간 +50% 후보 KRW-CPOOL, KRW-LIT, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
