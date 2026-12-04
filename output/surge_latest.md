# Surge V2.0

- 완료 캔들 기준 2026-12-04T09:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 91개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-HYPE | 38.10 | 84150.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:spring_reclaim, h1:relative_volume, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-MOVE | 31.95 | 6.32 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-CT | 31.76 | 186.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-QUID | 31.25 | 49.3 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDT | 29.89 | 1361.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-KAIA | 29.12 | 35.8 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-SENT | 28.62 | 32.7 | 관찰 | m15:bb_squeeze_release, m15:rsi_bullish_divergence, h1:relative_volume, h1:spring_reclaim, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-USDC | 26.62 | 1365.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-PROS | 24.76 | 823.0 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-MMT | 24.68 | 150.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-NEAR | 23.99 | 4501.0 | 관찰 | h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-PIEVERSE | 21.69 | 3534.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h4:rsi_bullish_divergence, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-LIT | 21.49 | 3336.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-STX | 21.34 | 317.0 | 관찰 | h1:relative_volume, h1:spring_reclaim, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-CPOOL | 21.31 | 21.1 | 관찰 | m15:relative_volume, h1:relative_volume, h4:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-HYPE, KRW-PIEVERSE, KRW-SANC
- 4시간 비용 차감 후 상승 후보 KRW-USDT, KRW-USDC, KRW-PROS
- 24시간 +10% 후보 KRW-PROS, KRW-LIT, KRW-USDC
- 24시간 +20% 후보 KRW-PROS, KRW-MOVE, KRW-LIT
- 24시간 +30% 후보 KRW-PROS, KRW-MOVE, KRW-SANC
- 24시간 +50% 후보 KRW-PIEVERSE, KRW-SANC, KRW-CASHCAT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
