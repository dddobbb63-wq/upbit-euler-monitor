# Surge V2.0

- 완료 캔들 기준 2026-12-07T06:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 57개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-VVV | 36.91 | 33820.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance | — |
| KRW-LIT | 25.18 | 2773.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-ALGO | 24.72 | 169.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:downtrend |
| KRW-ETC | 22.92 | 6510.0 | 관찰 | m15:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-O | 22.06 | 1169.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-BTC | 22.00 | 65528000.0 | 관찰 | h1:relative_volume, h1:breakout20 | long_trend:downtrend, trade_flow:missing |
| KRW-TRX | 21.20 | 361.0 | 관찰 | h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-JUP | 20.35 | 289.0 | 관찰 | h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-STX | 19.95 | 289.0 | 관찰 | — | long_trend:downtrend |
| KRW-DOS | 19.86 | 69.1 | 관찰 | — | long_trend:insufficient |
| KRW-ETH | 19.29 | 2030000.0 | 관찰 | h1:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-PUFFER | 19.03 | 19.3 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:insufficient |
| KRW-AVAX | 18.58 | 7875.0 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-PROS | 18.39 | 789.0 | 관찰 | — | trade_flow:missing |
| KRW-MPLX | 18.05 | 56.1 | 관찰 | h4:relative_volume | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-VVV, KRW-ALGO, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-VVV, KRW-ATOM, KRW-JUP
- 24시간 +10% 후보 KRW-VVV, KRW-ATOM, KRW-PUFFER
- 24시간 +20% 후보 KRW-VVV, KRW-O, KRW-PUFFER
- 24시간 +30% 후보 KRW-VVV, KRW-O, KRW-ALGO
- 24시간 +50% 후보 KRW-ALGO, KRW-O, KRW-VVV
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
