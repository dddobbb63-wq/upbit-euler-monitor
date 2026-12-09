# Surge V2.0

- 완료 캔들 기준 2026-12-08T23:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 44개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-BIGTIME | 27.45 | 6.02 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PIEVERSE | 25.95 | 5655.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance | market_alert:TRADING_VOLUME_SOARING |
| KRW-AXIS | 25.75 | 79.1 | 관찰 | m15:relative_volume, m15:btc_outperformance, h4:btc_outperformance | long_trend:insufficient |
| KRW-VVV | 25.32 | 31000.0 | 관찰 | m15:bb_squeeze_release, h4:bb_squeeze_release | trade_flow:missing |
| KRW-HYPE | 23.70 | 80000.0 | 관찰 | h4:btc_outperformance | long_trend:insufficient |
| KRW-CT | 23.59 | 202.0 | 관찰 | h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-META2 | 21.69 | 2660.0 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-TRX | 20.46 | 364.0 | 관찰 | — | long_trend:downtrend |
| KRW-USDT | 19.42 | 1348.0 | 관찰 | h1:spring_reclaim, h1:verified_trade_buy_pressure | — |
| KRW-PEPE | 18.22 | 0.005 | 관찰 | h4:btc_outperformance | long_trend:downtrend |
| KRW-NEAR | 16.94 | 3965.0 | 관찰 | h4:btc_outperformance | long_trend:downtrend |
| KRW-O | 16.52 | 1157.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-DOS | 15.72 | 72.7 | 관찰 | h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-BTC | 14.37 | 63751000.0 | 관찰 | — | long_trend:downtrend, trade_flow:missing |
| KRW-ENS | 13.68 | 3824.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-AXIS, KRW-PIEVERSE, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-PEPE, KRW-TRX
- 24시간 +10% 후보 KRW-CT, KRW-PEPE, KRW-O
- 24시간 +20% 후보 KRW-CT, KRW-O, KRW-HYPE
- 24시간 +30% 후보 KRW-O, KRW-AXIS, KRW-PIEVERSE
- 24시간 +50% 후보 KRW-AXIS, KRW-PIEVERSE, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
