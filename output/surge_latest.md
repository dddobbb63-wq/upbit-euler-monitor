# Surge V2.0

- 완료 캔들 기준 2026-12-04T19:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 81개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 53.80 | 1374.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | trade_flow:missing |
| KRW-ARB | 35.56 | 168.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-POL | 35.27 | 91.1 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-MEGA | 32.37 | 51.9 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-PROM | 29.23 | 5400.0 | 관찰 | m15:btc_outperformance, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-HYPE | 27.97 | 86600.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-PROS | 22.43 | 846.0 | 관찰 | m15:btc_outperformance, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-BTC | 19.95 | 67582000.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-STX | 19.58 | 293.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-SOL | 19.52 | 85750.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:rsi_bullish_divergence, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-CP | 18.44 | 6.71 | 관찰 | m15:relative_volume | long_trend:insufficient |
| KRW-AXIS | 18.38 | 90.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:spring_reclaim | long_trend:insufficient |
| KRW-SANC | 18.26 | 73.1 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-XPL | 17.95 | 62.9 | 관찰 | m15:rsi_bullish_divergence, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-PEPE | 16.19 | 0.00431 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-HYPE, KRW-SANC, KRW-AXIS
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-ARB, KRW-PROM
- 24시간 +10% 후보 KRW-USDT, KRW-PROM, KRW-ARB
- 24시간 +20% 후보 KRW-USDT, KRW-PROM, KRW-SANC
- 24시간 +30% 후보 KRW-USDT, KRW-SANC, KRW-HYPE
- 24시간 +50% 후보 KRW-CASHCAT, KRW-SANC, KRW-HYPE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
