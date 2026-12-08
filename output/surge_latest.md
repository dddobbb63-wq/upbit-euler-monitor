# Surge V2.0

- 완료 캔들 기준 2026-12-08T22:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 46개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-AXIS | 28.23 | 78.5 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-CT | 25.67 | 201.0 | 관찰 | h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-PIEVERSE | 22.35 | 5625.0 | 관찰 | h1:bb_squeeze_release, h4:btc_outperformance | market_alert:TRADING_VOLUME_SOARING |
| KRW-TRX | 22.28 | 364.0 | 관찰 | h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-META2 | 22.01 | 2646.0 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-WLD | 19.81 | 278.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-NEAR | 18.59 | 3987.0 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PEPE | 18.37 | 0.00502 | 관찰 | h4:btc_outperformance | long_trend:downtrend |
| KRW-VVV | 17.73 | 31180.0 | 관찰 | h4:bb_squeeze_release | — |
| KRW-STX | 16.75 | 288.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDT | 16.57 | 1350.0 | 관찰 | h1:spring_reclaim, h1:verified_trade_buy_pressure | — |
| KRW-BIGTIME | 14.34 | 6.05 | 관찰 | h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-AAVE | 14.17 | 120500.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-HYPE | 13.68 | 80700.0 | 관찰 | h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-DOS | 13.12 | 72.6 | 관찰 | m15:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-PIEVERSE, KRW-ALGO
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-PEPE, KRW-PIEVERSE
- 24시간 +10% 후보 KRW-CT, KRW-PEPE, KRW-PIEVERSE
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-CT, KRW-PEPE
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-AXIS, KRW-O
- 24시간 +50% 후보 KRW-AXIS, KRW-ALGO, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
