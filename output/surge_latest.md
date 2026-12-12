# Surge V2.0

- 완료 캔들 기준 2026-12-12T02:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 41개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-MPLX | 46.75 | 59.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-USDT | 35.53 | 1354.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release | — |
| KRW-HYPE | 29.43 | 80700.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-VVV | 25.12 | 30250.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release | — |
| KRW-XPL | 23.01 | 34.6 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-PIEVERSE | 22.64 | 6365.0 | 관찰 | h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-TRX | 21.26 | 364.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SYRUP | 21.00 | 94.6 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-DOS | 20.69 | 75.1 | 관찰 | m15:relative_volume, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-AXIS | 18.79 | 97.6 | 관찰 | m15:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-CKB | 17.69 | 1.74 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-BTC | 17.40 | 64228000.0 | 관찰 | h1:breakout20, h1:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-ALGO | 16.41 | 138.0 | 관찰 | m15:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-NEAR | 16.12 | 3469.0 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence, h4:spring_reclaim | long_trend:downtrend, trade_flow:missing |
| KRW-BCH | 16.03 | 253400.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-MPLX, KRW-CKB, KRW-HYPE
- 4시간 비용 차감 후 상승 후보 KRW-MPLX, KRW-XPL, KRW-HYPE
- 24시간 +10% 후보 KRW-MPLX, KRW-XPL, KRW-HYPE
- 24시간 +20% 후보 KRW-MPLX, KRW-XPL, KRW-HYPE
- 24시간 +30% 후보 KRW-MPLX, KRW-HYPE, KRW-AXIS
- 24시간 +50% 후보 KRW-MPLX, KRW-CKB, KRW-AXIS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
