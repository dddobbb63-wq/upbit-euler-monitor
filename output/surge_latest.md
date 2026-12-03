# Surge V2.0

- 완료 캔들 기준 2026-12-03T23:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 73개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-POD | 38.96 | 458.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-CT | 32.54 | 193.0 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-USDC | 28.19 | 1360.0 | 관찰 | h4:btc_outperformance | — |
| KRW-USDT | 26.12 | 1359.0 | 관찰 | h4:btc_outperformance | — |
| KRW-TRX | 25.59 | 384.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-ARB | 25.12 | 163.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PROS | 24.53 | 805.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-ZK | 24.06 | 8.68 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-HYPE | 23.22 | 88950.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-CASHCAT | 22.67 | 71.4 | 관찰 | m15:relative_volume, h1:btc_outperformance | long_trend:insufficient |
| KRW-OPG | 22.60 | 198.0 | 관찰 | m15:btc_outperformance, h1:spring_reclaim, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-STX | 21.69 | 332.0 | 관찰 | m15:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PEPE | 20.82 | 0.00452 | 관찰 | m15:bb_squeeze_release, m15:rsi_bullish_divergence, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-FIL | 20.03 | 681.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-SOL | 19.36 | 93800.0 | 관찰 | m15:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-POD, KRW-CT, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-HYPE, KRW-CT, KRW-ARB
- 24시간 +10% 후보 KRW-HYPE, KRW-POD, KRW-USDC
- 24시간 +20% 후보 KRW-POD, KRW-HYPE, KRW-CT
- 24시간 +30% 후보 KRW-POD, KRW-CASHCAT, KRW-CT
- 24시간 +50% 후보 KRW-POD, KRW-PIEVERSE, KRW-CASHCAT
- 장기 하락 후 급반등 후보 KRW-WLD, KRW-FIL, KRW-AXS
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
