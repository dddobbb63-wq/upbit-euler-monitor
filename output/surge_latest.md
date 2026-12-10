# Surge V2.0

- 완료 캔들 기준 2026-12-10T01:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 56개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-TRX | 42.46 | 365.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-VVV | 40.79 | 33360.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:bb_squeeze_release | — |
| KRW-DOS | 32.51 | 75.3 | 관찰 | m15:relative_volume, h1:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:insufficient |
| KRW-CP | 29.86 | 5.86 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-USDT | 29.26 | 1346.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release | — |
| KRW-PEPE | 28.27 | 0.0048 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-SANC | 27.95 | 68.7 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-STX | 27.93 | 280.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-ELSA | 26.44 | 142.0 | 관찰 | m15:relative_volume, h1:relative_volume | — |
| KRW-O | 24.36 | 1078.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-CHIP | 24.12 | 27.1 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-HYPE | 23.73 | 84850.0 | 관찰 | m15:relative_volume | long_trend:insufficient |
| KRW-AAVE | 19.96 | 122700.0 | 관찰 | m15:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-BTC | 18.96 | 66337000.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-CT | 18.54 | 193.0 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-CP, KRW-DOS
- 4시간 비용 차감 후 상승 후보 KRW-VVV, KRW-HYPE, KRW-PIEVERSE
- 24시간 +10% 후보 KRW-VVV, KRW-HYPE, KRW-PIEVERSE
- 24시간 +20% 후보 KRW-VVV, KRW-DOS, KRW-PIEVERSE
- 24시간 +30% 후보 KRW-DOS, KRW-VVV, KRW-ELSA
- 24시간 +50% 후보 KRW-CP, KRW-DOS, KRW-ELSA
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-GEOD, KRW-BEAM, KRW-BERA, KRW-PROS
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
