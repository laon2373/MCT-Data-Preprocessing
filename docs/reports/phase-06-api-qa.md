# Phase 6 API 및 M2* 집계 QA 결과

2026-12-21 · Windows · refactor/qa-improvement · 기존 .venv-phase1

## 실행 결과

저장소 루트에서 아래 명령으로 같은 테스트 전체를 수정 전후 실행했다.

```powershell
.\.venv-phase1\Scripts\python.exe -m pytest tests -v -p no:cacheprovider
```

| 시점 | 수집 | 통과 | 실패 | 경고 | 시간 | 종료 코드 |
|---|---:|---:|---:|---:|---:|---:|
| 수정 전 | 133 | 121 | 12 | 1 | 9.98초 | 1 |
| 최종 | 133 | 133 | 0 | 1 | 9.12초 | 0 |

실패한 API 4개와 집계 8개는 요청한 8건과 일치했다. 기존 테스트에 skip, xfail, assert 변경을 적용하지 않았다. 아래 추가 검증은 일회성 실행으로 진행했다.

## 결함별 재현 및 수정

| ID | 실패 사례와 관측값 | 원인과 수정 결과 |
|---|---|---|
| MCT-BUG-015 | test_empty_upload[/predict]에서 200 | 임시 파일 복사 후 길이를 확인하지 않아 테스트용 분석 함수가 호출됐다. 0바이트는 모델 준비 확인과 추론 전에 400을 반환하며 finally에서 임시 파일을 삭제한다. |
| MCT-BUG-016 | test_invalid_m2_zip의 손상 ZIP과 LOG 없는 ZIP이 각각 500 | ZIP 검사 오류가 일반 서버 예외로 전달됐다. ZIP 열기, 목록·한도 검사, 멤버 읽기 오류를 업로드 예외로 구분해 두 경우 모두 400을 반환한다. |
| MCT-BUG-017 | test_invalid_log_encoding에서 CP949 미완성 바이트가 500 | LOG 디코딩 실패의 출처를 구분하지 않았다. 공통 파서가 LOG를 읽을 때 발생한 UnicodeDecodeError만 입력 예외로 감싸 400을 반환한다. |
| MCT-BUG-018 | test_alarm_episode_boundary[machine-2], test_interleaved_machine_alarms에서 각각 1건 | 전체 시계열을 한 설비처럼 처리했다. 설비별 직전 감지와 비교해 각 사례가 2건으로 분리되며 A–B–A 교차 입력의 A는 연속된다. |
| MCT-BUG-019 | test_alarm_episode_boundary의 tool-2, band-2가 각각 1건 | 시간 차이만 적용했다. 설비별 전체 측정에서 공구·RPM Band가 변경될 때마다 구간을 나눈 뒤 감지 행을 추출해 각각 2건이 됐다. |
| MCT-BUG-020 | test_machine_specific_alarm_duration에서 18초, 28초 | 5초·10초 수집 설비의 간격을 합친 중앙값 7.5초를 공통으로 더했다. 설비별 대표값을 더해 15초, 30초로 수정했다. |
| MCT-BUG-021 | test_novel_machine_isolation에서 1건 | 미등록 행을 설비 구분 없이 묶었다. 설비별로 분리해 2건을 반환하며 미등록 여부 자체는 바꾸지 않았다. |
| MCT-BUG-022 | test_event_isolation의 machine, event_type에서 각각 1건 | ERROR와 EMG를 합친 뒤 ERROR가 하나라도 있으면 사건 전체가 ERROR가 됐다. 유형과 설비별로 독립 집계해 각각 2건이 됐다. |

### 경계와 정책

- 알람은 같은 설비의 동일 운전 구간에서 감지 간격이 60초를 **초과**하면 새 사건이다. 미등록은 300초, 이벤트는 같은 유형에서 120초 초과 시 분리한다. 비감지 행에서 공구가 1→2→1로 바뀐 추가 입력도 2건으로 분리됐다. 60/61초는 기존 테스트에서 각각 1/2건, 300/301초는 미등록 추가 검증에서 1/2건이었다.
- ERROR와 EMG 동시 발생은 한 행을 두 유형에 각각 포함한다. 두 신호가 함께 발생한 3개 측정에서 각 유형 1건씩 15초로 집계됐다. 두 신호가 동시에 있는 두 표본의 간격을 120초와 121초로 바꾸면 총 2건과 4건이었다. 이벤트 건수는 고유 측정 행 수와 다르다.
- 알람과 이벤트의 지속초는 마지막 감지 시각과 첫 감지 시각의 차이에 그 설비의 전체 측정 중 0초 초과 15초 이하인 연속 수집 간격의 중앙값을 더해 초 단위로 반올림한다. 유효 간격이 없으면 보정하지 않는다. 단일 표본만 있는 설비에서 0초를 확인했다. 사건 내부의 미감지 시간도 포함할 수 있는 추정치다.

## 수정 파일과 함수

| 파일 | 변경 |
|---|---|
| backend/preprocessing/errors.py | UploadInputError 정의. 사용자에게 표시할 고정 문구만 전달 |
| backend/preprocessing/archives.py | open_logs에서 손상·빈 목록·암호화·빈 LOG·한도 위반 처리. _log_chunks와 copy_log로 압축 데이터 읽기와 디스크 쓰기 오류 구분 |
| backend/preprocessing/parse_mct_log.py | parse_raw_log의 CP949 오류 처리 및 숫자 형태 설비명 원문 보존 |
| backend/api/main.py | predict_log의 크기 확인, predict_log와 predict_m2의 입력 예외 매핑 |
| backend/inference/m2/pipeline.py | parse_uploaded_zip에서 ZIP 멤버 스트리밍 복사 함수 호출 |
| backend/inference/m2/tables.py | episodes, sample_intervals, duration_seconds, make_alarm_table, make_novel_table, make_event_table에 설비·연속 구간·유형 정책 적용 |
| frontend/client.py | api_predict_m2에서 CSV의 machine 문자열 보존 |
| frontend/views/m2_view.py | render_m2_view에 다중 설비 선택 추가. 선택한 설비의 측정·집계·리플레이·운영 리포트만 표시하고 make_daily_table 재사용 |
| requirements-dev.txt | 기존 -r requirements.txt 및 개발 도구 목록 유지. 설치된 pytest==8.3.4와 httpx==0.28.1 명시 |
| docs/reports/phase-06-api-qa.md | 본 검증 기록 |

## API와 호환성 검증

- 업로드 누락 422, 미준비 모델 503, 내부 오류 500, 정상 응답과 임시 파일 삭제 테스트가 통과했다. 두 분석 함수에 일반 ValueError를 일회성으로 발생시켰을 때 모두 500과 고정 안내만 반환했다. 서버 경로나 예외 상세는 응답에 없었다.
- /predict의 잘못된 CP949 LOG와 /predict/m2의 인코딩 오류 멤버, CRC 손상 멤버, 빈 LOG 멤버, 101개 LOG ZIP은 모두 400이었다. ZIP 제한은 LOG 100개와 LOG 압축 해제 크기 합계 1,500,000,000바이트다. 한도 코드와 스트리밍 복사를 유지했다.
- FastAPI TestClient와 frontend.client를 연결해 요청과 응답을 처리했다. 실제 output/phase4 합성 모델을 사용했다. XGBoost는 ZIP의 LOG별 요청 후 클라이언트에서 합산했다. M2* 응답 ZIP의 기존 파일 8개와 기존 열을 유지하고 alarms.csv, novel.csv, events.csv 끝에 machine을 추가했다. daily.csv는 기존 전체 날짜별 합계를 유지한다.
- 수정 전후 같은 입력에서 클라이언트가 읽은 M2* 측정 DataFrame의 CSV 직렬화와 XGBoost 결과의 키 정렬 JSON 직렬화를 각각 SHA-256으로 대조했다. 네 입력 모두 일치했다. 집계 CSV는 열이 추가돼 해시 비교에서 제외했다. XGBoost PDF 생성과 %PDF 헤더도 전후 확인했다.

| Test 입력 | M2* 측정 행 | 알람 | XGBoost 지원 Window | 측정 및 응답 해시 |
|---|---:|---:|---:|---|
| normal/s30021.log | 147 | 0 | 9 | 동일 |
| anomaly/s30000.log | 147 | 1 | 9 | 동일 |
| normal.zip | 1,176 | 0 | 72 | 동일 |
| anomaly.zip | 7,056 | 35 | 432 | 동일 |

- 다중 설비 확인에는 합성 s30000.log의 설비명을 메모리에서 01과 1로 구별해 ZIP을 만들었다. 각 147행과 150초 알람 1건이 반환됐고 날짜별 전체는 294행, 알람 2건이었다. Streamlit AppTest에서 파일 선택기 반환값으로 이 ZIP을 제공하고 분석 버튼과 설비 선택을 실행했다. 양쪽 화면에서 선택한 설비의 147행과 알람 1건만 표시됐고 화면 예외가 없었다.
- 이번 검증은 프로세스 내 HTTP 호출과 AppTest 기준이다. 실제 브라우저·네트워크·PDF 인쇄 레이아웃은 이번 단계에서 재검증하지 않았다.

## 무결성과 Git

기존 tests 아래 Python 파일 7개의 수정 전후 SHA-256이 모두 일치했다.

```text
test_api.py 99F28E76E8BA2F52E6820C654B26860B572F27C8240E9CC74674C18D8FE3AEDD
test_log_parser.py 5484DB8E770DFECF405F4784E927864E8F1AFF720BBA8BD541CC10F3AA4B859C
test_m2_core.py 5A3D2FFDE34B6A0DA6E21F8978B5D0F7372F4300987E9F6D32B605739BE491D2
test_m2_tables.py 755FBF53F329179EA7873D9A8A2E988C6F86EF55A067F9736A0529793BD363AC
test_preprocessing.py FE5465E77AB95737B0F0C21C50BB5B0341AD2E646876E1EF52BC6DD8526720C4
test_synthetic_data.py 7E96CF814F5E221D36B80B6A1B821FB9649E53DA921AB411BE1C03AE81AC7FF9
test_xgboost.py 2A038FBCB917821BE5DF4D80EC70D23F1B5572206C0E6485B11241B629483BFE
```

변경된 Python 파일의 `ruff check --select I,F` 통과. `git diff --check`는 종료 코드 0으로 공백 오류가 없었다. Windows 줄바꿈 변환 안내가 있었다. 아래 `git status -sb`에는 이전 단계 변경과 사용자가 추가한 미추적 테스트·ZIP도 포함된다. 테스트나 ZIP을 수정하지 않았고 모델 재학습, 점수 산식·임계값 변경, Git 커밋·푸시·병합·이력 변경을 수행하지 않았다.

```text
## refactor/qa-improvement...origin/refactor/qa-improvement
 M README.md
 M backend/api/main.py
 M backend/config.py
 M backend/inference/m2/pipeline.py
 M backend/inference/m2/pipeline_core.py
 M backend/inference/m2/tables.py
 M backend/inference/xgboost/features.py
 M backend/inference/xgboost/pipeline.py
 M backend/preprocessing/archives.py
 M backend/preprocessing/build_clean_dataset.py
 M backend/preprocessing/parse_mct_log.py
 M backend/preprocessing/windows.py
 M backend/services/m2_response.py
 M backend/services/pdf_report.py
 M backend/services/xgb_response.py
 M backend/services/xgb_summary.py
 M docs/data-requirements.md
 M frontend/app.py
 M frontend/client.py
 M frontend/views/comparison_view.py
 M frontend/views/m2_view.py
 M frontend/views/xgb_view.py
 M mct_poc_dashboard_common/dashboard/pipeline_core.py
 M mct_poc_dashboard_common/dashboard/regenerate.py
 M requirements-dev.txt
 M run_app.py
?? backend/preprocessing/errors.py
?? backend/services/experiment.py
?? backend/training/
?? docs/phase4-runbook.md
?? docs/phase4-stress.md
?? docs/phase4.md
?? docs/reports/
?? phase6-review.zip
?? scripts/train_synthetic_models.py
?? tests/test_api.py
?? tests/test_log_parser.py
?? tests/test_m2_core.py
?? tests/test_m2_tables.py
?? tests/test_preprocessing.py
?? tests/test_synthetic_data.py
?? tests/test_xgboost.py
```

## 잔존 위험과 후속 QA

- Starlette TestClient에서 httpx 사용 중단 예정 경고가 1개 발생했다. 기존 환경을 그대로 재현하도록 버전을 고정했다. httpx2 전환과 새 가상환경 설치 검증은 별도 작업이다.
- HTTP 요청 본문 전체와 단일 LOG의 서버 측 용량 제한, 대량 동시 업로드, 압축 해제 실제 크기의 경계 부하, 전송 중단 시 임시 파일 정리는 추가 검증이 필요하다. M2*는 업로드 바이트를 메모리에 읽는다.
- CP949로도 해석 가능한 다른 인코딩, 문법상 잘못된 비어 있지 않은 LOG, 센서 범위·결측·비정상 형식, 중복 시각·중복 LOG의 수용 기준은 별도로 정의해야 한다. 일부 입력은 기존 경로에서 500 또는 데이터 누락으로 이어질 수 있다.
- 날짜를 넘는 사건은 기존처럼 시작일에 집계한다. 설비 내 수집 주기 변경, 장시간 누락, 같은 시각의 서로 다른 조건에 따른 지속 시간의 오차를 추가 평가해야 한다. 새 machine 열을 순서 기반으로 읽는 외부 소비자와 구버전 서버·신버전 UI 혼용은 미검증이다.
