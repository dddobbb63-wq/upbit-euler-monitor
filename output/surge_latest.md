# Surge V2.0

- 완료 캔들 기준 2026-12-10T03:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 57개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CHIP | 42.44 | 29.1 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRUST | 40.04 | 112.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRX | 25.97 | 365.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-USDT | 25.80 | 1345.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | — |
| KRW-O | 22.20 | 1080.0 | 관찰 | m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-NIL | 21.43 | 52.3 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-CP | 20.75 | 5.87 | 관찰 | h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-ELSA | 20.35 | 142.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance | — |
| KRW-AAVE | 18.87 | 124500.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SUI | 18.81 | 804.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AXIS | 17.18 | 86.5 | 관찰 | h1:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-SANC | 15.35 | 68.7 | 관찰 | m15:spring_reclaim, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-DOS | 15.24 | 77.0 | 관찰 | h4:breakout20, h4:btc_outperformance | long_trend:insufficient |
| KRW-PIEVERSE | 15.09 | 5820.0 | 관찰 | m15:bb_squeeze_release, m15:spring_reclaim, m15:btc_outperformance, h1:btc_outperformance | trade_flow:missing |
| KRW-TAO | 15.04 | 203300.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:rsi_bullish_divergence, h4:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-TRUST, KRW-CP, KRW-CHIP
- 4시간 비용 차감 후 상승 후보 KRW-ELSA, KRW-AAVE, KRW-CHIP
- 24시간 +10% 후보 KRW-ELSA, KRW-NIL, KRW-DOS
- 24시간 +20% 후보 KRW-ELSA, KRW-CP, KRW-DOS
- 24시간 +30% 후보 KRW-TRUST, KRW-CP, KRW-ELSA
- 24시간 +50% 후보 KRW-TRUST, KRW-AXIS, KRW-CP
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-GEOD, KRW-BEAM, KRW-BERA, KRW-PROS
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
