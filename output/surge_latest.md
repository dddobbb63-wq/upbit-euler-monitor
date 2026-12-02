# Surge V2.0

- 완료 캔들 기준 2026-12-02T15:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 78개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-SENT | 54.29 | 36.6 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-FLOCK | 49.15 | 38.5 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PYTH | 36.72 | 65.9 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRX | 34.04 | 394.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-UNI | 33.79 | 6525.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-AVAX | 33.59 | 8705.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ENS | 31.32 | 4540.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume | long_trend:downtrend |
| KRW-HYPE | 31.14 | 89500.0 | 관찰 | m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume | long_trend:insufficient |
| KRW-SOON | 28.10 | 359.0 | 관찰 | m15:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-MEGA | 27.62 | 52.4 | 관찰 | m15:btc_outperformance, h1:breakout20, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 26.44 | 1346.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | — |
| KRW-SAND | 26.35 | 45.6 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CASHCAT | 24.76 | 77.9 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-DOS | 23.72 | 94.0 | 관찰 | h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h4:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-GTC | 23.69 | 167.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-SENT, KRW-CASHCAT, KRW-PYTH
- 4시간 비용 차감 후 상승 후보 KRW-SENT, KRW-SOON, KRW-VVV
- 24시간 +10% 후보 KRW-SENT, KRW-SOON, KRW-VVV
- 24시간 +20% 후보 KRW-SENT, KRW-SOON, KRW-CASHCAT
- 24시간 +30% 후보 KRW-SENT, KRW-CASHCAT, KRW-PYTH
- 24시간 +50% 후보 KRW-ELSA, KRW-CASHCAT, KRW-SENT
- 장기 하락 후 급반등 후보 KRW-APT, KRW-XPL, KRW-PENGU
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-NCT, KRW-PRL
- Timing unconfirmed: KRW-MBL, KRW-STEEM, KRW-CKB, KRW-WAXP
- Already moved: KRW-CP
- Low liquidity, negative CMF and missing flow remain explicit risks.
