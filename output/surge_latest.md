# Surge V2.0

- 완료 캔들 기준 2026-12-11T15:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 78개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDC | 42.01 | 1358.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-USDT | 39.48 | 1356.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-PIEVERSE | 36.29 | 6270.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-AVNT | 31.99 | 71.9 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-MOVE | 29.59 | 5.08 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-ZK | 29.04 | 7.97 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-ELSA | 28.57 | 147.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-ALGO | 27.93 | 138.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOT | 27.33 | 743.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-QUID | 27.28 | 49.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-PONS | 25.42 | 159.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-DOS | 25.07 | 74.3 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-O | 24.39 | 875.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-TREE | 24.07 | 28.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-KITE | 23.80 | 129.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-O, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-PIEVERSE, KRW-USDT, KRW-USDC
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-USDT, KRW-PONS
- 24시간 +20% 후보 KRW-PONS, KRW-PIEVERSE, KRW-ELSA
- 24시간 +30% 후보 KRW-PONS, KRW-PIEVERSE, KRW-ELSA
- 24시간 +50% 후보 KRW-PONS, KRW-KITE, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: KRW-PROS
- Low liquidity, negative CMF and missing flow remain explicit risks.
