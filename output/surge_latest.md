# Surge V2.0

- 완료 캔들 기준 2026-12-09T01:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 44개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CP | 43.50 | 6.14 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-USDT | 38.04 | 1350.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:verified_trade_buy_pressure | — |
| KRW-CT | 38.00 | 201.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-UP2 | 34.20 | 50.6 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-DOS | 33.74 | 74.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-META2 | 29.51 | 2630.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-PEPE | 27.85 | 0.00502 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-TRX | 27.27 | 363.0 | 관찰 | h1:breakout20, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PIEVERSE | 26.39 | 5545.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-VVV | 22.67 | 30700.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:verified_trade_buy_pressure | — |
| KRW-CHIP | 21.01 | 26.3 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h1:spring_reclaim | long_trend:downtrend |
| KRW-BIGTIME | 20.93 | 5.88 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-MOVE | 19.65 | 5.01 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-XLM | 18.71 | 165.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-HYPE | 18.57 | 80250.0 | 관찰 | h1:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CP, KRW-PIEVERSE, KRW-UP2
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-TRX, KRW-PEPE
- 24시간 +10% 후보 KRW-CT, KRW-TRX, KRW-PIEVERSE
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-CT, KRW-CP
- 24시간 +30% 후보 KRW-CP, KRW-PIEVERSE, KRW-CT
- 24시간 +50% 후보 KRW-CP, KRW-PIEVERSE, KRW-UP2
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
