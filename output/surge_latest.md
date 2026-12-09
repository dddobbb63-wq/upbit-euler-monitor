# Surge V2.0

- 완료 캔들 기준 2026-12-09T08:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 68개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PONS | 54.76 | 160.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:insufficient |
| KRW-AXIS | 41.46 | 89.5 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-CASHCAT | 38.95 | 63.8 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-ONG | 38.41 | 64.2 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h4:breakout20, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-HYPE | 36.22 | 81600.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-DOS | 35.51 | 76.3 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-PEPE | 33.92 | 0.00495 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-GTC | 32.44 | 138.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-BTC | 32.07 | 65120000.0 | 관찰 | h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-ELSA | 30.22 | 142.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | — |
| KRW-ETH | 29.98 | 1944000.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim | long_trend:downtrend, trade_flow:missing |
| KRW-TRX | 28.98 | 364.0 | 관찰 | h1:relative_volume | long_trend:downtrend |
| KRW-CFG | 28.40 | 66.1 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-BARD | 24.49 | 77.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, m15:spring_reclaim, h1:relative_volume, h1:spring_reclaim | long_trend:downtrend, trade_flow:missing |
| KRW-BIRB | 23.87 | 80.2 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-AXIS, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-PONS, KRW-DOS, KRW-ELSA
- 24시간 +10% 후보 KRW-PONS, KRW-ELSA, KRW-AXIS
- 24시간 +20% 후보 KRW-PONS, KRW-AXIS, KRW-ELSA
- 24시간 +30% 후보 KRW-PONS, KRW-AXIS, KRW-ELSA
- 24시간 +50% 후보 KRW-AXIS, KRW-PONS, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
