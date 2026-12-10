# Surge V2.0

- 완료 캔들 기준 2026-12-10T21:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 41개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CAP | 43.29 | 136.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-USDT | 40.08 | 1359.0 | 관찰 | m15:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-PEPE | 29.02 | 0.00493 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-ALGO | 22.70 | 139.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRUST | 22.03 | 103.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-JTO | 20.12 | 214.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-ORCA | 20.11 | 1366.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-TRX | 19.74 | 367.0 | 관찰 | h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-PIEVERSE | 19.21 | 5950.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-O | 18.80 | 889.0 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim | long_trend:insufficient |
| KRW-AXIS | 18.55 | 87.3 | 관찰 | h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-ONDO | 18.31 | 304.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-DOS | 16.70 | 74.3 | 관찰 | m15:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:insufficient, trade_flow:missing |
| KRW-XRP | 16.38 | 1073.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-NEAR | 16.16 | 3609.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CAP, KRW-PIEVERSE, KRW-TRUST
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-CAP, KRW-ALGO
- 24시간 +10% 후보 KRW-CAP, KRW-USDT, KRW-ALGO
- 24시간 +20% 후보 KRW-CAP, KRW-ALGO, KRW-USDT
- 24시간 +30% 후보 KRW-CAP, KRW-PIEVERSE, KRW-ALGO
- 24시간 +50% 후보 KRW-O, KRW-PONS, KRW-TRUST
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA, KRW-LINEA
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
