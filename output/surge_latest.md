# Surge V2.0

- 완료 캔들 기준 2026-12-08T10:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 74개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-AAVE | 47.27 | 121500.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-DOS | 44.51 | 74.9 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-AXIS | 41.30 | 82.2 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-AKT | 41.19 | 578.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-PROM | 35.42 | 6730.0 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-HYPE | 32.47 | 80700.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-NEAR | 32.07 | 4056.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-VIRTUAL | 31.41 | 364.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-SAND | 30.85 | 39.6 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-BCH | 30.74 | 259100.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PEPE | 30.57 | 0.00499 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-STX | 30.10 | 294.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-ONG | 29.51 | 63.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-POL | 27.15 | 82.2 | 관찰 | m15:relative_volume, h1:relative_volume, h1:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-CT | 26.97 | 195.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-DOS, KRW-AAVE
- 4시간 비용 차감 후 상승 후보 KRW-PROM, KRW-DOS, KRW-AXIS
- 24시간 +10% 후보 KRW-DOS, KRW-AXIS, KRW-AKT
- 24시간 +20% 후보 KRW-AXIS, KRW-DOS, KRW-AKT
- 24시간 +30% 후보 KRW-AXIS, KRW-DOS, KRW-AKT
- 24시간 +50% 후보 KRW-AXIS, KRW-DOS, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
