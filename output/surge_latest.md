# Surge V2.0

- 완료 캔들 기준 2026-12-11T14:00:00+00:00
- 신규 신호 1개 / 분석 대상 306개 / 적격 81개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CAP | 67.71 | 164.0 | 탐지 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-PONS | 39.74 | 157.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-KAIA | 39.17 | 31.1 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-MMT | 36.76 | 151.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDC | 35.94 | 1357.0 | 관찰 | m15:bb_squeeze_release, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-ELSA | 35.86 | 148.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-USDT | 30.65 | 1357.0 | 관찰 | m15:bb_squeeze_release, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-TRUST | 29.48 | 106.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-DATA | 28.73 | 69.2 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-QUID | 28.66 | 49.1 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-PIEVERSE | 27.91 | 6310.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-CASHCAT | 27.36 | 66.6 | 관찰 | h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-ZK | 26.09 | 8.02 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-BERA | 25.56 | 87.5 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-KITE | 25.14 | 129.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CAP, KRW-PONS, KRW-KAIA
- 4시간 비용 차감 후 상승 후보 KRW-CAP, KRW-PIEVERSE, KRW-PONS
- 24시간 +10% 후보 KRW-CAP, KRW-PONS, KRW-ELSA
- 24시간 +20% 후보 KRW-CAP, KRW-PONS, KRW-ELSA
- 24시간 +30% 후보 KRW-CAP, KRW-PONS, KRW-ELSA
- 24시간 +50% 후보 KRW-PONS, KRW-CAP, KRW-TRUST
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: KRW-PROS
- Low liquidity, negative CMF and missing flow remain explicit risks.
