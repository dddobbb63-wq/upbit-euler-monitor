# Surge V2.0

- 완료 캔들 기준 2026-12-04T01:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 74개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CT | 39.85 | 197.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-AXIS | 39.07 | 95.9 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-BREV | 32.18 | 73.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-UNI | 32.16 | 6180.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-USDC | 32.00 | 1362.0 | 관찰 | m15:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-POL | 31.49 | 93.7 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-USDT | 28.49 | 1361.0 | 관찰 | m15:relative_volume, h4:btc_outperformance | — |
| KRW-HBAR | 27.15 | 69.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-O | 26.82 | 792.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-BCH | 24.00 | 283000.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-ARB | 23.82 | 164.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-DOS | 22.54 | 84.1 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-KITE | 22.50 | 144.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-PYTH | 21.75 | 62.9 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-SUI | 21.71 | 901.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-CT, KRW-BREV
- 4시간 비용 차감 후 상승 후보 KRW-O, KRW-HYPE, KRW-CT
- 24시간 +10% 후보 KRW-O, KRW-HYPE, KRW-ARB
- 24시간 +20% 후보 KRW-O, KRW-AXIS, KRW-CT
- 24시간 +30% 후보 KRW-AXIS, KRW-O, KRW-CT
- 24시간 +50% 후보 KRW-AXIS, KRW-ELSA, KRW-CT
- 장기 하락 후 급반등 후보 KRW-ADA, KRW-SUI, KRW-DOGE
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
