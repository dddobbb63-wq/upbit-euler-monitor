# Surge V2.0

- 완료 캔들 기준 2026-12-06T19:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 51개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-DOS | 32.00 | 68.9 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-POD | 25.56 | 417.0 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient |
| KRW-TRX | 23.78 | 360.0 | 관찰 | h4:relative_volume | long_trend:downtrend |
| KRW-HYPE | 19.96 | 85900.0 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient |
| KRW-O | 19.28 | 1148.0 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-BIRB | 19.18 | 75.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-USDC | 19.00 | 1372.0 | 관찰 | h1:spring_reclaim, h1:verified_trade_buy_pressure | — |
| KRW-ALGO | 18.53 | 180.0 | 관찰 | m15:btc_outperformance, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-AKT | 18.22 | 551.0 | 관찰 | h1:rsi_bullish_divergence, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CAP | 18.04 | 117.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:insufficient |
| KRW-CASHCAT | 17.20 | 64.7 | 관찰 | m15:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-NEAR | 17.18 | 4110.0 | 관찰 | h4:btc_outperformance | long_trend:downtrend |
| KRW-LIT | 16.71 | 2949.0 | 관찰 | h4:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-ETH | 16.41 | 1994000.0 | 관찰 | h4:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-ENS | 16.08 | 3945.0 | 관찰 | h4:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-ALGO, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-ALGO, KRW-BIRB, KRW-HYPE
- 24시간 +10% 후보 KRW-ALGO, KRW-BIRB, KRW-TRX
- 24시간 +20% 후보 KRW-ALGO, KRW-O, KRW-HYPE
- 24시간 +30% 후보 KRW-O, KRW-ALGO, KRW-CASHCAT
- 24시간 +50% 후보 KRW-O, KRW-CASHCAT, KRW-ALGO
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
