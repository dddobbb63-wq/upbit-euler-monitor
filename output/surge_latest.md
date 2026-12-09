# Surge V2.0

- 완료 캔들 기준 2026-12-09T07:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 61개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PONS | 42.68 | 161.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance | long_trend:insufficient |
| KRW-CT | 29.66 | 199.0 | 관찰 | m15:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-DOS | 27.61 | 76.6 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-O | 25.43 | 1157.0 | 관찰 | m15:relative_volume | long_trend:insufficient |
| KRW-BIRB | 23.80 | 80.4 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-SYRUP | 22.68 | 107.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-CP | 21.37 | 5.85 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-CASHCAT | 20.26 | 63.4 | 관찰 | m15:breakout20, m15:btc_outperformance, h1:spring_reclaim, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-ONG | 19.81 | 64.5 | 관찰 | h1:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-DRV | 19.72 | 404.0 | 관찰 | m15:relative_volume, h1:rsi_bullish_divergence | long_trend:insufficient |
| KRW-SANC | 19.18 | 67.7 | 관찰 | m15:bb_squeeze_release, m15:spring_reclaim, h4:relative_volume | long_trend:insufficient |
| KRW-TRX | 18.39 | 362.0 | 관찰 | h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDT | 18.17 | 1346.0 | 관찰 | m15:bb_squeeze_release, h4:relative_volume | trade_flow:missing |
| KRW-AAVE | 14.17 | 118800.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:spring_reclaim | long_trend:downtrend, trade_flow:missing |
| KRW-CFG | 12.96 | 67.4 | 관찰 | m15:bb_squeeze_release, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PONS, KRW-O, KRW-PIEVERSE
- 4시간 비용 차감 후 상승 후보 KRW-PONS, KRW-SYRUP, KRW-CT
- 24시간 +10% 후보 KRW-PONS, KRW-SYRUP, KRW-DOS
- 24시간 +20% 후보 KRW-PONS, KRW-SYRUP, KRW-DOS
- 24시간 +30% 후보 KRW-PONS, KRW-O, KRW-DOS
- 24시간 +50% 후보 KRW-PONS, KRW-CP, KRW-DRV
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
