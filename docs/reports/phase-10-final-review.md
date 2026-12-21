# Phase 10 최종 검토

2026-12-21 · refactor/qa-improvement · Windows · Python 3.12.10

**로컬 회귀와 합성 서비스 재현은 완료했다. 현재 저장소의 외부 공개는 보류한다.** 기존 Git 이력에 연구 모델과 분석 자료가 남아 있으며 로컬 검증에 사용한 파일 일부는 아직 Git에서 추적하지 않는다. 테스트 통과만으로 공개 준비나 실제 설비 고장 예측 성능을 보증할 수 없다.

## 1. 검증 자료와 요구사항

|산출물|확인할 내용|
|---|---|
|[요구사항](../qa/requirements.md)|동작과 수용 기준 27개|
|[테스트 계획](../qa/test-plan.md)|우선순위, 환경, 재실행 명령과 종료 조건|
|[테스트 케이스](../qa/test-cases.md)|실제 pytest 수집 ID, 조건, 기대, 목적, 실행 결과 139행|
|[추적표](../qa/rtm.md)|요구사항별 TC 범위, 직접 연결되는 결함, 별도 검증 근거|
|[결함 보고서](../qa/defect-report.md)|MCT-BUG-001–022의 재현 조건과 수정 전·후 구분|
|[테스트 요약](../qa/test-summary-report.md)|단계별 실패 이력, 현재 영역별 통과 수와 커버리지|

|요구사항|상태|검증 경계|
|---|---|---|
|RQ-01–05|검증|HTTP 오류·정상 응답, 합성 모델 통합|
|RQ-06–07|검증|측정 묶음과 결측 처리, 혼합 묶음 거부. 오류 뒤 모든 복구 경로까지 확인하지는 않았다.|
|RQ-08–14|검증|M2 상태·통계·시간 경계·설비별 집계의 지정 사례|
|RQ-15–18|검증|전처리·절삭 구간과 최소 표본 경계|
|RQ-19–20|검증|합성 재현·분리·출력 보호|
|RQ-21–23|검증|Feature·Baseline·모의 예측의 지정 입력|
|RQ-24|검증|8개 후보, 기본·강건성 결과 파일 재현|
|RQ-25|부분|실제 다운로드와 한글 표시 확인, 쪽 나눔 문제|
|RQ-26|부분|로컬 실행과 정적 검토, GitHub 호스팅 실행 미확인|
|RQ-27|미검증|경로와 패턴 조사를 마쳤으나 공개 권한과 완전한 비식별화 미확인|

Phase 1 구조 기록, Phase 2 합성 명세, 데이터 요구사항, Phase 4 실험 계획·실행 안내, Phase 5·6·8·9 보고서와 현재 구현 및 테스트를 대조했다. Phase 3의 수정 전 수치는 소유자의 재현 기록을 사용했다. Phase 3·7 이름의 독립 보고서는 확인되지 않아 해당 단계의 실행 기록을 새로 만들지 않았다.

## 2. README 검증

사용자 원본의 구성과 디자인을 유지했다. 아키텍처에서 ZIP을 직접 받는 API가 M2이고 PDF가 XGBoost용임을 명시했다. XGBoost ZIP은 화면에서 LOG로 분리한다. Phase 1 경로를 갱신하고 마지막 검증 자료 표에 QA 6종과 본 보고서를 연결했다.

- README의 Markdown 링크·이미지 41회 중 외부 배지 5개를 제외한 로컬 경로·목차 36회를 점검했다. 화면 이미지 5개를 Pillow로 열어 파일 무결성을 확인했다. 외부 배지 가용성은 검사하지 않았다.
- Mermaid 11.4.1 브라우저 번들을 임시 공간에서만 사용해 로컬 Chrome에서 도식 4개 모두 SVG로 변환했다. GitHub 자체 렌더러는 미확인이다.
- 224세션, 32,928행, 2,016개 Window를 distribution.csv와 대조했다. 학습·검증·시험 Window는 1,008·504·504개이며 양성은 192·96·96개다. QA 손상 입력 10종은 별도 생성 옵션이다.
- 세 평가군의 공통 Window F1 24개가 README의 소수 넷째 자리 표시와 일치했다. Validation 선정은 PCA와 Logistic Regression이다. 지도 후보의 Stress TP는 Logistic 62, RF 16, XGBoost 68이었다. XGBoost의 검증 정상 P95 0.00335와 P99 0.00440은 참고선이며 분류 기준은 0.95다.
- 139건과 결함 22건, 핵심 HTTP와 전체 백엔드의 구분은 현재 근거와 일치한다. README에 표시된 Phase 8 WSL 및 Phase 9 Windows 시간은 과거 기록으로 유지했다. 구조도는 핵심 실행 경로의 요약이다.

## 3. 정리 후 실행 결과

기존 가상환경에서 pip check가 통과했다. 새 임시 루트에 backend, frontend, tests, Streamlit 설정, 실행기, 학습·보고 CLI, QA 의존성 명세와 실험 계획을 복사했다. 원본 output이나 과거 모델 없이 [계획의 명령](../qa/test-plan.md)을 실행했다. Windows Python의 UTF-8 모드를 사용했으며 기존 실험 결과는 읽기 비교만 했다.

|확인 항목|관측 결과|
|---|---|
|독립 학습·강건성|Seed 42, 16/8/8 재학습과 stress 종료 0. metrics.csv, by_type.csv, selection.json, stress/metrics.csv 및 stress/by_type.csv의 텍스트가 기존 Phase 4와 동일했다. 시간과 모델 바이너리 동일성은 판정 대상에서 제외했다.|
|회귀|139 수집, 139 PASS, 실패·건너뜀 0, 22.27초. Starlette의 TestClient 관련 경고 1건. 기존 테스트 8파일 SHA-256 전후 동일. 사본과 원본 backend·frontend·tests Python 파일 바이트 일치.|
|핵심 HTTP 15파일|구문 84.76%, 분기 66.23%, 종합 **80.45%**. 기존 80% 기준 통과.|
|전체 백엔드 28파일|구문 50.31%, 분기 42.51%, 종합 **48.43%**. 오프라인 학습과 PDF까지 포함한다.|
|재로드·추론|학습 CLI의 재생 및 서비스 추론 검증 완료. 정상·주입 예시 각 147행에서 M2 지원 각 108행, 알람 표시 행 0·18. XGBoost 각 9구간, 최고 점수 약 0.00540·0.99706.|
|통합|실제 합성 모델로 정상·과부하 LOG와 M2 ZIP 통과. ZIP 2파일 총 294행, 알람 양수. HTTP 통합 테스트는 TestClient를 사용했다.|
|실서비스|run_app.py로 8000 FastAPI와 8501 Streamlit 기동, health 200. Chrome 헤드리스에서 비교 화면 PCA 0.9735·Logistic 1.0000과 XGBoost 이상 주입 예시의 일반 7·이상 2·제외 0을 확인했다. 검증 후 해당 프로세스 트리를 종료했다.|
|PDF|브라우저 다운로드 mct_supervised_report.pdf 49,251바이트. Windows.Data.Pdf로 2쪽을 렌더링했다. 제목·한글·표·최대 점수와 9개 구간이 화면과 부합했다. 주의사항 마지막 한 줄만 2쪽에 남는다. 문단 단위 쪽 나눔과 인쇄 검토를 권고한다.|
|정적 검사|ruff check --no-cache --statistics . 결과 356건. ruff check --no-cache --select I,F --statistics backend frontend scripts tests run_app.py 결과 I001 19건, F401 3건으로 실패했다. 자동 수정하지 않았다.|
|Git|git diff --check 종료 0. Windows 줄바꿈 변환 예고는 있었다. 미추적 신규 문서는 별도 공백·링크 점검을 적용했다.|

### CI 이식성

[워크플로](../../.github/workflows/backend-qa.yml)의 sparse checkout 경로 모두 로컬에 존재한다. pytest.xml, backend.json, core.json, backend-html, core-html을 임시 사본에서 생성했다. 업로드 목록에는 모델이나 원본 데이터가 없다. 이번 단계에서 새 패키지 설치, Ubuntu 재실행, 원격 push·PR 및 실제 Artifact 게시를 하지 않았다.

**현재 Git 인덱스에는 검사 대상 22파일이 빠져 있다.** 워크플로 자체, .coveragerc, requirements-qa.txt, backend/preprocessing/errors.py, backend/services/experiment.py, backend/training의 Python 6파일, tests의 Python 8파일, docs/phase4.md, scripts/train_synthetic_models.py와 scripts/report_coverage.py다. 이 외에도 frontend/dashboard.css, frontend/views/home.py, 화면 이미지와 새 문서가 미추적이다. 기존 추적 파일의 미커밋 변경도 필요하므로 현재 HEAD만으로는 재현이 불가능하다. 승인된 배포본에서 이 목록과 변경된 소스를 함께 확인해야 한다.

## 4. 파일 정리

### 정리 전

```text
루트
├── backend/  frontend/  scripts/  tests/  .github/  .streamlit/
├── docs/ (phase1.md, reports/, 실험·위험 명세)
├── PROJECT_STATUS.md  README.md  run_app.py  requirements*.txt  .gitignore  .coveragerc
├── api/  src/  archive/  mct_poc_dashboard_common/  models/  notebooks/  reports/  web_report/
├── data/  output/ (qa-coverage 포함)  qa-results/  .coverage  phase6-review.zip
└── .pytest_cache/  .ruff_cache/  __pycache__/ 및 하위 캐시
```

### 정리 후

```text
루트
├── backend/  frontend/  scripts/  tests/  .github/  .streamlit/
├── docs/
│   ├── qa/ (요구사항·계획·케이스·RTM·결함·요약)
│   ├── reports/ (단계별 보고서·PROJECT_STATUS.md·공개 검토 목록·screenshots/phase-09/)
│   └── 데이터·실험·위험 명세
├── README.md  run_app.py  requirements*.txt  .gitignore  .coveragerc
├── api/  src/  archive/  mct_poc_dashboard_common/  models/  notebooks/  reports/  web_report/
└── data/  output/  qa-results/  .coverage  phase6-review.zip
```

두 트리는 루트 기준 요약이다. .git과 .venv-phase1은 보존하고 집계에서 제외했다. 무시된 로컬 산출물도 두 시점 모두 포함했다.

|시점|파일 수|논리 크기(바이트)|
|---|---:|---:|
|시작|1,342|261,649,339|
|종료|1,197|259,688,270|

캐시와 이전 HTML 총 153파일 2,039,215바이트를 삭제했다. 문서 이동 2건은 수량 변화가 없고 QA 문서 6개와 보고서·검토 목록 2개를 추가했다.

|삭제 대상과 하위 파일 전체|수|삭제 근거|
|---|---:|---|
|.pytest_cache/|6|이전 테스트 상태. 현재 실행은 cacheprovider 비활성|
|.ruff_cache/|51|재구성 가능한 검사 캐시. 이번 실행은 --no-cache|
|17곳의 __pycache__/|69|대응 원본 Python 파일이 존재하는 바이트코드|
|output/qa-coverage/|27|이전 HTML과 정적 파일. 현행 보고 명령과 CI는 qa-results/를 사용하며 해당 디렉터리를 입력으로 참조하지 않음|

캐시 상위 경로는 루트, api, backend, backend/api, backend/inference/m2, backend/inference/xgboost, backend/preprocessing, backend/services, backend/simulation, backend/training, frontend, frontend/views, mct_poc_dashboard_common/dashboard, 그 아래 experiments, scripts, src, tests다. 삭제 후 해당 빈 캐시 디렉터리를 정리했다.

- docs/phase1.md → [docs/reports/phase-01-refactoring.md](phase-01-refactoring.md), PROJECT_STATUS.md → [docs/reports/PROJECT_STATUS.md](PROJECT_STATUS.md). README, 이동 문서 내부의 상대 링크, docs/disclosure.md 경로를 갱신했다. git status에서 원래 위치 D와 새 reports/ 미추적으로 표시된다.
- .gitignore에 추가 가상환경 패턴, IDE·비밀·로컬 로그·빌드·검사 결과와 phase6-review.zip을 반영했다. git check-ignore로 출력·환경·키·로그 예시가 제외되고 .coveragerc와 워크플로, 의존성 명세는 제외되지 않는 것을 확인했다.
- 현재 실행의 중심은 run_app.py, backend, frontend다. api·src 호환 경로, 과거 비교 스크립트, 연구 노트북, archive와 기존 대시보드는 이전 실행 및 연구 근거라 제거하지 않았다. 과거 두 대시보드에 동일 해시의 README와 연구 보고서가 있으나 각 스냅샷의 독립성을 확인하기 전에는 삭제하지 않는다.
- output/phase2-copy는 재현 자료, phase4-repeat는 다른 실행의 기록이다. 기존 .coverage와 qa-results는 이전 측정 근거다. phase6-review.zip에는 현재와 다른 코드가 있어 소유자 확인이 필요하다. 합성 실험 데이터·8개 후보 결과·설정·모델과 기존 스크린샷을 보존했다. 따라서 로컬 루트에는 과거 자료가 남는다.

## 5. 공개 전 보안 검토

[경로별 위험 유형](phase-10-publication-inventory.md)은 내부 승인용이다. 로컬 Git 인덱스 195파일과 모든 로컬 참조에서 도달 가능한 24커밋의 트리를 열거했다. 인덱스와 이력 합계 250경로, 서로 다른 blob 229개를 검사했다. 현재 작업 파일과 미추적 소스도 살폈다. Git 작성자·커미터 및 메시지, 텍스트와 gzip 내용에 대해 연락처·개인 경로, 키·토큰·비밀 할당, 설비명·시각·운전 자료 후보를 검색했다. 과거 ZIP은 내부 경로를 확인했다. 모델은 역직렬화하지 않았다.

- Git 경로에서 원본 LOG 확장자는 발견되지 않았다. 파생 CSV·scored.csv.gz, 모델·정상 기준, 과거 ZIP 내부 모델과 캐시, 노트북 출력 및 승인되지 않은 연구 보고서가 남아 있다. 확장자만으로 원본 미포함을 확정할 수 없다.
- 연락처 또는 개인 경로 후보는 커밋 메타데이터와 노트북에 있다. 적용한 인증 패턴에 명시적 일치는 없었다. 이미지 OCR, 바이너리·중첩 압축 내부 전수 판독, 도달 불가 Git 객체, 원격 포크, 무시된 환경 전체는 보증 범위 밖이다. 문서와 코드의 합성 값도 검색 후보가 될 수 있다.
- .gitignore는 이미 추적한 경로나 과거 이력을 제거하지 않는다. 현재 저장소의 공개 전환은 보류한다. 권리자에게 경로별 승인과 보존 조건을 확인하고 실제 인증정보가 확인되면 폐기·재발급한다.
- 승인 후 원본은 비공개로 보존하고, 승인된 소스·설정·테스트·합성 문서와 이미지만 별도 빈 저장소로 복사하는 방안을 권고한다. .git, 구 연구 자료, 개인 경로가 포함된 기록, 내부 검토 목록, 기존 모델과 생성 결과는 제외한다. 공개본 문서의 내부 링크를 재점검하고 새 체크아웃에서 합성 학습, 139건 회귀, 서비스와 원격 CI를 다시 검증한다.

## 6. 완료 판단

이번 범위의 문서화, 안전성이 확인된 파일 정리와 로컬 회귀를 마쳤다. 제품·알고리즘·의존성·테스트·워크플로·기존 모델을 변경하지 않았다. 커밋, 스테이징, push, main 병합과 이력 수정은 하지 않았다. 제출 전 우선순위는 자료 승인과 배포본 구성, 깨끗한 체크아웃에서 CI 확인, PDF 쪽 나눔·Ruff·의존성 경고 처리, 학습 및 보고서 분기 검증 확대 순이다.
