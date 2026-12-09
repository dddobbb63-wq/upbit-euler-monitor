# Surge V2.0

- 완료 캔들 기준 2026-12-09T09:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 69개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-HYPE | 38.92 | 81250.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-ONDO | 38.02 | 309.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:rsi_bullish_divergence, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-BTC | 35.38 | 64822000.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-CASHCAT | 33.34 | 63.7 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume | long_trend:insufficient |
| KRW-O | 31.88 | 1176.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-GTC | 29.45 | 139.0 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-QUID | 28.77 | 49.6 | 관찰 | m15:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-ETH | 27.58 | 1932000.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume | long_trend:downtrend |
| KRW-DOS | 26.76 | 74.7 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-SUI | 26.59 | 788.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:relative_volume | long_trend:downtrend |
| KRW-PROM | 25.27 | 6710.0 | 관찰 | h1:breakout20, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-ONG | 23.67 | 64.2 | 관찰 | h1:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-PIEVERSE | 22.91 | 5550.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:verified_trade_buy_pressure | — |
| KRW-ELSA | 21.96 | 142.0 | 관찰 | h1:btc_outperformance | — |
| KRW-TRX | 21.76 | 363.0 | 관찰 | h1:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PIEVERSE, KRW-CASHCAT, KRW-HYPE
- 4시간 비용 차감 후 상승 후보 KRW-ELSA, KRW-PROM, KRW-ONG
- 24시간 +10% 후보 KRW-ELSA, KRW-ONG, KRW-DOS
- 24시간 +20% 후보 KRW-ELSA, KRW-ONG, KRW-O
- 24시간 +30% 후보 KRW-ELSA, KRW-CASHCAT, KRW-PIEVERSE
- 24시간 +50% 후보 KRW-CASHCAT, KRW-PIEVERSE, KRW-CP
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
