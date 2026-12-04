# Surge V2.0

- 완료 캔들 기준 2026-12-04T14:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 94개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-MEGA | 38.30 | 51.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-QUID | 32.23 | 50.1 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-JUP | 31.49 | 308.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | — |
| KRW-INJ | 31.20 | 8470.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ARB | 30.86 | 162.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDC | 29.12 | 1364.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-PIEVERSE | 27.08 | 3708.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-USDT | 26.99 | 1363.0 | 관찰 | m15:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-PEPE | 26.77 | 0.00438 | 관찰 | m15:relative_volume, h1:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-POL | 26.37 | 91.1 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:spring_reclaim, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-TRX | 25.91 | 386.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CASHCAT | 25.85 | 66.4 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-AVAX | 24.11 | 8230.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-MOVE | 23.16 | 6.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-AXIS | 21.56 | 90.6 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-JUP, KRW-CASHCAT, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-PIEVERSE, KRW-TRX
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-PROS, KRW-USDT
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-PROS, KRW-CASHCAT
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-CASHCAT, KRW-PROS
- 24시간 +50% 후보 KRW-CASHCAT, KRW-POD, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
