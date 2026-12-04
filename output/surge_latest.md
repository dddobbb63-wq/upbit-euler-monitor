# Surge V2.0

- 완료 캔들 기준 2026-12-04T06:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 82개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PROS | 54.24 | 858.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-MOVE | 35.40 | 5.96 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-CT | 35.29 | 196.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDC | 33.48 | 1363.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-SOON | 28.28 | 319.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 28.16 | 1361.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-PROM | 23.49 | 5265.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-DRV | 22.86 | 501.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-VVV | 22.70 | 29610.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-MMT | 21.84 | 144.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 21.76 | 79.1 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-KITE | 20.17 | 144.0 | 관찰 | m15:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CP | 20.00 | 6.94 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-SAHARA | 19.62 | 6.1 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-SANC | 18.56 | 74.3 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PROS, KRW-CT, KRW-DOS
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-PROS, KRW-DRV
- 24시간 +10% 후보 KRW-CT, KRW-PROS, KRW-USDC
- 24시간 +20% 후보 KRW-PROS, KRW-CT, KRW-DRV
- 24시간 +30% 후보 KRW-PROS, KRW-CT, KRW-SANC
- 24시간 +50% 후보 KRW-PROS, KRW-DOS, KRW-ELSA
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-GAS
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
