# Surge V2.0

- 완료 캔들 기준 2026-12-05T21:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 65개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PIEVERSE | 34.65 | 4261.0 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:breakout20, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-PROM | 31.66 | 5420.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-LIT | 29.16 | 2901.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-GTC | 27.00 | 133.0 | 관찰 | m15:relative_volume, h1:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-PEPE | 26.40 | 0.00414 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDT | 24.88 | 1378.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-SOON | 24.13 | 295.0 | 관찰 | h1:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SANC | 24.12 | 64.6 | 관찰 | m15:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-CT | 23.49 | 195.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-VVV | 22.61 | 32780.0 | 관찰 | h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | — |
| KRW-CAP | 21.03 | 118.0 | 관찰 | m15:rsi_bullish_divergence, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PYTH | 18.91 | 54.4 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-STX | 18.07 | 259.0 | 관찰 | h1:rsi_bullish_divergence, h4:spring_reclaim | long_trend:downtrend, trade_flow:missing |
| KRW-XLM | 17.74 | 153.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-HYPE | 17.16 | 83050.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-SANC, KRW-PROM, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-PIEVERSE, KRW-VVV
- 24시간 +10% 후보 KRW-CT, KRW-PIEVERSE, KRW-VVV
- 24시간 +20% 후보 KRW-CT, KRW-PIEVERSE, KRW-PROM
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-PROM, KRW-CT
- 24시간 +50% 후보 KRW-SANC, KRW-LIT, KRW-CFG
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
