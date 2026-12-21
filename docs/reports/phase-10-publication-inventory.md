# 공개 전 경로별 검토 목록

로컬 참조 전체의 과거 버전과 인덱스, 현재 파일에서 탐지된 위험 유형의 합집합이다. 경로별로 동일 유형이 모든 버전에 존재한다는 뜻은 아니다. 합성 예시와 코드 상수도 후보에 포함한다. 이력 전용은 인덱스 기준이다.

|경로|범위|위험 유형|
|---|---|---|
|`Git 작성자·커미터 및 메시지`|이력|설비·운전 수치 확인, 연락처·개인 경로 후보|
|`PROJECT_STATUS.md`|추적|문서·출력 공개 승인, 설비·운전 수치 확인|
|`README.md`|추적|문서·출력 공개 승인, 설비·운전 수치 확인|
|`api/main.py`|추적|구 연구·코드 승인|
|`archive/benchmark_outputs/bench_A_원본.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/benchmark_outputs/bench_B_persist단독.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/benchmark_outputs/bench_C_둘다.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/benchmark_outputs/bench_D_분리단독.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/benchmark_outputs/bench_K1.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/benchmark_outputs/bench_K2.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/benchmark_outputs/bench_K3.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/benchmark_outputs/bench_K6.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/legacy_app/m2_old_api.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`archive/legacy_app/m2_old_app.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`archive/legacy_app/streamlit_app.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`archive/mct_poc_dashboard_original/dashboard/.streamlit/config.toml`|추적|구 연구·코드 승인|
|`archive/mct_poc_dashboard_original/dashboard/README.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`archive/mct_poc_dashboard_original/dashboard/api.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`archive/mct_poc_dashboard_original/dashboard/app.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`archive/mct_poc_dashboard_original/dashboard/data/alarms.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/bench.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/bench_A_원본.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/bench_B_persist단독.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/bench_C_둘다.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/bench_D_분리단독.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/bench_K1.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/bench_K2.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/bench_K3.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/bench_K6.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/daily.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/events.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/lstm_ae.pt`|추적|구 연구·코드 승인, 모델 바이너리|
|`archive/mct_poc_dashboard_original/dashboard/data/meta.json`|추적|구 연구·코드 승인, 모델·설정 검토, 설비·운전 수치 확인|
|`archive/mct_poc_dashboard_original/dashboard/data/model_artifacts.joblib`|추적|구 연구·코드 승인, 모델·설정 검토|
|`archive/mct_poc_dashboard_original/dashboard/data/novel.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/data/scored.csv.gz`|추적|구 연구·코드 승인, 대용량 또는 압축 해제 후 대용량, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`archive/mct_poc_dashboard_original/dashboard/experiments/benchmark.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`archive/mct_poc_dashboard_original/dashboard/experiments/classifier.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`archive/mct_poc_dashboard_original/dashboard/experiments/fairness_check.py`|추적|구 연구·코드 승인|
|`archive/mct_poc_dashboard_original/dashboard/experiments/lstm_ae.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`archive/mct_poc_dashboard_original/dashboard/pipeline_core.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`archive/mct_poc_dashboard_original/dashboard/regenerate.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`archive/mct_poc_dashboard_original/dashboard/reports/benchmark_conditions.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`archive/mct_poc_dashboard_original/dashboard/reports/benchmark_k_sweep.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`archive/mct_poc_dashboard_original/dashboard/reports/classifier.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`archive/mct_poc_dashboard_original/dashboard/reports/fairness_check.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`archive/mct_poc_dashboard_original/dashboard/reports/lstm_ae.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`archive/streamlit_app_backup.py`|추적|구 연구·코드 승인|
|`backend/inference/m2/pipeline.py`|추적|설비·운전 수치 확인|
|`backend/inference/m2/pipeline_core.py`|추적|설비·운전 수치 확인|
|`backend/inference/m2/tables.py`|추적|설비·운전 수치 확인|
|`backend/inference/xgboost/features.py`|추적|설비·운전 수치 확인|
|`backend/preprocessing/build_clean_dataset.py`|추적|설비·운전 수치 확인|
|`backend/preprocessing/parse_mct_log.py`|추적|설비·운전 수치 확인|
|`backend/services/pdf_report.py`|추적|설비·운전 수치 확인|
|`backend/simulation/generator.py`|추적|설비·운전 수치 확인|
|`backend/simulation/scenarios.py`|추적|설비·운전 수치 확인|
|`backend/training/stress.py`|로컬|설비·운전 수치 확인|
|`docs/STREAMLIT_UI_REDESIGN_GUIDE.md`|이력|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/data-requirements.md`|추적|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/disclosure.md`|추적|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/phase1.md`|추적|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/phase4-runbook.md`|로컬|문서·출력 공개 승인|
|`docs/phase4-stress.md`|로컬|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/phase4.md`|로컬|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/reports/PROJECT_STATUS.md`|로컬|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/reports/phase-01-refactoring.md`|로컬|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/reports/phase-05-service-integration.md`|로컬|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/reports/phase-06-api-qa.md`|로컬|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/reports/phase-08-ci-coverage.md`|로컬|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/reports/phase-09-ui-redesign.md`|로컬|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/reports/screenshots/phase-09/comparison.png`|로컬|문서·출력 공개 승인|
|`docs/reports/screenshots/phase-09/m2.png`|로컬|문서·출력 공개 승인|
|`docs/reports/screenshots/phase-09/mobile.png`|로컬|문서·출력 공개 승인|
|`docs/reports/screenshots/phase-09/overview.png`|로컬|문서·출력 공개 승인|
|`docs/reports/screenshots/phase-09/stress.png`|로컬|문서·출력 공개 승인|
|`docs/reports/screenshots/phase-09/xgboost.png`|로컬|문서·출력 공개 승인|
|`docs/risks.md`|추적|문서·출력 공개 승인, 설비·운전 수치 확인|
|`docs/synthetic-data.md`|추적|문서·출력 공개 승인, 설비·운전 수치 확인|
|`frontend/app.py`|추적|설비·운전 수치 확인|
|`frontend/views/m2_view.py`|추적|설비·운전 수치 확인|
|`frontend/views/xgb_view.py`|추적|설비·운전 수치 확인|
|`mct_poc_dashboard1.zip`|이력|내부 모델·파생 자료·Python 캐시 포함, 대용량 또는 압축 해제 후 대용량, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/.streamlit/config.toml`|추적|구 연구·코드 승인|
|`mct_poc_dashboard_common/dashboard/README.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/api.py`|이력|구 연구·코드 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/app.py`|이력|구 연구·코드 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/comparison_view.py`|추적|구 연구·코드 승인|
|`mct_poc_dashboard_common/dashboard/data/alarms.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/bench.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/bench_A_원본.csv`|이력|구 연구·코드 승인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/bench_B_persist단독.csv`|이력|구 연구·코드 승인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/bench_C_둘다.csv`|이력|구 연구·코드 승인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/bench_D_분리단독.csv`|이력|구 연구·코드 승인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/bench_K1.csv`|이력|구 연구·코드 승인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/bench_K2.csv`|이력|구 연구·코드 승인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/bench_K3.csv`|이력|구 연구·코드 승인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/bench_K6.csv`|이력|구 연구·코드 승인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/daily.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/events.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/lstm_ae.pt`|추적|구 연구·코드 승인, 모델 바이너리|
|`mct_poc_dashboard_common/dashboard/data/meta.json`|추적|구 연구·코드 승인, 모델·설정 검토, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/data/model_artifacts.joblib`|추적|구 연구·코드 승인, 모델·설정 검토|
|`mct_poc_dashboard_common/dashboard/data/novel.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/data/scored.csv.gz`|추적|구 연구·코드 승인, 대용량 또는 압축 해제 후 대용량, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`mct_poc_dashboard_common/dashboard/experiments/benchmark.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/experiments/classifier.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/experiments/fairness_check.py`|추적|구 연구·코드 승인|
|`mct_poc_dashboard_common/dashboard/experiments/lstm_ae.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/m2_upload_pipeline.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/pipeline_core.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/regenerate.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/reports/benchmark_conditions.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`mct_poc_dashboard_common/dashboard/reports/benchmark_k_sweep.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`mct_poc_dashboard_common/dashboard/reports/classifier.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/reports/fairness_check.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`mct_poc_dashboard_common/dashboard/reports/lstm_ae.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`mct_poc_dashboard_common/dashboard/streamlit_integrated.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_common/dashboard/xgb_view.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_original/dashboard/README.md`|이력|문서·출력 공개 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_original/dashboard/api.py`|이력|설비·운전 수치 확인|
|`mct_poc_dashboard_original/dashboard/app.py`|이력|설비·운전 수치 확인|
|`mct_poc_dashboard_original/dashboard/data/alarms.csv`|이력|설비·운전 수치 확인, 원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/bench.csv`|이력|원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/bench_A_원본.csv`|이력|원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/bench_B_persist단독.csv`|이력|원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/bench_C_둘다.csv`|이력|원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/bench_D_분리단독.csv`|이력|원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/bench_K1.csv`|이력|원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/bench_K2.csv`|이력|원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/bench_K3.csv`|이력|원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/bench_K6.csv`|이력|원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/daily.csv`|이력|설비·운전 수치 확인, 원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/events.csv`|이력|설비·운전 수치 확인, 원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/meta.json`|이력|모델·설정 검토, 설비·운전 수치 확인|
|`mct_poc_dashboard_original/dashboard/data/model_artifacts.joblib`|이력|모델·설정 검토|
|`mct_poc_dashboard_original/dashboard/data/novel.csv`|이력|설비·운전 수치 확인, 원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/data/scored.csv.gz`|이력|대용량 또는 압축 해제 후 대용량, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`mct_poc_dashboard_original/dashboard/experiments/benchmark.py`|이력|설비·운전 수치 확인|
|`mct_poc_dashboard_original/dashboard/experiments/classifier.py`|이력|설비·운전 수치 확인|
|`mct_poc_dashboard_original/dashboard/experiments/lstm_ae.py`|이력|설비·운전 수치 확인|
|`mct_poc_dashboard_original/dashboard/pipeline_core.py`|이력|설비·운전 수치 확인|
|`mct_poc_dashboard_original/dashboard/regenerate.py`|이력|설비·운전 수치 확인|
|`mct_poc_dashboard_original/dashboard/reports/benchmark_conditions.md`|이력|문서·출력 공개 승인|
|`mct_poc_dashboard_original/dashboard/reports/benchmark_k_sweep.md`|이력|문서·출력 공개 승인|
|`mct_poc_dashboard_original/dashboard/reports/classifier.md`|이력|문서·출력 공개 승인, 설비·운전 수치 확인|
|`mct_poc_dashboard_original/dashboard/reports/fairness_check.md`|이력|문서·출력 공개 승인|
|`mct_poc_dashboard_original/dashboard/reports/lstm_ae.md`|이력|문서·출력 공개 승인|
|`models/feature_columns.json`|추적|구 연구·코드 승인, 모델·설정 검토|
|`models/train_normal_baseline.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`models/xgboost_model.json`|추적|구 연구·코드 승인, 모델·설정 검토|
|`notebooks/feature_engineering.ipynb`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`notebooks/model_comparison.ipynb`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`notebooks/model_eda.ipynb`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인, 연락처·개인 경로 후보|
|`notebooks/synthetic_anomaly.ipynb`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인, 연락처·개인 경로 후보|
|`notebooks/train_xgboost.ipynb`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`phase6-review.zip`|로컬|원본·파생·압축 자료|
|`reports/abnormal_intervals.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/alarm_counts.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`reports/daily_counts.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/eda/basic_info.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/eda/correlation.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/eda/correlation_heatmap.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/daily_event_summary.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/eda/delta_spindle_rpm_event_comparison.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/event_comparison.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`reports/eda/event_summary.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`reports/eda/feed_rate_event_comparison.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/numeric_distributions.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/numeric_summary.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/eda/rpm_error_distribution.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/run_cutting_distribution.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/sampling_interval_distribution.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/spindle_load_event_comparison.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/spindle_rate_event_comparison.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/status_distribution.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/tool_median_rpm.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/tool_median_spindle_load.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/x_axis_mm_event_comparison.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/y_axis_mm_event_comparison.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/eda/z_axis_mm_event_comparison.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/interval_summary.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`reports/machine_counts.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/missing_counts.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`reports/model/model_comparison.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`reports/model/model_comparison.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/model/validation_pr_curve_comparison.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/model/xgboost_feature_importance.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/model/xgboost_test_confusion_matrix.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/model/xgboost_test_metrics.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`reports/model_comparison/comparison_calibrated_p99.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/comparison_calibrated_p99_common.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/comparison_daily.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/comparison_daily_common.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/comparison_report.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`reports/model_comparison/comparison_report_common.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`reports/model_comparison/comparison_score090.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/comparison_score090_common.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/comparison_summary.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`reports/model_comparison/comparison_summary_common.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`reports/model_comparison/supervised_episodes_calibrated_p99.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/supervised_episodes_calibrated_p99_common.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/supervised_episodes_score090.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/supervised_episodes_score090_common.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/supervised_test_windows.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/supervised_test_windows_common.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/synthetic_same_scenario_comparison.csv`|추적|구 연구·코드 승인, 원본·파생·압축 자료|
|`reports/model_comparison/synthetic_same_scenario_detail.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/synthetic_same_scenario_report.md`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`reports/model_comparison/unsupervised_m2_alarms_test.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_comparison/unsupervised_m2_alarms_test_common.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/model_eda/normal_baseline_by_tool.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/numeric_summary.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/status_counts.csv`|추적|구 연구·코드 승인, 설비·운전 수치 확인, 원본·파생·압축 자료|
|`reports/synthetic/load_rise_example.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/synthetic/rpm_error_drift_example.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`reports/synthetic/rpm_instability_example.png`|추적|구 연구·코드 승인, 문서·출력 공개 승인|
|`run_app.py`|추적|설비·운전 수치 확인|
|`scripts/analyze_high_score_transitions.py`|추적|설비·운전 수치 확인|
|`scripts/benchmark_xgb_same_synthetic.py`|추적|설비·운전 수치 확인|
|`scripts/benchmark_xgb_same_synthetic_common.py`|추적|설비·운전 수치 확인|
|`scripts/compare_supervised_unsupervised.py`|추적|설비·운전 수치 확인|
|`scripts/compare_supervised_unsupervised_common.py`|추적|설비·운전 수치 확인|
|`src/build_clean_dataset.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`src/eda_mct.py`|추적|구 연구·코드 승인|
|`src/inference_pipeline.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`src/parse_mct_log.py`|추적|구 연구·코드 승인, 설비·운전 수치 확인|
|`src/validate_mct_data.py`|추적|구 연구·코드 승인|
|`streamlit_app.py`|이력|설비·운전 수치 확인|
|`tests/README.md`|추적|문서·출력 공개 승인|
|`tests/test_log_parser.py`|로컬|설비·운전 수치 확인|
|`tests/test_m2_core.py`|로컬|설비·운전 수치 확인|
|`tests/test_preprocessing.py`|로컬|설비·운전 수치 확인|
|`tests/test_xgboost.py`|로컬|설비·운전 수치 확인|
|`web_report/assets/correlation_heatmap.png`|이력|구 연구·코드 승인, 문서·출력 공개 승인|
|`web_report/assets/data.js`|이력|구 연구·코드 승인, 설비·운전 수치 확인|
|`web_report/assets/notebook_data.js`|이력|구 연구·코드 승인, 설비·운전 수치 확인|
|`web_report/assets/numeric_distributions.png`|이력|구 연구·코드 승인, 문서·출력 공개 승인|
|`web_report/index.html`|이력|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`web_report/mct_predictive_maintenance_FINAL_2026-08-21.html`|추적|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`web_report/mct_predictive_maintenance_full_report.html`|이력|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`web_report/mct_predictive_maintenance_full_report_v2_2026-08-18.html`|이력|구 연구·코드 승인, 문서·출력 공개 승인, 설비·운전 수치 확인|
|`web_report/script.js`|이력|구 연구·코드 승인, 설비·운전 수치 확인|
|`web_report/style.css`|이력|구 연구·코드 승인|
|`mct_poc_dashboard_original/dashboard/data/lstm_ae.pt`|이력|모델 바이너리|
