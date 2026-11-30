# 제2의 오일러 급등 탐색 — Upbit KRW 모니터

**매수/매도 기능이 없는 읽기 전용 수집기**입니다. API 키가 필요하지 않습니다. EUL 2026-11-29 일봉까지의 기준을 고정하고, 매시간 KRW 전 종목을 재평가합니다. Python 3.11 이상, 외부 패키지 불필요.

## GitHub에 설치 (PC 브라우저 추천)
1. https://github.com/new 에서 `upbit-euler-monitor` 저장소를 만듭니다. Public은 코드와 공개 시세 결과가 누구에게나 보입니다. 개인 정보나 API 키를 올리지 마세요. Private은 Actions 사용량과 ChatGPT 접근 권한을 별도로 확인해야 합니다. 무료 공개 표준 러너를 가정합니다. 저장소 초기화 시 README 선택 가능.
2. 압축을 풀어 `collect.py`, `README.md`, `.gitignore`를 저장소 루트에 올립니다. 기존 README가 있으면 이 내용으로 대체합니다. `Add file > Upload files > Commit changes`.
3. `.github/workflows/collect.yml`도 정확한 경로에 올립니다. 숨김 폴더가 업로드되지 않으면 `Add file > Create new file`에서 파일명에 `.github/workflows/collect.yml`을 입력하고 해당 파일 내용을 붙여 넣어 커밋합니다.
4. `Actions > Upbit hourly scan > Run workflow`로 첫 실행을 테스트합니다. 필요시 Settings > Actions > General에서 워크플로 실행 정책 및 저장소 쓰기 권한 허용을 확인합니다. 보호 브랜치가 쓰기를 금지하면 정책을 확인하세요.
5. 성공 후 기본 브랜치의 `output/latest.md`와 `output/latest.json`을 확인합니다. **실제 URL을 ChatGPT에 전달**하면 기존 58분 모니터링 작업의 데이터 출처를 연결할 수 있습니다. 공개 저장소라도 ChatGPT가 URL을 읽을 수 있는지 별도 검증이 필요합니다. 비공개 저장소라면 인증된 연결이 필요하며 토큰을 채팅에 보내지 마세요.

## 자동 실행 / 결과물
- 매시간 20분(UTC/KST 모두 분 동일), GitHub 예약 지연 가능. 실행 시간은 최대 30분. 기존 58분 분석과 연계하는 것은 실제 보고서 주소 확인 후 진행합니다.
- `output/latest.md`: 요약, `output/latest.json`: 기준 시각·커버리지·상위 후보·관찰 목록·누락·오류, `output/all_scores.json`: 분석 가능 종목 전체.
- Actions의 실행별 `upbit-...` 아티팩트에 `raw.json` 원시 데이터(캔들/현재가/호가/일부 체결)를 3일 보관합니다. 장기 이력은 별도 저장소로 관리해야 합니다. 매시간 결과 커밋으로 저장소 이력이 증가할 수 있습니다. 보고서가 업데이트되지 않으면 마지막 성공 자료일 수 있으므로 기준 시각을 확인합니다.
- 일봉 61개 연속 완료 여부 확인(09시 KST 경계), 1시간봉 25개와 15분봉 97개 연속 확인. 거래가 없는 구간에 API가 캔들을 생성하지 않으므로 결측 종목은 해당 지표 제외; 절대 임의로 채우지 않음.
- 가격·거래대금 유사도는 이전 EUL 6요소 가중 지표와 동일. 장중 지표는 별도 표시. EUL은 순위에서 제외. 전체 원화마켓의 현재가/호가를 조회하되 종목별 일봉 평가에 실패하면 점수 보고서에서 제외하고 원시 데이터에 보관합니다.
- 임시 단계: 일봉 점수 65 이상 + 거래대금 1.2배 이상 관찰, 추가로 최신 완료 1시간봉 양봉 및 거래대금 1.5배 이상이면 초기 후보. 일중 +10% 또는 1시간 +5% 이상은 이미 상승한 종목으로 분리. 이 조건은 백테스트 전 휴리스틱입니다. 최근 체결 200건의 매수/매도 체결대금 비율은 상위 20개와 조건 충족 후보만 수집하며 1시간 전체 수급으로 간주하지 않습니다. 호가는 스냅샷입니다. 거래유의 정보는 원본에 기록하고 별도 위험 판단에 사용합니다. 거래소 온체인 입금은 시세 API에서 제공하지 않습니다.
- API 호출은 전체 그룹 합계 약 초당 4회로 제한, 429 대기·재시도, 418 중단. API 실패 및 누락은 명시. 전 종목 점수 실패 시 기존 리포트를 덮어쓰지 않으며 Actions 실패로 표시됩니다. GitHub 러너의 실제 한국 API 연결 가능 여부는 첫 실행에서 확인해야 합니다.

## 로컬 실행 / 첨부 CSV 재현
```sh
python collect.py
python collect.py --offline-csv /path/to/upbit_90days.csv --output ./offline-test
```
오프라인 모드는 일봉 점수만 계산합니다. 실시간 현재가, 분봉, 호가, 체결 정보는 비워 둡니다. 사용자 CSV는 패키지나 공개 저장소에 포함하지 않습니다.

## 공식 문서
- https://docs.upbit.com/kr/reference/rate-limits
- https://docs.upbit.com/kr/reference/list-candles-minutes
- https://docs.upbit.com/kr/reference/list-pair-trades
- https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule
