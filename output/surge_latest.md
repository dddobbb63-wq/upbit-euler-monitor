# Surge V2.0

- 완료 캔들 기준 2026-12-06T23:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 39개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-VVV | 34.24 | 32270.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | — |
| KRW-TRX | 30.33 | 361.0 | 관찰 | m15:relative_volume | long_trend:downtrend |
| KRW-IRYS | 28.53 | 16.7 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-LIT | 24.35 | 2829.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-O | 22.68 | 1168.0 | 관찰 | h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-MEGA | 22.34 | 53.1 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 21.95 | 1369.0 | 관찰 | m15:relative_volume | — |
| KRW-NEAR | 21.71 | 3951.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:downtrend |
| KRW-SOL | 21.29 | 83400.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-VIRTUAL | 19.98 | 367.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume | long_trend:downtrend |
| KRW-ETH | 18.95 | 1960000.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-DOS | 18.45 | 69.5 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient |
| KRW-BERA | 18.26 | 83.3 | 관찰 | m15:relative_volume, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-AXIS | 17.69 | 76.2 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-SUI | 17.41 | 802.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-VVV, KRW-IRYS, KRW-O
- 4시간 비용 차감 후 상승 후보 KRW-IRYS, KRW-ALGO, KRW-TRX
- 24시간 +10% 후보 KRW-TRX, KRW-IRYS, KRW-ALGO
- 24시간 +20% 후보 KRW-IRYS, KRW-O, KRW-ALGO
- 24시간 +30% 후보 KRW-O, KRW-IRYS, KRW-ALGO
- 24시간 +50% 후보 KRW-XPL, KRW-VVV, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
