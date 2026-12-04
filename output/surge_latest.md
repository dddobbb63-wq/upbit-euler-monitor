# Surge V2.0

- 완료 캔들 기준 2026-12-04T13:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 91개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-ALGO | 46.53 | 141.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-MEGA | 40.60 | 51.5 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-INJ | 35.00 | 8490.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-PIEVERSE | 33.33 | 3628.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-JUP | 33.05 | 309.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-LIT | 31.17 | 3352.0 | 관찰 | h1:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-USDT | 28.77 | 1363.0 | 관찰 | h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-TRX | 26.31 | 388.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDC | 26.09 | 1363.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | — |
| KRW-MOVE | 25.77 | 6.05 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-SOL | 25.71 | 89550.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:rsi_bullish_divergence, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-UNI | 24.94 | 5800.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:spring_reclaim, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-QUID | 24.45 | 49.7 | 관찰 | h4:btc_outperformance | long_trend:insufficient |
| KRW-ARB | 23.72 | 166.0 | 관찰 | h1:btc_outperformance, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-APT | 22.68 | 513.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:rsi_bullish_divergence, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ALGO, KRW-PIEVERSE, KRW-JUP
- 4시간 비용 차감 후 상승 후보 KRW-ALGO, KRW-USDT, KRW-PIEVERSE
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-ALGO, KRW-USDT
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-ALGO, KRW-INJ
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-ALGO, KRW-INJ
- 24시간 +50% 후보 KRW-PIEVERSE, KRW-ALGO, KRW-CASHCAT
- 장기 하락 후 급반등 후보 KRW-APT, KRW-XPL, KRW-ADA
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
