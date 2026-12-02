# Surge V2.0

- 완료 캔들 기준 2026-12-02T21:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 42개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PONS | 36.19 | 166.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:breakout20, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-BCH | 35.21 | 291300.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-SUI | 29.49 | 905.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:downtrend |
| KRW-ONDO | 29.21 | 377.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-SENT | 29.20 | 36.2 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-CP | 28.24 | 7.79 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-LINK | 23.84 | 12060.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-MPLX | 21.53 | 69.9 | 관찰 | — | long_trend:insufficient |
| KRW-ENA | 20.34 | 144.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-CASHCAT | 20.04 | 79.4 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-PUFFER | 18.19 | 24.8 | 관찰 | — | long_trend:insufficient |
| KRW-VVV | 17.65 | 32040.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release | market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-FIL | 17.63 | 705.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-TRX | 17.54 | 392.0 | 관찰 | m15:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-ETH | 17.35 | 2247000.0 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-SENT, KRW-MON
- 4시간 비용 차감 후 상승 후보 KRW-PONS, KRW-SENT, KRW-BCH
- 24시간 +10% 후보 KRW-SENT, KRW-PONS, KRW-BCH
- 24시간 +20% 후보 KRW-PONS, KRW-SENT, KRW-CASHCAT
- 24시간 +30% 후보 KRW-PONS, KRW-SENT, KRW-CASHCAT
- 24시간 +50% 후보 KRW-PONS, KRW-PIEVERSE, KRW-ELSA
- 장기 하락 후 급반등 후보 KRW-BCH, KRW-SUI, KRW-ONDO
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-DOOD, KRW-PRL, KRW-CKB, KRW-LAYER, KRW-ORCA
- Timing unconfirmed: KRW-MBL, KRW-COW, KRW-STEEM, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
