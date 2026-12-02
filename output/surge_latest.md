# Surge V2.0

- 완료 캔들 기준 2026-12-02T02:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 41개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-QUID | 49.26 | 58.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-ELSA | 44.94 | 145.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release | — |
| KRW-USDT | 36.59 | 1343.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim | trade_flow:missing |
| KRW-CFG | 30.01 | 71.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-AXIS | 25.71 | 92.8 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-VVV | 24.33 | 32710.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-IRYS | 22.57 | 19.1 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, h1:relative_volume, h1:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend |
| KRW-DATA | 22.15 | 101.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-CAP | 21.67 | 124.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-TRX | 19.23 | 389.0 | 관찰 | m15:relative_volume, h4:spring_reclaim | long_trend:downtrend |
| KRW-ERA | 19.03 | 80.4 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-MPLX | 17.56 | 69.4 | 관찰 | m15:spring_reclaim, h1:relative_volume | long_trend:insufficient |
| KRW-PIEVERSE | 16.79 | 3952.0 | 관찰 | m15:relative_volume, h1:relative_volume | — |
| KRW-DOS | 13.58 | 94.7 | 관찰 | m15:relative_volume, h1:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-XRP | 13.26 | 1267.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-QUID, KRW-ELSA, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-QUID, KRW-ELSA, KRW-CAP
- 24시간 +10% 후보 KRW-ELSA, KRW-QUID, KRW-CAP
- 24시간 +20% 후보 KRW-ELSA, KRW-QUID, KRW-CAP
- 24시간 +30% 후보 KRW-ELSA, KRW-QUID, KRW-O
- 24시간 +50% 후보 KRW-ELSA, KRW-PIEVERSE, KRW-QUID
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
