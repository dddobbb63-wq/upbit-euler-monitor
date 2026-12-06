# Surge V2.0

- 완료 캔들 기준 2026-12-06T15:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 50개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-QUID | 39.48 | 45.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:insufficient |
| KRW-TRX | 29.24 | 361.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-KITE | 28.94 | 130.0 | 관찰 | m15:rsi_bullish_divergence, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-USDC | 27.92 | 1374.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | — |
| KRW-KAIA | 27.25 | 33.9 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-POL | 24.56 | 85.7 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PUFFER | 24.18 | 19.8 | 관찰 | m15:relative_volume, h4:rsi_bullish_divergence, h4:spring_reclaim, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-POD | 23.58 | 410.0 | 관찰 | — | long_trend:insufficient |
| KRW-HYPE | 19.90 | 84350.0 | 관찰 | h1:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-DATA | 18.23 | 71.5 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-VVV | 17.61 | 32240.0 | 관찰 | h1:relative_volume, h4:rsi_bullish_divergence | — |
| KRW-SANC | 17.27 | 64.8 | 관찰 | h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-O | 17.16 | 1172.0 | 관찰 | — | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-DOS | 16.89 | 68.5 | 관찰 | — | long_trend:insufficient, trade_flow:missing |
| KRW-BIRB | 16.53 | 73.2 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PUFFER, KRW-QUID, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-KAIA, KRW-BIRB, KRW-HYPE
- 24시간 +10% 후보 KRW-KAIA, KRW-BARD, KRW-TRX
- 24시간 +20% 후보 KRW-O, KRW-KAIA, KRW-AXIS
- 24시간 +30% 후보 KRW-O, KRW-CASHCAT, KRW-AXIS
- 24시간 +50% 후보 KRW-CASHCAT, KRW-O, KRW-QUID
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
