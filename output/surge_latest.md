# Surge V2.0

- 완료 캔들 기준 2026-12-02T16:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 82개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-SENT | 46.66 | 36.6 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | — |
| KRW-CASHCAT | 38.42 | 79.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-CP | 38.18 | 8.03 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-CAP | 32.96 | 128.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-AXIS | 30.75 | 94.6 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:spring_reclaim, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-VVV | 27.23 | 33840.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-KITE | 23.26 | 148.0 | 관찰 | m15:bb_squeeze_release, m15:rsi_bullish_divergence, h1:relative_volume, h1:rsi_bullish_divergence, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-QUID | 23.12 | 51.9 | 관찰 | h1:spring_reclaim, h4:relative_volume, h4:rsi_bullish_divergence | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-XPL | 22.91 | 62.3 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-USDT | 21.98 | 1346.0 | 관찰 | h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-O | 20.47 | 754.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim | long_trend:insufficient |
| KRW-CC | 20.28 | 104.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-BCH | 20.21 | 288400.0 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-SOON | 18.14 | 358.0 | 관찰 | — | long_trend:downtrend, trade_flow:missing |
| KRW-GTC | 18.03 | 167.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CASHCAT, KRW-O, KRW-CP
- 4시간 비용 차감 후 상승 후보 KRW-SENT, KRW-CAP, KRW-AXIS
- 24시간 +10% 후보 KRW-SENT, KRW-CAP, KRW-AXIS
- 24시간 +20% 후보 KRW-SENT, KRW-CASHCAT, KRW-CAP
- 24시간 +30% 후보 KRW-SENT, KRW-CASHCAT, KRW-CP
- 24시간 +50% 후보 KRW-O, KRW-CASHCAT, KRW-CP
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-BIRB, KRW-CP, KRW-DOOD, KRW-PRL, KRW-ORCA
- Timing unconfirmed: KRW-STEEM, KRW-CKB, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
