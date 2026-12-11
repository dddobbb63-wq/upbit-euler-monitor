# Surge V2.0

- 완료 캔들 기준 2026-12-11T23:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 43개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-SOON | 39.10 | 323.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 35.33 | 1356.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release | — |
| KRW-BCH | 34.70 | 256300.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PIEVERSE | 32.94 | 6245.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-SENT | 32.33 | 34.8 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-MPLX | 31.51 | 56.4 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-HYPE | 27.61 | 81600.0 | 관찰 | m15:breakout20, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-DOS | 27.32 | 76.8 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-VVV | 21.85 | 29870.0 | 관찰 | m15:relative_volume | — |
| KRW-CASHCAT | 21.77 | 68.0 | 관찰 | m15:btc_outperformance | long_trend:insufficient |
| KRW-ONG | 19.44 | 72.6 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-LINK | 19.41 | 9750.0 | 관찰 | m15:relative_volume, h4:spring_reclaim, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ERA | 18.37 | 63.9 | 관찰 | m15:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-IRYS | 18.11 | 16.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-PONS | 17.61 | 158.0 | 관찰 | m15:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-MPLX, KRW-PONS, KRW-CKB
- 4시간 비용 차감 후 상승 후보 KRW-SENT, KRW-SOON, KRW-BCH
- 24시간 +10% 후보 KRW-SENT, KRW-USDT, KRW-MPLX
- 24시간 +20% 후보 KRW-MPLX, KRW-SENT, KRW-SOON
- 24시간 +30% 후보 KRW-MPLX, KRW-PONS, KRW-SOON
- 24시간 +50% 후보 KRW-MPLX, KRW-CKB, KRW-PONS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
