# Surge V2.0

- 완료 캔들 기준 2026-12-06T22:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 39개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-TRX | 30.68 | 361.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDT | 30.40 | 1372.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:spring_reclaim, h1:verified_trade_buy_pressure | — |
| KRW-HYPE | 29.44 | 85100.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-DOS | 26.82 | 68.6 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-ETC | 26.72 | 6325.0 | 관찰 | m15:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-NEAR | 23.17 | 3989.0 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-LINK | 22.94 | 10260.0 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-TAO | 20.50 | 212300.0 | 관찰 | m15:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-LIT | 18.52 | 2860.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-SUI | 18.49 | 800.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:downtrend |
| KRW-O | 18.15 | 1169.0 | 관찰 | m15:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-XLM | 17.42 | 164.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-SOL | 16.33 | 83050.0 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-ADA | 16.25 | 174.0 | 관찰 | m15:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-AXIS | 16.17 | 75.8 | 관찰 | — | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-DOS, KRW-O, KRW-ALGO
- 4시간 비용 차감 후 상승 후보 KRW-ALGO, KRW-HYPE, KRW-TRX
- 24시간 +10% 후보 KRW-TRX, KRW-HYPE, KRW-ALGO
- 24시간 +20% 후보 KRW-ALGO, KRW-DOS, KRW-HYPE
- 24시간 +30% 후보 KRW-DOS, KRW-ALGO, KRW-O
- 24시간 +50% 후보 KRW-WLFI, KRW-DOS, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
