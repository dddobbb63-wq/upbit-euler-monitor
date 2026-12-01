# Surge V2.0

- 완료 캔들 기준 2026-12-01T13:00:00+00:00
- 신규 신호 1개 / 분석 대상 301개 / 적격 82개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-STX | 55.39 | 371.0 | 탐지 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-HYPE | 48.93 | 93400.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:breakout20, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PONS | 47.71 | 163.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-BIRB | 45.83 | 76.2 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ZRO | 35.73 | 1545.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-ENSO | 35.08 | 520.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-KAIA | 34.37 | 38.2 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-ONDO | 33.81 | 385.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:breakout20, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SOL | 32.79 | 98450.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-GTC | 30.74 | 165.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-ENA | 30.55 | 146.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AXS | 30.13 | 878.0 | 관찰 | m15:relative_volume, m15:breakout20, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-POL | 28.60 | 101.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-QUID | 28.44 | 53.0 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-AI | 28.06 | 20.5 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, h1:relative_volume, h1:rsi_bullish_divergence, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-HYPE, KRW-BERA
- 4시간 비용 차감 후 상승 후보 KRW-HYPE, KRW-STX, KRW-NEAR
- 24시간 +10% 후보 KRW-HYPE, KRW-STX, KRW-PONS
- 24시간 +20% 후보 KRW-HYPE, KRW-STX, KRW-PONS
- 24시간 +30% 후보 KRW-HYPE, KRW-PONS, KRW-STX
- 24시간 +50% 후보 KRW-PONS, KRW-RE, KRW-BERA
- 장기 하락 후 급반등 후보 KRW-XPL, KRW-POL
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
