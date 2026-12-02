# Surge V2.0

- 완료 캔들 기준 2026-12-02T12:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 78개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-GTC | 52.42 | 172.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-SENT | 47.86 | 36.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-SOON | 43.07 | 362.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-MEGA | 38.81 | 52.7 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-UNI | 37.97 | 6615.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-QUID | 34.27 | 52.7 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-BEAM | 33.73 | 4.55 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | — |
| KRW-AVAX | 32.11 | 8785.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-KAIA | 31.93 | 37.7 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume | long_trend:insufficient |
| KRW-USDT | 31.70 | 1346.0 | 관찰 | h1:relative_volume, h4:relative_volume, h4:btc_outperformance | trade_flow:missing |
| KRW-VVV | 29.84 | 34160.0 | 관찰 | m15:breakout20, m15:bb_squeeze_release, h1:bb_squeeze_release | market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-CASHCAT | 29.43 | 75.7 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-AXIS | 28.21 | 91.2 | 관찰 | m15:relative_volume, h1:relative_volume, h1:spring_reclaim, h4:relative_volume, h4:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-PONS | 26.63 | 159.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-PUFFER | 25.86 | 24.8 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-SENT, KRW-ELSA, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-SENT, KRW-SOON, KRW-GTC
- 24시간 +10% 후보 KRW-PIEVERSE, KRW-GTC, KRW-SENT
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-SENT, KRW-GTC
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-SENT, KRW-PONS
- 24시간 +50% 후보 KRW-O, KRW-CASHCAT, KRW-ELSA
- 장기 하락 후 급반등 후보 KRW-SHIB, KRW-HBAR, KRW-AVAX
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-NCT, KRW-PRL
- Timing unconfirmed: KRW-MBL, KRW-STEEM, KRW-CKB, KRW-WAXP
- Already moved: KRW-CP
- Low liquidity, negative CMF and missing flow remain explicit risks.
