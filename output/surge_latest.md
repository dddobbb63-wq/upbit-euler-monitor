# Surge V2.0

- 완료 캔들 기준 2026-12-04T23:00:00+00:00
- 신규 신호 1개 / 분석 대상 304개 / 적격 79개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 63.64 | 1384.0 | 탐지 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:btc_outperformance | trade_flow:missing |
| KRW-ELSA | 41.01 | 114.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance | — |
| KRW-PROM | 39.49 | 5080.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-VVV | 36.45 | 29880.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-HYPE | 36.13 | 84850.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-PIEVERSE | 31.83 | 3820.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-ALGO | 31.57 | 146.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-O | 30.30 | 816.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-CP | 29.74 | 5.59 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-ARB | 29.67 | 144.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-SANC | 29.44 | 75.1 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-NEAR | 29.16 | 4086.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-TRX | 28.67 | 367.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-CASHCAT | 28.18 | 60.2 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-POL | 28.00 | 84.2 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-SANC, KRW-ELSA, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-PIEVERSE, KRW-HYPE
- 24시간 +10% 후보 KRW-USDT, KRW-PIEVERSE, KRW-HYPE
- 24시간 +20% 후보 KRW-USDT, KRW-PIEVERSE, KRW-HYPE
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-SANC, KRW-O
- 24시간 +50% 후보 KRW-SANC, KRW-CASHCAT, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-WIF
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
