# 독립 합성 데이터 생성 및 검증

[데이터 계약](data-requirements.md) · [Phase 1 위험 분석](risks.md)

## 실행

프로젝트 루트에서 Python 3.12로 실행한다. Windows에서는 python 대신 py -3.12 또는 기존 검증 환경의 .venv-phase1/Scripts/python.exe를 사용할 수 있다.

~~~bash
python scripts/generate_synthetic_data.py
python scripts/generate_synthetic_data.py --seed 42 --cycles 2 1 1 --qa --output output/demo-v1
python scripts/generate_synthetic_data.py --seed 43 --cycles 1 1 1 --event spike:3:40:10:1.5 --event overload:1:20:60:0.8 --output output/tuned-v1
~~~

기본 생성 위치는 output/synthetic 이다. 기존 디렉터리는 덮어쓰지 않는다. 재실행 시 새 경로를 지정한다. output/은 기존 Git 제외 규칙을 사용한다. 실패로 일부 파일만 남았을 때는 manifest.json의 생성 여부를 확인하고 새 경로에서 다시 실행한다.

~~~text
output/demo-v1/
├── manifest.json
├── labels.csv
├── train/
│   ├── normal/       # 세션별 LOG
│   ├── normal.zip
│   ├── anomaly/
│   └── anomaly.zip
├── validation/       # train과 동일한 구조
├── test/
├── qa/               # --qa 사용 시에만 생성
└── qa.zip
~~~

--cycles는 Train, Validation, Test 순서로 각 1~16회다. 한 회는 정상 전용 1세션과 이상 유형별 1세션씩 총 7세션이다. 기본은 2/1/1이며 합성 시연용으로 작게 구성했다. 분할별 이상 ZIP이 최대 96개 LOG로 기존 100개 제한을 지킨다. 예시 규모는 실제 이상 발생률이나 권장 학습 비율을 의미하지 않는다.

## 정상 주기

가상 조건 세 개를 각 세션에서 섞어 한 번씩 사용한다.

|공구|지령 RPM|기준 이송량|부하 가산값|
|---|---:|---:|---:|
|1|3200|180|4|
|1|5200|280|4|
|2|4200|250|13|

각 블록은 대기 또는 공구 교체 15초, 가속 20초, 절삭 180초, 감속 20초, 정지 10초다. 다음 블록에서 재시작한다. 절삭 RPM은 지령 ±12, 이송은 기준 ±8의 정수 잡음이다. 기본 부하는 6 + 공구 가산값 + 이송량 × 0.08 + RPM / 950에 ±1.2의 균등 잡음을 더한다. X축은 이송에 비례해 누적하고 Y와 Z는 블록과 절삭 상태를 표현한다. 실제 기계의 동역학·공구 수명·안전 한계를 추정하는 식은 아니다.

## 주입 이벤트

--event TYPE:BLOCK:START:DURATION:STRENGTH를 유형별로 반복한다. 기본 블록은 무작위이며 지정 시 1~3이다. 시작은 해당 블록의 **절삭 시작** 기준 초다. 5초 단위로 시작과 길이를 지정하며 180초 안에 끝나야 한다. 강도 s는 0.1~2다. 한 유형을 여러 번 지정하면 마지막 설정이 적용된다. 매 이상 세션에는 한 가지 이벤트만 주입한다.

|유형|기본 시작/길이(초)|강도 1 기준 변화|
|---|---|---|
|overload|30 / 90|스핀들 부하 +82%p|
|rpm_instability|45 / 60|측정 RPM에 −240과 +240 교대|
|rpm_error|60 / 90|측정 RPM −320|
|degradation|15 / 150|진행률에 따라 부하 최대 +30%p, RPM 최대 −100|
|breakage|90 / 45|부하 80% 감소. 파손형 부하 소실 모사|
|spike|75 / 5|한 표본 부하 +90%p|

변화량에 s를 곱한다. 파손형 감소율은 98%로 제한한다. 점진 저하와 RPM 불안정에는 10초 이상이 필요하다. 강도를 낮추면 실제 과부하 플래그가 켜지지 않을 수 있다. 정답은 주입 여부이며 기존 모델의 판단과 독립적이다.

## 실행 검증 기록

Windows Python 3.12.10에서 일회성 명령으로 확인했다. pytest 코드는 작성하지 않았다.

~~~bash
python scripts/generate_synthetic_data.py --qa --output output/phase2
python -S scripts/generate_synthetic_data.py --qa --output output/phase2-copy
python scripts/generate_synthetic_data.py --seed 43 --qa --output output/phase2-other
python scripts/generate_synthetic_data.py --cycles 1 1 1 --event spike:3:40:10:1.5 --output output/phase2-custom
python -m compileall -q backend/simulation scripts/generate_synthetic_data.py
ruff check backend/simulation scripts/generate_synthetic_data.py
~~~

|Seed 42 기본 분할|세션|측정|정상 행|이상 행|
|---|---:|---:|---:|---:|
|Train|14|2058|1882|176|
|Validation|7|1029|941|88|
|Test|7|1029|941|88|
|합계|28|4116|3764|352|

- 데이터셋 sim-d7b8a40f691be3fe. 정상 전용 4세션 중 정상 기준용 Train 2세션 294행은 모두 정상이다. 전체에 서로 다른 세션 ID 28개, 파생 Seed 28개, 시각 4116개를 확인했다. 분할 시간 범위와 Window가 겹치지 않았다.
- labels.csv SHA-256은 7c4e0d14841ef2da103ac1b79f870552bb013cb9903b20000ca497af4583a8cf 이다. 같은 설정의 47파일이 경로별 SHA-256까지 일치했다. Seed 43에서는 세션 ID로 대응한 28개 모델용 LOG가 모두 달라졌다. ZIP 7개의 모든 항목은 대응하는 개별 LOG와 동일했다. ZIP 압축 결과의 다른 Python·zlib 버전 간 일치는 미검증이다.
- 임시 폴더에 생성기 3개 모듈과 CLI만 복사하고 python -I -S scripts/generate_synthetic_data.py --qa 로 실행했다. 기존 모델·데이터·패키지 없이 같은 47파일이 생성됐다. QA 없는 사용자 설정에서는 21세션, 3087행이며 3번 블록의 강도 1.5 스파이크는 총 6행이었다.
- parse_raw_log와 prepare_clean_data로 28개 LOG를 처리했다. 제외 줄 0, 정답과 설비·시각·공구·지령 불일치 0세션, 라벨 구간 불일치 0행이었다. extract_cutting_segments → build_one_minute_windows → filter_valid_windows → calculate_base_features에서 252개 유효 Window와 제외 0개를 확인했다. M2 parse_uploaded_zip으로 분할별 6개 ZIP도 4116행을 복원했다.
- 기존 경로 재사용 및 절삭 범위를 넘는 주입은 각각 종료 코드 2로 거부됐다. 생성기 컴파일과 Ruff 검사를 통과했다.

## QA 입력 관찰 결과

--qa 전용 2041년 가상 세션이다. 각 항목은 별도 LOG로 확인했다. 일반 생성 데이터 및 labels.csv에는 포함되지 않는다.

|파일명(.log 제외)|관찰 결과|
|---|---|
|missing_sensor|스핀들 부하 결측 1행이 남고 Window는 제외되지 않음|
|duplicate|25행 중 중복 1건 유지|
|reversed_time|원시 시각 비단조, 정제에서 정렬|
|gap|65초 간격 1건이 비정상 간격으로 표시됨|
|multiple_machines|한 절삭 구간에 설비 2개가 섞임|
|invalid_sensor|문자 RPM이 정제를 통과한 뒤 절삭 구간의 양수 비교에서 TypeError 발생|
|unknown_tool|학습용 조건에 없는 공구 9999가 절삭 처리까지 유지됨|
|short_window|8표본 Window 1개 제외|
|empty|0바이트, 파싱 0행 및 절삭 없음|
|missing_alarm|비어 있는 알람이 실제 알람 1건으로 표시됨|

## 다음 학습·QA 단계

M2의 clean_to_m2_schema와 classify를 호출한 결과 기본 RPM 오차 72행과 불안정 48행 전부가 transient였다. 현행 steady 전용 분석에서 이 행들이 제외된다. 해당 행의 모델 점수나 최종 탐지율을 측정한 것은 아니다. 분류 경계 양쪽의 주입 강도를 추가하고 전체 이상 중 채점 가능 비율도 별도로 보고한다.

운전조건·시작 위치·길이·강도·장비별 분포를 다양화하고 미등록 조건 평가군을 별도로 둔다. 생성 날짜가 2040년이므로 과거 실험의 고정 날짜 필터를 재사용하면 정상 학습군이 비게 될 수 있다. manifest 기반 분할, 정상 기준용 필터와 부분 이상 Window 라벨 정책을 먼저 확정한다. 이번 단계에서 기존 모델 로드·재학습, API 응답·UI 시연, Linux 실행, 대규모 학습 성능 검증은 수행하지 않았다.
