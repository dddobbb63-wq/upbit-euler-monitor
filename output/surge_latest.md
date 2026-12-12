# Surge V2.0

- 완료 캔들 기준 2026-12-12T11:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 76개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CASHCAT | 41.24 | 75.5 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, trade_flow:missing |
| KRW-BIRB | 33.13 | 82.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume | long_trend:downtrend |
| KRW-ELSA | 32.88 | 154.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-AAVE | 30.01 | 118300.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-O | 29.81 | 957.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-CT | 28.52 | 196.0 | 관찰 | h4:btc_outperformance | long_trend:insufficient |
| KRW-SAHARA | 27.80 | 5.23 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-TRUST | 24.33 | 101.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-ALGO | 24.17 | 133.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-ELF | 23.98 | 56.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-TRX | 22.40 | 367.0 | 관찰 | h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-LINK | 22.11 | 9765.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h4:rsi_bullish_divergence, h4:spring_reclaim | long_trend:downtrend |
| KRW-MPLX | 21.62 | 56.7 | 관찰 | h4:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-HYPE | 20.95 | 81100.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-IRYS | 19.45 | 16.1 | 관찰 | m15:relative_volume, h4:relative_volume | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-O, KRW-ELSA
- 4시간 비용 차감 후 상승 후보 KRW-CASHCAT, KRW-CT, KRW-ELSA
- 24시간 +10% 후보 KRW-CASHCAT, KRW-CT, KRW-ELSA
- 24시간 +20% 후보 KRW-CASHCAT, KRW-ELSA, KRW-CT
- 24시간 +30% 후보 KRW-CASHCAT, KRW-O, KRW-ELSA
- 24시간 +50% 후보 KRW-O, KRW-TRUST, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
