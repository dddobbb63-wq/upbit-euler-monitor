# Surge V2.0

- 완료 캔들 기준 2026-12-09T03:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 44개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PEPE | 36.17 | 0.00494 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-TRX | 31.72 | 362.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-CP | 26.79 | 6.28 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-STX | 21.35 | 276.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-USDT | 20.75 | 1349.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume | — |
| KRW-DOS | 20.68 | 74.9 | 관찰 | m15:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-NEAR | 18.59 | 3847.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-PIEVERSE | 17.51 | 5515.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-CT | 17.37 | 200.0 | 관찰 | h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-VVV | 16.69 | 30250.0 | 관찰 | h1:relative_volume | — |
| KRW-HYPE | 16.12 | 79100.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-O | 15.26 | 1153.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:spring_reclaim | long_trend:insufficient |
| KRW-UP2 | 15.23 | 49.5 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-AAVE | 10.52 | 118700.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-CASHCAT | 9.68 | 59.0 | 관찰 | — | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PIEVERSE, KRW-CP, KRW-PEPE
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-TRX, KRW-PIEVERSE
- 24시간 +10% 후보 KRW-TRX, KRW-CP, KRW-CT
- 24시간 +20% 후보 KRW-CP, KRW-PIEVERSE, KRW-CT
- 24시간 +30% 후보 KRW-CP, KRW-PIEVERSE, KRW-PEPE
- 24시간 +50% 후보 KRW-CP, KRW-PIEVERSE, KRW-ALGO
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
