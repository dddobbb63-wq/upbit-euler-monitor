# Surge V2.0

- 완료 캔들 기준 2026-12-01T11:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 84개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-VVV | 46.67 | 34770.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-STX | 42.92 | 372.0 | 관찰 | m15:breakout20, h1:relative_volume, h1:breakout20, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CHIP | 40.85 | 40.9 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-PONS | 40.16 | 167.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-HBAR | 36.47 | 71.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ELSA | 32.82 | 134.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | — |
| KRW-PUMP | 30.34 | 3.99 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-NEAR | 29.73 | 4406.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-ETH | 29.57 | 2299000.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ENS | 29.05 | 4687.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20 | long_trend:downtrend |
| KRW-BTC | 28.65 | 82323000.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:breakout20, h4:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-QUID | 28.06 | 53.5 | 관찰 | h4:relative_volume | long_trend:insufficient |
| KRW-AAVE | 27.37 | 132500.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:breakout20, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-UNI | 26.83 | 6650.0 | 관찰 | m15:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-HYPE | 26.60 | 94650.0 | 관찰 | — | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-O, KRW-ELSA
- 4시간 비용 차감 후 상승 후보 KRW-HYPE, KRW-NEAR, KRW-PUMP
- 24시간 +10% 후보 KRW-HYPE, KRW-NEAR, KRW-PUMP
- 24시간 +20% 후보 KRW-HYPE, KRW-PONS, KRW-VVV
- 24시간 +30% 후보 KRW-PONS, KRW-VVV, KRW-CHIP
- 24시간 +50% 후보 KRW-O, KRW-ELSA, KRW-PONS
- 장기 하락 후 급반등 후보 KRW-XPL
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.
