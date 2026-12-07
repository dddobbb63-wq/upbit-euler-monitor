# Surge V2.0

- 완료 캔들 기준 2026-12-07T04:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 46개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-TRX | 23.98 | 362.0 | 관찰 | h1:relative_volume | long_trend:downtrend |
| KRW-ETH | 18.89 | 2009000.0 | 관찰 | h1:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-MMT | 18.53 | 141.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SHIB | 17.84 | 0.00443 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-USDT | 17.13 | 1367.0 | 관찰 | h1:relative_volume | — |
| KRW-O | 17.04 | 1172.0 | 관찰 | — | long_trend:insufficient |
| KRW-VVV | 16.58 | 32000.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | — |
| KRW-LINK | 16.22 | 10420.0 | 관찰 | h1:rsi_bullish_divergence | long_trend:downtrend |
| KRW-DOS | 16.19 | 68.7 | 관찰 | — | long_trend:insufficient |
| KRW-SOL | 15.76 | 83850.0 | 관찰 | m15:rsi_bullish_divergence | long_trend:downtrend |
| KRW-MPLX | 15.75 | 56.0 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-AAVE | 15.14 | 117800.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-ETC | 13.67 | 6390.0 | 관찰 | — | long_trend:downtrend, trade_flow:missing |
| KRW-ADA | 12.78 | 176.0 | 관찰 | — | long_trend:downtrend, trade_flow:missing |
| KRW-BERA | 12.66 | 85.1 | 관찰 | h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-MMT, KRW-ALGO
- 4시간 비용 차감 후 상승 후보 KRW-AAVE, KRW-MMT, KRW-ETH
- 24시간 +10% 후보 KRW-AAVE, KRW-TRX, KRW-MMT
- 24시간 +20% 후보 KRW-MMT, KRW-O, KRW-DOS
- 24시간 +30% 후보 KRW-O, KRW-MMT, KRW-DOS
- 24시간 +50% 후보 KRW-O, KRW-ALGO, KRW-CPOOL
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
