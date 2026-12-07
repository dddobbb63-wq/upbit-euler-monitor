# Surge V2.0

- 완료 캔들 기준 2026-12-07T18:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 70개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PONS | 27.81 | 140.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-PROM | 24.58 | 6480.0 | 관찰 | m15:bb_squeeze_release, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-NCT | 23.26 | 8.73 | 관찰 | m15:bb_squeeze_release, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-PEPE | 20.68 | 0.00489 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-CT | 19.93 | 194.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance | long_trend:insufficient |
| KRW-XPL | 19.71 | 35.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-STX | 19.23 | 287.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend |
| KRW-TRX | 19.09 | 360.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PIEVERSE | 18.65 | 5130.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-VVV | 18.52 | 33020.0 | 관찰 | m15:btc_outperformance | — |
| KRW-LIT | 16.09 | 2601.0 | 관찰 | h4:relative_volume | long_trend:insufficient |
| KRW-MEGA | 15.15 | 54.0 | 관찰 | h1:btc_outperformance | long_trend:downtrend |
| KRW-USDC | 13.89 | 1351.0 | 관찰 | h4:relative_volume | trade_flow:missing |
| KRW-CASHCAT | 13.86 | 66.2 | 관찰 | h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-O | 13.77 | 1160.0 | 관찰 | — | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-PROM, KRW-PONS
- 4시간 비용 차감 후 상승 후보 KRW-PONS, KRW-CT, KRW-MEGA
- 24시간 +10% 후보 KRW-PONS, KRW-CT, KRW-VVV
- 24시간 +20% 후보 KRW-PONS, KRW-CT, KRW-O
- 24시간 +30% 후보 KRW-PONS, KRW-O, KRW-PIEVERSE
- 24시간 +50% 후보 KRW-O, KRW-PIEVERSE, KRW-NCT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
