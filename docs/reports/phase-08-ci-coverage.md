# Phase 8 백엔드 QA 자동화와 커버리지

2026-12-21 · `refactor/qa-improvement`

## 검증 결과

WSL의 Ubuntu 24.04와 Windows에서 139개가 모두 통과했다. Linux에서는 기존 산출물이 없는 별도 작업 공간에 새 Python 3.12.3 가상환경을 만들었다. 백엔드 소스·테스트·학습 및 보고 스크립트·실험 계획·설정 파일만 복사해 생성부터 검증까지 실행했다. Windows에서는 기존 Python 3.12.10 환경과 Phase 4 합성 산출물의 임시 복사본으로 테스트와 보고 단계를 재현했다. 두 환경의 커버리지 집계가 일치했다.

| 범위 | 파일 | 구문 | 분기 | 종합 | CI 기준 |
|---|---:|---:|---:|---:|---|
| 전체 backend | 28 | 1,054/2,086 (50.53%) | 284/668 (42.51%) | 1,338/2,754 (48.58%) | 기록 |
| 핵심 HTTP 서비스 | 15 | 862/1,017 (84.76%) | 204/308 (66.23%) | 1,066/1,325 (80.45%) | 80% 이상 통과 |
| 이전에 관측된 파일만 | 18 | 1,054/1,220 (86.39%) | 284/400 (71.00%) | 1,338/1,620 (82.59%) | 과거 범위 참고 |

종합 비율은 실행한 구문 수와 통과한 분기 수의 합을 전체 구문 수와 분기 수의 합으로 나눈다. 모듈별 퍼센트의 평균을 사용하지 않는다. 핵심 서비스 기준은 반올림 전 정수 비율로 판정한다. 현재 기준을 0.45%p 웃돌며 분기 커버리지는 66.23%다. 분기 단독 80% 통과를 의미하지 않는다.

| 환경 | 테스트 결과 | 검증 범위 |
|---|---|---|
| Ubuntu 24.04 WSL | 139 passed, 1 warning, 7.36초 | 새 환경 설치, pip check, 합성 학습, 테스트, 보고서와 기준 검사 |
| Windows | 139 passed, 1 warning, 19.26초 | 기존 합성 모델로 동일 테스트·보고 명령 실행 |

실행 시간은 pytest 단계 기준이다. Linux JUnit XML에서 실패·오류·건너뜀 각 0건과 `test_integration.py`의 6건을 확인했다. 실제 모델 준비 상태, 정상·과부하 LOG의 M2* 및 XGBoost 추론, M2* ZIP 통합 처리가 포함된다. Starlette TestClient가 httpx 사용 중단 예정 경고를 남겼다. 이번에는 현재 환경 버전을 유지했다.

## 기존 보고서에서 파일이 누락된 이유

저장소에 커버리지 설정이 없었고 기존 `.coverage`의 측정 파일은 18개였다. backend와 하위 디렉터리에 `__init__.py`가 없어 일반 패키지 탐색만으로는 미실행 파일을 모두 찾을 수 없었다. 별도 프로세스에서 실행한 사전 학습도 pytest 측정에 포함되지 않는다. 이전 실행 명령 전체는 확인할 수 없었다.

`.coveragerc`는 source를 backend로 정하고 branch 및 include_namespace_packages를 활성화한다. 이 설정으로 새로 수집하면 아래 10개 미실행 파일도 0%로 나타난다. 이전보다 전체 비율이 낮아진 이유는 실행된 구문과 분기 수가 같은 상태에서 분모가 늘었기 때문이다.

- `backend/training/`의 dataset, evaluation, models, report, stress, verify
- `backend/preprocessing/validate_mct_data.py`
- `backend/services/`의 m2_summary, xgb_summary, pdf_report

전체 측정은 `backend/**/*.py` 전부이며 보고서의 제외 구문은 0개다. CLI 진입점, frontend, 테스트, 연구 자료는 backend 외부다. 모델 준비 과정은 측정에 합치지 않는다. 학습을 한 번 실행했다는 사실만으로 학습 코드의 자동화 테스트가 보장되지 않는다.

핵심 범위는 FastAPI의 상태 확인 및 두 추론 엔드포인트가 사용하는 설정, API, 공통 파서·정제·Window·ZIP 처리·입력 예외, M2*와 XGBoost 추론 및 집계, experiment, m2_response, xgb_response다. 모듈 안의 미실행 분기와 CLI 코드도 그대로 포함한다. 별도 학습과 실험을 담당하는 training, 데이터 생성용 simulation, 독립 배치 검증기 validate_mct_data, Streamlit 전용 요약·PDF 3개만 핵심 집계에서 분리한다. 높은 커버리지의 simulation 3개 역시 전체에만 들어간다.

`scripts/report_coverage.py`는 전체 및 핵심 JSON에 기록된 파일 목록을 실제 소스 목록과 대조하고 분기 측정 여부를 확인한다. 새 서비스 파일은 기본적으로 핵심 범위에 포함된다. 호출 구조가 달라지면 NON_HTTP 목록도 함께 검토한다.

## 재현 명령

Python 3.12 가상환경을 활성화하고 저장소 루트에서 실행한다. 새 작업 공간 기준이며 기존 `output/phase4`가 있다면 재학습은 별도 작업 공간에서 진행한다. 기존 실험을 이용할 때는 학습 명령을 생략한다. pytest-cov가 로컬 측정 파일을 새로 생성하므로 과거 측정값을 보존해야 하면 별도 디렉터리에서 실행한다.

```bash
python -m pip install -r requirements-qa.txt
python -m pip check
python scripts/train_synthetic_models.py --run phase4 --seed 42 --cycles 16 8 8
python -m pytest tests -v -p no:cacheprovider --junitxml=qa-results/pytest.xml --cov=backend --cov-branch --cov-config=.coveragerc --cov-report=term-missing --cov-report=json:qa-results/backend.json --cov-report=html:qa-results/backend-html
python scripts/report_coverage.py
```

학습 CLI가 Seed 42와 16/8/8 반복으로 합성데이터 생성, 후보 학습, 재현성과 저장 모델 재검증을 수행했다. 이 단계에는 `docs/phase4.md`가 필요하다. 별도 stress 실행은 현재 통합 테스트의 선행 조건에 해당하지 않는다.

## CI 구성과 변경 파일

- `.github/workflows/backend-qa.yml`은 push와 pull_request에서 Ubuntu 24.04, Python 3.12로 실행된다. 작업 제한은 30분이며 저장소 읽기 권한만 요청한다. checkout, setup-python, upload-artifact는 확인한 v6 참조의 커밋 SHA로 고정했다.
- 체크아웃은 QA에 필요한 소스 경로와 실험 계획으로 한정한다. 기존 기업 LOG·모델·노트북·루트 보고서·output 폴더에 의존하지 않는다. 별도 API 키가 필요 없다. pip 캐시는 requirements.txt와 requirements-qa.txt를 기준으로 하며 실험 데이터나 모델을 캐시하지 않는다.
- `requirements-qa.txt`가 기존 requirements.txt를 포함하고 pytest 8.3.4, httpx 0.28.1, pytest-cov 7.1.0, coverage 7.18.0을 고정한다. `requirements-dev.txt`가 이를 포함해 노트북과 개발 도구는 CI에서 따로 설치하지 않는다. 전체 전이 의존성 잠금은 적용하지 않았다.
- `.coveragerc`와 `scripts/report_coverage.py`가 두 범위의 보고 및 판정을 담당한다. `.gitignore`에 로컬 측정 데이터와 보고서 경로를 추가했다. 기존 .coverage는 보존했다.
- 이 보고서의 위치는 `docs/reports/phase-08-ci-coverage.md`다.

## 산출물과 제한

테스트가 실행됐다면 실패 시에도 보고와 업로드를 시도하며 실패 상태를 무시하지 않는다. Artifact 이름은 `backend-qa`, 보존 기간은 14일이다. 아래 경로만 업로드하도록 지정했다. Linux에서 생성한 결과를 로컬의 Git 제외 경로 `qa-results/`에도 복사했다.

| 경로 | 내용 |
|---|---|
| qa-results/pytest.xml | JUnit XML |
| qa-results/backend-html/index.html | 전체 백엔드 HTML |
| qa-results/core-html/index.html | 핵심 서비스 HTML |
| qa-results/backend.json, qa-results/core.json | 파일별 구문·분기 및 전체 집계 |

HTML에는 측정 대상 Python 소스가 포함된다. 원본 데이터, 모델, 가상환경, .coverage, output 디렉터리는 업로드 목록에 없다. Linux에서 워크플로 YAML 파싱과 업로드 대상 5개 경로의 존재를 확인했다. 보고 스크립트의 Ruff 검사와 git diff --check가 통과했다.

실제 GitHub 호스팅 러너의 이벤트 발생, sparse checkout, 캐시 복원, Artifact 업로드·다운로드는 미검증이다. 작업 시작 시 미추적 상태인 테스트, 학습 모듈, 학습 CLI, 실험 계획, 서비스 모듈도 향후 원격 브랜치에 포함돼야 동일한 검증이 가능하다. 기존 테스트와 제품 코드는 수정하지 않았고 커밋·푸시·병합이나 이력 변경을 수행하지 않았다.
