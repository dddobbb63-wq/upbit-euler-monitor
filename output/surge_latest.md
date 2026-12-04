# Surge V2.0

- 완료 캔들 기준 2026-12-04T07:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 87개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-PROS | 45.00 | 861.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-CT | 44.47 | 198.0 | 관찰 | m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-MMT | 42.43 | 150.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-LIT | 35.57 | 3410.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-QUID | 32.54 | 49.3 | 관찰 | m15:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-USDT | 29.81 | 1364.0 | 관찰 | h1:relative_volume, h4:relative_volume, h4:btc_outperformance | trade_flow:missing |
| KRW-SAND | 29.04 | 44.2 | 관찰 | m15:relative_volume, h1:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-KAIA | 27.71 | 35.8 | 관찰 | m15:relative_volume, h1:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-HYPE | 27.10 | 86350.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-USDC | 26.90 | 1365.0 | 관찰 | h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-MOVE | 26.82 | 6.63 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-AKT | 26.29 | 566.0 | 관찰 | m15:relative_volume, m15:spring_reclaim, h1:relative_volume, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-FOLD | 24.78 | 35.0 | 관찰 | h1:bb_squeeze_release, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, trade_flow:missing |
| KRW-CP | 24.67 | 7.0 | 관찰 | m15:spring_reclaim, m15:btc_outperformance, h1:bb_squeeze_release, h1:spring_reclaim, h4:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-ARB | 24.28 | 161.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PROS, KRW-MMT, KRW-LIT
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-PROS, KRW-DRV
- 24시간 +10% 후보 KRW-CT, KRW-PROS, KRW-DRV
- 24시간 +20% 후보 KRW-PROS, KRW-CT, KRW-MMT
- 24시간 +30% 후보 KRW-PROS, KRW-MMT, KRW-CT
- 24시간 +50% 후보 KRW-MMT, KRW-CASHCAT, KRW-LIT
- 장기 하락 후 급반등 후보 KRW-APT, KRW-ADA, KRW-BCH
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-GAS
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
