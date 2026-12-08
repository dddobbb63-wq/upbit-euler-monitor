# Surge V2.0

- 완료 캔들 기준 2026-12-08T01:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 41개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-SANC | 52.86 | 67.4 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-NEAR | 31.18 | 3919.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ERA | 26.29 | 69.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend |
| KRW-HYPE | 23.44 | 77900.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, h1:relative_volume, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-PEPE | 21.42 | 0.00488 | 관찰 | m15:relative_volume, m15:spring_reclaim | long_trend:downtrend |
| KRW-BABY | 21.27 | 7.4 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDT | 20.90 | 1353.0 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence | — |
| KRW-SHIB | 20.27 | 0.00444 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-TRX | 18.19 | 360.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-ATOM | 17.20 | 1399.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume | long_trend:downtrend |
| KRW-ETC | 16.89 | 6415.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-BIGTIME | 15.01 | 5.71 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-O | 13.35 | 1156.0 | 관찰 | h1:btc_outperformance | long_trend:insufficient |
| KRW-ARB | 13.29 | 142.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-SUI | 12.94 | 797.0 | 관찰 | m15:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-SANC, KRW-ERA, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-SANC, KRW-NEAR, KRW-O
- 24시간 +10% 후보 KRW-SANC, KRW-O, KRW-NEAR
- 24시간 +20% 후보 KRW-SANC, KRW-O, KRW-NEAR
- 24시간 +30% 후보 KRW-SANC, KRW-O, KRW-NEAR
- 24시간 +50% 후보 KRW-SANC, KRW-ERA, KRW-ALGO
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
