# Surge V2.0

- 완료 캔들 기준 2026-12-03T12:00:00+00:00
- 신규 신호 3개 / 분석 대상 303개 / 적격 86개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDC | 64.58 | 1369.0 | 탐지 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-USDT | 59.80 | 1367.0 | 탐지 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | trade_flow:missing |
| KRW-XPL | 55.36 | 62.5 | 탐지 | m15:relative_volume, m15:breakout20, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-CT | 53.04 | 192.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-NEAR | 41.83 | 4273.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-QUID | 35.47 | 48.2 | 관찰 | m15:btc_outperformance, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-TRX | 35.04 | 390.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 31.64 | 85.7 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PROM | 31.25 | 5495.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-KAIA | 27.25 | 35.8 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-PONS | 26.96 | 136.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-PYTH | 26.73 | 59.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-NCT | 26.13 | 8.98 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-LINK | 25.54 | 11410.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-JTO | 24.51 | 285.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CT, KRW-QUID, KRW-DOS
- 4시간 비용 차감 후 상승 후보 KRW-USDC, KRW-USDT, KRW-CT
- 24시간 +10% 후보 KRW-USDC, KRW-USDT, KRW-CT
- 24시간 +20% 후보 KRW-USDC, KRW-USDT, KRW-CT
- 24시간 +30% 후보 KRW-USDC, KRW-CT, KRW-USDT
- 24시간 +50% 후보 KRW-PONS, KRW-CASHCAT, KRW-CT
- 장기 하락 후 급반등 후보 KRW-XPL
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: KRW-CKB
- Low liquidity, negative CMF and missing flow remain explicit risks.
