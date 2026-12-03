# Surge V2.0

- 완료 캔들 기준 2026-12-03T03:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 42개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-BIGTIME | 35.25 | 5.93 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance | long_trend:downtrend |
| KRW-VVV | 25.45 | 30960.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:spring_reclaim | — |
| KRW-BCH | 24.93 | 286500.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-PONS | 24.40 | 164.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-SLX | 23.44 | 39.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-USDT | 22.28 | 1343.0 | 관찰 | m15:relative_volume, h1:relative_volume | trade_flow:missing |
| KRW-PUFFER | 18.97 | 24.9 | 관찰 | h1:relative_volume, h1:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-NEAR | 18.46 | 4299.0 | 관찰 | m15:rsi_bullish_divergence, h4:relative_volume | long_trend:downtrend |
| KRW-SENT | 17.65 | 35.0 | 관찰 | h4:btc_outperformance | — |
| KRW-MMT | 16.46 | 156.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim | long_trend:downtrend |
| KRW-ENA | 16.18 | 143.0 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-ZRO | 13.82 | 1398.0 | 관찰 | m15:spring_reclaim, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-TRX | 13.21 | 390.0 | 관찰 | h1:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-KITE | 13.04 | 148.0 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-ELSA | 11.84 | 122.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:bb_squeeze_release | trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-BIGTIME, KRW-PIEVERSE, KRW-PONS
- 4시간 비용 차감 후 상승 후보 KRW-BIGTIME, KRW-PONS, KRW-SLX
- 24시간 +10% 후보 KRW-PONS, KRW-BIGTIME, KRW-PIEVERSE
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-PONS, KRW-BIGTIME
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-PONS, KRW-BIGTIME
- 24시간 +50% 후보 KRW-O, KRW-MMT, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-LAYER, KRW-ORCA, KRW-PRL, KRW-WCT
- Timing unconfirmed: KRW-STEEM, KRW-SIGN, KRW-TOKAMAK, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
