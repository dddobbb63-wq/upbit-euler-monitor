# Surge V2.0

- 완료 캔들 기준 2026-12-04T10:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 91개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDC | 38.07 | 1363.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-USDT | 35.29 | 1363.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-QUID | 32.75 | 49.2 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-MMT | 31.74 | 149.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-MOVE | 29.96 | 6.3 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-SENT | 29.54 | 32.4 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-PROS | 25.38 | 846.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-PIEVERSE | 22.97 | 3842.0 | 관찰 | m15:btc_outperformance, h1:spring_reclaim, h1:btc_outperformance, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-TRX | 20.95 | 382.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-LIT | 20.73 | 3340.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-BREV | 19.83 | 69.3 | 관찰 | m15:breakout20, m15:bb_squeeze_release, m15:btc_outperformance, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-CPOOL | 19.76 | 21.2 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:downtrend |
| KRW-CT | 19.44 | 187.0 | 관찰 | h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-NEAR | 19.37 | 4463.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-FOLD | 19.18 | 34.7 | 관찰 | m15:bb_squeeze_release, m15:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PIEVERSE, KRW-PROS, KRW-MMT
- 4시간 비용 차감 후 상승 후보 KRW-USDC, KRW-USDT, KRW-PROS
- 24시간 +10% 후보 KRW-USDC, KRW-USDT, KRW-PROS
- 24시간 +20% 후보 KRW-PROS, KRW-USDC, KRW-USDT
- 24시간 +30% 후보 KRW-PROS, KRW-PIEVERSE, KRW-SANC
- 24시간 +50% 후보 KRW-PIEVERSE, KRW-SENT, KRW-SANC
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
