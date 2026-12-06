# Surge V2.0

- 완료 캔들 기준 2026-12-06T20:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 35개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-TRX | 33.55 | 361.0 | 관찰 | m15:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-MEGA | 31.28 | 53.5 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-DOS | 25.55 | 69.1 | 관찰 | m15:relative_volume | long_trend:insufficient |
| KRW-HYPE | 22.74 | 85800.0 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient |
| KRW-LIT | 21.97 | 2960.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-NEAR | 20.37 | 4076.0 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend |
| KRW-SOL | 20.04 | 85150.0 | 관찰 | h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CASHCAT | 19.11 | 65.7 | 관찰 | h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-USDT | 17.63 | 1372.0 | 관찰 | h1:spring_reclaim | — |
| KRW-VVV | 16.48 | 32520.0 | 관찰 | h1:bb_squeeze_release, h4:rsi_bullish_divergence | — |
| KRW-AXIS | 14.37 | 76.1 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-BIRB | 13.54 | 75.6 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-BTC | 13.34 | 64075000.0 | 관찰 | — | long_trend:downtrend, trade_flow:missing |
| KRW-O | 12.48 | 1161.0 | 관찰 | m15:spring_reclaim | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-POL | 12.47 | 85.7 | 관찰 | — | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-XPL, KRW-DOS, KRW-MEGA
- 4시간 비용 차감 후 상승 후보 KRW-ALGO, KRW-BIRB, KRW-HYPE
- 24시간 +10% 후보 KRW-ALGO, KRW-BIRB, KRW-TRX
- 24시간 +20% 후보 KRW-ALGO, KRW-BIRB, KRW-HYPE
- 24시간 +30% 후보 KRW-ALGO, KRW-DOS, KRW-O
- 24시간 +50% 후보 KRW-XPL, KRW-DOS, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
