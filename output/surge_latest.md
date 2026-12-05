# Surge V2.0

- 완료 캔들 기준 2026-12-05T20:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 78개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CPOOL | 30.42 | 19.5 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PROM | 29.71 | 5395.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-CAP | 24.04 | 117.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:spring_reclaim, h1:rsi_bullish_divergence, h1:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-LIT | 23.84 | 2869.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-VVV | 23.79 | 32050.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | — |
| KRW-USDT | 22.49 | 1378.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-CASHCAT | 22.21 | 63.3 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDC | 22.12 | 1380.0 | 관찰 | m15:spring_reclaim, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-TRX | 22.05 | 352.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-PEPE | 21.90 | 0.00413 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PROS | 20.06 | 759.0 | 관찰 | h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:spring_reclaim | — |
| KRW-ZK | 19.91 | 8.27 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-CT | 19.50 | 188.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-PIEVERSE | 18.35 | 4104.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | trade_flow:missing |
| KRW-BEAM | 17.01 | 4.21 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CPOOL, KRW-CASHCAT, KRW-CT
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-VVV, KRW-PROM
- 24시간 +10% 후보 KRW-CT, KRW-VVV, KRW-USDC
- 24시간 +20% 후보 KRW-CT, KRW-VVV, KRW-CASHCAT
- 24시간 +30% 후보 KRW-CASHCAT, KRW-CT, KRW-VVV
- 24시간 +50% 후보 KRW-CPOOL, KRW-CASHCAT, KRW-SANC
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
