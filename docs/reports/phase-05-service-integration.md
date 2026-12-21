# Phase 5 합성데이터 서비스 통합 검증

2026-12-21 · Windows x64 · CPython 3.12.10 · 기존 `.venv-phase1` · `refactor/qa-improvement`

## 실행 방법

Python 3.12 가상환경을 활성화한 후 저장소 루트에서 실행한다. 최초 설치 및 빈 실험 경로 기준이다.

```bash
python -m pip install -r requirements.txt
python scripts/train_synthetic_models.py --run phase4 --seed 42 --cycles 16 8 8
python -m backend.training.stress --run phase4
python run_app.py
```

학습 명령이 합성 LOG와 정답을 생성하고 모델 학습·검증을 수행한다. 실험 계획 원본인 `docs/phase4.md`와 `docs/phase4-stress.md`도 필요하다. 이미 생성된 실험에서는 마지막 명령만 사용한다. 강건성 평가를 생략하면 해당 탭에 실행 안내가 표시된다. 기존 실험이 불완전하면 기존 폴더를 보존하고 새 이름으로 생성한다. 예를 들어 두 명령에 `--run demo`를 지정한 뒤 PowerShell에서 `$env:MCT_RUN_DIR="output/demo"`로 선택한다. 다른 실험을 선택할 때는 이전 모델 경로 환경 설정과 충돌하지 않게 한다.

- 대시보드 주소는 http://127.0.0.1:8501 이며 API 상태는 http://127.0.0.1:8000/health 에서 확인한다.
- 기본 시연 자료는 `output/phase4/data/test/{normal,anomaly}.zip`과 각각의 하위 LOG다. CP949 로그를 사용한다. M2* 기본 화면은 anomaly.zip을 API에 보내며 직접 업로드도 가능하다.
- 합성 서비스에 필요한 파일은 한 실험 아래의 `config.json`, `selection.json`, XGBoost 참고선용 `validation_features.csv`, `models/`의 `model_artifacts.joblib`, `xgboost_model.json`, `feature_columns.json`, `train_normal_baseline.csv`다. 비교 탭은 루트와 `stress/`의 `metrics.csv`, `by_type.csv`를 읽는다. 예시 ZIP과 비교 CSV는 직접 추론의 필수 조건에서 제외했다.
- 기존 `models/`, 대시보드의 `scored.csv.gz`·기준 파일·벤치마크, 과거 `reports/model_comparison/`은 공개 실행 경로에서 읽지 않는다. 이전 연구 자료는 그대로 보존한다. 저장소 공개 승인이나 기존 Git 이력 내 민감 정보 제거는 별도 작업이다.

## 변경 내역

| 파일 | 변경 내용 |
|---|---|
| README.md, run_app.py | 생성부터 실행까지 안내, API 인스턴스와 준비 상태 확인, Streamlit 로컬 바인딩 |
| backend/config.py | 기본 실험과 데이터·모델·결과 경로 통합. MCT_MODELS_DIR과 MCT_M2_MODEL은 동일한 output 하위 실험만 허용. MCT_DASHBOARD_DATA 참조 제거 |
| backend/services/experiment.py | 설정 읽기, 모델 실로드, 정상 기준·Feature 순서·M2* 임계값 및 보조 모델 호출 확인, XGBoost 판정 정책 계산 |
| backend/api/main.py | 상태를 모델별로 반환하고 준비되지 않은 모델 요청에 503 반환. 예외 상세는 서버 로그에 기록 |
| backend/inference/m2/pipeline.py, backend/services/m2_response.py | 설비명을 입력에서 읽고 기존 응답 ZIP의 df.csv에 machine과 analysis_status 추가 |
| backend/inference/m2/tables.py | 고정 5.5초 보정 대신 설비별 양의 수집 간격 중 15초 이하인 간격의 전체 중앙값을 마지막 표본 길이로 사용. 추정 불가 시 시각 차이만 사용 |
| backend/inference/xgboost/pipeline.py, backend/services/xgb_response.py | 정제 행에서 업로드 기간 산출. 조기 종료 이력이 없는 모델에서도 기여도 계산 지원 |
| backend/services/xgb_summary.py, backend/services/pdf_report.py | 단일·ZIP 결과와 PDF의 판정 기준 일치, ZIP 내 정책 불일치 거부, 과거 장비명·분위수 제거 |
| frontend/app.py, frontend/views/m2_view.py | 합성 데이터 표시, 실제 날짜·시각과 학습 기준 사용, 시각별 상태와 제외 건수 제공, 빈 알람 표 처리 |
| frontend/views/xgb_view.py | API score_policy를 요약·차트·필터·상세 판정에 사용. 날짜별 최고점과 합성 Test 성능 표시 |
| frontend/views/comparison_view.py | 기존 테마로 8개 후보의 Validation 선정, 기본 Test 및 독립 강건성, 유형·분석 가능 비율·모델 한계 표시 |
| docs/reports/phase-05-service-integration.md | 본 실행 및 검증 기록 |

## 판정과 실험 결과의 일관성

M2*의 기존 순간·드리프트 채널 중 하나가 켜지면 이상이다. 미등록 조건은 별도 상태로 분리하며 비절삭·transient 등 점수가 없는 행은 분석 대상 제외로 기록한다. 판정 가능한 나머지 행만 정상이다. Isolation Forest는 보조 채널이다. 기존 6회 지속 기준, 점수 산식, 저장된 임계값은 유지했다. 알람 에피소드 길이는 표시용 추정치이며 개별 판정이나 학습에는 사용하지 않는다.

XGBoost는 `selection.json`의 임계값 이상을 합성 이상으로 판정한다. 이번 실험은 **0.95 이상**이다. Validation의 지원 가능 정상 라벨 Window에서 계산한 P95 약 0.003348과 P99 약 0.004397은 분포 참고선이다. P95 이상이면서 임계값 미만인 경우 관찰로 표시한다. 정상 LOG의 최고점이 P99를 넘더라도 모델의 양성 판정과 구분한다. 점수는 실제 고장 확률을 나타내지 않는다.

비교 표는 `unit=window`만 사용한다. F1은 각 모델이 지원한 Window에서 계산하며 전체 양성 탐지율은 제외된 양성도 분모에 포함한다. Validation 선정은 비지도 PCA와 지도 Logistic Regression이다. 기존 서비스의 분석 모델은 유지했다.

| 모델 | Validation F1 | Test F1 | Test 지원 / 전체 | Test 탐지 / 전체 양성 | 강건성 F1 | 강건성 탐지 / 전체 양성 |
|---|---:|---:|---:|---:|---:|---:|
| PCA | 0.9735 | 0.9453 | 504/504 | 95/96 | 0.6619 | 46/88 |
| Logistic Regression | 1.0000 | 1.0000 | 504/504 | 96/96 | 0.8267 | 62/88 |
| M2* | 0.8707 | 0.8767 | 472/504 | 64/96 | 0.5369 | 40/88 |
| XGBoost | 1.0000 | 1.0000 | 504/504 | 96/96 | 0.8718 | 68/88 |

## 서비스 실행 검증

기존 기업 자료나 과거 모델 폴더 없이 backend, frontend, run_app.py, 필요한 합성 산출물만 복사한 임시 디렉터리에서 실행했다. 기존 Python 환경을 사용했고 패키지를 새로 설치하지 않았다. 첫 실행 중 검증 프로세스가 응답을 기다려 해당 실행 프로세스를 종료했다. 별도 클라이언트 요청에서 조기 종료를 쓰지 않은 XGBoost의 best_iteration 접근으로 HTTP 500을 재현했다. 조기 종료 정보가 있으면 해당 범위, 없으면 학습한 전체 트리로 기여도를 계산하게 수정하고 제한 시간을 둔 격리 실행을 완료했다.

- 실제 run_app.py가 기동한 Streamlit의 `/_stcore/health` 응답은 ok, FastAPI의 `/health`는 200과 두 모델 ready였다. 클라이언트로 M2* LOG·ZIP을 /predict/m2에 전송하고 XGBoost ZIP은 내부 LOG별로 /predict에 전송한 뒤 합쳤다.
- Streamlit AppTest에서 세 화면을 열고 파일 선택기 반환값에 메모리의 LOG 두 개와 정상 ZIP을 차례로 제공했다. 두 분석 버튼을 눌러 실제 API와 연결된 결과 화면을 확인했다. 화면 예외·오류 표시가 없었고 모델 비교에는 세 분할의 표 6개가 생성됐다. 브라우저 파일 선택 동작과 시각적 배치는 미검증이다.

| Test 입력 | 행 | M2* 정상 / 이상 / 제외 | 알람 건수 | XGBoost 양성 / 지원 Window | 최대 점수 | PDF 바이트 |
|---|---:|---|---:|---:|---:|---:|
| normal/s30021.log | 147 | 108 / 0 / 39 | 0 | 0/9 | 0.004481 | 48,662 |
| normal.zip, 8개 | 1,176 | 864 / 0 / 312 | 0 | 0/72 | 0.004481 | 48,960 |
| anomaly/s30000.log | 147 | 78 / 30 / 39 | 1 | 2/9 | 0.998810 | 49,097 |
| anomaly.zip, 48개 | 7,056 | 4,139 / 789 / 2,128 | 35 | 96/432 | 0.998974 | 48,891 |

- 네 입력에서 미등록 조건은 0건이었다. 별도로 정상 LOG의 공구 번호를 메모리에서 999로 바꿔 미등록 108건, 제외 39건을 확인했다.
- 이상 ZIP과 합성 정답을 설비·시각으로 일대일 연결했다. rpm_error 144건과 rpm_instability 96건 모두 transient이면서 분석 대상 제외였다. RPM 이상을 탐지한 결과로 계산하지 않는다.
- 네 XGBoost 결과에서 PDF 생성과 %PDF 헤더를 확인했다. 출력 문서의 인쇄 품질, Linux 한글 글꼴은 확인하지 않았다.
- 임시 복사본에서 강건성 metrics.csv를 빼면 나머지 표 4개와 생성 명령만 표시됐다. XGBoost 모델을 빼면 503과 m2 ready, xgboost unavailable이 반환됐고 M2* 파일도 빼면 두 모델 모두 unavailable, M2* 요청도 503이었다. 원본 산출물은 변경하지 않았다.

## 재현성과 회귀 검증

기존 실험과 별개인 빈 임시 폴더에서 위 학습 및 강건성 평가 명령을 실행했다. 처음에 소스만 복사했을 때는 실험 계획 문서 누락으로 학습 시작 전에 실패했다. backend, 학습 스크립트와 Phase 4 문서를 함께 복사한 후 Seed 42, 16/8/8 조건으로 완료했다. 기존 output이나 모델 없이 생성했으며 `selection.json`, `metrics.csv`, `by_type.csv`, `stress/metrics.csv`, `stress/by_type.csv` 모두 원래 Phase 4와 바이트 단위로 일치했다. 모델 파일 자체의 바이트 동일성은 검사하지 않았다.

| 명령 | 결과 |
|---|---|
| `python -m backend.training.verify output/phase4` | 기존 합성 Validation 정상 s20005, 이상 s20000 각 147행·9 Window에서 저장한 Feature와 점수, M2* 채널 재검증 성공 |
| `python -m pytest tests -v -p no:cacheprovider` | 102 passed, 7.77초. 테스트 파일 추가·변경 없음 |
| `ruff check --select I,F` | 서비스 관련 검사 대상 import 및 Pyflakes 검사 통과. 전체 규칙 검사에서는 기존 dict 작성 방식과 광범위 예외 처리 등 지적이 있어 전체 린트 통과를 주장하지 않음 |
| `git diff --check` | 종료 코드 0. Windows LF → CRLF 변환 안내 이외 공백 오류 없음 |
| `git check-ignore output/phase4/metrics.csv` | 무시 대상 확인 |

### git status -sb

브랜치는 `refactor/qa-improvement`이며 원격 추적 브랜치는 origin/refactor/qa-improvement다. 아래 결과에는 작업 시작 전부터 있던 수정과 미추적 파일이 포함된다. README.md와 M2*·XGBoost pipeline.py는 기존 변경 위에 이번 변경을 추가했다. 테스트 5개와 학습 모듈·스크립트, Phase 4 문서는 기존 미추적 상태를 유지했다. 커밋·푸시·병합·이력 변경은 수행하지 않았다. 새로 내려받은 환경에서 재현하려면 소유자가 향후 이 소스와 계획 문서도 버전 관리에 포함해야 한다.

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
 M backend/preprocessing/build_clean_dataset.py
 M backend/preprocessing/parse_mct_log.py
 M backend/preprocessing/windows.py
 M backend/services/m2_response.py
 M backend/services/pdf_report.py
 M backend/services/xgb_response.py
 M backend/services/xgb_summary.py
 M docs/data-requirements.md
 M frontend/app.py
 M frontend/views/comparison_view.py
 M frontend/views/m2_view.py
 M frontend/views/xgb_view.py
 M mct_poc_dashboard_common/dashboard/pipeline_core.py
 M mct_poc_dashboard_common/dashboard/regenerate.py
 M run_app.py
?? backend/services/experiment.py
?? backend/training/
?? docs/phase4-runbook.md
?? docs/phase4-stress.md
?? docs/phase4.md
?? docs/reports/
?? scripts/train_synthetic_models.py
?? tests/test_log_parser.py
?? tests/test_m2_core.py
?? tests/test_preprocessing.py
?? tests/test_synthetic_data.py
?? tests/test_xgboost.py
```

## 후속 QA와 한계

1. M2* 알람·이벤트·미등록 에피소드는 시각 간격으로 묶는다. 다중 설비·공구 전환·불규칙 수집에서 서로 다른 사건이 합쳐질 수 있다. 설비별 분리, 구간 키와 종료 시각 정책, 최장 가동 통계를 검증한다. 현재 화면은 다중 설비에 경고한다.
2. RPM 편차와 급변을 별도 채널로 평가하려면 정상 가감속과 주입 이상을 구분하고 합성 Train으로 재학습한 후 Validation 기준 고정과 독립 평가를 거쳐야 한다. 이번에는 제외 상태 표시만 개선했다.
3. 손상 ZIP, 잘못된 인코딩·센서값, 중복 파일, 과대 업로드 및 동시 요청은 추가 검증 대상이다. 일부 입력 오류가 일반 500으로 반환될 수 있다. 요청 크기 제한과 4xx 분류를 보완한다.
4. M2* 입력은 TemporaryDirectory, 응답 ZIP은 전송 후 백그라운드 삭제, XGBoost 입력은 finally 삭제 방식이다. 결과와 PDF는 세션·메모리에서 처리한다. 예시 캐시 수명은 300초다. 강제 종료나 전송 중단 시 잔존 파일, 장시간 세션 메모리, 반복적인 모델 로드 비용은 미측정이다.
5. joblib은 직접 생성한 신뢰 가능한 파일만 사용한다. 경로·설정 검사는 파일 출처를 인증하지 않는다. 서비스 실행 중 실험 파일 교체는 피하고 다른 실험으로 전환할 때는 재시작한다. 운영 배포, Linux 및 실제 설비 고장 예측 성능은 검증 범위 밖이다.
