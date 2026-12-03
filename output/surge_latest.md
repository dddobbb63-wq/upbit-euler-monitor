# Surge V2.0

- 완료 캔들 기준 2026-12-03T00:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 43개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PUFFER | 51.29 | 24.5 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-USDT | 31.92 | 1347.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | — |
| KRW-BARD | 29.22 | 93.1 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-CP | 28.70 | 8.44 | 관찰 | m15:spring_reclaim, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-TRX | 28.67 | 394.0 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-O | 26.64 | 735.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h4:spring_reclaim | long_trend:insufficient |
| KRW-MPLX | 25.50 | 68.3 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-ZRO | 24.64 | 1445.0 | 관찰 | h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-ELSA | 24.49 | 124.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | — |
| KRW-NEAR | 23.67 | 4279.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend |
| KRW-LINK | 23.19 | 11960.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:spring_reclaim | long_trend:downtrend |
| KRW-VVV | 20.87 | 31780.0 | 관찰 | m15:spring_reclaim, h1:relative_volume, h4:relative_volume, h4:spring_reclaim | market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-PONS | 20.69 | 168.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-BTC | 20.66 | 79841000.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-XRP | 20.51 | 1255.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-ELSA, KRW-BARD
- 4시간 비용 차감 후 상승 후보 KRW-PONS, KRW-USDT, KRW-PUFFER
- 24시간 +10% 후보 KRW-PONS, KRW-O, KRW-USDT
- 24시간 +20% 후보 KRW-PONS, KRW-O, KRW-MPLX
- 24시간 +30% 후보 KRW-O, KRW-PONS, KRW-MPLX
- 24시간 +50% 후보 KRW-ELSA, KRW-O, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-LAYER, KRW-ORCA, KRW-PRL, KRW-WCT
- Timing unconfirmed: KRW-STEEM, KRW-SIGN, KRW-TOKAMAK, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
