# Surge V2.0

- 완료 캔들 기준 2026-12-09T05:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 46개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CP | 40.73 | 6.59 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-DOS | 35.66 | 75.8 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-TRX | 28.57 | 361.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend |
| KRW-ONG | 23.06 | 63.5 | 관찰 | h1:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-CT | 20.65 | 202.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-PEPE | 17.60 | 0.00496 | 관찰 | h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-O | 17.38 | 1162.0 | 관찰 | m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-STX | 16.47 | 278.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-PIEVERSE | 15.45 | 5495.0 | 관찰 | — | — |
| KRW-USDT | 14.59 | 1346.0 | 관찰 | h4:relative_volume | — |
| KRW-CASHCAT | 10.67 | 60.5 | 관찰 | h4:bb_squeeze_release | long_trend:insufficient |
| KRW-BTC | 10.03 | 64107000.0 | 관찰 | h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-HYPE | 9.72 | 79900.0 | 관찰 | h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-PRL | 8.73 | 74.7 | 관찰 | h1:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-MMT | 8.55 | 140.0 | 관찰 | h1:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CP, KRW-PIEVERSE, KRW-DOS
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-CP, KRW-ONG
- 24시간 +10% 후보 KRW-CP, KRW-CT, KRW-PIEVERSE
- 24시간 +20% 후보 KRW-CP, KRW-CT, KRW-PIEVERSE
- 24시간 +30% 후보 KRW-CP, KRW-PIEVERSE, KRW-DOS
- 24시간 +50% 후보 KRW-CP, KRW-PIEVERSE, KRW-DOS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
