# Surge V2.0

- 완료 캔들 기준 2026-12-09T11:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 71개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-LA | 44.52 | 41.6 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-GTC | 44.11 | 139.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-USDC | 35.80 | 1348.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:spring_reclaim, h4:relative_volume | — |
| KRW-UP2 | 27.84 | 55.5 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-LIT | 27.74 | 2380.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-DRV | 27.63 | 419.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-AVAX | 26.91 | 7685.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-ATOM | 25.78 | 1346.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release, h1:spring_reclaim, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-ELSA | 24.17 | 142.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume | — |
| KRW-TRX | 23.98 | 364.0 | 관찰 | h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-DOS | 23.60 | 76.4 | 관찰 | h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-HYPE | 23.36 | 82700.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-BTC | 22.60 | 65584000.0 | 관찰 | h1:relative_volume, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-XLM | 22.30 | 165.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-CP | 19.71 | 5.78 | 관찰 | m15:rsi_bullish_divergence, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-DRV, KRW-ELSA, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-LA, KRW-PROM, KRW-HYPE
- 24시간 +10% 후보 KRW-LA, KRW-GTC, KRW-ELSA
- 24시간 +20% 후보 KRW-LA, KRW-ELSA, KRW-GTC
- 24시간 +30% 후보 KRW-LA, KRW-ELSA, KRW-GTC
- 24시간 +50% 후보 KRW-UP2, KRW-DRV, KRW-CP
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
