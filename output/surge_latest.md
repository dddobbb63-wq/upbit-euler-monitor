# Surge V2.0

- 완료 캔들 기준 2026-12-04T20:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 77개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 44.89 | 1375.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-ARB | 38.67 | 167.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-PROM | 29.18 | 5385.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-CC | 26.32 | 95.8 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-POL | 23.47 | 90.8 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:spring_reclaim, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-PROS | 23.16 | 834.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-MON | 21.82 | 11.5 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-CP | 21.73 | 6.71 | 관찰 | m15:spring_reclaim, h1:relative_volume | long_trend:insufficient |
| KRW-PIEVERSE | 21.51 | 3812.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-HYPE | 21.31 | 86100.0 | 관찰 | m15:bb_squeeze_release, m15:rsi_bullish_divergence, m15:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-XPL | 20.53 | 63.3 | 관찰 | m15:bb_squeeze_release, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-SOL | 19.70 | 85050.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h1:rsi_bullish_divergence, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-BTC | 19.59 | 66705000.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-SANC | 19.18 | 73.6 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-CASHCAT | 18.06 | 62.9 | 관찰 | m15:btc_outperformance, h1:btc_outperformance | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-SANC, KRW-MON, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-PIEVERSE, KRW-ARB
- 24시간 +10% 후보 KRW-USDT, KRW-PIEVERSE, KRW-PROM
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-USDT, KRW-SANC
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-SANC, KRW-USDT
- 24시간 +50% 후보 KRW-CASHCAT, KRW-SANC, KRW-CP
- 장기 하락 후 급반등 후보 KRW-XPL
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-WIF
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
