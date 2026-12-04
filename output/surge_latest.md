# Surge V2.0

- 완료 캔들 기준 2026-12-04T05:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 75개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PROS | 51.11 | 851.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-MOVE | 41.35 | 5.91 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDC | 33.05 | 1360.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-CT | 30.58 | 197.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-MMT | 30.25 | 146.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDT | 27.07 | 1358.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-SANC | 23.79 | 78.3 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-SAHARA | 23.57 | 6.15 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-TRX | 21.80 | 380.0 | 관찰 | m15:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-GTC | 20.61 | 151.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-ZK | 19.81 | 7.76 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-NEAR | 18.28 | 4440.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-TREE | 16.36 | 32.3 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-VVV | 15.98 | 29800.0 | 관찰 | h4:spring_reclaim, h4:btc_outperformance | trade_flow:missing |
| KRW-KITE | 14.68 | 143.0 | 관찰 | h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PROS, KRW-MMT, KRW-GTC
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-PROS, KRW-SANC
- 24시간 +10% 후보 KRW-CT, KRW-USDC, KRW-PROS
- 24시간 +20% 후보 KRW-PROS, KRW-CT, KRW-SANC
- 24시간 +30% 후보 KRW-PROS, KRW-SANC, KRW-CT
- 24시간 +50% 후보 KRW-PROS, KRW-CASHCAT, KRW-SANC
- 장기 하락 후 급반등 후보 KRW-BCH
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-GAS
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
