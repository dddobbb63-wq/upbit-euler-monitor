# Surge V2.0

- 완료 캔들 기준 2026-12-11T22:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 45개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-SOON | 38.54 | 322.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 37.10 | 78.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-SENT | 35.95 | 35.2 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-USDT | 32.16 | 1355.0 | 관찰 | h1:bb_squeeze_release, h4:bb_squeeze_release | — |
| KRW-HYPE | 30.87 | 81100.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PONS | 28.91 | 157.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-ONG | 28.03 | 72.6 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-TRUST | 26.91 | 111.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-MPLX | 26.85 | 56.4 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-CASHCAT | 24.21 | 68.5 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient |
| KRW-PIEVERSE | 20.72 | 6285.0 | 관찰 | h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-XPL | 19.21 | 34.5 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:spring_reclaim, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-VVV | 17.76 | 29930.0 | 관찰 | m15:relative_volume, h1:btc_outperformance | trade_flow:missing |
| KRW-SHIB | 17.43 | 0.0044 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-ERA | 16.79 | 64.1 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-DOS, KRW-HYPE, KRW-PONS
- 4시간 비용 차감 후 상승 후보 KRW-SENT, KRW-SOON, KRW-USDT
- 24시간 +10% 후보 KRW-SENT, KRW-PONS, KRW-USDT
- 24시간 +20% 후보 KRW-PONS, KRW-SENT, KRW-TRUST
- 24시간 +30% 후보 KRW-PONS, KRW-DOS, KRW-TRUST
- 24시간 +50% 후보 KRW-DOS, KRW-HYPE, KRW-PONS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
