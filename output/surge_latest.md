# Surge V2.0

- 완료 캔들 기준 2026-12-01T21:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 38개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-XRP | 32.22 | 1287.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:rsi_bullish_divergence, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-POKT | 25.07 | 7.06 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-NEAR | 21.09 | 4346.0 | 관찰 | h4:btc_outperformance | long_trend:downtrend |
| KRW-ONDO | 20.94 | 381.0 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-ARB | 20.83 | 159.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 19.65 | 1344.0 | 관찰 | h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | — |
| KRW-VVV | 19.44 | 33480.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-SOL | 19.40 | 98400.0 | 관찰 | m15:bb_squeeze_release | long_trend:downtrend |
| KRW-MPLX | 19.37 | 71.2 | 관찰 | h1:btc_outperformance | long_trend:insufficient |
| KRW-DOS | 18.48 | 98.1 | 관찰 | h1:btc_outperformance | long_trend:insufficient |
| KRW-ERA | 17.99 | 81.5 | 관찰 | h1:btc_outperformance | long_trend:downtrend |
| KRW-XLM | 17.07 | 169.0 | 관찰 | h4:bb_squeeze_release | long_trend:downtrend |
| KRW-ENSO | 16.63 | 521.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-SUI | 15.88 | 910.0 | 관찰 | h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-CASHCAT | 15.19 | 76.0 | 관찰 | h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-VVV, KRW-O, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-NEAR, KRW-MPLX, KRW-XRP
- 24시간 +10% 후보 KRW-NEAR, KRW-ARB, KRW-MPLX
- 24시간 +20% 후보 KRW-NEAR, KRW-DOS, KRW-MPLX
- 24시간 +30% 후보 KRW-O, KRW-CASHCAT, KRW-DOS
- 24시간 +50% 후보 KRW-CASHCAT, KRW-O, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
