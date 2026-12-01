# Surge V2.0

- 완료 캔들 기준 2026-12-01T15:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 76개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-STX | 47.96 | 372.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PROS | 46.12 | 884.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | market_alert:TRADING_VOLUME_SOARING |
| KRW-BEAM | 43.87 | 4.55 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-HYPE | 42.33 | 93350.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:insufficient |
| KRW-XPL | 41.60 | 63.4 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-UNI | 37.16 | 6615.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-ENSO | 35.88 | 521.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-CT | 33.30 | 181.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:bb_squeeze_release, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-NEAR | 32.04 | 4311.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-VIRTUAL | 31.20 | 479.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-B3 | 30.73 | 0.592 | 관찰 | m15:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-BIRB | 29.83 | 77.0 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:breakout20, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-ADA | 28.19 | 201.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-ETH | 27.33 | 2280000.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-SHIB | 26.75 | 0.005 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-BEAM, KRW-PROS, KRW-HYPE
- 4시간 비용 차감 후 상승 후보 KRW-STX, KRW-HYPE, KRW-NEAR
- 24시간 +10% 후보 KRW-STX, KRW-HYPE, KRW-CT
- 24시간 +20% 후보 KRW-STX, KRW-HYPE, KRW-CT
- 24시간 +30% 후보 KRW-HYPE, KRW-STX, KRW-PROS
- 24시간 +50% 후보 KRW-O, KRW-HYPE, KRW-PROS
- 장기 하락 후 급반등 후보 KRW-XPL
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
