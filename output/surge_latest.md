# Surge V2.0

- 완료 캔들 기준 2026-12-11T03:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 42개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 38.86 | 1356.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-CAP | 33.06 | 137.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-CASHCAT | 32.58 | 70.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence | long_trend:insufficient |
| KRW-ALGO | 27.93 | 133.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 27.79 | 71.9 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-PIEVERSE | 22.56 | 5990.0 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-TRUST | 22.51 | 96.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-ONDO | 18.38 | 296.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-TRX | 16.43 | 364.0 | 관찰 | h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-PEPE | 15.97 | 0.00498 | 관찰 | h4:btc_outperformance | long_trend:downtrend |
| KRW-MPLX | 15.84 | 57.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-KITE | 14.68 | 158.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PONS | 12.69 | 145.0 | 관찰 | m15:rsi_bullish_divergence, h1:spring_reclaim, h4:relative_volume | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-VVV | 10.96 | 30690.0 | 관찰 | m15:spring_reclaim, h1:relative_volume | trade_flow:missing |
| KRW-TAO | 10.35 | 194800.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-TRUST, KRW-CAP
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-PIEVERSE, KRW-CAP
- 24시간 +10% 후보 KRW-USDT, KRW-PIEVERSE, KRW-CAP
- 24시간 +20% 후보 KRW-USDT, KRW-PIEVERSE, KRW-CAP
- 24시간 +30% 후보 KRW-CASHCAT, KRW-PIEVERSE, KRW-TRUST
- 24시간 +50% 후보 KRW-CASHCAT, KRW-TRUST, KRW-PONS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-PROS, KRW-TRUMP
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
