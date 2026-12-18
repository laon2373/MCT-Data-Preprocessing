# MCT 예지보전 AI 프로젝트

MCT 설비 로그를 분석하여 이상 징후를 탐지하는 예지보전 PoC 프로젝트입니다.

비지도학습 **M2\***와 지도학습 **XGBoost**를 함께 구현했으며,  
사용자는 Streamlit 대시보드에서 `.log` 또는 `.zip` 파일을 업로드하여 분석할 수 있습니다.

---

## 1. 최종 서비스 구조

```text
사용자
  ↓
Streamlit
  ↓
FastAPI
  ├─ /predict/m2  → M2*
  └─ /predict     → XGBoost
        ↓
      분석 결과
        ↓
     Streamlit
```

- **Streamlit**: 사용자 화면, 로그 업로드, 결과 시각화
- **FastAPI**: 분석 요청 처리
- **M2\***: 정상 운전조건에서 벗어나는 지속적인 변화 탐지
- **XGBoost**: 학습한 가상 이상 패턴과 유사한 1분 절삭 Window 분석
- **모델 비교**: 실제 로그 반응과 동일 합성 이상 실험 결과 비교

> 실제 설비 고장 정답 라벨이 부족하므로 XGBoost의 Anomaly Score를 실제 고장 확률로 해석하지 않습니다.

---

## 2. 실행 방법

Windows x64에서 CPython 3.12와 requirements.txt 조합을 확인했습니다. Linux도 3.12를 기준으로 하며 실행 검증은 남아 있습니다. 저장소 루트에서 새 환경을 만드세요. 같은 이름의 환경이 있으면 다른 이름을 사용하세요.

**Windows PowerShell**

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python run_app.py
~~~

**Linux**

~~~bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_app.py
~~~

브라우저에서 http://127.0.0.1:8501 을 열고 Ctrl+C로 종료합니다. API와 UI를 따로 실행할 때는 환경을 활성화하고 두 터미널에서 각각 다음 명령을 사용합니다.

~~~bash
python -m uvicorn backend.api.main:app --host 127.0.0.1 --port 8000
python -m streamlit run frontend/app.py --server.address 127.0.0.1
~~~

- 개발 도구와 노트북은 같은 환경에서 python -m pip install -r requirements-dev.txt 로 설치합니다. 보존된 LSTM 실험만 별도 PyTorch가 필요합니다.
- 입력은 CP949 LOG입니다. ZIP 안의 LOG는 최대 100개, 압축 해제 합계 1,500,000,000바이트입니다. Streamlit 설정은 업로드당 1024MB입니다. API에 별도 요청 크기 제한을 두지 않았으므로 로컬에서 신뢰할 수 있는 자료만 사용하세요.
- MCT_MODELS_DIR 기본값은 models/ 입니다. xgboost_model.json, feature_columns.json, train_normal_baseline.csv가 필요합니다.
- MCT_DASHBOARD_DATA 기본값은 mct_poc_dashboard_common/dashboard/data/ 입니다. M2* 기본 화면은 scored.csv.gz, alarms.csv, novel.csv, events.csv, daily.csv, meta.json을 읽습니다. 벤치마크는 bench.csv를 사용합니다. MCT_M2_MODEL 기본값은 해당 데이터 폴더의 model_artifacts.joblib입니다. 신뢰하는 출처의 모델만 로드하세요.
- 경로 변경 시 실행 전에 환경 변수에 절대 경로를 설정합니다. 비교 화면은 reports/model_comparison/의 CSV를 참조합니다. 한글 PDF에는 Windows 맑은 고딕 또는 Linux /usr/share/fonts/truetype/nanum/NanumGothic.ttf가 필요합니다.
- 기존 서비스에는 연구 자료가 필요합니다. Phase 2 생성기는 기업 자료 없이 동작합니다. 합성 모델 재학습과 서비스 교체는 후속 범위입니다. **공개 승인 전** [검토 대장](docs/disclosure.md)을 확인하세요.

### Phase 2 합성 LOG 생성

Python 3.12 표준 라이브러리만 사용합니다. 프로젝트 루트에서 실행하세요.

```bash
python scripts/generate_synthetic_data.py --seed 42 --cycles 2 1 1 --qa --output output/demo-v1
```

Train, Validation, Test에 정상 및 이상 LOG와 ZIP을 생성합니다. 정답은 labels.csv, 설정과 세션 목록은 manifest.json에 저장합니다. QA 입력은 --qa를 지정할 때만 별도 폴더에 생성됩니다. 기존 경로를 덮어쓰지 않으므로 재실행 시 새 경로를 지정하세요.

[생성 옵션과 검증 결과](docs/synthetic-data.md) · [로그 및 정답 데이터 계약](docs/data-requirements.md)

---

## 3. 주요 기능

### 비지도학습 M2*

- `.log`, `.zip` 업로드
- 공통 전처리
- 저장된 정상 기준을 이용한 추론
- 이상 알람 확인
- 신규 운전조건 확인
- 실시간 관제 형태의 로그 리플레이
- 운영 리포트
- 공구별 운전 분석

### 지도학습 XGBoost

- `.log`, `.zip` 업로드
- 1분 절삭 Window 생성
- Anomaly Score 계산
- 점수가 높은 시간대 확인
- Feature Contribution 확인
- 공구별 분석 가능 범위 확인
- PDF 리포트

### 모델 비교

- 공통 전처리 기준 실제 로그 반응 비교
- 동일 합성 이상 시나리오 비교
- M2*와 XGBoost의 탐지 특성 비교

실제 로그에는 고장 정답 라벨이 없으므로  
**탐지 후보가 많다고 더 정확한 모델이라는 의미는 아닙니다.**

---

## 4. 서비스 구성

- backend/config.py 에서 경로와 로컬 API 주소를 관리합니다.
- backend/preprocessing/ 에서 파싱, 정제, 검증, 절삭 구간, Window 및 ZIP 목록 검사를 담당합니다.
- backend/inference/ 아래 m2/와 xgboost/에서 모델별 추론을 담당합니다.
- backend/api/는 HTTP 요청과 응답 수명, backend/services/는 응답 변환·요약·PDF를 담당합니다.
- frontend/app.py 에서 화면을 선택하고 views/에서 표시하며 client.py에서 API에 요청합니다.
- api/main.py, src/의 기존 진입점과 기존 대시보드 경로는 호환용으로 유지합니다. src/eda_mct.py 는 별도 분석 코드입니다.
- [변경 및 실행 기록](docs/phase1.md) · [알고리즘 검토](docs/risks.md) · [QA 작업 공간](tests/README.md)

## 5. 데이터 분석 및 실험 자료

초기 EDA, 모델 개발 및 검증 과정은 최종 서비스 코드와 별도로 보존합니다.

- `notebooks/` : EDA, Feature Engineering, 합성 이상 생성, 모델 학습 및 비교
- `reports/eda/` : EDA 결과
- `reports/model/` : 지도학습 모델 평가 결과
- `reports/model_comparison/` : M2* / XGBoost 비교 결과
- `reports/synthetic/` : 합성 이상 예시
- `mct_poc_dashboard_common/dashboard/experiments/` : M2* 후보 모델 및 벤치마크 실험
- `mct_poc_dashboard_common/dashboard/reports/` : M2* 실험 보고서

`archive/`에는 현재 서비스 실행에는 사용하지 않는 구버전/백업 파일을 보관합니다.

---

## 6. API

FastAPI 기본 주소:

```text
http://127.0.0.1:8000
```

주요 Endpoint:

```text
GET  /health
POST /predict
POST /predict/m2
```

- `/predict`는 LOG 하나를 받아 JSON으로 반환합니다. XGBoost ZIP은 클라이언트가 파일별 요청 후 합칩니다.
- `/predict/m2`는 LOG 또는 ZIP을 받아 결과 ZIP으로 반환합니다. 두 POST 모두 multipart 필드명은 file입니다.
- `/health`는 프로세스 응답만 확인합니다. 모델 ready 표시는 고정값입니다.

---

## 7. 모델 해석 주의사항

현재 데이터에는 실제 고장 라벨이 충분하지 않습니다.

따라서 다음 표현은 사용하지 않습니다.

- 실제 고장 확률
- N시간 후 고장 예측
- 실제 제품 불량 확률
- 실제 현장 고장 Accuracy

XGBoost의 출력은 **Anomaly Score(이상 패턴 점수)**로 해석하며,  
M2*는 **정상 운전조건에서 벗어나는 정도와 지속성**을 중심으로 해석합니다.

실제 고장 라벨이 확보되면 두 모델의 현장 성능을 다시 검증해야 합니다.
