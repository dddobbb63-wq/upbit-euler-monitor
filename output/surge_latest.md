# Surge V2.0

- 완료 캔들 기준 2026-12-02T10:00:00+00:00
- 신규 신호 0개 / 분석 대상 302개 / 적격 77개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-QUID | 50.48 | 55.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:rsi_bullish_divergence, h4:btc_outperformance | long_trend:insufficient, market_alert:TRADING_VOLUME_SOARING |
| KRW-PONS | 40.01 | 161.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-CT | 39.72 | 189.0 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-SENT | 37.84 | 35.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume | — |
| KRW-MON | 36.38 | 13.1 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim, h4:btc_outperformance | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING |
| KRW-BMT | 35.11 | 22.4 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:insufficient |
| KRW-PIEVERSE | 32.53 | 4109.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:spring_reclaim | trade_flow:missing |
| KRW-ELSA | 30.33 | 146.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:bb_squeeze_release | — |
| KRW-BEAM | 29.68 | 4.66 | 관찰 | h1:btc_outperformance, h4:rsi_bullish_divergence, h4:btc_outperformance | — |
| KRW-TRX | 27.08 | 394.0 | 관찰 | h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-USDT | 27.07 | 1345.0 | 관찰 | h1:relative_volume, h1:bb_squeeze_release, h4:rsi_bullish_divergence, h1:verified_trade_buy_pressure | — |
| KRW-PROM | 26.92 | 5800.0 | 관찰 | m15:relative_volume, m15:bb_squeeze_release, m15:rsi_bullish_divergence, m15:spring_reclaim, h1:relative_volume, h4:bb_squeeze_release | long_trend:insufficient |
| KRW-VVV | 26.32 | 33430.0 | 관찰 | h1:relative_volume | market_alert:DEPOSIT_AMOUNT_SOARING, trade_flow:missing |
| KRW-MPLX | 26.17 | 69.4 | 관찰 | h1:relative_volume | long_trend:insufficient, trade_flow:missing |
| KRW-CASHCAT | 24.02 | 76.6 | 관찰 | m15:btc_outperformance, h1:relative_volume | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-PIEVERSE, KRW-CASHCAT, KRW-PONS
- 4시간 비용 차감 후 상승 후보 KRW-BEAM, KRW-PONS, KRW-ELSA
- 24시간 +10% 후보 KRW-CT, KRW-ELSA, KRW-PONS
- 24시간 +20% 후보 KRW-CT, KRW-PIEVERSE, KRW-ELSA
- 24시간 +30% 후보 KRW-PIEVERSE, KRW-CT, KRW-PONS
- 24시간 +50% 후보 KRW-PIEVERSE, KRW-CASHCAT, KRW-O
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-IOST, KRW-CP, KRW-NCT, KRW-PRL
- Timing unconfirmed: KRW-MBL, KRW-ANIME, KRW-STEEM, KRW-CKB, KRW-WAXP
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
