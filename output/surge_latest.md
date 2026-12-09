# Surge V2.0

- 완료 캔들 기준 2026-12-09T19:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 64개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-DOS | 31.06 | 77.7 | 관찰 | h4:relative_volume, h4:breakout20 | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-HYPE | 28.40 | 84750.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-SANC | 27.89 | 70.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-BTC | 27.88 | 68192000.0 | 관찰 | h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:rsi_bullish_divergence | long_trend:downtrend, trade_flow:missing |
| KRW-TRX | 26.83 | 365.0 | 관찰 | h4:breakout20, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-ETH | 25.00 | 2026000.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-CHIP | 24.44 | 27.5 | 관찰 | m15:btc_outperformance, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-CP | 22.46 | 5.84 | 관찰 | m15:bb_squeeze_release, h1:rsi_bullish_divergence, h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-OPG | 21.17 | 190.0 | 관찰 | h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-VVV | 20.01 | 32260.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | — |
| KRW-ARX | 19.78 | 228.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-ELSA | 19.77 | 142.0 | 관찰 | h1:verified_trade_buy_pressure | — |
| KRW-SOL | 19.07 | 83650.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-AVAX | 17.89 | 7800.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-TRUST | 17.06 | 104.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-CHIP, KRW-OPG, KRW-ELSA
- 4시간 비용 차감 후 상승 후보 KRW-HYPE, KRW-PIEVERSE, KRW-BTC
- 24시간 +10% 후보 KRW-BTC, KRW-HYPE, KRW-DOS
- 24시간 +20% 후보 KRW-PIEVERSE, KRW-DOS, KRW-HYPE
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-DOS, KRW-VVV
- 24시간 +50% 후보 KRW-CP, KRW-TRUST, KRW-ELSA
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BEAM, KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
