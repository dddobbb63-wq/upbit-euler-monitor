# Surge V2.0

- 완료 캔들 기준 2026-12-06T18:00:00+00:00
- 신규 신호 0개 / 분석 대상 304개 / 적격 65개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-USDC | 27.72 | 1371.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:relative_volume, h1:verified_trade_buy_pressure | — |
| KRW-POD | 27.66 | 415.0 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient |
| KRW-DRV | 26.33 | 492.0 | 관찰 | m15:bb_squeeze_release, h4:bb_squeeze_release, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient |
| KRW-TRX | 23.91 | 360.0 | 관찰 | h4:relative_volume | long_trend:downtrend |
| KRW-LIT | 21.87 | 2932.0 | 관찰 | m15:relative_volume, h1:bb_squeeze_release, h4:relative_volume | long_trend:insufficient |
| KRW-DOS | 21.09 | 69.2 | 관찰 | h1:bb_squeeze_release | long_trend:insufficient |
| KRW-ALGO | 18.58 | 183.0 | 관찰 | m15:btc_outperformance, h1:btc_outperformance | long_trend:downtrend |
| KRW-CAP | 16.75 | 117.0 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-CASHCAT | 16.43 | 65.1 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient |
| KRW-FLOCK | 16.02 | 30.9 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-O | 15.69 | 1169.0 | 관찰 | m15:bb_squeeze_release | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-ETC | 15.64 | 6270.0 | 관찰 | h4:relative_volume | long_trend:downtrend |
| KRW-ENS | 15.42 | 3920.0 | 관찰 | h1:btc_outperformance, h4:relative_volume | long_trend:downtrend |
| KRW-DOGE | 14.89 | 67.2 | 관찰 | h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, trade_flow:missing |
| KRW-SUI | 14.83 | 808.0 | 관찰 | h1:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-ALGO, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-ALGO, KRW-ARB, KRW-BIRB
- 24시간 +10% 후보 KRW-ALGO, KRW-ARB, KRW-TRX
- 24시간 +20% 후보 KRW-ALGO, KRW-ARB, KRW-O
- 24시간 +30% 후보 KRW-ALGO, KRW-O, KRW-ARB
- 24시간 +50% 후보 KRW-O, KRW-CASHCAT, KRW-ALGO
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: none
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
