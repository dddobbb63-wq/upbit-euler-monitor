# Surge V2.0

- 완료 캔들 기준 2026-12-02T18:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 61개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-SENT | 30.20 | 36.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-FIL | 29.72 | 706.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-CP | 26.64 | 7.91 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-BCH | 24.62 | 289000.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-QUID | 24.48 | 52.7 | 관찰 | h1:spring_reclaim, h4:relative_volume, h4:rsi_bullish_divergence | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-PONS | 23.70 | 162.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance | long_trend:insufficient |
| KRW-PUFFER | 23.10 | 24.9 | 관찰 | m15:bb_squeeze_release, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-GTC | 22.48 | 167.0 | 관찰 | h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-CASHCAT | 21.97 | 80.4 | 관찰 | m15:btc_outperformance, h1:btc_outperformance | long_trend:insufficient |
| KRW-STX | 19.92 | 350.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-WLD | 19.21 | 326.0 | 관찰 | m15:bb_squeeze_release | long_trend:downtrend |
| KRW-MPLX | 18.89 | 69.5 | 관찰 | — | long_trend:insufficient |
| KRW-USDT | 18.28 | 1347.0 | 관찰 | h4:btc_outperformance | trade_flow:missing |
| KRW-NEAR | 17.78 | 4168.0 | 관찰 | — | long_trend:downtrend, trade_flow:missing |
| KRW-ARB | 17.72 | 158.0 | 관찰 | m15:relative_volume, h1:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-MMT, KRW-PONS, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-SENT, KRW-PONS, KRW-CASHCAT
- 24시간 +10% 후보 KRW-SENT, KRW-PONS, KRW-CASHCAT
- 24시간 +20% 후보 KRW-SENT, KRW-PONS, KRW-CASHCAT
- 24시간 +30% 후보 KRW-SENT, KRW-CASHCAT, KRW-PONS
- 24시간 +50% 후보 KRW-MMT, KRW-CASHCAT, KRW-ELSA
- 장기 하락 후 급반등 후보 KRW-WLD
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-BIRB, KRW-CP, KRW-DOOD, KRW-PRL, KRW-ORCA
- Timing unconfirmed: KRW-STEEM, KRW-CKB, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
