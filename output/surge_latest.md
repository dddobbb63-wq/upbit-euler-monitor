# Surge V2.0

- 완료 캔들 기준 2026-12-06T02:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 51개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-SOL | 32.96 | 81450.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-TAO | 28.76 | 202800.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-BIGTIME | 27.92 | 6.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-USDT | 26.76 | 1383.0 | 관찰 | h1:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-SAND | 26.60 | 37.7 | 관찰 | m15:relative_volume, h1:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 25.08 | 66.1 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-STX | 24.03 | 259.0 | 관찰 | h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-DATA | 22.51 | 69.7 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:spring_reclaim | long_trend:downtrend |
| KRW-XRP | 20.96 | 1029.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-O | 20.79 | 1154.0 | 관찰 | m15:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-SAHARA | 20.48 | 4.9 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-TRX | 20.13 | 355.0 | 관찰 | h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-UNI | 19.89 | 5230.0 | 관찰 | h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-ETC | 19.56 | 5990.0 | 관찰 | m15:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-SUI | 19.56 | 785.0 | 관찰 | h1:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-BIGTIME, KRW-AXIS, KRW-DOS
- 4시간 비용 차감 후 상승 후보 KRW-NEAR, KRW-HYPE, KRW-USDT
- 24시간 +10% 후보 KRW-NEAR, KRW-SOL, KRW-HYPE
- 24시간 +20% 후보 KRW-NEAR, KRW-AXIS, KRW-BIGTIME
- 24시간 +30% 후보 KRW-AXIS, KRW-BIGTIME, KRW-NEAR
- 24시간 +50% 후보 KRW-BIGTIME, KRW-AXIS, KRW-CP
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
