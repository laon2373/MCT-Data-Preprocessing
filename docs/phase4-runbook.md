# 합성 모델 학습과 검증 실행 안내

## 재현

기존 Windows 검증 환경에서 프로젝트 루트를 작업 디렉터리로 사용한다. 기본 실험은 [사전 계획](phase4.md), 추가 실험은 [강건성 계획](phase4-stress.md)을 따른다. 동일 이름으로 재학습하거나 강건성 평가를 반복할 수 없으므로 새 실행 이름을 지정한다. 각 실행은 독립 폴더에 보존된다.

~~~powershell
$python = ".\.venv-phase1\Scripts\python.exe"
& $python scripts/train_synthetic_models.py --run my-run --seed 42 --cycles 16 8 8
& $python -m backend.training.stress --run my-run
& $python -m backend.training.verify output/my-run
~~~

학습 스크립트는 Phase 2 CLI와 동일한 backend.simulation.export.generate를 호출한다. 기존 경로에서 수동으로 LOG나 모델을 복사하지 않는다. 정상 통계와 모델을 Train에서 학습하고 Validation 결과로 selection.json을 저장한 뒤 Test 예측을 수행한다. Test 입력 정합성과 라벨 수 검사는 분할 점검 단계에서 먼저 수행한다. 설정을 바꾸면 별도 실험으로 취급한다. Seed 137은 추가 평가용으로 예약한다.

## 실행 폴더

|상대 경로|내용|
|---|---|
|config.json, plan.md, data/manifest.json|환경, 실험 규칙, Seed, 세션 설정|
|data/labels.csv, sessions.csv, sensor_hashes.csv|측정 정답, LOG 해시, 절삭 센서 시퀀스 해시|
|distribution.csv|전체·절삭·Window의 클래스 수|
|selection.json, threshold_grid.csv|Validation 선정 결과와 지도 후보별 임계값 탐색 기록|
|models/|8개 학습 결과와 Feature 목록·공구 기준값|
|validation.csv, test.csv, metrics.csv|분할별 및 통합 지표|
|by_type.csv|주입 유형별 분석 가능 양성 수, 탐지 수, 세션 수와 지연|
|validation_features.csv, *_windows.csv, *_samples.csv|행별 재검증 자료와 모델별 판정. 미지원은 공란|
|timing.csv|모델별 학습 시간 및 평가 데이터 점수 계산 시간(초). 파일 I/O, 공통 전처리, 보고서 생성은 제외|
|checks.json, serving.json|동일 Seed 재생성·재학습과 저장 모델 검증, 운영 추론 함수 호출 결과|
|report.md, charts.html|기본 실험 상세 결과와 오프라인 그래프|
|stress/, comparison.html|추가 평가 데이터·판정·지표와 통합 결과표|

비지도 모델의 score는 정상 99.9분위수로 나눈 점수다. 1 초과가 경보이며 확률이 아니다. M2는 여러 채널의 논리합이라 단일 score는 비운다. 지도 score는 클래스 1 확률이다. 판정 임계값은 실험 전용이며 서비스의 기존 표시 규칙을 바꾸지 않는다.

sample은 5초 간격의 실제 절삭 측정, window는 모든 유효 Window, common_window는 8개 모델이 전부 지원하는 Window다. support가 다르면 F1만 비교하지 말고 coverage, positive_coverage, overall_recall을 함께 본다. 동시 지원 집합에는 일부 유형의 양성이 아예 없을 수 있다. 이때 해당 유형은 유형별 표에 나타나지 않는다. 평균 첫 탐지 지연은 탐지된 이벤트에만 정의한다. 측정은 주입 중 알람, Window는 양성 Window에 나온 알람을 사용하므로 주입 전후 정상 측정에서 발생한 알람도 같은 Window 내에서는 양성 판정에 기여할 수 있다.

## 합성 모델만 지정해 실제 추론하기

verify 명령은 별도 Python 프로세스에서 두 환경 변수를 설정한 뒤 기존 run_inference와 analyze_uploaded_file을 실행한다. 새로운 Python 프로세스의 직접 호출 예시는 아래와 같다. PowerShell이나 Windows의 지속적인 환경 설정은 바뀌지 않는다. 본인이 생성한 파일만 로드한다.

~~~powershell
@'
from pathlib import Path
import os
root = Path("output/my-run").resolve()
os.environ["MCT_MODELS_DIR"] = str(root / "models")
os.environ["MCT_M2_MODEL"] = str(root / "models/model_artifacts.joblib")
from backend.inference.xgboost.pipeline import run_inference
from backend.inference.m2.pipeline import analyze_uploaded_file
for group in ("normal", "anomaly"):
    path = next((root / "data/test" / group).glob("*.log"))
    print(path.name, run_inference(path)["results"]["anomaly_score"].describe())
    print(analyze_uploaded_file(path.name, path.read_bytes())["summary"])
'@ | .\.venv-phase1\Scripts\python.exe -
~~~

모델 설정은 모듈 import 시 결정된다. 두 변수를 지정해도 기존 Streamlit의 기본 관제 데이터, 비교 화면, PDF 참고 분위수까지 합성용으로 바뀌지는 않는다. 기존 자료 없이 검증하려면 위의 CLI 또는 추론 함수를 사용한다. Logistic과 PCA 등 비교 후보는 실험용이며 API 기본 모델을 변경하지 않았다.
