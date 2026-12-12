# Surge V2.0

- 완료 캔들 기준 2026-12-12T01:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 43개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 42.41 | 1354.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:bb_squeeze_release | — |
| KRW-PIEVERSE | 35.76 | 6205.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-ONG | 34.44 | 72.4 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-DATA | 32.50 | 76.4 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-XPL | 31.98 | 34.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-PONS | 30.90 | 169.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-ALGO | 28.28 | 136.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-AXIS | 25.90 | 98.6 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-TRX | 24.14 | 364.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-ERA | 22.56 | 62.7 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 22.52 | 76.1 | 관찰 | m15:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-VVV | 22.26 | 30280.0 | 관찰 | m15:relative_volume | — |
| KRW-CASHCAT | 22.23 | 69.7 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, trade_flow:missing |
| KRW-BREV | 21.84 | 69.4 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:spring_reclaim, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-BTC | 20.87 | 64450000.0 | 관찰 | m15:relative_volume, h1:breakout20, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-PONS, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-XPL, KRW-ALGO, KRW-USDT
- 24시간 +10% 후보 KRW-XPL, KRW-ALGO, KRW-USDT
- 24시간 +20% 후보 KRW-ALGO, KRW-XPL, KRW-USDT
- 24시간 +30% 후보 KRW-AXIS, KRW-ALGO, KRW-PONS
- 24시간 +50% 후보 KRW-AXIS, KRW-CKB, KRW-ZETA
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
