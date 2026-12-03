# Surge V2.0

- 완료 캔들 기준 2026-12-03T09:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 78개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 50.72 | 1366.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | trade_flow:missing |
| KRW-PROS | 42.42 | 886.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-TRX | 40.02 | 393.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-CT | 38.19 | 186.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-AXIS | 38.10 | 97.5 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-HBAR | 35.90 | 66.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-PROM | 29.41 | 5615.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-NEAR | 28.62 | 4156.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-QUID | 24.04 | 48.7 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-ARB | 23.49 | 153.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PUFFER | 22.90 | 23.8 | 관찰 | h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-XPL | 21.85 | 61.1 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-CP | 21.61 | 7.69 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-BERA | 21.24 | 100.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-HYPE | 20.82 | 82550.0 | 관찰 | h1:relative_volume, h1:rsi_bullish_divergence, h4:relative_volume | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-PROS, KRW-PONS
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-CT, KRW-AXIS
- 24시간 +10% 후보 KRW-USDT, KRW-PROS, KRW-CT
- 24시간 +20% 후보 KRW-USDT, KRW-AXIS, KRW-PROS
- 24시간 +30% 후보 KRW-AXIS, KRW-PROS, KRW-O
- 24시간 +50% 후보 KRW-PONS, KRW-AXIS, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 KRW-XPL, KRW-HBAR
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-SIGN
- Timing unconfirmed: KRW-CARV
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
