# Surge V2.0

- 완료 캔들 기준 2026-12-01T08:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 81개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-GTC | 46.19 | 165.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-FOLD | 32.99 | 38.6 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-NEAR | 29.94 | 4357.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-QUID | 29.46 | 52.3 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-VVV | 29.32 | 34670.0 | 관찰 | h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-DRV | 28.68 | 545.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-HYPE | 28.03 | 92650.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-PROM | 26.85 | 5865.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-CASHCAT | 25.69 | 79.6 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-PENGU | 23.08 | 6.02 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-B3 | 22.51 | 0.58 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim | long_trend:downtrend |
| KRW-UNI | 22.33 | 6580.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ETH | 21.40 | 2281000.0 | 관찰 | h1:rsi_bullish_divergence, h4:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-AKT | 21.30 | 655.0 | 관찰 | h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-BTC | 20.96 | 81650000.0 | 관찰 | m15:bb_squeeze_release, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-GTC, KRW-PONS
- 4시간 비용 차감 후 상승 후보 KRW-NEAR, KRW-HYPE, KRW-CASHCAT
- 24시간 +10% 후보 KRW-NEAR, KRW-HYPE, KRW-DRV
- 24시간 +20% 후보 KRW-NEAR, KRW-CASHCAT, KRW-HYPE
- 24시간 +30% 후보 KRW-CASHCAT, KRW-ELSA, KRW-NEAR
- 24시간 +50% 후보 KRW-O, KRW-CASHCAT, KRW-GTC
- 장기 하락 후 급반등 후보 KRW-AKT
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
