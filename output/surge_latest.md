# Surge V2.0

- 완료 캔들 기준 2026-12-08T05:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 43개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-DOS | 38.40 | 72.8 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-ZKP | 37.28 | 31.9 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-ELSA | 26.36 | 138.0 | 관찰 | m15:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-USDT | 26.19 | 1351.0 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:verified_trade_buy_pressure | — |
| KRW-NEAR | 25.65 | 3968.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-BABY | 21.68 | 7.38 | 관찰 | m15:relative_volume, h1:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim | long_trend:downtrend |
| KRW-O | 20.15 | 1154.0 | 관찰 | m15:relative_volume | long_trend:insufficient |
| KRW-SAHARA | 18.88 | 5.0 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-AVAX | 17.64 | 7625.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SEI | 17.48 | 42.9 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-PEPE | 16.17 | 0.00485 | 관찰 | h4:btc_outperformance | long_trend:downtrend |
| KRW-STX | 15.35 | 289.0 | 관찰 | m15:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-SANC | 15.19 | 67.7 | 관찰 | h4:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-ETC | 15.16 | 6445.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-HYPE | 14.97 | 79850.0 | 관찰 | m15:breakout20, h1:btc_outperformance | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-ZKP, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-DOS, KRW-NEAR, KRW-ZKP
- 24시간 +10% 후보 KRW-DOS, KRW-NEAR, KRW-O
- 24시간 +20% 후보 KRW-DOS, KRW-O, KRW-NEAR
- 24시간 +30% 후보 KRW-DOS, KRW-O, KRW-ZKP
- 24시간 +50% 후보 KRW-ELSA, KRW-O, KRW-ZKP
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
