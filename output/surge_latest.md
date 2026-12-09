# Surge V2.0

- 완료 캔들 기준 2026-12-09T18:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 79개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-DOS | 28.82 | 78.0 | 관찰 | h4:relative_volume, h4:breakout20 | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-VVV | 28.30 | 32240.0 | 관찰 | h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release | — |
| KRW-HYPE | 27.79 | 85150.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-ARX | 26.66 | 230.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-BTC | 26.35 | 68232000.0 | 관찰 | h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-TRX | 26.03 | 366.0 | 관찰 | h4:breakout20, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-CHIP | 25.59 | 28.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-SANC | 24.88 | 69.8 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-PROM | 24.00 | 6785.0 | 관찰 | — | long_trend:insufficient |
| KRW-CASHCAT | 23.95 | 68.7 | 관찰 | h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-CP | 23.35 | 5.88 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-ETH | 22.95 | 2027000.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-FOLD | 21.56 | 32.4 | 관찰 | m15:rsi_bullish_divergence, h4:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-PIEVERSE | 20.65 | 5880.0 | 관찰 | — | — |
| KRW-GTC | 19.88 | 137.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-VVV, KRW-ELSA, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-HYPE, KRW-PROM, KRW-PIEVERSE
- 24시간 +10% 후보 KRW-BTC, KRW-HYPE, KRW-CASHCAT
- 24시간 +20% 후보 KRW-CASHCAT, KRW-PIEVERSE, KRW-VVV
- 24시간 +30% 후보 KRW-VVV, KRW-PIEVERSE, KRW-CASHCAT
- 24시간 +50% 후보 KRW-VVV, KRW-CP, KRW-TRUST
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BEAM, KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
