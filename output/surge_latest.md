# Surge V2.0

- 완료 캔들 기준 2026-12-10T19:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 48개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 51.42 | 1357.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:breakout20, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-USDC | 46.72 | 1357.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-CAP | 31.97 | 135.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-LIT | 30.97 | 2699.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-TRX | 28.05 | 366.0 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ALGO | 25.90 | 134.0 | 관찰 | m15:btc_outperformance, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-JTO | 21.96 | 218.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-AXIS | 21.40 | 87.1 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-AAVE | 21.19 | 126300.0 | 관찰 | m15:relative_volume, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PIEVERSE | 19.76 | 5895.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-TRUST | 18.33 | 105.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-DOS | 17.24 | 73.7 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence | long_trend:insufficient |
| KRW-ORCA | 16.13 | 1366.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-PRL | 15.97 | 74.8 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-VVV | 15.68 | 33170.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CAP, KRW-AXIS, KRW-TRUST
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-CAP, KRW-USDC
- 24시간 +10% 후보 KRW-USDT, KRW-CAP, KRW-USDC
- 24시간 +20% 후보 KRW-USDT, KRW-CAP, KRW-ALGO
- 24시간 +30% 후보 KRW-CAP, KRW-USDT, KRW-TRUST
- 24시간 +50% 후보 KRW-PONS, KRW-CASHCAT, KRW-TRUST
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA, KRW-LINEA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
