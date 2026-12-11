# Surge V2.0

- 완료 캔들 기준 2026-12-11T21:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 51개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-SOON | 38.21 | 321.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-SENT | 33.06 | 35.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-O | 31.77 | 908.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-CASHCAT | 30.25 | 67.4 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-USDT | 28.79 | 1354.0 | 관찰 | h4:bb_squeeze_release | — |
| KRW-DOS | 25.94 | 76.5 | 관찰 | h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-PONS | 21.97 | 159.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, market_alert:CONCENTRATION_OF_SMALL_ACCOUNTS |
| KRW-BCH | 21.95 | 257700.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-TRUST | 20.97 | 110.0 | 관찰 | m15:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PIEVERSE | 20.50 | 6205.0 | 관찰 | h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-VVV | 18.80 | 29500.0 | 관찰 | m15:relative_volume | — |
| KRW-MPLX | 16.49 | 55.7 | 관찰 | — | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-CT | 16.48 | 192.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-HYPE | 16.03 | 79800.0 | 관찰 | h4:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-XLM | 15.23 | 167.0 | 관찰 | m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-CASHCAT, KRW-PONS
- 4시간 비용 차감 후 상승 후보 KRW-SENT, KRW-SOON, KRW-PONS
- 24시간 +10% 후보 KRW-SENT, KRW-PONS, KRW-BCH
- 24시간 +20% 후보 KRW-PONS, KRW-SENT, KRW-SOON
- 24시간 +30% 후보 KRW-PONS, KRW-SENT, KRW-O
- 24시간 +50% 후보 KRW-O, KRW-CASHCAT, KRW-PONS
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
