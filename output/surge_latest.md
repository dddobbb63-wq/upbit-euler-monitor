# Surge V2.0

- 완료 캔들 기준 2026-12-12T04:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 43개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CASHCAT | 41.67 | 73.7 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-MPLX | 28.85 | 58.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-SYRUP | 27.59 | 95.4 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PIEVERSE | 25.88 | 6315.0 | 관찰 | h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-UNI | 24.34 | 5160.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:breakout20, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDT | 21.14 | 1352.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release | — |
| KRW-KITE | 19.76 | 102.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-NEAR | 16.94 | 3497.0 | 관찰 | m15:bb_squeeze_release, h1:rsi_bullish_divergence, h4:spring_reclaim | long_trend:downtrend |
| KRW-TRUMP | 16.24 | 1026.0 | 관찰 | m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SUI | 15.81 | 789.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release | long_trend:downtrend |
| KRW-TRX | 15.53 | 365.0 | 관찰 | h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-LINK | 14.22 | 9805.0 | 관찰 | h4:rsi_bullish_divergence, h4:spring_reclaim | long_trend:downtrend |
| KRW-VVV | 14.11 | 30190.0 | 관찰 | h1:rsi_bullish_divergence, h4:relative_volume | trade_flow:missing |
| KRW-SOL | 14.02 | 78200.0 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-WLD | 13.42 | 276.0 | 관찰 | — | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-MPLX, KRW-CASHCAT, KRW-AXIS
- 4시간 비용 차감 후 상승 후보 KRW-CASHCAT, KRW-PIEVERSE, KRW-ONG
- 24시간 +10% 후보 KRW-CASHCAT, KRW-PIEVERSE, KRW-MPLX
- 24시간 +20% 후보 KRW-CASHCAT, KRW-MPLX, KRW-PIEVERSE
- 24시간 +30% 후보 KRW-CASHCAT, KRW-MPLX, KRW-AXIS
- 24시간 +50% 후보 KRW-MPLX, KRW-KITE, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
