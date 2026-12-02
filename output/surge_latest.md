# Surge V2.0

- 완료 캔들 기준 2026-12-02T22:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 44개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-NEAR | 39.37 | 4363.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 34.28 | 1348.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:verified_trade_buy_pressure | — |
| KRW-CP | 32.87 | 7.63 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-ZRO | 32.46 | 1439.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:spring_reclaim, h1:relative_volume, h1:bb_squeeze_release, h1:spring_reclaim | long_trend:downtrend |
| KRW-PONS | 31.08 | 167.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-FIL | 30.18 | 704.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-SHIB | 26.47 | 0.00492 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:downtrend |
| KRW-VVV | 25.83 | 31390.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release | market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-ADA | 25.74 | 196.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-CASHCAT | 25.58 | 79.8 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-KITE | 25.51 | 149.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim | long_trend:downtrend |
| KRW-PUFFER | 25.00 | 24.9 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:insufficient |
| KRW-MPLX | 23.46 | 69.5 | 관찰 | m15:relative_volume, h1:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-XLM | 22.86 | 164.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-PEPE | 22.40 | 0.00457 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-CP, KRW-NEAR
- 4시간 비용 차감 후 상승 후보 KRW-PONS, KRW-CASHCAT, KRW-NEAR
- 24시간 +10% 후보 KRW-PONS, KRW-NEAR, KRW-CASHCAT
- 24시간 +20% 후보 KRW-PONS, KRW-CASHCAT, KRW-NEAR
- 24시간 +30% 후보 KRW-PONS, KRW-CASHCAT, KRW-NEAR
- 24시간 +50% 후보 KRW-PONS, KRW-CASHCAT, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-DOOD, KRW-PRL, KRW-CKB, KRW-LAYER, KRW-ORCA
- Timing unconfirmed: KRW-MBL, KRW-COW, KRW-STEEM, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
