# Surge V2.0

- 완료 캔들 기준 2026-12-02T06:00:00+00:00
- 신규 신호 0개 / 분석 대상 302개 / 적격 51개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-IRYS | 36.56 | 20.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-QUID | 36.00 | 54.8 | 관찰 | h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-VVV | 29.17 | 33140.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence | market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-ELSA | 29.12 | 148.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release | — |
| KRW-USDT | 23.87 | 1343.0 | 관찰 | h4:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim | — |
| KRW-PYTH | 21.95 | 67.0 | 관찰 | m15:rsi_bullish_divergence, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend |
| KRW-TRX | 20.08 | 391.0 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-OPG | 20.05 | 207.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-MPLX | 19.47 | 69.4 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-SAHARA | 18.05 | 6.1 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-BERA | 15.74 | 109.0 | 관찰 | h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-DOGE | 15.60 | 79.7 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-CFG | 15.44 | 68.5 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h4:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-HBAR | 14.37 | 68.3 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-AXIS | 13.47 | 92.3 | 관찰 | h1:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-VVV, KRW-QUID
- 4시간 비용 차감 후 상승 후보 KRW-PYTH, KRW-ELSA, KRW-OPG
- 24시간 +10% 후보 KRW-OPG, KRW-ELSA, KRW-PYTH
- 24시간 +20% 후보 KRW-ELSA, KRW-OPG, KRW-PYTH
- 24시간 +30% 후보 KRW-ELSA, KRW-OPG, KRW-O
- 24시간 +50% 후보 KRW-ELSA, KRW-O, KRW-QUID
- 장기 하락 후 급반등 후보 KRW-DOGE
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-CP, KRW-NCT, KRW-PRL, KRW-SC, KRW-TREE
- Timing unconfirmed: KRW-MBL, KRW-POD, KRW-STEEM, KRW-CKB, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
