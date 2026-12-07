# Surge V2.0

- 완료 캔들 기준 2026-12-07T01:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 44개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-AAVE | 29.68 | 116000.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-BIGTIME | 29.01 | 5.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-DOS | 28.09 | 67.3 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-AXIS | 27.31 | 73.2 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-MMT | 26.94 | 136.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:rsi_bullish_divergence | long_trend:downtrend |
| KRW-LIT | 25.79 | 2757.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-MPLX | 25.71 | 56.3 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-O | 25.37 | 1127.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:insufficient |
| KRW-TRX | 25.07 | 360.0 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-HYPE | 22.40 | 83150.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-VANA | 21.28 | 806.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-WLD | 20.48 | 281.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-CPOOL | 20.46 | 21.2 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-ARB | 19.83 | 148.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-LINK | 17.93 | 10210.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-ALGO, KRW-AXIS
- 4시간 비용 차감 후 상승 후보 KRW-AAVE, KRW-SHIB, KRW-ETC
- 24시간 +10% 후보 KRW-TRX, KRW-MPLX, KRW-DATA
- 24시간 +20% 후보 KRW-MPLX, KRW-ALGO, KRW-TRX
- 24시간 +30% 후보 KRW-ALGO, KRW-MPLX, KRW-O
- 24시간 +50% 후보 KRW-O, KRW-CPOOL, KRW-AXIS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
