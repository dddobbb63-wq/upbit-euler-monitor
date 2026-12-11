# Surge V2.0

- 완료 캔들 기준 2026-12-11T11:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 76개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-KAIA | 47.74 | 31.9 | 관찰 | m15:relative_volume, h1:relative_volume, h1:spring_reclaim, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-DOS | 44.44 | 75.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-SLX | 40.63 | 31.8 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-PONS | 40.03 | 162.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-DOT | 38.38 | 740.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PIEVERSE | 35.13 | 6215.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-CASHCAT | 33.89 | 71.8 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-CP | 31.64 | 5.58 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-USDC | 30.50 | 1355.0 | 관찰 | h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-ERA | 30.46 | 62.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-ARB | 29.09 | 132.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:spring_reclaim, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-POL | 28.79 | 84.2 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend |
| KRW-SAND | 27.89 | 38.1 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:spring_reclaim, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-USDT | 26.57 | 1355.0 | 관찰 | h4:btc_outperformance | trade_flow:missing |
| KRW-QUID | 26.44 | 49.4 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-KAIA, KRW-DOS
- 4시간 비용 차감 후 상승 후보 KRW-PIEVERSE, KRW-SLX, KRW-PONS
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-SLX, KRW-PONS
- 24시간 +20% 후보 KRW-PONS, KRW-PIEVERSE, KRW-CASHCAT
- 24시간 +30% 후보 KRW-PONS, KRW-PIEVERSE, KRW-CASHCAT
- 24시간 +50% 후보 KRW-PONS, KRW-CP, KRW-DOS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: KRW-PROS
- Low liquidity, negative CMF and missing flow remain explicit risks.
