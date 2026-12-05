# Surge V2.0

- 완료 캔들 기준 2026-12-05T08:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 102개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-POD | 33.15 | 411.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDC | 32.51 | 1378.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-VVV | 30.72 | 31220.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-ELSA | 29.20 | 115.0 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-CFG | 26.90 | 54.3 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-BMT | 26.68 | 17.7 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-USDT | 24.71 | 1376.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-CC | 23.38 | 94.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CT | 22.24 | 182.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:spring_reclaim | long_trend:insufficient |
| KRW-DOOD | 21.19 | 1.41 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CASHCAT | 20.75 | 64.8 | 관찰 | h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-QUID | 19.94 | 44.4 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:insufficient |
| KRW-DRV | 19.26 | 453.0 | 관찰 | m15:btc_outperformance, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-KITE | 17.87 | 137.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-TRX | 17.86 | 357.0 | 관찰 | m15:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-POD, KRW-ELSA, KRW-CT
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-VVV, KRW-ELSA
- 24시간 +10% 후보 KRW-USDC, KRW-ELSA, KRW-CT
- 24시간 +20% 후보 KRW-ELSA, KRW-CT, KRW-CASHCAT
- 24시간 +30% 후보 KRW-POD, KRW-CASHCAT, KRW-ELSA
- 24시간 +50% 후보 KRW-POD, KRW-SANC, KRW-CFG
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
