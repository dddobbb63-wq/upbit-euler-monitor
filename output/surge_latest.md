# Surge V2.0

- 완료 캔들 기준 2026-12-10T05:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 61개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDT | 31.76 | 1345.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | — |
| KRW-DOS | 27.66 | 77.6 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-SEI | 26.66 | 42.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-GTC | 26.60 | 138.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-IRYS | 25.96 | 16.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-ELSA | 25.76 | 143.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-USDC | 24.48 | 1346.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:btc_outperformance, h4:relative_volume | — |
| KRW-SLX | 21.11 | 31.4 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend |
| KRW-TRX | 20.91 | 364.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-O | 20.23 | 1068.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-SAHARA | 19.93 | 5.11 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance | long_trend:downtrend |
| KRW-HBAR | 18.64 | 65.4 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SANC | 18.16 | 68.8 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-NIL | 17.47 | 54.1 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-POL | 16.60 | 84.4 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-ELSA, KRW-NIL
- 4시간 비용 차감 후 상승 후보 KRW-DOS, KRW-ELSA, KRW-POL
- 24시간 +10% 후보 KRW-ELSA, KRW-DOS, KRW-HYPE
- 24시간 +20% 후보 KRW-ELSA, KRW-DOS, KRW-NIL
- 24시간 +30% 후보 KRW-ELSA, KRW-AXIS, KRW-NIL
- 24시간 +50% 후보 KRW-AXIS, KRW-O, KRW-ELSA
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BEAM, KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
