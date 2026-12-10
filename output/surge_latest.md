# Surge V2.0

- 완료 캔들 기준 2026-12-10T00:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 57개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-VVV | 49.57 | 33300.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | — |
| KRW-SANC | 48.32 | 69.7 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-STX | 41.90 | 289.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-DOS | 32.53 | 79.2 | 관찰 | m15:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-USDT | 32.18 | 1347.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | — |
| KRW-BARD | 32.03 | 78.3 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ELSA | 28.48 | 146.0 | 관찰 | — | — |
| KRW-HYPE | 27.64 | 86700.0 | 관찰 | m15:btc_outperformance | long_trend:insufficient |
| KRW-CP | 27.44 | 5.97 | 관찰 | h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-SHIB | 26.08 | 0.00446 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume | long_trend:downtrend |
| KRW-BERA | 25.75 | 86.8 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRX | 24.72 | 366.0 | 관찰 | m15:bb_squeeze_release, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SAND | 22.06 | 39.0 | 관찰 | m15:breakout20, m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-PIEVERSE | 21.95 | 5840.0 | 관찰 | m15:relative_volume | trade_flow:missing |
| KRW-TAO | 20.55 | 202400.0 | 관찰 | h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h4:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-VVV, KRW-SANC, KRW-ELSA
- 4시간 비용 차감 후 상승 후보 KRW-SANC, KRW-HYPE, KRW-VVV
- 24시간 +10% 후보 KRW-VVV, KRW-SANC, KRW-HYPE
- 24시간 +20% 후보 KRW-VVV, KRW-SANC, KRW-DOS
- 24시간 +30% 후보 KRW-SANC, KRW-VVV, KRW-DOS
- 24시간 +50% 후보 KRW-SANC, KRW-VVV, KRW-TRUST
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-GEOD, KRW-BEAM, KRW-BERA, KRW-PROS
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
