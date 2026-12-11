# Surge V2.0

- 완료 캔들 기준 2026-12-11T13:00:00+00:00
- 신규 신호 1개 / 분석 대상 306개 / 적격 79개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PONS | 58.58 | 169.0 | 탐지 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-POL | 45.19 | 84.8 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-PIEVERSE | 39.09 | 6325.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-DOT | 37.24 | 747.0 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDC | 34.34 | 1357.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-TREE | 34.01 | 28.5 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-CASHCAT | 31.57 | 69.1 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-DATA | 30.18 | 69.8 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 27.81 | 73.9 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-SLX | 27.70 | 31.8 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-BERA | 27.30 | 88.5 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-QUID | 25.65 | 49.2 | 관찰 | m15:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-KAIA | 24.22 | 31.6 | 관찰 | h1:btc_outperformance, h4:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-AVNT | 23.32 | 71.4 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-CT | 21.86 | 192.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-PIEVERSE, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-PIEVERSE, KRW-PONS, KRW-DOT
- 24시간 +10% 후보 KRW-PONS, KRW-PIEVERSE, KRW-DOT
- 24시간 +20% 후보 KRW-PONS, KRW-PIEVERSE, KRW-DOT
- 24시간 +30% 후보 KRW-PONS, KRW-PIEVERSE, KRW-CASHCAT
- 24시간 +50% 후보 KRW-PONS, KRW-PIEVERSE, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: KRW-PROS
- Low liquidity, negative CMF and missing flow remain explicit risks.
