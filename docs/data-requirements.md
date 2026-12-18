# 합성 MCT 데이터 계약 v1

## 경계와 출처

생성기에 필요한 입력은 정수 Seed, 세 분할별 반복 수, 선택적인 이벤트 설정뿐이다. Python 3.12 표준 라이브러리로 생성한다. 기업 LOG, 기존 정상 통계, 모델, 노트북 출력, 실제 날짜와 설비별 패턴을 읽지 않는다. 기존 파서와의 호환성을 위해 필드 문법과 좌표 단위를 따른다. 운전 수치는 시뮬레이션 가정이다. 생성물과 기존 프로젝트 자료의 공개 범위는 구분한다. 기존 자료는 [공개 검토 대장](disclosure.md)을 따른다.

## LOG v1

CP949, CRLF, 밀리초 3자리, 가상 로컬 시각, 5초 간격이다. 측정 한 묶음의 13줄은 같은 시각과 설비명을 쓴다.

~~~text
2040-01-01 08:00:00,000 [가상MCT01] FEED_RATE: 0
~~~

|순서|키|값의 의미|
|---|---|---|
|1|FEED_RATE|측정 시작, 이송량 mm/min 가정|
|2|SPINDLE_RATE|지령 RPM|
|3~5|X_AXIS, Y_AXIS, Z_AXIS|정수, 정제 시 10,000으로 나누어 mm로 환산|
|6|CURRENT_TOOL|공구 1 또는 2|
|7~9|X LOAD, Y LOAD, Z LOAD|% 표기, 축별 간이 부하|
|10|SPINDLE_LOAD|부하 %, 과부하에서 100 초과 가능|
|11~12|SPINDLE_RPM, DELTA_SPINDLE_RPM|측정 RPM과 직전 측정 대비 절대 차이|
|13|STATUS|측정 종료, 아래 문법 사용|

~~~text
STATUS: STATUS_RUN, AUT_MODE: 1, RUN_MODE: 1, EMERGENCY: 0, ALARM: 0, ERROR_MESSAGE: -
~~~

정지·대기·공구 교체는 STATUS_READY, 가감속·절삭은 STATUS_RUN이다. 가감속에서는 이송량을 0으로 두어 기존 절삭 마스크에서 빠진다. 일반 세션의 ALARM과 EMERGENCY는 0으로 고정한다. 이상 주입 사실을 상태 필드로 알려주지 않는다. QA 입력에만 의도적인 계약 위반이 있다.

## 세션·라벨 계약

각 LOG에 하나의 독립 운전 세션을 쓴다. ZIP에는 해당 그룹의 LOG만 넣는다. **같은 세션의 LOG와 ZIP은 중복 표현이므로 한쪽만 학습에 사용한다.** QA ZIP은 여러 오류의 묶음이다. 개별 오류 진단에는 해당 LOG를 사용한다.

루트의 labels.csv는 UTF-8, 헤더 포함, QA 제외 측정당 한 행이다. CSV 파서로 읽어 시각 내부의 쉼표를 보존한다.

|열|정의|
|---|---|
|dataset_id|버전, Seed, 반복 수, 이벤트 설정을 직렬화한 SHA-256 앞 16자리와 sim- 접두사. QA 추가 여부는 모델 데이터 ID에 영향 없음|
|split, session_id|train / validation / test 및 확장자를 제외한 LOG 이름|
|machine, timestamp|설비명 및 원시 LOG와 같은 시각|
|phase, block|idle, tool_change, accel, cut, decel, stop 및 1~3번 가공 순서|
|tool, command_rpm|관측 시점의 공구 번호·지령 RPM|
|scenario, label|직접 주입한 표본은 유형명과 1, 나머지는 normal과 0|
|anomaly_start, anomaly_end|주입 구간의 시작 포함, 종료 제외. 정상 행은 공란|
|strength|무차원 주입 배수, 정상은 0|
|seed, session_seed|원본 Seed와 SHA-256에서 얻은 64비트 세션 Seed. 도구에 따라 문자열로 읽어 정밀도 손실 방지|

manifest.json은 데이터셋 설정, 세션별 경로·분할·Seed·행 수·주입 행 수·baseline 플래그, 별도 QA 항목을 담는다. QA 행에는 학습 라벨을 붙이지 않는다. QA용 시나리오와 행 수는 manifest의 qa 목록에서 확인한다.

## 분할과 누수 방지

- Train은 2040년 1월, Validation은 2월, Test는 3월에 시작한다. 각 월 1일 08시부터 한 시간 간격으로 세션을 배치한다. 가장 큰 설정에서도 한 분할은 112세션 이하다. 한 세션은 147표본, 마지막 측정은 시작 후 730초다.
- SHA-256 입력은 버전, Seed, split, 세션 ID이다. 시나리오 순서를 섞는 난수와 각 세션의 공구 순서·주입 블록·센서 잡음 난수를 분리한다. 분할 간 같은 세션이나 같은 시각을 사용하지 않는다. 공통 생성 규칙에서 나온 자료라 실제 설비의 분포 이동을 검증할 수는 없다.
- 원본 파일 단위로 파싱하고 Window를 먼저 만든다. 세션별로 다시 시작하는 source_segment_id와 window_id는 전체 데이터에서 유일하지 않다. dataset_id, split, session_id와 함께 관리한다. M2 업로드 ZIP은 내부에서 파일명에 접두사를 붙이므로 원본 대응 정보를 유지한다.
- 측정 정답 결합 키는 dataset_id, split, session_id, machine, timestamp이다. 파서 출력에 없는 ID는 manifest에서 얻는다. 모델에는 센서에서 계산한 허용 Feature만 전달한다. 정답 CSV, 경로, 파일명, 절대 시각, ID, Seed, 주입 정보, phase와 block은 Feature에서 제외한다.
- 이상 세션도 비주입 행은 정상이다. RPM 복귀 직후의 delta에는 이전 이상 영향이 남을 수 있다. **정상 기준 학습은 manifest에서 baseline=true인 train/normal 세션만** 선택하고 모델별 정상 운전 필터를 적용한다. 전체 Train에서 label=0만 추리는 방식은 피한다.
- 지도학습은 Train, 임계값 및 모델 선택은 Validation, 최종 평가는 고정 Test만 사용한다. 다른 설정으로 같은 Seed를 재사용하면 같은 세션의 변형이 나올 수 있다. 여러 생성본을 합치기 전 파생 Seed와 구간 중복을 확인한다.
- 현재 라벨은 측정 단위다. 1분 Window의 부분 주입과 순간 이상을 집계할 규칙은 모델 평가 전에 정한다. 운전 세션을 가로지르는 Rolling과 Window는 허용하지 않는다.
