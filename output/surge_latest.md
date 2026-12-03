# Surge V2.0

- 완료 캔들 기준 2026-12-03T11:00:00+00:00
- 신규 신호 1개 / 분석 대상 303개 / 적격 85개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDC | 56.02 | 1370.0 | 탐지 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-USDT | 54.28 | 1366.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | trade_flow:missing |
| KRW-TRX | 41.63 | 391.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-NEAR | 41.48 | 4270.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-AXIS | 38.73 | 96.3 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-O | 37.27 | 692.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:spring_reclaim | long_trend:insufficient |
| KRW-ELSA | 33.38 | 119.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:spring_reclaim, h1:btc_outperformance | — |
| KRW-STX | 32.08 | 322.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim | long_trend:downtrend |
| KRW-DOS | 29.61 | 86.6 | 관찰 | m15:relative_volume, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h4:relative_volume, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-PROS | 28.43 | 849.0 | 관찰 | m15:rsi_bullish_divergence, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-KAIA | 27.40 | 36.2 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-ONDO | 27.16 | 353.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-QUID | 27.05 | 48.5 | 관찰 | m15:rsi_bullish_divergence, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-UNI | 26.58 | 6015.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-CT | 26.49 | 193.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-O, KRW-NEAR
- 4시간 비용 차감 후 상승 후보 KRW-USDC, KRW-USDT, KRW-CT
- 24시간 +10% 후보 KRW-USDC, KRW-USDT, KRW-O
- 24시간 +20% 후보 KRW-USDC, KRW-USDT, KRW-O
- 24시간 +30% 후보 KRW-O, KRW-ELSA, KRW-USDC
- 24시간 +50% 후보 KRW-ELSA, KRW-O, KRW-PONS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-SIGN
- Timing unconfirmed: KRW-CARV
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
