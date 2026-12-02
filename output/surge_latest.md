# Surge V2.0

- 완료 캔들 기준 2026-12-02T04:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 45개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-QUID | 43.69 | 55.5 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-BARD | 31.28 | 96.9 | 관찰 | m15:breakout20, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDT | 30.37 | 1343.0 | 관찰 | h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h1:verified_trade_buy_pressure | — |
| KRW-BERA | 24.79 | 116.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-TRX | 21.96 | 390.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-MPLX | 18.60 | 69.5 | 관찰 | m15:spring_reclaim, h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-CFG | 18.35 | 70.5 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend |
| KRW-ELSA | 16.95 | 143.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:bb_squeeze_release | — |
| KRW-SAHARA | 16.89 | 6.11 | 관찰 | m15:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-PYTH | 14.68 | 66.3 | 관찰 | h1:btc_outperformance, h4:relative_volume | long_trend:downtrend |
| KRW-PEPE | 14.67 | 0.00463 | 관찰 | m15:spring_reclaim, h1:relative_volume, h1:spring_reclaim, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-LINK | 14.52 | 12010.0 | 관찰 | h1:spring_reclaim, h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-CAP | 14.36 | 123.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-O | 13.50 | 767.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-AXIS | 12.85 | 92.9 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-QUID, KRW-O, KRW-ELSA
- 4시간 비용 차감 후 상승 후보 KRW-PYTH, KRW-BARD, KRW-ELSA
- 24시간 +10% 후보 KRW-USDT, KRW-ELSA, KRW-CAP
- 24시간 +20% 후보 KRW-QUID, KRW-ELSA, KRW-CAP
- 24시간 +30% 후보 KRW-QUID, KRW-ELSA, KRW-O
- 24시간 +50% 후보 KRW-QUID, KRW-O, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-CP, KRW-NCT, KRW-PRL, KRW-SC, KRW-TREE
- Timing unconfirmed: KRW-MBL, KRW-POD, KRW-STEEM, KRW-CKB, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
