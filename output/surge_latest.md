# Surge V2.0

- 완료 캔들 기준 2026-12-07T11:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 84개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-CAP | 32.63 | 116.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-CASHCAT | 32.61 | 67.8 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-VVV | 30.78 | 32650.0 | 관찰 | h1:relative_volume, h4:relative_volume, h4:breakout20, h1:verified_trade_buy_pressure | — |
| KRW-KITE | 25.62 | 127.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance | long_trend:downtrend |
| KRW-PROM | 25.24 | 6720.0 | 관찰 | h1:btc_outperformance, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-PONS | 24.75 | 133.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-O | 23.43 | 1141.0 | 관찰 | h1:bb_squeeze_release | long_trend:insufficient |
| KRW-STX | 23.25 | 299.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 22.52 | 1355.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume | — |
| KRW-CT | 21.77 | 189.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-DOS | 21.08 | 69.2 | 관찰 | m15:btc_outperformance | long_trend:insufficient |
| KRW-BCH | 20.31 | 254500.0 | 관찰 | h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ONG | 20.30 | 59.7 | 관찰 | h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-HYPE | 20.27 | 82700.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-AVAX | 20.12 | 7755.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-CAP, KRW-PROM
- 4시간 비용 차감 후 상승 후보 KRW-VVV, KRW-PROM, KRW-O
- 24시간 +10% 후보 KRW-VVV, KRW-PROM, KRW-CASHCAT
- 24시간 +20% 후보 KRW-VVV, KRW-CASHCAT, KRW-PROM
- 24시간 +30% 후보 KRW-O, KRW-CASHCAT, KRW-VVV
- 24시간 +50% 후보 KRW-O, KRW-CASHCAT, KRW-PONS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
