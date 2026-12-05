# Surge V2.0

- 완료 캔들 기준 2026-12-05T09:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 108개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-VVV | 46.43 | 30690.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-CASHCAT | 38.95 | 64.1 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDC | 33.05 | 1375.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-ELSA | 30.07 | 114.0 | 관찰 | h1:btc_outperformance, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-POD | 29.23 | 417.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-LIT | 27.58 | 2907.0 | 관찰 | m15:relative_volume, h4:relative_volume | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-USDT | 26.44 | 1374.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-KITE | 23.38 | 137.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-CP | 22.58 | 5.59 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PIEVERSE | 21.03 | 3949.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-CT | 20.71 | 181.0 | 관찰 | h1:btc_outperformance, h4:spring_reclaim | long_trend:insufficient |
| KRW-ALGO | 20.24 | 137.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-PROM | 19.24 | 5165.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-DRV | 17.82 | 454.0 | 관찰 | h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-STX | 17.76 | 260.0 | 관찰 | h1:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-VVV, KRW-POD
- 4시간 비용 차감 후 상승 후보 KRW-ALGO, KRW-CT, KRW-VVV
- 24시간 +10% 후보 KRW-ELSA, KRW-CT, KRW-USDC
- 24시간 +20% 후보 KRW-CASHCAT, KRW-ELSA, KRW-CT
- 24시간 +30% 후보 KRW-CASHCAT, KRW-VVV, KRW-ELSA
- 24시간 +50% 후보 KRW-CASHCAT, KRW-VVV, KRW-LIT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
