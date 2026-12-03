# Surge V2.0

- 완료 캔들 기준 2026-12-03T19:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 86개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDC | 46.76 | 1369.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-USDT | 44.22 | 1368.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-ZK | 36.73 | 8.64 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-POD | 32.31 | 459.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-HYPE | 30.57 | 86450.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-KITE | 27.48 | 149.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-ARB | 25.40 | 158.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-O | 24.97 | 766.0 | 관찰 | m15:btc_outperformance, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-PROS | 24.37 | 806.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-AAVE | 22.85 | 122500.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CT | 22.68 | 190.0 | 관찰 | h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-VVV | 22.62 | 29930.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h1:verified_trade_buy_pressure | — |
| KRW-CAP | 22.38 | 124.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-CP | 21.72 | 7.43 | 관찰 | m15:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-XPL | 20.98 | 62.1 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-CT, KRW-POD
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-USDC, KRW-HYPE
- 24시간 +10% 후보 KRW-USDC, KRW-USDT, KRW-HYPE
- 24시간 +20% 후보 KRW-USDC, KRW-O, KRW-USDT
- 24시간 +30% 후보 KRW-O, KRW-CT, KRW-ZK
- 24시간 +50% 후보 KRW-PIEVERSE, KRW-O, KRW-POD
- 장기 하락 후 급반등 후보 KRW-BCH, KRW-ETC, KRW-SUI
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
