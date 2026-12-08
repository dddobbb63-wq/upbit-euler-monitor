# Surge V2.0

- 완료 캔들 기준 2026-12-08T11:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 68개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-QUID | 50.67 | 47.9 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-IRYS | 40.99 | 17.4 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PEPE | 40.63 | 0.005 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AAVE | 40.00 | 124600.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 38.72 | 74.6 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-PIEVERSE | 36.05 | 5595.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | market_alert:TRADING_VOLUME_SOARING |
| KRW-PROM | 35.32 | 6610.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:insufficient |
| KRW-TRUMP | 33.05 | 1037.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AKT | 32.96 | 570.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 30.56 | 1351.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:rsi_bullish_divergence | — |
| KRW-AVAX | 27.23 | 7850.0 | 관찰 | m15:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-SUI | 26.51 | 808.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-BERA | 25.10 | 88.6 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-ONG | 24.34 | 63.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-STX | 22.27 | 294.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-QUID, KRW-PIEVERSE, KRW-IRYS
- 4시간 비용 차감 후 상승 후보 KRW-PIEVERSE, KRW-DOS, KRW-QUID
- 24시간 +10% 후보 KRW-DOS, KRW-PIEVERSE, KRW-AAVE
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-QUID, KRW-DOS
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-QUID, KRW-DOS
- 24시간 +50% 후보 KRW-PIEVERSE, KRW-QUID, KRW-ALGO
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
