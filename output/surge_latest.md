# Surge V2.0

- 완료 캔들 기준 2026-12-07T10:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 80개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-ATOM | 38.11 | 1458.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-CT | 37.79 | 192.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-VVV | 33.61 | 33610.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20 | — |
| KRW-TRX | 30.13 | 363.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-CHIP | 29.18 | 27.8 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ATH | 23.73 | 4.08 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-KITE | 23.66 | 129.0 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-SHIB | 23.59 | 0.00451 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-XRP | 23.38 | 1106.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-SUI | 21.96 | 815.0 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-TAO | 21.72 | 213900.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-POD | 20.54 | 395.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:insufficient |
| KRW-HYPE | 20.49 | 83650.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-LINK | 20.23 | 10450.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-PROS | 20.08 | 794.0 | 관찰 | m15:relative_volume | trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CT, KRW-O, KRW-CHIP
- 4시간 비용 차감 후 상승 후보 KRW-VVV, KRW-CT, KRW-ATOM
- 24시간 +10% 후보 KRW-VVV, KRW-CT, KRW-ATOM
- 24시간 +20% 후보 KRW-VVV, KRW-CT, KRW-O
- 24시간 +30% 후보 KRW-VVV, KRW-CT, KRW-O
- 24시간 +50% 후보 KRW-O, KRW-CT, KRW-ALGO
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
