# Surge V2.0

- 완료 캔들 기준 2026-12-06T11:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 72개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-JUP | 49.11 | 286.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | — |
| KRW-HYPE | 45.84 | 85300.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h4:spring_reclaim, h4:btc_outperformance | long_trend:insufficient |
| KRW-VVV | 44.53 | 32810.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:bb_squeeze_release, h1:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | — |
| KRW-ARB | 40.91 | 154.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-NEAR | 40.49 | 4031.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h4:spring_reclaim | long_trend:downtrend |
| KRW-TRX | 39.81 | 358.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-STX | 39.28 | 274.0 | 관찰 | h1:relative_volume, h1:breakout20, h1:bb_squeeze_release | long_trend:downtrend |
| KRW-ZRO | 38.48 | 991.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-AAVE | 36.91 | 113200.0 | 관찰 | m15:relative_volume, m15:breakout20, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-LINK | 35.97 | 10240.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, h1:relative_volume, h4:spring_reclaim | long_trend:downtrend |
| KRW-SUI | 34.09 | 799.0 | 관찰 | m15:relative_volume, m15:breakout20, h1:relative_volume, h1:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-PYTH | 32.14 | 57.3 | 관찰 | m15:relative_volume, h1:relative_volume, h1:breakout20 | long_trend:downtrend |
| KRW-AXS | 32.01 | 699.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h4:spring_reclaim | long_trend:downtrend, trade_flow:missing |
| KRW-USDC | 31.84 | 1378.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, h1:bb_squeeze_release | trade_flow:missing |
| KRW-AVAX | 31.83 | 7620.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h4:spring_reclaim | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-JUP, KRW-NEAR, KRW-VVV
- 4시간 비용 차감 후 상승 후보 KRW-PIEVERSE, KRW-HYPE, KRW-JUP
- 24시간 +10% 후보 KRW-JUP, KRW-HYPE, KRW-AAVE
- 24시간 +20% 후보 KRW-JUP, KRW-HYPE, KRW-NEAR
- 24시간 +30% 후보 KRW-JUP, KRW-HYPE, KRW-NEAR
- 24시간 +50% 후보 KRW-VVV, KRW-JUP, KRW-NEAR
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
