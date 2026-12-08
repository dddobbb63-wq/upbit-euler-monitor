# Surge V2.0

- 완료 캔들 기준 2026-12-08T06:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 52개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-DOS | 48.39 | 74.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-AXIS | 39.41 | 78.4 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-ZKP | 28.55 | 31.8 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-NCT | 26.29 | 8.63 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-NEAR | 26.20 | 3997.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-HYPE | 25.53 | 80400.0 | 관찰 | h1:relative_volume | long_trend:insufficient |
| KRW-ELSA | 24.29 | 141.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | — |
| KRW-AAVE | 24.15 | 116500.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-STX | 23.50 | 293.0 | 관찰 | m15:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SEI | 23.09 | 43.3 | 관찰 | h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-XRP | 22.66 | 1075.0 | 관찰 | m15:relative_volume, m15:breakout20 | long_trend:downtrend |
| KRW-BABY | 22.22 | 7.48 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PEPE | 21.84 | 0.00486 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-DATA | 20.00 | 73.1 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-USDT | 18.37 | 1351.0 | 관찰 | h1:rsi_bullish_divergence, h1:spring_reclaim | trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-DOS, KRW-HYPE
- 4시간 비용 차감 후 상승 후보 KRW-DOS, KRW-AXIS, KRW-NEAR
- 24시간 +10% 후보 KRW-DOS, KRW-AXIS, KRW-NEAR
- 24시간 +20% 후보 KRW-DOS, KRW-AXIS, KRW-NEAR
- 24시간 +30% 후보 KRW-DOS, KRW-AXIS, KRW-HYPE
- 24시간 +50% 후보 KRW-AXIS, KRW-ELSA, KRW-DOS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
