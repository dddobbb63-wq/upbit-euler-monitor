# Surge V2.0

- 완료 캔들 기준 2026-12-04T21:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 78개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 40.01 | 1373.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | trade_flow:missing |
| KRW-POL | 31.04 | 90.4 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-AXIS | 30.06 | 91.1 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:spring_reclaim, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-XPL | 29.70 | 62.8 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-ARB | 27.97 | 164.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-HYPE | 27.56 | 85800.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-PROM | 26.34 | 5380.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-PIEVERSE | 23.74 | 3922.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-LINK | 21.27 | 11090.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:spring_reclaim, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-ALGO | 21.15 | 131.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-ADA | 20.81 | 183.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-AI | 20.52 | 16.3 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CASHCAT | 19.98 | 61.4 | 관찰 | m15:spring_reclaim, h1:relative_volume, h1:bb_squeeze_release, h1:spring_reclaim | long_trend:insufficient |
| KRW-PROS | 19.39 | 817.0 | 관찰 | m15:relative_volume, h4:spring_reclaim, h4:btc_outperformance | trade_flow:missing |
| KRW-BTC | 19.22 | 66226000.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-CASHCAT, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-PIEVERSE, KRW-ARB
- 24시간 +10% 후보 KRW-USDT, KRW-PIEVERSE, KRW-PROM
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-USDT, KRW-HYPE
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-O, KRW-HYPE
- 24시간 +50% 후보 KRW-CASHCAT, KRW-O, KRW-SANC
- 장기 하락 후 급반등 후보 KRW-XPL
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-WIF
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
