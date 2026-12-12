# Surge V2.0

- 완료 캔들 기준 2026-12-12T10:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 77개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-ELSA | 54.71 | 160.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | — |
| KRW-CASHCAT | 38.14 | 76.2 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:insufficient, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-PUFFER | 34.42 | 19.7 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-ELF | 34.24 | 56.1 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-PIEVERSE | 28.67 | 6240.0 | 관찰 | m15:spring_reclaim, h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-UNI | 26.56 | 5135.0 | 관찰 | m15:relative_volume, h1:relative_volume, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-O | 26.39 | 955.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume | long_trend:insufficient |
| KRW-VVV | 26.11 | 30200.0 | 관찰 | m15:bb_squeeze_release, h1:bb_squeeze_release | — |
| KRW-CT | 23.64 | 195.0 | 관찰 | h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-AVAX | 23.53 | 7885.0 | 관찰 | h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-TRX | 20.38 | 367.0 | 관찰 | h1:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-MMT | 20.13 | 154.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:relative_volume | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING |
| KRW-PROS | 19.30 | 948.0 | 관찰 | h1:relative_volume, h4:relative_volume, h4:btc_outperformance | market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-DRV | 19.18 | 394.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release | long_trend:insufficient, trade_flow:missing |
| KRW-BIRB | 18.90 | 81.4 | 관찰 | m15:btc_outperformance, h1:relative_volume | long_trend:downtrend, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-ELSA, KRW-O, KRW-CASHCAT
- 4시간 비용 차감 후 상승 후보 KRW-ELSA, KRW-CT, KRW-CASHCAT
- 24시간 +10% 후보 KRW-ELSA, KRW-CASHCAT, KRW-CT
- 24시간 +20% 후보 KRW-ELSA, KRW-CASHCAT, KRW-PIEVERSE
- 24시간 +30% 후보 KRW-ELSA, KRW-CASHCAT, KRW-O
- 24시간 +50% 후보 KRW-O, KRW-CASHCAT, KRW-ELSA
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
