# Surge V2.0

- 완료 캔들 기준 2026-12-01T23:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 41개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-MPLX | 45.21 | 71.9 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-USDT | 41.02 | 1345.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | — |
| KRW-CAP | 33.28 | 128.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-AXIS | 25.72 | 94.5 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-XRP | 25.12 | 1275.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-ARB | 24.47 | 156.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-SUI | 23.64 | 900.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-BTC | 23.34 | 80263000.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-ONDO | 22.77 | 376.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-VVV | 22.63 | 33050.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-O | 22.12 | 785.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-AVAX | 21.27 | 8745.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-CASHCAT | 21.08 | 74.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:spring_reclaim | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-ETH | 20.81 | 2235000.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-B3 | 20.55 | 0.587 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-MPLX, KRW-USDT, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-CAP, KRW-MPLX, KRW-USDT
- 24시간 +10% 후보 KRW-CAP, KRW-USDT, KRW-MPLX
- 24시간 +20% 후보 KRW-CAP, KRW-MPLX, KRW-USDT
- 24시간 +30% 후보 KRW-MPLX, KRW-O, KRW-USDT
- 24시간 +50% 후보 KRW-CASHCAT, KRW-O, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
