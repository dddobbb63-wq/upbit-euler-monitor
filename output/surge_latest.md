# Surge V2.0

- 완료 캔들 기준 2026-12-07T02:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 44개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-TRX | 26.85 | 360.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-AAVE | 26.49 | 119300.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SOL | 24.33 | 84500.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:spring_reclaim, h1:relative_volume | long_trend:downtrend |
| KRW-DATA | 24.16 | 74.1 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-XLM | 21.60 | 165.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume | long_trend:downtrend |
| KRW-O | 20.74 | 1144.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-WLD | 20.23 | 286.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-SHIB | 19.25 | 0.00445 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-USDT | 18.73 | 1366.0 | 관찰 | m15:relative_volume, h1:relative_volume | — |
| KRW-BIGTIME | 18.72 | 5.81 | 관찰 | m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 17.98 | 69.1 | 관찰 | h1:relative_volume | long_trend:insufficient |
| KRW-VVV | 17.73 | 32260.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:rsi_bullish_divergence | — |
| KRW-AXIS | 16.38 | 76.2 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-LIT | 15.48 | 2808.0 | 관찰 | h1:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-XRP | 15.46 | 1068.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-DATA, KRW-AXIS, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-AAVE, KRW-IRYS, KRW-SHIB
- 24시간 +10% 후보 KRW-AAVE, KRW-DATA, KRW-TRX
- 24시간 +20% 후보 KRW-DATA, KRW-AAVE, KRW-TRX
- 24시간 +30% 후보 KRW-DATA, KRW-AXIS, KRW-ALGO
- 24시간 +50% 후보 KRW-O, KRW-AXIS, KRW-ALGO
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
