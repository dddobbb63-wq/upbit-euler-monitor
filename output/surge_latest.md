# Surge V2.0

- 완료 캔들 기준 2026-12-04T02:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 74개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-SANC | 34.37 | 83.8 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-BREV | 31.55 | 71.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-ARB | 31.18 | 163.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AXIS | 30.81 | 94.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-CT | 30.56 | 195.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-SUI | 28.96 | 892.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-PRL | 26.13 | 87.4 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 26.10 | 1359.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h4:btc_outperformance | — |
| KRW-PYTH | 25.28 | 62.5 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDC | 24.30 | 1361.0 | 관찰 | m15:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-VVV | 22.77 | 30330.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-PEPE | 22.53 | 0.0045 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-HYPE | 22.36 | 87650.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-PROS | 22.28 | 794.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, h1:relative_volume, h4:bb_squeeze_release | trade_flow:missing |
| KRW-ADA | 21.94 | 192.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-SANC, KRW-CT
- 4시간 비용 차감 후 상승 후보 KRW-HYPE, KRW-ARB, KRW-CT
- 24시간 +10% 후보 KRW-HYPE, KRW-AXIS, KRW-ARB
- 24시간 +20% 후보 KRW-SANC, KRW-AXIS, KRW-HYPE
- 24시간 +30% 후보 KRW-SANC, KRW-AXIS, KRW-CT
- 24시간 +50% 후보 KRW-SANC, KRW-AXIS, KRW-WLFI
- 장기 하락 후 급반등 후보 KRW-APT, KRW-ADA, KRW-SUI
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
