# Surge V2.0

- 완료 캔들 기준 2026-12-12T03:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 41개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CASHCAT | 54.32 | 72.9 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-MPLX | 28.02 | 58.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-AXIS | 23.67 | 95.4 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-PIEVERSE | 23.14 | 6285.0 | 관찰 | h1:bb_squeeze_release, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-USDT | 22.63 | 1353.0 | 관찰 | h1:bb_squeeze_release, h4:bb_squeeze_release | — |
| KRW-VVV | 18.77 | 29870.0 | 관찰 | h1:bb_squeeze_release, h1:rsi_bullish_divergence | — |
| KRW-TRX | 18.18 | 365.0 | 관찰 | m15:breakout20, m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-DOS | 16.12 | 75.4 | 관찰 | h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-HYPE | 14.66 | 80150.0 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-LINK | 13.66 | 9750.0 | 관찰 | h4:rsi_bullish_divergence, h4:spring_reclaim | long_trend:downtrend |
| KRW-DOGE | 13.44 | 64.5 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend |
| KRW-ALGO | 13.41 | 135.0 | 관찰 | h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-BTC | 11.62 | 64165000.0 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-FIL | 10.47 | 535.0 | 관찰 | h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-NEAR | 10.19 | 3455.0 | 관찰 | h1:rsi_bullish_divergence, h4:spring_reclaim | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-MPLX, KRW-AXIS
- 4시간 비용 차감 후 상승 후보 KRW-CASHCAT, KRW-PIEVERSE, KRW-HYPE
- 24시간 +10% 후보 KRW-CASHCAT, KRW-MPLX, KRW-HYPE
- 24시간 +20% 후보 KRW-CASHCAT, KRW-MPLX, KRW-ALGO
- 24시간 +30% 후보 KRW-CASHCAT, KRW-MPLX, KRW-AXIS
- 24시간 +50% 후보 KRW-CASHCAT, KRW-MPLX, KRW-AXIS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
