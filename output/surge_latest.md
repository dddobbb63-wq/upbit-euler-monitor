# Surge V2.0

- 완료 캔들 기준 2026-12-08T14:00:00+00:00
- 신규 신호 0개 / 분석 대상 305개 / 적격 72개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-BIRB | 41.06 | 79.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-CT | 38.56 | 198.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release, h1:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:insufficient |
| KRW-IRYS | 36.26 | 17.0 | 관찰 | m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:breakout20, h4:btc_outperformance | long_trend:downtrend |
| KRW-MMT | 36.12 | 142.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-ENA | 33.13 | 124.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:breakout20, h1:bb_squeeze_release, h1:btc_outperformance | long_trend:downtrend |
| KRW-IN | 31.93 | 21.9 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-VANA | 30.63 | 838.0 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:btc_outperformance, h4:btc_outperformance | long_trend:downtrend |
| KRW-LIT | 30.50 | 2450.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h1:rsi_bullish_divergence | long_trend:insufficient |
| KRW-PRL | 30.33 | 76.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-O | 28.71 | 1172.0 | 관찰 | m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |
| KRW-QUID | 28.32 | 48.0 | 관찰 | h1:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:insufficient |
| KRW-PEPE | 27.56 | 0.00497 | 관찰 | h1:bb_squeeze_release | long_trend:downtrend |
| KRW-CFG | 27.03 | 64.7 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:bb_squeeze_release, h4:btc_outperformance | long_trend:downtrend |
| KRW-ADA | 26.54 | 174.0 | 관찰 | m15:relative_volume, h1:relative_volume | long_trend:downtrend, trade_flow:missing |
| KRW-CASHCAT | 26.54 | 62.4 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release | long_trend:insufficient |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-MMT, KRW-CT, KRW-ENA
- 4시간 비용 차감 후 상승 후보 KRW-CFG, KRW-IRYS, KRW-PEPE
- 24시간 +10% 후보 KRW-IRYS, KRW-CFG, KRW-MMT
- 24시간 +20% 후보 KRW-IRYS, KRW-CT, KRW-MMT
- 24시간 +30% 후보 KRW-IRYS, KRW-CT, KRW-MMT
- 24시간 +50% 후보 KRW-CASHCAT, KRW-NCT, KRW-LIT
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: KRW-BERA
- Timing unconfirmed: KRW-GEOD
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
