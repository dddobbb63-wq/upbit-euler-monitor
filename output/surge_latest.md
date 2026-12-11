# Surge V2.0

- 완료 캔들 기준 2026-12-11T16:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 76개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-AVNT | 51.14 | 72.4 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-MNT | 46.93 | 337.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-DATA | 38.33 | 72.3 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-DOT | 35.79 | 750.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:breakout20, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ERA | 35.05 | 63.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-TREE | 29.15 | 29.2 | 관찰 | h1:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PIEVERSE | 26.47 | 6300.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-FIL | 25.66 | 534.0 | 관찰 | m15:breakout20, h1:relative_volume, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-VVV | 25.55 | 29670.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:relative_volume | — |
| KRW-POL | 25.23 | 84.3 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CP | 24.85 | 5.71 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-USDT | 24.29 | 1356.0 | 관찰 | h4:bb_squeeze_release | — |
| KRW-USDC | 24.11 | 1356.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release | trade_flow:missing |
| KRW-BCH | 22.84 | 249100.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-PONS | 21.69 | 162.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-MNT, KRW-TREE
- 4시간 비용 차감 후 상승 후보 KRW-DOT, KRW-AVNT, KRW-PONS
- 24시간 +10% 후보 KRW-DOT, KRW-PONS, KRW-TREE
- 24시간 +20% 후보 KRW-PONS, KRW-DOT, KRW-TREE
- 24시간 +30% 후보 KRW-PONS, KRW-DOT, KRW-TREE
- 24시간 +50% 후보 KRW-PONS, KRW-KITE, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
