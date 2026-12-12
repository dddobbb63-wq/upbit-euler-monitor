# Surge V2.0

- 완료 캔들 기준 2026-12-12T07:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 58개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PIEVERSE | 47.47 | 6445.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-CASHCAT | 27.69 | 73.5 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-USDT | 27.60 | 1354.0 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release | — |
| KRW-PEPE | 27.01 | 0.00494 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-CKB | 23.99 | 1.82 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:spring_reclaim | long_trend:downtrend |
| KRW-MPLX | 23.33 | 55.8 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-TRX | 23.26 | 366.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-USDC | 21.84 | 1354.0 | 관찰 | h1:relative_volume, h4:relative_volume, h1:verified_trade_buy_pressure | — |
| KRW-HYPE | 21.49 | 81550.0 | 관찰 | m15:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-VVV | 20.24 | 30360.0 | 관찰 | h1:bb_squeeze_release, h4:relative_volume | — |
| KRW-ELSA | 19.13 | 156.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-STX | 18.99 | 269.0 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend |
| KRW-ELF | 18.15 | 55.7 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-AXIS | 16.99 | 97.1 | 관찰 | m15:rsi_bullish_divergence | long_trend:insufficient |
| KRW-BCH | 16.76 | 253000.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PIEVERSE, KRW-CKB, KRW-AXIS
- 4시간 비용 차감 후 상승 후보 KRW-PIEVERSE, KRW-CASHCAT, KRW-ELSA
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-CASHCAT, KRW-ELSA
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-CASHCAT, KRW-ELSA
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-CASHCAT, KRW-CKB
- 24시간 +50% 후보 KRW-KITE, KRW-PIEVERSE, KRW-CKB
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
