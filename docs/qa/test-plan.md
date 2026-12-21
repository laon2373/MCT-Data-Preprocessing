# 회귀 테스트 계획

## 판단할 사항

합성 데이터만 갖춘 새 작업 공간에서 모델 생성부터 파일 분석까지 같은 동작을 재현할 수 있는지 판단한다. [요구사항](requirements.md)의 입력·상태·경계별 기대 결과를 기준으로 한다. 실제 고장 예측력, 물리적 시뮬레이션 정확도, 현장 배포 승인과 부하 한계는 대상 밖이다.

## 위험과 전략

|우선도|실패 영향|검증 방법|
|---|---|---|
|최우선|서로 다른 설비를 합치거나 빠진 값을 정상으로 오인|LOG 묶음 변조, 결측, 설비 교차, 시간 정렬, 경계 바로 전·후 비교|
|최우선|미등록 또는 과거 구간 영향으로 오경보|6회 연속 조건과 중단, Rolling·EWMA 초기화, 60초와 61초 사건 수 비교|
|최우선|모델 오입력·허위 점수|기준 통계와 비유한 값의 거부, 모의 모델 입력 순서와 호출 수 검사 후 실제 합성 모델 반대 클래스 확인|
|최우선|오류 은폐·정보 노출|FastAPI TestClient로 400·422·500·503 구별, 정상 응답 구조와 임시 경로 정리 검사|
|높음|데이터 누수·실험 재현 실패|Seed, 세션 교집합, 시각, 라벨, QA 분리 검사 후 독립 학습 결과 대조|
|높음|표시와 분석 결과 불일치|실서비스 브라우저에서 선정 모델, 예측 구간, 다운로드한 PDF 대조|
|공개 전 필수|비승인 연구 자료 노출|Git 추적·과거 경로와 내용 후보 점검 후 권리자 승인 별도 확인|

## 실행 조건과 순서

Windows Python 3.12.10과 기존 .venv-phase1을 사용했다. 의존성은 [QA 목록](../../requirements-qa.txt)을 따른다. CI 목표는 Ubuntu 24.04, Python 3.12다. 입력은 비어 있는 별도 작업 공간에 서비스·테스트·설정·실험 계획과 학습 CLI만 복사한다. 기존 output, 기업 자료와 모델은 복사하지 않는다. 실행은 해당 사본의 루트에서 진행한다.

```sh
python -m pip check
python scripts/train_synthetic_models.py --run phase4 --seed 42 --cycles 16 8 8
python -m backend.training.stress --run phase4
python -m pytest tests --collect-only -q -p no:cacheprovider
python -m pytest tests -v -p no:cacheprovider --junitxml=qa-results/pytest.xml --cov=backend --cov-branch --cov-config=.coveragerc --cov-report=term-missing --cov-report=json:qa-results/backend.json --cov-report=html:qa-results/backend-html
python scripts/report_coverage.py
python run_app.py
```

실제 Windows 실행에서는 UTF-8 모드를 사용했다. 서비스 확인에는 8000·8501 포트와 한글 PDF 글꼴이 필요하다. 139개 수집 ID와 verbose 결과를 대조하고 JUnit 및 커버리지 결과는 사본에 남긴다. 수동 검증과 학습 실행은 pytest 수치에 합산하지 않는다.

## 종료 및 실패 처리

- 회귀 통과 조건은 기존 139건 전부 PASS, 실패·누락·건너뜀 0, 핵심 HTTP 구문·분기 합산 80% 이상이다. 백엔드 전체는 별도 기록한다.
- 필수 입력이 없거나 모델 준비에 실패하면 통합 검증을 중지하고 생성 단계부터 확인한다. 실패 시 node ID, 입력 조건, 기대와 실제, 재현 범위를 보존한다. 수정 승인 후 동일 케이스와 전체 회귀를 재실행한다.
- 서비스 인수는 브라우저와 다운로드 결과를 별도 평가한다. 공개 판단에는 원격 CI 실행 증빙과 권한 검토가 필요하다. [결과](test-summary-report.md)와 [추적표](rtm.md)를 함께 확인한다.
