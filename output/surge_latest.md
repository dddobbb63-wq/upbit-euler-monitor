# Surge V2.0

- 완료 캔들 기준 2026-12-07T13:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 89개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PROM | 43.05 | 6490.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-PEPE | 32.84 | 0.00491 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-USDC | 27.89 | 1351.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume | — |
| KRW-DOS | 27.73 | 66.5 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-TRX | 26.70 | 360.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CAP | 25.01 | 113.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume | long_trend:insufficient |
| KRW-LIT | 24.82 | 2601.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-STX | 24.69 | 287.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-HYPE | 24.45 | 80000.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-CHIP | 24.34 | 27.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume | long_trend:downtrend |
| KRW-XLM | 23.45 | 165.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-PROS | 23.12 | 766.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | — |
| KRW-CT | 22.75 | 185.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume | long_trend:insufficient |
| KRW-ME | 22.15 | 37.3 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-POD | 21.82 | 390.0 | 관찰 | m15:relative_volume, m15:btc_outperformance | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PROM, KRW-CT, KRW-AXIS
- 4시간 비용 차감 후 상승 후보 KRW-PROM, KRW-PONS, KRW-XLM
- 24시간 +10% 후보 KRW-PROM, KRW-PONS, KRW-VVV
- 24시간 +20% 후보 KRW-PROM, KRW-PONS, KRW-CT
- 24시간 +30% 후보 KRW-PROM, KRW-O, KRW-PONS
- 24시간 +50% 후보 KRW-PROM, KRW-AXIS, KRW-ALGO
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
