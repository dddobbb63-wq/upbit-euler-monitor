# Surge V2.0

- 완료 캔들 기준 2026-12-08T21:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 48개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PIEVERSE | 30.66 | 5665.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | market_alert:TRADING_VOLUME_SOARING |
| KRW-TRX | 24.84 | 364.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-NEAR | 24.34 | 3977.0 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-CT | 24.08 | 201.0 | 관찰 | h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-PEPE | 21.81 | 0.00503 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-HYPE | 19.08 | 80100.0 | 관찰 | h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-VVV | 16.61 | 30800.0 | 관찰 | h4:bb_squeeze_release | — |
| KRW-DOS | 16.46 | 71.4 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-STX | 15.67 | 289.0 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-SHIB | 15.29 | 0.00446 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-UNI | 14.91 | 5210.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume | long_trend:downtrend |
| KRW-BIGTIME | 14.78 | 5.97 | 관찰 | h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AXIS | 14.41 | 77.6 | 관찰 | h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-AAVE | 13.20 | 121000.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-USDT | 12.85 | 1350.0 | 관찰 | h1:bb_squeeze_release | trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PIEVERSE, KRW-ELSA, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-PEPE, KRW-CT, KRW-PIEVERSE
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-CT, KRW-PEPE
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-CT, KRW-PEPE
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-O, KRW-CT
- 24시간 +50% 후보 KRW-PIEVERSE, KRW-ALGO, KRW-ELSA
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
