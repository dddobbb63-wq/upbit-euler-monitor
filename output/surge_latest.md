# Surge V2.0

- 완료 캔들 기준 2026-12-02T03:00:00+00:00
- 신규 신호 0개 / 분석 대상 301개 / 적격 44개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-QUID | 33.53 | 56.1 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-ELSA | 32.70 | 141.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release | — |
| KRW-CFG | 26.16 | 71.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 25.84 | 1343.0 | 관찰 | m15:spring_reclaim, h1:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:spring_reclaim | — |
| KRW-CAP | 23.90 | 123.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-BERA | 21.32 | 115.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-VVV | 19.74 | 32880.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h4:btc_outperformance | market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-LINK | 19.02 | 12000.0 | 관찰 | m15:relative_volume, h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-TRX | 17.24 | 390.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:spring_reclaim | long_trend:downtrend |
| KRW-ARB | 15.93 | 155.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-BARD | 15.82 | 95.6 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PIEVERSE | 15.41 | 3860.0 | 관찰 | m15:bb_squeeze_release, h1:spring_reclaim | — |
| KRW-HBAR | 11.17 | 69.0 | 관찰 | m15:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-AXIS | 10.99 | 92.9 | 관찰 | h1:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-CHIP | 10.65 | 40.2 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-QUID, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-CAP, KRW-USDT, KRW-ELSA
- 24시간 +10% 후보 KRW-CAP, KRW-USDT, KRW-QUID
- 24시간 +20% 후보 KRW-CAP, KRW-ELSA, KRW-QUID
- 24시간 +30% 후보 KRW-ELSA, KRW-QUID, KRW-O
- 24시간 +50% 후보 KRW-ELSA, KRW-CASHCAT, KRW-PIEVERSE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-CP, KRW-NCT, KRW-PRL, KRW-SC, KRW-TREE, KRW-LAYER
- Timing unconfirmed: KRW-BOUNTY, KRW-MBL, KRW-POD, KRW-STEEM, KRW-W, KRW-ARDR, KRW-CKB, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
