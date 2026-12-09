# Surge V2.0

- 완료 캔들 기준 2026-12-09T20:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 63개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CHIP | 26.44 | 26.9 | 관찰 | m15:btc_outperformance, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-BTC | 26.07 | 66839000.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-CASHCAT | 24.21 | 66.7 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-DOS | 24.07 | 77.4 | 관찰 | h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-PEPE | 21.68 | 0.00485 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:spring_reclaim | long_trend:downtrend |
| KRW-SANC | 21.12 | 69.6 | 관찰 | m15:btc_outperformance | long_trend:insufficient |
| KRW-ELSA | 21.07 | 142.0 | 관찰 | h4:btc_outperformance | — |
| KRW-TRX | 21.05 | 367.0 | 관찰 | h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDT | 20.62 | 1348.0 | 관찰 | — | — |
| KRW-AAVE | 20.40 | 121800.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-VVV | 19.75 | 31970.0 | 관찰 | h4:relative_volume | — |
| KRW-NEAR | 18.54 | 3695.0 | 관찰 | h1:relative_volume, h1:spring_reclaim, h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-AVAX | 18.36 | 7675.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-ETH | 17.82 | 1998000.0 | 관찰 | h1:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-HYPE | 16.66 | 83900.0 | 관찰 | h1:relative_volume | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-CP, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-DOS, KRW-VVV, KRW-PIEVERSE
- 24시간 +10% 후보 KRW-VVV, KRW-PIEVERSE, KRW-CASHCAT
- 24시간 +20% 후보 KRW-CASHCAT, KRW-VVV, KRW-PIEVERSE
- 24시간 +30% 후보 KRW-CASHCAT, KRW-PIEVERSE, KRW-VVV
- 24시간 +50% 후보 KRW-CP, KRW-TRUST, KRW-ELSA
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BEAM, KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
