# Surge V2.0

- 완료 캔들 기준 2026-12-01T19:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 48개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-BEAM | 26.34 | 4.5 | 관찰 | h4:relative_volume, h4:rsi_bullish_divergence | market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-ADA | 25.41 | 202.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:rsi_bullish_divergence, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SUI | 25.01 | 913.0 | 관찰 | m15:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-KITE | 24.84 | 154.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:spring_reclaim | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-SOL | 24.05 | 99000.0 | 관찰 | m15:bb_squeeze_release, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-HYPE | 24.01 | 92550.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-TAO | 24.01 | 250600.0 | 관찰 | m15:breakout20, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ERA | 23.24 | 82.2 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-XRP | 23.06 | 1286.0 | 관찰 | m15:bb_squeeze_release, h1:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AVAX | 22.74 | 8865.0 | 관찰 | m15:relative_volume, h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-STX | 22.42 | 363.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-SOON | 22.04 | 361.0 | 관찰 | m15:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-WLD | 21.32 | 335.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-DOS | 20.72 | 98.0 | 관찰 | h4:btc_outperformance | long_trend:insufficient |
| KRW-BCH | 19.34 | 287500.0 | 관찰 | m15:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-O, KRW-KITE
- 4시간 비용 차감 후 상승 후보 KRW-SOON, KRW-TAO, KRW-ADA
- 24시간 +10% 후보 KRW-HYPE, KRW-STX, KRW-TAO
- 24시간 +20% 후보 KRW-HYPE, KRW-DOS, KRW-BEAM
- 24시간 +30% 후보 KRW-O, KRW-CASHCAT, KRW-DOS
- 24시간 +50% 후보 KRW-CASHCAT, KRW-O, KRW-ELSA
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
