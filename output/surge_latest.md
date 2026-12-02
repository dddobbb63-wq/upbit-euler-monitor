# Surge V2.0

- 완료 캔들 기준 2026-12-02T07:00:00+00:00
- 신규 신호 0개 / 분석 대상 302개 / 적격 62개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PIEVERSE | 47.94 | 4256.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | trade_flow:missing |
| KRW-IRYS | 42.85 | 20.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:rsi_bullish_divergence | long_trend:downtrend |
| KRW-QUID | 37.48 | 54.5 | 관찰 | h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-USDT | 34.23 | 1343.0 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release, h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h1:verified_trade_buy_pressure | — |
| KRW-BIRB | 31.02 | 76.5 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ELSA | 29.33 | 148.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:bb_squeeze_release | — |
| KRW-MPLX | 27.76 | 69.3 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:relative_volume | long_trend:insufficient |
| KRW-MEGA | 26.93 | 52.4 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-PEPE | 25.21 | 0.00464 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:rsi_bullish_divergence, h1:spring_reclaim, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-TRX | 24.90 | 391.0 | 관찰 | h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ZRO | 24.84 | 1456.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume | long_trend:downtrend |
| KRW-CFG | 24.52 | 68.8 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-DRV | 20.68 | 553.0 | 관찰 | h4:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-PYTH | 20.66 | 67.1 | 관찰 | h1:bb_squeeze_release, h4:relative_volume | long_trend:downtrend |
| KRW-ERA | 20.27 | 81.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PIEVERSE, KRW-ELSA, KRW-IRYS
- 4시간 비용 차감 후 상승 후보 KRW-ELSA, KRW-PYTH, KRW-IRYS
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-ELSA, KRW-IRYS
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-ELSA, KRW-IRYS
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-ELSA, KRW-IRYS
- 24시간 +50% 후보 KRW-PIEVERSE, KRW-O, KRW-ELSA
- 장기 하락 후 급반등 후보 KRW-DOGE
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-CP, KRW-NCT, KRW-PRL, KRW-SC, KRW-TREE
- Timing unconfirmed: KRW-MBL, KRW-POD, KRW-STEEM, KRW-CKB, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
