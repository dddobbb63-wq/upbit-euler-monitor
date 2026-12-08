# Surge V2.0

- 완료 캔들 기준 2026-12-08T04:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 44개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-DOS | 37.20 | 71.3 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-ZKP | 33.76 | 31.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-BABY | 33.20 | 7.43 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-BARD | 25.81 | 80.1 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-O | 24.22 | 1177.0 | 관찰 | m15:btc_outperformance | long_trend:insufficient |
| KRW-USDT | 21.21 | 1350.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:rsi_bullish_divergence | — |
| KRW-ARB | 19.86 | 143.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-NEAR | 18.42 | 3931.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-SANC | 18.23 | 67.5 | 관찰 | h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-MMT | 16.02 | 140.0 | 관찰 | m15:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-HYPE | 14.70 | 79200.0 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient |
| KRW-PEPE | 14.58 | 0.00486 | 관찰 | h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-SEI | 14.22 | 42.3 | 관찰 | m15:btc_outperformance, h1:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-SAHARA | 13.35 | 4.98 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-ELSA | 13.28 | 138.0 | 관찰 | h4:btc_outperformance | — |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ZKP, KRW-O, KRW-DOS
- 4시간 비용 차감 후 상승 후보 KRW-NEAR, KRW-DOS, KRW-O
- 24시간 +10% 후보 KRW-DOS, KRW-NEAR, KRW-O
- 24시간 +20% 후보 KRW-DOS, KRW-O, KRW-NEAR
- 24시간 +30% 후보 KRW-DOS, KRW-O, KRW-SANC
- 24시간 +50% 후보 KRW-O, KRW-ELSA, KRW-ZKP
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
