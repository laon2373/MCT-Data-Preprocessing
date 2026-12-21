# Phase 1 변경 및 검증 기록

기준은 refactor/qa-improvement 브랜치의 f1f7580이다. 시작 시 작업 트리에 변경은 없었다. 자동 커밋·푸시·병합·이력 수정은 수행하지 않았다.

## 구조와 문서 점검

기존 run_app.py 설명에는 M2*를 Streamlit 내부에서 처리한다고 적혀 있었으나 실제 화면은 /predict/m2에 요청했다. README의 서비스 흐름이 실제와 일치했다. 기존 통합 화면의 설명은 사전 계산 결과만 읽는다고 했지만 업로드 분석도 지원했다. PROJECT_STATUS는 연구 당시 성과와 경로 기록으로 보존한다. dashboard/README.md와 archive 아래 문서는 과거 구성 자료이며 현재 설치 기준은 루트 README다.

|이전 책임과 위치|현재 위치|
|---|---|
|src/에 배치 처리와 추론 혼재|backend/preprocessing/ 및 backend/inference/xgboost/|
|api/main.py에 모델 호출·통계·응답·HTTP 혼재|backend/api/main.py 및 backend/services/|
|mct_poc_dashboard_common/dashboard/에 화면·모델·통신·PDF 혼재|frontend/와 backend/inference/m2/, backend/services/|
|notebooks/, scripts/, dashboard/experiments/, dashboard/regenerate.py|기존 경로 유지. 각각 학습·비교 노트북, 후속 분석 및 비교 실행, 팀 실험, M2 산출물 생성|
|models/, dashboard/data/, reports/, dashboard/reports/, archive/, web_report/|연구 결과 및 모델 경로 유지. docs/와 tests/를 추가|

이하 dashboard는 mct_poc_dashboard_common/dashboard이다. 구현을 이동한 기존 파일은 호출자 호환용으로 남겼다. 모델이나 연구 자료의 물리적 이동·삭제는 없다.

## 변경·생성 파일과 이유

|변경한 기존 파일|새 구현과 변경 이유|
|---|---|
|run_app.py|backend/config.py에서 경로와 주소를 공유한다. backend.api.main:app 및 frontend/app.py를 실행한다.|
|api/main.py|backend/api/main.py에 세 HTTP 경로와 업로드·응답 수명 관리를 두고 기존 app을 재노출한다.|
|src/parse_mct_log.py|backend/preprocessing/parse_mct_log.py에 CP949 파서와 메모리 CSV 변환을 모았다.|
|src/build_clean_dataset.py|backend/preprocessing/build_clean_dataset.py에서 배치와 두 모델이 같은 정제 함수를 호출한다.|
|src/validate_mct_data.py|backend/preprocessing/validate_mct_data.py로 검증 CLI를 옮겼다. 데이터 변경을 막기 위해 자동 실행하지 않는다.|
|src/inference_pipeline.py|backend/preprocessing/windows.py에 절삭 구간·표본 수, backend/inference/xgboost/features.py에 특징·기준값 병합, 같은 폴더 pipeline.py에 모델 로드와 예측을 두었다.|
|dashboard/pipeline_core.py|backend/inference/m2/pipeline_core.py에 학습과 추론의 공용 통계·채널 계산을 보존했다.|
|dashboard/m2_upload_pipeline.py|backend/inference/m2/pipeline.py에서 업로드·스키마 변환·추론을 담당하고 tables.py에서 이벤트·알람·일별 표를 만든다.|
|dashboard/streamlit_integrated.py|frontend/app.py로 연결한다. frontend/theme.py는 공통 스타일, frontend/views/m2_view.py는 M2 관제와 업로드 상태를 담당한다.|
|dashboard/xgb_view.py|frontend/views/xgb_view.py에 화면과 진행 표시를 남겼다.|
|dashboard/comparison_view.py|frontend/views/comparison_view.py에서 기존 비교 CSV를 표시한다.|
|.gitignore|별도 검증 환경과 도구 캐시 제외.|
|README.md, PROJECT_STATUS.md|설치·실행·데이터 의존성 안내 및 과거 기록 구분.|

추가 공통 모듈과 문서는 다음과 같다.

- backend/preprocessing/archives.py에서 ZIP 열기·닫기, LOG 선별·정렬, 파일 수와 압축 해제 크기 검사를 통합했다. 두 모델의 분석 단위는 유지했다.
- frontend/client.py에서 multipart 요청, HTTP 오류 처리, M2 응답 복원과 XGBoost 파일별 요청을 처리한다. 기존 요청 시간 제한 1800초와 300초를 유지한다.
- backend/services/m2_response.py는 결과 ZIP, m2_summary.py는 최장 RUN 계산, xgb_response.py는 API 상세 통계와 기여도, xgb_summary.py는 단일 결과 정규화·ZIP 합산·설명, pdf_report.py는 한글 글꼴과 PDF 생성을 담당한다.
- requirements.txt는 실행에 사용한 직접 의존성을 고정했다. requirements-dev.txt는 노트북·시각화·정적 검사 도구를 추가한다. 전체 전이 의존성 잠금 파일은 아니다.
- docs/reports/phase-01-refactoring.md는 이 기록, [risks.md](../risks.md)는 재현 조건과 개선안, [disclosure.md](../disclosure.md)는 공개 전 검토 목록이다. tests/README.md만 QA 작업 공간에 추가했다.

## 동작 차이와 보존 범위

- 기존 API의 URL과 file 필드, JSON 및 ZIP 응답, 모델과 임계값, Window와 정제 규칙을 유지했다. 이번 단계의 수치 기준 변경과 재학습은 없다.
- 기존에는 모델 선택 전에 M2 기본 결과를 읽었다. 이제 M2 화면에서만 로드하므로 다른 두 화면이 대용량 파일을 먼저 읽지 않는다. M2 화면 자체는 여전히 기본 파일이 필요하다.
- 기존에는 복사 종료 후에 임시 LOG 경로를 기록했고 ZIP 작성 실패 때 정리하지 못했다. 경로를 먼저 확보하고 ZIP 생성 예외 시 삭제하도록 했다. 정상 결과 형식은 그대로다. ZIP 선택 중 예외가 발생해도 컨텍스트 관리자가 닫는다.
- 내부 서비스에서 sys.path 수정을 제거했다. 구형 스크립트를 직접 실행할 때만 호환 진입점에서 루트를 추가한다. 이전 비공개 함수 전체를 외부 API로 보장하지 않는다.
- 그래프와 HTML 등 표시 코드가 길게 남아 있다. 별도 컴포넌트 추출은 실제 재사용 단위가 확인될 때 진행한다.

## 검증 환경과 명령

Windows, CPython 3.12, 별도 .venv-phase1 환경이다. 기존 환경의 패키지는 변경하지 않았다. PATH에서 python 명령을 찾지 못해 py 런처로 생성했다. 아래는 실행한 주요 명령이다. 환경을 만든 다음 Scripts 디렉터리를 해당 셸의 PATH에 추가했다.

~~~powershell
git status -sb
py -0p
py -3.12 -m venv .venv-phase1
python -m pip install -q numpy==2.3.5 pandas==2.3.3 scikit-learn==1.9.0 xgboost==3.4.1 fastapi uvicorn python-multipart streamlit==1.55.0 plotly requests reportlab ruff
python -m pip check
python -m pip install --dry-run --no-index -r requirements.txt
python -m compileall -q backend frontend api src scripts run_app.py mct_poc_dashboard_common/dashboard
ruff check backend frontend api src run_app.py --select F
git diff --check
~~~

의존성 충돌 없음, 설치된 실행 버전 일치, 컴파일 및 F 계열 검사 성공, 추적 파일 diff 공백 오류 없음. 구형 대시보드 호환 파일도 F 검사에 포함해 별도 확인했다. 초기 검사에서 점수 표시 함수의 색상 변수 참조가 누락되어 기존 색상값을 복구했다.

다음은 python - 표준입력으로 실행한 일회성 smoke 확인의 요약이다. 테스트 파일은 만들지 않았다.

|실행 내용|관찰 결과|
|---|---|
|api.main, backend.api.main, src의 기존 진입점 4개, run_app, 두 화면과 M2 호환 모듈 import 및 app.openapi()|동일 app 객체, 세 경로 확인. Streamlit 런타임 밖에서 캐시 경고 발생.|
|git show HEAD:경로로 읽은 이전 파이프라인과 새 코드에 동일 CP949 합성 LOG 입력. 2026년 1월 1·2일 각 24행, 5초 간격, RUN, 공구 1, feed 200, RPM과 지령 일치, delta 0. 조건 A는 RPM 3000과 부하 8·9·10 반복, B는 RPM 9000과 부하 99|각 조건 첫날 XGBoost 2개 Window 결과와 제외 표가 DataFrame.equals로 일치했다. 두 날짜 ZIP의 M2 df·alarms·novel·events·daily도 각각 일치했다. A는 미등록 2건, B는 알람 2건이다. 14개 특징 이름·순서가 모델과 일치했다.|
|python run_app.py를 하위 프로세스로 실행, headless 및 로컬 주소 지정. requests GET /health와 Streamlit /_stcore/health, frontend.client로 조건 B 단일 및 ZIP 요청|두 GET과 M2 POST 2회, XGBoost POST 3회 모두 200. M2 단일 24행과 ZIP 48행 복원, XGBoost ZIP 합산 후 make_pdf_report 반환 바이트가 %PDF-로 시작했다. 검증용 프로세스 트리는 종료했다.|
|Streamlit AppTest.from_file(...).run()으로 frontend/app.py 및 기존 streamlit_integrated.py에서 라디오 선택 변경|각 진입점에서 기본 M2, XGBoost, 비교 초기 화면 모두 예외 0건. 테스트 런타임 경고가 있었다.|
|빈 ALARM, 서로 다른 machine, 연속 참 6개 입력|결측 알람 참, 한 구간에 설비 2개, 여섯 번째 persistence 참을 확인했다.|

실제 원본 LOG 전체 재처리, 학습·벤치마크 재실행, Linux, 개발 의존성 전체 설치, 브라우저 업로드·재생 조작, PDF 시각 품질, 손상·대용량·동시 요청과 강제 중단 복구는 미검증이다. 범위는 Windows 로컬 합성 입력과 기존 기본 화면의 smoke 확인으로 제한했다. 추적된 pytest 테스트 파일은 발견하지 못했다. pytest 실행이나 신규 테스트·CI 작성은 하지 않았다.

## 소유자 확인 및 Phase 2

삭제 파일은 없다. archive/legacy_app/, archive/streamlit_app_backup.py, archive/mct_poc_dashboard_original/, archive/benchmark_outputs/, 비공통판 비교 스크립트·결과, dashboard의 실험별 bench 파일과 중복 설정은 원본 재현 및 팀 기여 보존 필요성을 소유자가 판단할 때까지 유지한다. 루트 .streamlit/config.toml은 업로드 제한과 테마 설정에 사용한다.

1. 공개 권리와 보존 범위를 확인하고 원본을 seed로 사용하지 않는 합성 LOG 및 정답 생성 규격을 정한다.
2. 설비 경계, 결측·중복, 시간 단절, 공구·band 전환과 미등록 구간의 기대 결과를 확정한다. 소유자가 QA 설계와 자동화를 진행한다.
3. 개별 알고리즘 변경마다 이전 결과와 차이를 기록한다. 날짜·설비별 학습/검증/시험을 분리하고 합성 데이터로 두 모델과 기준값을 새로 생성한다.
4. 입력 제한·오류 응답·모델 준비 상태를 개선하고 공개용 보고서와 대시보드 데이터를 재생성한다. 기업 자료 없는 환경에서 설치부터 추론까지 다시 확인한다.
