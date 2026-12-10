# Surge V2.0

- 완료 캔들 기준 2026-12-10T23:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 39개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 42.37 | 1360.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-CAP | 42.33 | 136.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-PEPE | 39.65 | 0.00495 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRX | 30.41 | 366.0 | 관찰 | m15:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ALGO | 25.02 | 131.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-PIEVERSE | 24.33 | 5975.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-TRUST | 22.90 | 102.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AXIS | 22.85 | 85.3 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-AVAX | 22.56 | 7595.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-DOS | 22.56 | 73.4 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:insufficient |
| KRW-PONS | 22.04 | 145.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-SOL | 20.44 | 79000.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:downtrend |
| KRW-SHIB | 20.18 | 0.00438 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-ONDO | 19.75 | 301.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-LINK | 19.05 | 9790.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-CAP, KRW-TRUST
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-CAP, KRW-PIEVERSE
- 24시간 +10% 후보 KRW-USDT, KRW-CAP, KRW-PIEVERSE
- 24시간 +20% 후보 KRW-CAP, KRW-USDT, KRW-ALGO
- 24시간 +30% 후보 KRW-CAP, KRW-ALGO, KRW-AXIS
- 24시간 +50% 후보 KRW-AXIS, KRW-PONS, KRW-TRUST
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA, KRW-LINEA
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
