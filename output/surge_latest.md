# Surge V2.0

- 완료 캔들 기준 2026-12-09T22:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 58개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CP | 35.03 | 6.24 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-USDT | 31.01 | 1348.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | — |
| KRW-SANC | 30.11 | 71.0 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:breakout20, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-DOS | 29.79 | 78.4 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-ELSA | 29.48 | 143.0 | 관찰 | h4:btc_outperformance | — |
| KRW-STX | 28.75 | 290.0 | 관찰 | m15:btc_outperformance, h1:relative_volume | long_trend:downtrend |
| KRW-HBAR | 25.56 | 65.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence | long_trend:downtrend |
| KRW-TRX | 24.49 | 366.0 | 관찰 | — | long_trend:downtrend |
| KRW-HYPE | 23.93 | 85550.0 | 관찰 | m15:relative_volume | long_trend:insufficient |
| KRW-CT | 23.87 | 198.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PEPE | 22.74 | 0.00493 | 관찰 | m15:relative_volume, h1:spring_reclaim, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-LA | 22.65 | 41.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-BARD | 22.60 | 77.8 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-VVV | 21.88 | 32780.0 | 관찰 | h4:relative_volume, h1:verified_trade_buy_pressure | — |
| KRW-UNI | 19.07 | 5265.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CP, KRW-ELSA, KRW-CT
- 4시간 비용 차감 후 상승 후보 KRW-SANC, KRW-DOS, KRW-VVV
- 24시간 +10% 후보 KRW-HYPE, KRW-SANC, KRW-VVV
- 24시간 +20% 후보 KRW-SANC, KRW-VVV, KRW-HYPE
- 24시간 +30% 후보 KRW-CP, KRW-SANC, KRW-CT
- 24시간 +50% 후보 KRW-CP, KRW-CT, KRW-ELSA
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-GEOD, KRW-BEAM, KRW-BERA
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
