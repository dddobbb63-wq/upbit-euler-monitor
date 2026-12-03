# Surge V2.0

- 완료 캔들 기준 2026-12-03T21:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 76개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDC | 36.73 | 1363.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-USDT | 35.22 | 1360.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-POD | 28.64 | 464.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-NEAR | 27.08 | 4728.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-O | 25.99 | 792.0 | 관찰 | h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-ZK | 23.01 | 8.81 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-SOL | 22.70 | 94400.0 | 관찰 | m15:bb_squeeze_release, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-ARB | 22.39 | 164.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-CT | 21.80 | 195.0 | 관찰 | h1:rsi_bullish_divergence, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-HYPE | 21.35 | 88300.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-KITE | 20.11 | 148.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRX | 19.93 | 386.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:spring_reclaim, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-VVV | 19.65 | 31110.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | trade_flow:missing |
| KRW-ETH | 19.38 | 2228000.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-SUI | 18.66 | 893.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-POD, KRW-ELSA, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-USDC, KRW-NEAR
- 24시간 +10% 후보 KRW-USDC, KRW-USDT, KRW-NEAR
- 24시간 +20% 후보 KRW-O, KRW-NEAR, KRW-USDC
- 24시간 +30% 후보 KRW-O, KRW-NEAR, KRW-ELSA
- 24시간 +50% 후보 KRW-PIEVERSE, KRW-CASHCAT, KRW-O
- 장기 하락 후 급반등 후보 KRW-ADA, KRW-APT, KRW-SUI
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
