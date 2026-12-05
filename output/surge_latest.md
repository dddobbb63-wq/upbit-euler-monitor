# Surge V2.0

- 완료 캔들 기준 2026-12-05T10:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 105개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CASHCAT | 37.98 | 63.7 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDC | 32.99 | 1381.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-POD | 29.03 | 407.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-MEGA | 29.01 | 48.3 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-INJ | 28.94 | 6520.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:spring_reclaim, h4:relative_volume, h4:rsi_bullish_divergence | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-ELSA | 28.20 | 110.0 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-USDT | 25.67 | 1378.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-VVV | 25.16 | 31030.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-BIRB | 21.58 | 64.9 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-PROM | 21.52 | 5400.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-TRX | 21.44 | 355.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-CT | 21.08 | 179.0 | 관찰 | h1:btc_outperformance, h4:spring_reclaim | long_trend:insufficient |
| KRW-KITE | 20.57 | 135.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-SENT | 20.26 | 29.9 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance | trade_flow:missing |
| KRW-AKT | 20.16 | 515.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-ELSA, KRW-POD
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-ELSA, KRW-VVV
- 24시간 +10% 후보 KRW-ELSA, KRW-CT, KRW-USDC
- 24시간 +20% 후보 KRW-CASHCAT, KRW-ELSA, KRW-CT
- 24시간 +30% 후보 KRW-CASHCAT, KRW-ELSA, KRW-CT
- 24시간 +50% 후보 KRW-CASHCAT, KRW-INJ, KRW-POD
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
