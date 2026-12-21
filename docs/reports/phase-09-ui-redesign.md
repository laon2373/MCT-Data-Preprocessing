# Phase 9 설비 상태 분석 대시보드

2026-12-21 · refactor/qa-improvement · Windows / Python 3.12 · Streamlit · Plotly · FastAPI

## 목표와 변경 방향

기존 첫 화면은 M2* 결과가 바로 열렸고, 세 화면의 상단 라디오 버튼으로 모델을 전환했다. 분석 목적과 준비 상태를 한눈에 확인하기 어려웠다. 화면마다 색상, 지표 카드와 차트 설정이 중복됐으며 일부 설명은 ZIP 입력을 월간 자료로 단정했다. 리플레이가 첫 측정부터 시작해 그래프가 비어 보이고, XGBoost의 관찰 참고값과 이상 판정을 구분하려면 설명을 여러 곳에서 읽어야 했다.

메인 화면과 세 분석 페이지를 사이드바로 연결했다. 짙은 네이비 배경과 차콜 계열 패널을 사용하고, 정상은 청록, 주의와 미등록은 주황, 이상은 붉은색, 분석 제외는 회청색으로 표시한다. 색과 함께 상태명과 측정 단위를 제공한다. 판정과 차트에는 실제 합성 분석 결과나 저장된 실험 결과만 쓴다. 모델 준비 상태는 페이지 실행과 새로고침 시 확인한 값이다.

## 화면별 동작과 실제 화면

| 화면 | 변경 내용 | Chrome 캡처 |
|---|---|---|
| 분석 개요 | 두 모델의 역할과 페이지 링크, 모델별 /health 상태, 정상·이상 주입 Test 로그 선택과 M2* 부하 추이 | [데스크톱](screenshots/phase-09/overview.png) · [410px](screenshots/phase-09/mobile.png) |
| M2* 운전 분석 | LOG·ZIP 입력, 합성 ZIP 복귀, 설비별 필터, 분석 가능 공구와 RPM 대역, 측정별 네 상태, 알람과 이벤트, 측정 리플레이, 운영 리포트 | [알람 추이](screenshots/phase-09/m2.png) |
| XGBoost 패턴 분석 | 직접 업로드와 합성 예시, 점수 및 상태별 구간 수, P95·P99 참고선 확대, 상세 필터·기여도, 공구별 분석 범위 및 PDF | [이상 주입 예시](screenshots/phase-09/xgboost.png) |
| 모델 비교 | 8개 후보의 Validation·Test·Stress Test 분리, Precision·Recall·F1 및 분석 범위 차트 전환, 유형별 결과와 모델별 한계 | [Validation](screenshots/phase-09/comparison.png) · [Stress Test](screenshots/phase-09/stress.png) |

### 해석 기준

- M2* 합성 이상 ZIP에서 7,056행 중 정상 4,139건, 이상 789건, 제외 2,128건, 미등록 0건이었다. 알람 에피소드는 35건이다. 측정 횟수와 사건 수를 구분하며 RPM 과도 상태를 정상으로 집계하지 않는다. 5분 집계값이 없는 구간에서는 추이선을 끊는다.
- XGBoost는 저장된 정책의 P95 이상이면서 분류 임계값 미만인 구간을 관찰로 표시한다. 현재 실험에서 P95는 약 0.00335, P99는 약 0.00440, 이상 기준은 0.95 이상이다. ZIP에서는 서로 다른 로그 사이를 선으로 잇지 않는다. 점수는 합성 이상 패턴에 대한 모델 출력이며 실제 고장 확률을 뜻하지 않는다.
- Validation에서 선정된 PCA와 Logistic Regression의 F1은 각각 0.9735, 1.0000이었다. M2*는 정상 기준 대비 지속적인 부하 이탈을, XGBoost는 주입 패턴 점수와 기여 변수를 설명하기 위해 유지했다. 독립 강건성 평가에서 XGBoost는 양성 88개 중 68개를 탐지했고 F1은 0.8718이었다. 성능 표는 Phase 4의 Window 단위 결과다.

## 변경 파일

- `.streamlit/config.toml`, `frontend/theme.py`, `frontend/dashboard.css`에서 색상, 타이포그래피, 아이콘, 반응형 카드, Plotly 설정 및 탐색 스타일을 통합했다.
- `frontend/app.py`, `frontend/client.py`에서 페이지 전환과 모델 상태 조회를 구성했다. 한 모델이 미준비인 경우 다른 모델 상태도 읽을 수 있도록 503 응답의 모델별 정보를 활용한다.
- `frontend/views/home.py`에서 합성 manifest의 Test 세션을 읽고 기존 API로 미리보기를 생성한다.
- `frontend/views/m2_view.py`, `frontend/views/xgb_view.py`, `frontend/views/comparison_view.py`에 화면별 개선을 적용했다.
- `backend/services/pdf_report.py`에 인쇄용 흰 배경, 네이비·청록색 머리글, 표 색상과 페이지 번호를 적용했다.
- `docs/reports/phase-09-ui-redesign.md`와 `docs/reports/screenshots/phase-09/`의 PNG 6장을 추가했다.

API 계약, 전처리, 모델, 점수 산식, 학습 임계값, 테스트와 의존성은 변경하지 않았다. 실제 기업 자료와 기존 기업 모델을 사용하지 않았다. 기존 작업 디렉터리의 이전 단계 변경을 유지했으며 커밋·푸시·병합은 수행하지 않았다.

## 실행 검증

- 실제 `python run_app.py`로 8000 포트 FastAPI와 8501 포트 Streamlit을 기동했다. 두 모델 모두 ready였으며 Streamlit 상태 응답은 ok였다. 개발 중 서버가 이전 공통 모듈을 유지해 import 오류가 났고 재시작 후 화면을 다시 확인했다. 검증용 프로세스는 종료했다.
- 별도 프로필의 Chrome 헤드리스 브라우저에서 네 페이지, 사이드바 이동, 합성 정상 로그 선택, M2* 리플레이 탭, XGBoost 이상 주입 예시 분석, 강건성 탭을 확인했다. 410px 뷰포트에서 개요 카드가 세로로 전환됐고 문서 너비도 410px였다.
- 일회성 Streamlit AppTest에서 파일 선택기에 메모리의 합성 자료를 제공하고 실제 API로 요청했다. 정상 s30021.log, 이상 s30000.log와 normal.zip은 양쪽 화면에서 예외 없이 처리됐다. CP949 디코딩 불가 바이트는 둘 다 HTTP 400 안내를 표시했고 결과 차트는 나타나지 않았다. 정상 LOG의 공구를 메모리에서 999로 바꾼 경우 XGBoost의 분석 불가 안내를 확인했다.
- 설정 파일 경로만 임시 빈 위치로 대체한 FastAPI TestClient에서 /health가 503과 두 모델 unavailable을 반환했다. 이 응답을 AppTest에 전달해 경고 한 개와 차트 0개를 확인했다. 실제 모델 파일은 옮기지 않았다.
- XGBoost 정상·이상 LOG와 정상 ZIP에서 PDF 다운로드 버튼을 확인했다. 이상 LOG 결과로 생성한 PDF는 49,251바이트였으며 시작 및 종료 표식을 확인했다.
- 기존 .venv-phase1에서 테스트와 합성 산출물을 임시 복사해 아래 명령을 실행했다. 기존 커버리지 파일과 실험 결과를 보존했다.

```bash
python -m pytest tests -v -p no:cacheprovider --junitxml=qa-results/pytest.xml --cov=backend --cov-branch --cov-config=.coveragerc --cov-report=term-missing --cov-report=json:qa-results/backend.json --cov-report=html:qa-results/backend-html
python scripts/report_coverage.py
```

**139 passed, 0 failed, 1 warning** · 최종 pytest 20.85초. 기존 Starlette TestClient의 httpx 사용 중단 예정 경고가 남았다.

| 범위 | 구문 | 분기 | 종합 |
|---|---:|---:|---:|
| 핵심 HTTP 서비스 15개 | 84.76% | 66.23% | 80.45% |
| 전체 백엔드 28개 | 50.31% | 42.51% | 48.43% |

핵심 80% 기준을 통과했다. 전체 백엔드는 PDF 표시 코드 추가로 측정 대상 구문이 늘었다. 프론트엔드 화면은 위 수치에 포함되지 않는다. 변경 Python 파일의 Ruff I,F 검사와 git diff --check가 통과했다.

## 로컬 실행

저장소 루트에서 Python 3.12 환경을 활성화한다. 설치와 학습이 끝난 환경에서는 마지막 명령만 실행한다. 학습과 강건성 평가는 기존 결과가 없는 새 경로에서만 수행한다.

```bash
python -m pip install -r requirements.txt
python scripts/train_synthetic_models.py --run phase4 --seed 42 --cycles 16 8 8
python -m backend.training.stress --run phase4
python run_app.py
```

http://127.0.0.1:8501 에서 대시보드를 연다. 합성 예시와 업로드 자료는 `output/phase4/data/test/`에서 확인한다. 한글 PDF에는 Windows 맑은 고딕 또는 Linux NanumGothic이 필요하다.

## 제한과 후속 확인

실제 모바일 기기와 다른 브라우저, 운영체제의 파일 선택 창, PDF 인쇄 품질, 긴 리플레이 및 동시 대용량 업로드는 검증하지 않았다. 기본 실행기는 모델 미준비 시 시작을 중단하므로 해당 상태 화면은 별도로 검증했다. Streamlit 내부 선택자에 의존하는 일부 스타일은 라이브러리 버전 변경 시 재확인이 필요하다. 합성 평가로 실제 설비 고장 예측 성능을 판단할 수 없다.
