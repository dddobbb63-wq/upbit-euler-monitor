# Surge V2.0

- 완료 캔들 기준 2026-12-04T04:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 74개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-SAHARA | 50.36 | 6.41 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PROS | 40.93 | 827.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-MOVE | 40.49 | 6.04 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-MMT | 36.80 | 148.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CT | 34.03 | 197.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDT | 30.57 | 1356.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-SANC | 27.33 | 82.4 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDC | 23.83 | 1359.0 | 관찰 | h1:btc_outperformance, h4:btc_outperformance | — |
| KRW-LIT | 21.14 | 3297.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-NEAR | 19.03 | 4519.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-KITE | 18.27 | 144.0 | 관찰 | h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ADA | 18.05 | 189.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-BREV | 17.90 | 69.9 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-GTC | 16.27 | 155.0 | 관찰 | h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-PYTH | 15.94 | 61.8 | 관찰 | m15:relative_volume, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-MMT, KRW-SAHARA, KRW-PROS
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-SAHARA, KRW-VVV
- 24시간 +10% 후보 KRW-USDC, KRW-CT, KRW-SANC
- 24시간 +20% 후보 KRW-CT, KRW-SANC, KRW-SAHARA
- 24시간 +30% 후보 KRW-MMT, KRW-SANC, KRW-SAHARA
- 24시간 +50% 후보 KRW-MMT, KRW-PROS, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-GAS
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
