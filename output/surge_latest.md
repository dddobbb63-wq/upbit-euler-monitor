# Surge V2.0

- 완료 캔들 기준 2026-12-07T23:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 42개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-O | 32.33 | 1162.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-USDT | 27.43 | 1355.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:verified_trade_buy_pressure | — |
| KRW-SANC | 23.23 | 70.6 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-NEAR | 22.51 | 3974.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-ADA | 20.14 | 176.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-STX | 19.95 | 288.0 | 관찰 | m15:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-BCH | 19.87 | 251700.0 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-BTC | 19.23 | 64374000.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-DOS | 18.70 | 69.2 | 관찰 | — | long_trend:insufficient, trade_flow:missing |
| KRW-TRX | 18.51 | 361.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ETC | 17.59 | 6415.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-XLM | 16.86 | 168.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PEPE | 16.58 | 0.00488 | 관찰 | h4:btc_outperformance | long_trend:downtrend, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS, trade_flow:missing |
| KRW-SHIB | 14.16 | 0.00445 | 관찰 | m15:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-XRP | 12.96 | 1068.0 | 관찰 | m15:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-SANC, KRW-BCH
- 4시간 비용 차감 후 상승 후보 KRW-O, KRW-XLM, KRW-NEAR
- 24시간 +10% 후보 KRW-O, KRW-NEAR, KRW-SANC
- 24시간 +20% 후보 KRW-O, KRW-SANC, KRW-NEAR
- 24시간 +30% 후보 KRW-O, KRW-SANC, KRW-NEAR
- 24시간 +50% 후보 KRW-O, KRW-ALGO, KRW-SANC
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
