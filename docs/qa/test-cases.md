# pytest 실행 원장

수집 순서로 부여한 이번 버전의 ID다. 각 절의 파일 경로와 함수·매개변수를 :: 로 연결하면 pytest node ID가 된다. 입력과 기대값은 기존 테스트의 fixture와 단언을 요약했다. 결과는 같은 작업 사본의 verbose 실행 로그와 대조했다. [추적표](rtm.md) · [실행 조건](test-plan.md)

- TC-015의 ZIP은 df·alarms·novel·events·daily CSV 및 meta·summary·file_infos JSON으로 구성된다.
- TC-036–042의 지령은 1000이다. TC-054–064는 기본 5초 간격 6행에서 마지막 행의 설비, 공구, Band 또는 시각(+60초)을 바꾼다. 조건 복귀는 5번째 공구만 변경한다. 지속성은 zload 10을 6회 주며 통계의 부하는 100 다섯 번 뒤 10이다.
- TC-024–025는 최고 점수와 저장 임계값이 각각 0 이상 1 이하인지도 확인한다.

## [tests/test_api.py](../../tests/test_api.py)

|ID|요구|pytest 함수·ID|입력 조건|기대 결과|목적|실행|
|---|---|---|---|---|---|---|
|TC-001|RQ-01|`test_health_status[True-True-200]`|/health M2·XGB True, True|HTTP 200, 모델별 상태와 ok|모델 준비 조합|PASS|
|TC-002|RQ-01|`test_health_status[True-False-503]`|/health M2·XGB True, False|HTTP 503, 모델별 상태와 not_ready|모델 준비 조합|PASS|
|TC-003|RQ-01|`test_health_status[False-True-503]`|/health M2·XGB False, True|HTTP 503, 모델별 상태와 not_ready|모델 준비 조합|PASS|
|TC-004|RQ-01|`test_health_status[False-False-503]`|/health M2·XGB False, False|HTTP 503, 모델별 상태와 not_ready|모델 준비 조합|PASS|
|TC-005|RQ-02|`test_missing_upload[/predict]`|파일 필드 없음 /predict|422|파일 필수|PASS|
|TC-006|RQ-02|`test_missing_upload[/predict/m2]`|파일 필드 없음 /predict/m2|422|파일 필수|PASS|
|TC-007|RQ-02|`test_unsupported_extension[/predict-test.txt]`|경로 및 파일명 /predict-test.txt|400|확장자 제한|PASS|
|TC-008|RQ-02|`test_unsupported_extension[/predict-test.zip]`|경로 및 파일명 /predict-test.zip|400|확장자 제한|PASS|
|TC-009|RQ-02|`test_unsupported_extension[/predict/m2-test.txt]`|경로 및 파일명 /predict/m2-test.txt|400|확장자 제한|PASS|
|TC-010|RQ-02|`test_empty_upload[/predict]`|0바이트 /predict|400, 분석 미호출|빈 입력 차단|PASS|
|TC-011|RQ-02|`test_empty_upload[/predict/m2]`|0바이트 /predict/m2|400, 분석 미호출|빈 입력 차단|PASS|
|TC-012|RQ-02|`test_model_unavailable[/predict]`|모델 로드 불가 /predict|503|미준비 전파|PASS|
|TC-013|RQ-02|`test_model_unavailable[/predict/m2]`|모델 로드 불가 /predict/m2|503|미준비 전파|PASS|
|TC-014|RQ-03|`test_xgboost_success_and_cleanup`|모의 XGB LOG|200, 점수 0.8 및 정책 일치, 임시 파일 삭제|JSON 계약·정리|PASS|
|TC-015|RQ-03|`test_m2_zip_response_and_cleanup`|모의 M2 LOG|200, ZIP 8개 항목, 총 1행, 임시 응답 삭제|압축 계약·정리|PASS|
|TC-016|RQ-04|`test_invalid_m2_zip[corrupted_zip]`|M2 손상 또는 LOG 부재 corrupted_zip|400|ZIP 입력 오류 구분|PASS|
|TC-017|RQ-04|`test_invalid_m2_zip[zip_without_logs]`|M2 손상 또는 LOG 부재 zip_without_logs|400|ZIP 입력 오류 구분|PASS|
|TC-018|RQ-04|`test_invalid_log_encoding`|CP949 불완전 바이트|400|디코딩 오류 구분|PASS|
|TC-019|RQ-04|`test_internal_error_sanitization[/predict]`|분석 함수 내부 예외 /predict|500, 내부 오류 문구 숨김|내부 정보 보호|PASS|
|TC-020|RQ-04|`test_internal_error_sanitization[/predict/m2]`|분석 함수 내부 예외 /predict/m2|500, 내부 오류 문구 숨김|내부 정보 보호|PASS|

## [tests/test_integration.py](../../tests/test_integration.py)

|ID|요구|pytest 함수·ID|입력 조건|기대 결과|목적|실행|
|---|---|---|---|---|---|---|
|TC-021|RQ-05|`test_real_model_readiness`|두 합성 모델 /health|200, ok, 두 모델 준비|실제 로딩|PASS|
|TC-022|RQ-05|`test_real_m2_inference[normal]`|합성 LOG normal|200, 147행·상태 결측 없음, 알람 0|실제 M2 판정|PASS|
|TC-023|RQ-05|`test_real_m2_inference[overload]`|합성 LOG overload|200, 147행·상태 결측 없음, 알람 양수|실제 M2 판정|PASS|
|TC-024|RQ-05|`test_real_xgboost_inference[normal]`|합성 LOG normal|200, 파싱·정제 147행, 지원 9·제외 0, 저장 기준 일치, 최고 점수 기준 미만|실제 XGB 판정|PASS|
|TC-025|RQ-05|`test_real_xgboost_inference[overload]`|합성 LOG overload|200, 파싱·정제 147행, 지원 9·제외 0, 저장 기준 일치, 최고 점수 기준 이상|실제 XGB 판정|PASS|
|TC-026|RQ-05|`test_real_m2_zip_inference`|정상+과부하 ZIP|200, 2파일 294행, 알람 양수|다중 파일 통합|PASS|

## [tests/test_log_parser.py](../../tests/test_log_parser.py)

|ID|요구|pytest 함수·ID|입력 조건|기대 결과|목적|실행|
|---|---|---|---|---|---|---|
|TC-027|RQ-06|`test_valid_log`|완전한 측정 묶음|1행, 이송 200·RPM 1000·부하 50·알람 0|필드 매핑|PASS|
|TC-028|RQ-06|`test_multiple_records`|5초 간격 두 묶음|2행|연속 묶음 파싱|PASS|
|TC-029|RQ-06|`test_incomplete_record`|STATUS 없음|0행|미완료 묶음 차단|PASS|
|TC-030|RQ-06|`test_invalid_line`|문법 불일치 행 뒤 정상 묶음|건너뜀 1, 유효 1행|오류 집계|PASS|
|TC-031|RQ-06|`test_empty_log`|빈 LOG|0행|빈 입력 처리|PASS|
|TC-032|RQ-06|`test_missing_sensor`|센서 누락|1행, spindle_load NaN|센서 결측 보존|PASS|
|TC-033|RQ-06|`test_missing_alarm`|알람 누락|1행, alarm NaN|알람 결측 보존|PASS|
|TC-034|RQ-07|`test_mixed_machine_record`|묶음 내부 설비 변경|0행|설비 혼합 차단|PASS|
|TC-035|RQ-07|`test_mixed_timestamp_record`|묶음 내부 시각 변경|0행|시각 혼합 차단|PASS|

## [tests/test_m2_core.py](../../tests/test_m2_core.py)

|ID|요구|pytest 함수·ID|입력 조건|기대 결과|목적|실행|
|---|---|---|---|---|---|---|
|TC-036|RQ-08|`test_classify_state[STATUS_READY-1000-0-ready]`|상태·RPM·변화량 'STATUS_READY', 1000, 0|state = 'ready'|상태 전이 경계|PASS|
|TC-037|RQ-08|`test_classify_state[STATUS_ERROR-1000-0-error]`|상태·RPM·변화량 'STATUS_ERROR', 1000, 0|state = 'error'|상태 전이 경계|PASS|
|TC-038|RQ-08|`test_classify_state[STATUS_RUN-1000-0-steady]`|상태·RPM·변화량 'STATUS_RUN', 1000, 0|state = 'steady'|상태 전이 경계|PASS|
|TC-039|RQ-08|`test_classify_state[STATUS_RUN-1200-0-steady]`|상태·RPM·변화량 'STATUS_RUN', 1200, 0|state = 'steady'|상태 전이 경계|PASS|
|TC-040|RQ-08|`test_classify_state[STATUS_RUN-1201-0-transient]`|상태·RPM·변화량 'STATUS_RUN', 1201, 0|state = 'transient'|상태 전이 경계|PASS|
|TC-041|RQ-08|`test_classify_state[STATUS_RUN-1000-200-steady]`|상태·RPM·변화량 'STATUS_RUN', 1000, 200|state = 'steady'|상태 전이 경계|PASS|
|TC-042|RQ-08|`test_classify_state[STATUS_RUN-1000-201-transient]`|상태·RPM·변화량 'STATUS_RUN', 1000, 201|state = 'transient'|상태 전이 경계|PASS|
|TC-043|RQ-08|`test_robust_statistics[values0-10-0.5]`|관측 배열 [10, 10, 10]|중앙값·척도 10, 0.5|MAD 하한·특이값|PASS|
|TC-044|RQ-08|`test_robust_statistics[values1-2-1.4826]`|관측 배열 [1, 2, 3]|중앙값·척도 2, 1.4826|MAD 하한·특이값|PASS|
|TC-045|RQ-08|`test_robust_statistics[values2-10-0.5]`|관측 배열 [10, 10, 10, 1000]|중앙값·척도 10, 0.5|MAD 하한·특이값|PASS|
|TC-046|RQ-09|`test_persistence[flags0-expected0]`|초과 배열 [True] * 5|판정 [False] * 5|6회 지속·초기화|PASS|
|TC-047|RQ-09|`test_persistence[flags1-expected1]`|초과 배열 [True] * 6|판정 [False] * 5 + [True]|6회 지속·초기화|PASS|
|TC-048|RQ-09|`test_persistence[flags2-expected2]`|초과 배열 [True] * 7|판정 [False] * 5 + [True, True]|6회 지속·초기화|PASS|
|TC-049|RQ-09|`test_persistence[flags3-expected3]`|초과 배열 [True] * 5 + [False] + [True] * 6|판정 [False] * 11 + [True]|6회 지속·초기화|PASS|
|TC-050|RQ-09|`test_statistics_lookup[1-2-10]`|공구·Band 1, 2|부하 기준 10|통계 조회 우선순위|PASS|
|TC-051|RQ-09|`test_statistics_lookup[1-9-20]`|공구·Band 1, 9|부하 기준 20|통계 조회 우선순위|PASS|
|TC-052|RQ-09|`test_statistics_lookup[99-9-30]`|공구·Band 99, 9|부하 기준 30|통계 조회 우선순위|PASS|
|TC-053|RQ-10|`test_novel_context_persistence_isolation`|초과 6회 중 앞 5개 novel|순간 채널 모두 꺼짐|미등록 영향 차단|PASS|
|TC-054|RQ-10|`test_persistence_boundary[machine]`|초과 도중 경계 machine|순간 채널 모두 꺼짐|경계별 지속 초기화|PASS|
|TC-055|RQ-10|`test_persistence_boundary[gap]`|초과 도중 경계 gap|순간 채널 모두 꺼짐|경계별 지속 초기화|PASS|
|TC-056|RQ-10|`test_persistence_boundary[tool]`|초과 도중 경계 tool|순간 채널 모두 꺼짐|경계별 지속 초기화|PASS|
|TC-057|RQ-10|`test_persistence_boundary[band]`|초과 도중 경계 band|순간 채널 모두 꺼짐|경계별 지속 초기화|PASS|
|TC-058|RQ-11|`test_rolling_boundary[machine]`|부하 변화와 경계 machine|6번째 rstd·rmax_z 모두 0|이동 통계 분리|PASS|
|TC-059|RQ-11|`test_rolling_boundary[gap]`|부하 변화와 경계 gap|6번째 rstd·rmax_z 모두 0|이동 통계 분리|PASS|
|TC-060|RQ-11|`test_rolling_boundary[tool]`|부하 변화와 경계 tool|6번째 rstd·rmax_z 모두 0|이동 통계 분리|PASS|
|TC-061|RQ-11|`test_rolling_boundary[band]`|부하 변화와 경계 band|6번째 rstd·rmax_z 모두 0|이동 통계 분리|PASS|
|TC-062|RQ-11|`test_ewma_boundary[machine]`|점수 변화와 경계 machine|6번째 EWMA 0|지수평활 분리|PASS|
|TC-063|RQ-11|`test_ewma_boundary[gap]`|점수 변화와 경계 gap|6번째 EWMA 0|지수평활 분리|PASS|
|TC-064|RQ-11|`test_ewma_boundary[context_return]`|점수 변화와 경계 context_return|6번째 EWMA 0|지수평활 분리|PASS|
|TC-065|RQ-12|`test_channel_thresholds[3.0-3.0-1.0-expected0]`|z·EWMA·m3 6회, 기준 3·3·1, 입력 3.0, 3.0, 1.0|순간·평활·보조 (False, False, False)|엄격한 초과 연산|PASS|
|TC-066|RQ-12|`test_channel_thresholds[3.01-3.01-0.0-expected1]`|z·EWMA·m3 6회, 기준 3·3·1, 입력 3.01, 3.01, 0.0|순간·평활·보조 (True, True, False)|엄격한 초과 연산|PASS|
|TC-067|RQ-12|`test_channel_thresholds[-3.01--3.01-0.0-expected2]`|z·EWMA·m3 6회, 기준 3·3·1, 입력 -3.01, -3.01, 0.0|순간·평활·보조 (True, True, False)|엄격한 초과 연산|PASS|
|TC-068|RQ-12|`test_channel_thresholds[0.0-0.0-1.01-expected3]`|z·EWMA·m3 6회, 기준 3·3·1, 입력 0.0, 0.0, 1.01|순간·평활·보조 (False, False, True)|엄격한 초과 연산|PASS|

## [tests/test_m2_tables.py](../../tests/test_m2_tables.py)

|ID|요구|pytest 함수·ID|입력 조건|기대 결과|목적|실행|
|---|---|---|---|---|---|---|
|TC-069|RQ-13|`test_alarm_episode_boundary[same_context-1]`|연속 감지 조건 'same_context'|사건 수 1|알람 분리|PASS|
|TC-070|RQ-13|`test_alarm_episode_boundary[machine-2]`|연속 감지 조건 'machine'|사건 수 2|알람 분리|PASS|
|TC-071|RQ-13|`test_alarm_episode_boundary[tool-2]`|연속 감지 조건 'tool'|사건 수 2|알람 분리|PASS|
|TC-072|RQ-13|`test_alarm_episode_boundary[band-2]`|연속 감지 조건 'band'|사건 수 2|알람 분리|PASS|
|TC-073|RQ-13|`test_interleaved_machine_alarms`|설비 A·B·A|알람 2건|교차 시 연속성|PASS|
|TC-074|RQ-13|`test_machine_specific_alarm_duration`|5초·10초 간격 각 3개|15초·30초|설비별 마지막 표본 보정|PASS|
|TC-075|RQ-14|`test_novel_machine_isolation`|두 설비 novel|2건|신규 조건 분리|PASS|
|TC-076|RQ-14|`test_event_isolation[machine]`|설비 또는 유형 변경 machine|2건|오류·비상 사건 분리|PASS|
|TC-077|RQ-14|`test_event_isolation[event_type]`|설비 또는 유형 변경 event_type|2건|오류·비상 사건 분리|PASS|
|TC-078|RQ-14|`test_episode_gap_boundary[60-1]`|간격 초 60|사건 수 1|병합 상한|PASS|
|TC-079|RQ-14|`test_episode_gap_boundary[61-2]`|간격 초 61|사건 수 2|병합 상한|PASS|

## [tests/test_preprocessing.py](../../tests/test_preprocessing.py)

|ID|요구|pytest 함수·ID|입력 조건|기대 결과|목적|실행|
|---|---|---|---|---|---|---|
|TC-080|RQ-15|`test_alarm_detection[0-False]`|알람 0|is_alarm False|결측 오탐 방지·코드 판정|PASS|
|TC-081|RQ-15|`test_alarm_detection[1-True]`|알람 1|is_alarm True|결측 오탐 방지·코드 판정|PASS|
|TC-082|RQ-15|`test_alarm_detection[100-True]`|알람 100|is_alarm True|결측 오탐 방지·코드 판정|PASS|
|TC-083|RQ-15|`test_alarm_detection[nan-False]`|알람 float('nan')|is_alarm False|결측 오탐 방지·코드 판정|PASS|
|TC-084|RQ-15|`test_spindle_overload[50-False]`|부하 50|과부하 False|100 초과만 과부하|PASS|
|TC-085|RQ-15|`test_spindle_overload[99.99-False]`|부하 99.99|과부하 False|100 초과만 과부하|PASS|
|TC-086|RQ-15|`test_spindle_overload[100-False]`|부하 100|과부하 False|100 초과만 과부하|PASS|
|TC-087|RQ-15|`test_spindle_overload[100.01-True]`|부하 100.01|과부하 True|100 초과만 과부하|PASS|
|TC-088|RQ-15|`test_spindle_overload[150-True]`|부하 150|과부하 True|100 초과만 과부하|PASS|
|TC-089|RQ-15|`test_abnormal_interval[5-False]`|간격 초 5|간격 보존, 단절 False|15초 초과만 단절|PASS|
|TC-090|RQ-15|`test_abnormal_interval[14-False]`|간격 초 14|간격 보존, 단절 False|15초 초과만 단절|PASS|
|TC-091|RQ-15|`test_abnormal_interval[15-False]`|간격 초 15|간격 보존, 단절 False|15초 초과만 단절|PASS|
|TC-092|RQ-15|`test_abnormal_interval[16-True]`|간격 초 16|간격 보존, 단절 True|15초 초과만 단절|PASS|
|TC-093|RQ-15|`test_abnormal_interval[60-True]`|간격 초 60|간격 보존, 단절 True|15초 초과만 단절|PASS|
|TC-094|RQ-15|`test_emergency_and_reset[0-False-False]`|비상 코드 0|비상·리셋 False, False|비상·리셋 구분|PASS|
|TC-095|RQ-15|`test_emergency_and_reset[1-True-False]`|비상 코드 1|비상·리셋 True, False|비상·리셋 구분|PASS|
|TC-096|RQ-15|`test_emergency_and_reset[2-False-True]`|비상 코드 2|비상·리셋 False, True|비상·리셋 구분|PASS|
|TC-097|RQ-16|`test_timestamp_sorting`|순서 뒤섞인 두 설비|A,A,B,B 및 설비별 오름차순|시간 정렬|PASS|
|TC-098|RQ-16|`test_machine_interval_isolation`|두 설비 5초·10초|NaN, 5, NaN, 10|간격 독립성|PASS|
|TC-099|RQ-16|`test_axis_unit_conversion`|양·음·영 축 원시값|mm 단위 1, −2, 0|좌표 환산|PASS|
|TC-100|RQ-16|`test_invalid_timestamp`|잘못된 시각|ValueError|시각 검증|PASS|
|TC-101|RQ-16|`test_row_count_preserved`|정제용 표본|입출력 행 수 동일|행 보존|PASS|
|TC-102|RQ-17|`test_segment_machine_isolation`|복수 설비 절삭|행 수 보존, 구간당 설비 1개|구간 독립성|PASS|
|TC-103|RQ-17|`test_segment_boundary[seconds0-tools0-statuses0-2041-01-01 09:00:00-1]`|초·공구·상태·시작 [0, 5], [1, 1], ['STATUS_RUN'] * 2, '2041-01-01 09:00:00'|구간 수 1|절삭 분할 경계|PASS|
|TC-104|RQ-17|`test_segment_boundary[seconds1-tools1-statuses1-2041-01-01 09:00:00-1]`|초·공구·상태·시작 [0, 15], [1, 1], ['STATUS_RUN'] * 2, '2041-01-01 09:00:00'|구간 수 1|절삭 분할 경계|PASS|
|TC-105|RQ-17|`test_segment_boundary[seconds2-tools2-statuses2-2041-01-01 09:00:00-2]`|초·공구·상태·시작 [0, 16], [1, 1], ['STATUS_RUN'] * 2, '2041-01-01 09:00:00'|구간 수 2|절삭 분할 경계|PASS|
|TC-106|RQ-17|`test_segment_boundary[seconds3-tools3-statuses3-2041-01-01 09:00:00-2]`|초·공구·상태·시작 [0, 5], [1, 2], ['STATUS_RUN'] * 2, '2041-01-01 09:00:00'|구간 수 2|절삭 분할 경계|PASS|
|TC-107|RQ-17|`test_segment_boundary[seconds4-tools4-statuses4-2041-01-01 09:00:00-2]`|초·공구·상태·시작 [0, 5, 10], [1, 1, 1], ['STATUS_RUN', 'STATUS_READY', 'STATUS_RUN'], '2041-01-01 09:00:00'|구간 수 2|절삭 분할 경계|PASS|
|TC-108|RQ-17|`test_segment_boundary[seconds5-tools5-statuses5-2041-01-01 23:59:58-2]`|초·공구·상태·시작 [0, 5], [1, 1], ['STATUS_RUN'] * 2, '2041-01-01 23:59:58'|구간 수 2|절삭 분할 경계|PASS|
|TC-109|RQ-18|`test_window_time_boundary`|0,15,30,45,59,60초|처음 5개 ID 0, 마지막 ID 1|분 경계 귀속|PASS|
|TC-110|RQ-18|`test_minimum_window_samples[8-False]`|표본 수 8|유효 False (거짓이면 insufficient_samples)|최소 표본 수|PASS|
|TC-111|RQ-18|`test_minimum_window_samples[9-True]`|표본 수 9|유효 True (거짓이면 insufficient_samples)|최소 표본 수|PASS|
|TC-112|RQ-18|`test_minimum_window_samples[10-True]`|표본 수 10|유효 True (거짓이면 insufficient_samples)|최소 표본 수|PASS|

## [tests/test_synthetic_data.py](../../tests/test_synthetic_data.py)

|ID|요구|pytest 함수·ID|입력 조건|기대 결과|목적|실행|
|---|---|---|---|---|---|---|
|TC-113|RQ-19|`test_same_seed_reproducibility`|동일 Seed 두 번|목록과 파일 바이트 동일|재현성|PASS|
|TC-114|RQ-19|`test_different_seed`|다른 Seed|데이터셋 ID와 비교 LOG 바이트 다름|시드 효과|PASS|
|TC-115|RQ-19|`test_log_label_alignment`|세션별 LOG·라벨|건너뜀 0, 행 수·시각·설비·주입 합계 일치|정답 정합성|PASS|
|TC-116|RQ-19|`test_split_isolation`|학습·검증·시험 그룹|교집합 없음, 시간 순서 엄격 분리|분할 누수 예방|PASS|
|TC-117|RQ-19|`test_qa_data_isolation`|QA 생성 포함|QA 파일 10개, 학습 분할과 세션 분리|손상 데이터 격리|PASS|
|TC-118|RQ-20|`test_existing_directory_protection`|기존 출력 경로|FileExistsError, 라벨 불변|덮어쓰기 금지|PASS|
|TC-119|RQ-20|`test_invalid_generation_counts[counts0]`|분할 반복 수 (0, 1, 1)|ValueError|반복 수 검증|PASS|
|TC-120|RQ-20|`test_invalid_generation_counts[counts1]`|분할 반복 수 (17, 1, 1)|ValueError|반복 수 검증|PASS|
|TC-121|RQ-20|`test_invalid_generation_counts[counts2]`|분할 반복 수 (1, 1)|ValueError|반복 수 검증|PASS|
|TC-122|RQ-20|`test_duplicate_qa_fixture`|중복 QA 표본|중복 1건|중복 시나리오 검증|PASS|

## [tests/test_xgboost.py](../../tests/test_xgboost.py)

|ID|요구|pytest 함수·ID|입력 조건|기대 결과|목적|실행|
|---|---|---|---|---|---|---|
|TC-123|RQ-21|`test_base_feature_calculation`|RPM 1000·1100·900, 지령 1000, 부하 10·20·30|RPM 평균·표준편차·최소·최대·범위 1000·100·900·1100·200, 부하 평균·표준편차·최대 20·10·30, 오차 평균·표준편차·절대최대 0·100·100|기본 11개 통계|PASS|
|TC-124|RQ-21|`test_baseline_calculation`|등록 공구와 정상 기준|지원, 부하·RPM 편차·오차 비 2·2·3|상대값 계산|PASS|
|TC-125|RQ-21|`test_unknown_tool`|기준에 없는 공구|미지원, 상대 부하 NaN|미등록 처리|PASS|
|TC-126|RQ-21|`test_zero_baseline_denominator`|세 기준 분모 0|상대값 20·10·6|0 분모 보호|PASS|
|TC-127|RQ-21|`test_missing_baseline_value`|load_center 결측|미지원|기준 결측 처리|PASS|
|TC-128|RQ-22|`test_duplicate_baseline`|중복 공구 기준|ValueError|병합 증식 방지|PASS|
|TC-129|RQ-22|`test_infinite_baseline`|load_center 무한대|ValueError|기준 유한성|PASS|
|TC-130|RQ-22|`test_fractional_tool`|Feature 공구 1.5|ValueError|식별자 절삭 방지|PASS|
|TC-131|RQ-22|`test_negative_tolerance`|rpmerr_tol −1|ValueError|음수 거부|PASS|
|TC-132|RQ-23|`test_prediction_feature_order`|지원·미지원 혼합|부하 평균→RPM 평균 순 1행 1회 호출, 점수 0.8·NaN|순서 및 지원 필터|PASS|
|TC-133|RQ-23|`test_all_unsupported_windows`|모두 미지원|호출 0, 전부 NaN|추론 생략|PASS|
|TC-134|RQ-23|`test_invalid_prediction_score[-0.1]`|모의 양성 점수 -0.1|ValueError|점수 범위 보호|PASS|
|TC-135|RQ-23|`test_invalid_prediction_score[1.1]`|모의 양성 점수 1.1|ValueError|점수 범위 보호|PASS|
|TC-136|RQ-23|`test_invalid_prediction_score[nan]`|모의 양성 점수 nan|ValueError|점수 범위 보호|PASS|
|TC-137|RQ-23|`test_invalid_prediction_score[inf]`|모의 양성 점수 inf|ValueError|점수 범위 보호|PASS|
|TC-138|RQ-23|`test_invalid_feature_value[nan]`|지원 구간 load_mean nan|ValueError|입력 유한성|PASS|
|TC-139|RQ-23|`test_invalid_feature_value[inf]`|지원 구간 load_mean inf|ValueError|입력 유한성|PASS|
