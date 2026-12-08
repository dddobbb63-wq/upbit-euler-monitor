# Surge V2.0

- 완료 캔들 기준 2026-12-08T07:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 59개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-DOS | 46.03 | 74.6 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-AXIS | 37.64 | 81.6 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-SAHARA | 31.80 | 5.1 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PEPE | 28.05 | 0.0049 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-UP2 | 27.58 | 45.9 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-CT | 27.21 | 194.0 | 관찰 | m15:relative_volume, m15:breakout20, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-BCH | 27.04 | 251200.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AAVE | 25.58 | 116200.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-SANC | 25.51 | 66.6 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-BABY | 24.47 | 7.43 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim | long_trend:downtrend |
| KRW-CASHCAT | 23.45 | 66.9 | 관찰 | h4:relative_volume, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-USDT | 21.52 | 1350.0 | 관찰 | h1:rsi_bullish_divergence, h1:spring_reclaim | — |
| KRW-NCT | 19.05 | 8.65 | 관찰 | h4:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-ELSA | 18.94 | 140.0 | 관찰 | h1:relative_volume, h4:btc_outperformance | — |
| KRW-AVAX | 18.15 | 7660.0 | 관찰 | h1:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-DOS, KRW-AXIS, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-DOS, KRW-AXIS, KRW-CT
- 24시간 +10% 후보 KRW-DOS, KRW-AXIS, KRW-NEAR
- 24시간 +20% 후보 KRW-DOS, KRW-AXIS, KRW-UP2
- 24시간 +30% 후보 KRW-DOS, KRW-AXIS, KRW-UP2
- 24시간 +50% 후보 KRW-DOS, KRW-ELSA, KRW-UP2
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
