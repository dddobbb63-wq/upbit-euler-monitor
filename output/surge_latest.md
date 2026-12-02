# Surge V2.0

- 완료 캔들 기준 2026-12-02T20:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 48개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CASHCAT | 31.91 | 80.0 | 관찰 | m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-CP | 25.96 | 7.87 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-PONS | 24.88 | 168.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-ZRO | 23.35 | 1450.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:spring_reclaim, h1:relative_volume, h1:spring_reclaim | long_trend:downtrend |
| KRW-MPLX | 23.15 | 70.2 | 관찰 | m15:breakout20, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-HYPE | 22.51 | 90250.0 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim | long_trend:insufficient |
| KRW-VVV | 21.99 | 32280.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release | market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-NEAR | 20.42 | 4571.0 | 관찰 | m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ONDO | 20.26 | 380.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ETH | 20.11 | 2257000.0 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:downtrend |
| KRW-BCH | 19.29 | 292100.0 | 관찰 | h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 17.97 | 94.9 | 관찰 | h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PUFFER | 17.67 | 24.8 | 관찰 | — | long_trend:insufficient, trade_flow:missing |
| KRW-LINK | 17.55 | 12110.0 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-USDT | 16.84 | 1345.0 | 관찰 | — | trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-CP, KRW-VVV
- 4시간 비용 차감 후 상승 후보 KRW-CASHCAT, KRW-PONS, KRW-HYPE
- 24시간 +10% 후보 KRW-PONS, KRW-CASHCAT, KRW-CP
- 24시간 +20% 후보 KRW-CASHCAT, KRW-PONS, KRW-CP
- 24시간 +30% 후보 KRW-CASHCAT, KRW-PONS, KRW-CP
- 24시간 +50% 후보 KRW-O, KRW-CASHCAT, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 KRW-ONDO, KRW-SHIB, KRW-SUI
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-DOOD, KRW-PRL, KRW-LAYER, KRW-ORCA
- Timing unconfirmed: KRW-MBL, KRW-COW, KRW-STEEM, KRW-CKB, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
