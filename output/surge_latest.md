# Surge V2.0

- 완료 캔들 기준 2026-12-08T02:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 44개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-DOS | 37.19 | 72.1 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-BABY | 30.38 | 7.39 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:btc_outperformance | long_trend:downtrend |
| KRW-SANC | 24.00 | 67.3 | 관찰 | h1:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-O | 23.98 | 1179.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance | long_trend:insufficient |
| KRW-ERA | 22.96 | 70.3 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-TRX | 13.60 | 359.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDT | 13.23 | 1350.0 | 관찰 | h1:rsi_bullish_divergence, h1:verified_trade_buy_pressure | — |
| KRW-NEAR | 12.88 | 3919.0 | 관찰 | h1:btc_outperformance | long_trend:downtrend |
| KRW-HYPE | 12.19 | 78300.0 | 관찰 | h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PEPE | 11.72 | 0.00487 | 관찰 | m15:spring_reclaim, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SEI | 7.79 | 42.2 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-BCH | 6.58 | 248800.0 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend |
| KRW-STX | 5.83 | 285.0 | 관찰 | — | long_trend:downtrend, trade_flow:missing |
| KRW-ETC | 5.70 | 6425.0 | 관찰 | m15:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-SHIB | 5.49 | 0.00446 | 관찰 | m15:rsi_bullish_divergence, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-SANC, KRW-DOS, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-O, KRW-NEAR, KRW-DOS
- 24시간 +10% 후보 KRW-DOS, KRW-O, KRW-NEAR
- 24시간 +20% 후보 KRW-DOS, KRW-O, KRW-NEAR
- 24시간 +30% 후보 KRW-DOS, KRW-O, KRW-SANC
- 24시간 +50% 후보 KRW-SANC, KRW-O, KRW-ERA
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
