# Surge V2.0

- 완료 캔들 기준 2026-12-08T13:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 67개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-BIRB | 52.37 | 80.8 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-IN | 45.88 | 22.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-ELSA | 40.27 | 143.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume | — |
| KRW-IRYS | 34.42 | 17.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-O | 32.22 | 1188.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-VANA | 30.34 | 837.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-CASHCAT | 28.37 | 65.2 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-PEPE | 28.23 | 0.00497 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SAND | 28.08 | 39.6 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SANC | 24.13 | 66.6 | 관찰 | m15:relative_volume | long_trend:insufficient |
| KRW-SEI | 23.36 | 43.5 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-LIT | 23.28 | 2520.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:insufficient |
| KRW-APT | 22.92 | 490.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-NCT | 22.62 | 8.6 | 관찰 | m15:relative_volume, h1:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-KAIA | 22.56 | 32.2 | 관찰 | h1:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-BIRB, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-BIRB, KRW-CFG, KRW-PROM
- 24시간 +10% 후보 KRW-BIRB, KRW-IRYS, KRW-IN
- 24시간 +20% 후보 KRW-BIRB, KRW-IRYS, KRW-O
- 24시간 +30% 후보 KRW-BIRB, KRW-ELSA, KRW-O
- 24시간 +50% 후보 KRW-ELSA, KRW-CASHCAT, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
