# Surge V2.0

- 완료 캔들 기준 2026-12-03T06:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 57개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 51.31 | 1357.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume | trade_flow:missing |
| KRW-AXIS | 45.79 | 97.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-CP | 45.59 | 8.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-PUFFER | 40.30 | 24.1 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-TRX | 39.46 | 392.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-PONS | 35.43 | 145.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-CT | 33.38 | 184.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-ELSA | 32.01 | 126.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | — |
| KRW-NEAR | 31.77 | 4097.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-QUID | 31.44 | 50.7 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-SENT | 30.53 | 34.8 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:btc_outperformance | — |
| KRW-MPLX | 28.74 | 64.4 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-UP2 | 27.92 | 49.2 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-XPL | 25.56 | 61.2 | 관찰 | m15:relative_volume, m15:spring_reclaim, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h4:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-CASHCAT | 25.31 | 73.7 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CP, KRW-ELSA, KRW-AXIS
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-CP, KRW-AXIS
- 24시간 +10% 후보 KRW-USDT, KRW-CP, KRW-AXIS
- 24시간 +20% 후보 KRW-CP, KRW-USDT, KRW-AXIS
- 24시간 +30% 후보 KRW-CP, KRW-ELSA, KRW-AXIS
- 24시간 +50% 후보 KRW-ELSA, KRW-CP, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-LAYER, KRW-ORCA, KRW-PRL, KRW-WCT
- Timing unconfirmed: KRW-CARV, KRW-COW, KRW-SIGN, KRW-TOKAMAK, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
