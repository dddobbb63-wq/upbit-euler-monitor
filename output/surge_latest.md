# Surge V2.0

- 완료 캔들 기준 2026-12-12T09:00:00+00:00
- 신규 신호 0개 / 분석 대상 306개 / 적격 72개

| 종목 | Surge Score | 현재가 | 신호 | 상승 근거 | 위험 요인 |
|---|---:|---:|---|---|---|
| KRW-BIRB | 32.32 | 81.2 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CP | 30.30 | 5.63 | 관찰 | h1:relative_volume, h4:btc_outperformance | long_trend:insufficient |
| KRW-ELF | 25.00 | 56.5 | 관찰 | h1:relative_volume, h1:btc_outperformance, h4:relative_volume, h4:btc_outperformance | long_trend:downtrend |
| KRW-O | 24.74 | 948.0 | 관찰 | h1:relative_volume, h4:relative_volume | long_trend:insufficient |
| KRW-USDT | 24.37 | 1352.0 | 관찰 | m15:bb_squeeze_release, h1:relative_volume | — |
| KRW-BREV | 24.35 | 70.8 | 관찰 | m15:relative_volume, m15:rsi_bullish_divergence, m15:btc_outperformance, h1:relative_volume, h4:relative_volume | long_trend:downtrend, market_alert:TRADING_VOLUME_SOARING |
| KRW-TRX | 23.41 | 365.0 | 관찰 | m15:relative_volume, h4:bb_squeeze_release, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-CT | 22.15 | 195.0 | 관찰 | h4:btc_outperformance | long_trend:insufficient |
| KRW-PIEVERSE | 20.18 | 6090.0 | 관찰 | h1:relative_volume, h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance | — |
| KRW-UNI | 19.72 | 5130.0 | 관찰 | m15:relative_volume, h1:relative_volume, h1:bb_squeeze_release, h4:bb_squeeze_release | long_trend:downtrend |
| KRW-MPLX | 18.91 | 56.9 | 관찰 | h4:relative_volume | long_trend:insufficient |
| KRW-BABY | 18.83 | 7.22 | 관찰 | m15:relative_volume, m15:btc_outperformance, h1:relative_volume, h4:relative_volume, h4:rsi_bullish_divergence | long_trend:downtrend, market_alert:DEPOSIT_AMOUNT_SOARING, market_alert:TRADING_VOLUME_SOARING, trade_flow:missing |
| KRW-ALGO | 18.73 | 133.0 | 관찰 | m15:spring_reclaim, h4:bb_squeeze_release | long_trend:downtrend, trade_flow:missing |
| KRW-AVAX | 18.60 | 7915.0 | 관찰 | h4:relative_volume, h4:bb_squeeze_release, h4:btc_outperformance, h1:verified_trade_buy_pressure | long_trend:downtrend |
| KRW-DOS | 17.62 | 75.3 | 관찰 | m15:bb_squeeze_release, m15:spring_reclaim, h4:rsi_bullish_divergence | long_trend:insufficient, trade_flow:missing |

## 실험 관찰 순위

- 4시간 +5% 후보 KRW-O, KRW-CP, KRW-BABY
- 4시간 비용 차감 후 상승 후보 KRW-CT, KRW-ELSA, KRW-AVAX
- 24시간 +10% 후보 KRW-CT, KRW-ELSA, KRW-HYPE
- 24시간 +20% 후보 KRW-CT, KRW-ELSA, KRW-CP
- 24시간 +30% 후보 KRW-O, KRW-CP, KRW-ELSA
- 24시간 +50% 후보 KRW-O, KRW-BABY, KRW-KITE
- 장기 하락 후 급반등 후보 없음
- 순위 점수는 검증 중인 우선순위입니다.

전체 종목, 시간봉별 지표와 누락 사유는 surge_all_scores.json에서 확인할 수 있습니다.

## Quiet-base research watch (not a trading signal)
- Quiet base: none
- Timing unconfirmed: KRW-NCT
- Already moved: none
- Low liquidity, negative CMF and missing flow remain explicit risks.
