# Surge V2.0

- 완료 캔들 기준 2026-12-03T15:00:00+00:00
- 신규 신호 0개 / 분석 대상 303개 / 적격 100개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDC | 47.95 | 1362.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | — |
| KRW-USDT | 45.36 | 1360.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | trade_flow:missing |
| KRW-SENT | 41.57 | 34.3 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | — |
| KRW-HYPE | 39.65 | 88600.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-ARB | 39.63 | 163.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-HBAR | 36.26 | 70.7 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PEPE | 35.86 | 0.00458 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-ZK | 35.54 | 8.84 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |
| KRW-GTC | 34.52 | 161.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:bb_squeeze_release, h4:spring_reclaim, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-POL | 34.35 | 98.0 | 관찰 | m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-XPL | 33.94 | 65.5 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-AERO | 32.99 | 510.0 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume | long_trend:downtrend |
| KRW-VVV | 32.26 | 30830.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:spring_reclaim, h1:btc_outperformance, h4:relative_volume | trade_flow:missing |
| KRW-BIRB | 32.00 | 74.2 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:rsi_bullish_divergence, h1:spring_reclaim, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |
| KRW-PYTH | 31.92 | 64.1 | 관찰 | m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-HYPE, KRW-PYTH, KRW-SENT
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-USDT, KRW-USDC
- 24시간 +10% 후보 KRW-USDC, KRW-USDT, KRW-CT
- 24시간 +20% 후보 KRW-USDC, KRW-USDT, KRW-HYPE
- 24시간 +30% 후보 KRW-USDC, KRW-HYPE, KRW-O
- 24시간 +50% 후보 KRW-PONS, KRW-O, KRW-ELSA
- 장기 하락 후 급반등 후보 KRW-XPL, KRW-APT, KRW-HBAR
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: KRW-CKB
- Low liquidity, negative CMF and missing flow remain explicit risks.
