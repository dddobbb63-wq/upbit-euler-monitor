# Surge V2.0

- 완료 캔들 기준 2026-12-08T09:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 74개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-AKT | 48.77 | 592.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 46.88 | 75.9 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-PEPE | 45.72 | 0.00506 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AXIS | 44.49 | 78.9 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-BCH | 41.63 | 257700.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-AAVE | 38.45 | 118300.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SLX | 38.15 | 31.5 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-CT | 33.47 | 195.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-ONG | 32.67 | 63.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOT | 31.70 | 728.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-BERA | 31.59 | 89.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-SAND | 31.44 | 39.4 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-POL | 31.13 | 82.9 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-TRX | 31.01 | 363.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:breakout20, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-CFG | 30.69 | 63.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-VANA, KRW-PEPE
- 4시간 비용 차감 후 상승 후보 KRW-DOS, KRW-AKT, KRW-PEPE
- 24시간 +10% 후보 KRW-AKT, KRW-DOS, KRW-AXIS
- 24시간 +20% 후보 KRW-AKT, KRW-DOS, KRW-AXIS
- 24시간 +30% 후보 KRW-AXIS, KRW-DOS, KRW-AKT
- 24시간 +50% 후보 KRW-AXIS, KRW-VVV, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
