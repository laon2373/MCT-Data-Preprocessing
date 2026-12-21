# 공개 범위 검토 대장

아래는 작업 시작 시점 Git 추적 파일의 경로·형식 기반 선별 결과다. 공개 허가 여부는 전부 미정이다. 수치와 원본 행은 옮기지 않았다. 공개 전 소유자와 제공 기업이 계약, 재배포 권한, 설비명과 시각, 파생 통계 및 과거 Git 이력까지 확인해야 한다. ignore 규칙은 이미 추적한 자료를 숨기지 않는다.

- **교체** 대상은 공개 데모용 독립 합성 로그에서 다시 생성한다. 기존 파일은 연구 기록으로 별도 보존한다. 예전 합성 이상도 실제 정상 구간을 seed로 썼다면 독립 합성 자료로 볼 수 없다.
- **보존** 대상은 비공개 연구 기록으로 분류해 심사를 기다린다. 노트북은 출력·이미지·경로·메타데이터까지 검토하고 공개 사본에서 합성 데이터로 재실행한다.
- **검토** 대상에는 코드의 실제 날짜·설비명·스코어 분위수, 문서와 HTML 내 그래프 및 내장 데이터가 포함된다. 신규 backend/services/xgb_summary.py 의 P95/P99와 frontend의 설비명도 교체 후보이다.
- 추적 외 data/ 원본, output/ 정제본, reports/inference/ 결과, 사용자 생성 PDF와 ZIP도 동일하게 통제한다. 파일 전수 내용 판독이나 권리 검토를 완료한 것은 아니다.

|경로|조치|확인 근거|
|---|---|---|
|docs/reports/PROJECT_STATUS.md|검토|경로 및 본문 검토 필요|
|README.md|검토|경로 및 본문 검토 필요|
|api/main.py|검토|코드 상수·경로·예시|
|archive/benchmark_outputs/bench_A_원본.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/benchmark_outputs/bench_B_persist단독.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/benchmark_outputs/bench_C_둘다.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/benchmark_outputs/bench_D_분리단독.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/benchmark_outputs/bench_K1.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/benchmark_outputs/bench_K2.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/benchmark_outputs/bench_K3.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/benchmark_outputs/bench_K6.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/legacy_app/m2_old_api.py|보존|코드 상수·경로·예시|
|archive/legacy_app/m2_old_app.py|보존|코드 상수·경로·예시|
|archive/legacy_app/streamlit_app.py|보존|코드 상수·경로·예시|
|archive/mct_poc_dashboard_original/dashboard/README.md|보존|경로 및 본문 검토 필요|
|archive/mct_poc_dashboard_original/dashboard/api.py|보존|코드 상수·경로·예시|
|archive/mct_poc_dashboard_original/dashboard/app.py|보존|코드 상수·경로·예시|
|archive/mct_poc_dashboard_original/dashboard/data/alarms.csv|보존|통계·시계열·실험값 (헤더 10열)|
|archive/mct_poc_dashboard_original/dashboard/data/bench.csv|보존|통계·시계열·실험값 (헤더 12열)|
|archive/mct_poc_dashboard_original/dashboard/data/bench_A_원본.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/mct_poc_dashboard_original/dashboard/data/bench_B_persist단독.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/mct_poc_dashboard_original/dashboard/data/bench_C_둘다.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/mct_poc_dashboard_original/dashboard/data/bench_D_분리단독.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/mct_poc_dashboard_original/dashboard/data/bench_K1.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/mct_poc_dashboard_original/dashboard/data/bench_K2.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/mct_poc_dashboard_original/dashboard/data/bench_K3.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/mct_poc_dashboard_original/dashboard/data/bench_K6.csv|보존|통계·시계열·실험값 (헤더 13열)|
|archive/mct_poc_dashboard_original/dashboard/data/daily.csv|보존|통계·시계열·실험값 (헤더 5열)|
|archive/mct_poc_dashboard_original/dashboard/data/events.csv|보존|통계·시계열·실험값 (헤더 3열)|
|archive/mct_poc_dashboard_original/dashboard/data/lstm_ae.pt|보존|경로 및 본문 검토 필요|
|archive/mct_poc_dashboard_original/dashboard/data/meta.json|보존|학습 산출물·설정·메타데이터|
|archive/mct_poc_dashboard_original/dashboard/data/model_artifacts.joblib|보존|학습 산출물·설정·메타데이터|
|archive/mct_poc_dashboard_original/dashboard/data/novel.csv|보존|통계·시계열·실험값 (헤더 4열)|
|archive/mct_poc_dashboard_original/dashboard/data/scored.csv.gz|보존|통계·시계열·실험값 (헤더 19열)|
|archive/mct_poc_dashboard_original/dashboard/experiments/benchmark.py|보존|코드 상수·경로·예시|
|archive/mct_poc_dashboard_original/dashboard/experiments/classifier.py|보존|코드 상수·경로·예시|
|archive/mct_poc_dashboard_original/dashboard/experiments/fairness_check.py|보존|코드 상수·경로·예시|
|archive/mct_poc_dashboard_original/dashboard/experiments/lstm_ae.py|보존|코드 상수·경로·예시|
|archive/mct_poc_dashboard_original/dashboard/pipeline_core.py|보존|코드 상수·경로·예시|
|archive/mct_poc_dashboard_original/dashboard/regenerate.py|보존|코드 상수·경로·예시|
|archive/mct_poc_dashboard_original/dashboard/reports/benchmark_conditions.md|보존|경로 및 본문 검토 필요|
|archive/mct_poc_dashboard_original/dashboard/reports/benchmark_k_sweep.md|보존|경로 및 본문 검토 필요|
|archive/mct_poc_dashboard_original/dashboard/reports/classifier.md|보존|경로 및 본문 검토 필요|
|archive/mct_poc_dashboard_original/dashboard/reports/fairness_check.md|보존|경로 및 본문 검토 필요|
|archive/mct_poc_dashboard_original/dashboard/reports/lstm_ae.md|보존|경로 및 본문 검토 필요|
|archive/streamlit_app_backup.py|보존|코드 상수·경로·예시|
|mct_poc_dashboard_common/dashboard/README.md|검토|경로 및 본문 검토 필요|
|mct_poc_dashboard_common/dashboard/comparison_view.py|검토|코드 상수·경로·예시|
|mct_poc_dashboard_common/dashboard/data/alarms.csv|교체|통계·시계열·실험값 (헤더 10열)|
|mct_poc_dashboard_common/dashboard/data/bench.csv|교체|통계·시계열·실험값 (헤더 12열)|
|mct_poc_dashboard_common/dashboard/data/daily.csv|교체|통계·시계열·실험값 (헤더 5열)|
|mct_poc_dashboard_common/dashboard/data/events.csv|교체|통계·시계열·실험값 (헤더 3열)|
|mct_poc_dashboard_common/dashboard/data/lstm_ae.pt|교체|경로 및 본문 검토 필요|
|mct_poc_dashboard_common/dashboard/data/meta.json|교체|학습 산출물·설정·메타데이터|
|mct_poc_dashboard_common/dashboard/data/model_artifacts.joblib|교체|학습 산출물·설정·메타데이터|
|mct_poc_dashboard_common/dashboard/data/novel.csv|교체|통계·시계열·실험값 (헤더 4열)|
|mct_poc_dashboard_common/dashboard/data/scored.csv.gz|교체|통계·시계열·실험값 (헤더 19열)|
|mct_poc_dashboard_common/dashboard/experiments/benchmark.py|검토|코드 상수·경로·예시|
|mct_poc_dashboard_common/dashboard/experiments/classifier.py|검토|코드 상수·경로·예시|
|mct_poc_dashboard_common/dashboard/experiments/fairness_check.py|검토|코드 상수·경로·예시|
|mct_poc_dashboard_common/dashboard/experiments/lstm_ae.py|검토|코드 상수·경로·예시|
|mct_poc_dashboard_common/dashboard/m2_upload_pipeline.py|검토|코드 상수·경로·예시|
|mct_poc_dashboard_common/dashboard/pipeline_core.py|검토|코드 상수·경로·예시|
|mct_poc_dashboard_common/dashboard/regenerate.py|검토|코드 상수·경로·예시|
|mct_poc_dashboard_common/dashboard/reports/benchmark_conditions.md|보존|경로 및 본문 검토 필요|
|mct_poc_dashboard_common/dashboard/reports/benchmark_k_sweep.md|보존|경로 및 본문 검토 필요|
|mct_poc_dashboard_common/dashboard/reports/classifier.md|보존|경로 및 본문 검토 필요|
|mct_poc_dashboard_common/dashboard/reports/fairness_check.md|보존|경로 및 본문 검토 필요|
|mct_poc_dashboard_common/dashboard/reports/lstm_ae.md|보존|경로 및 본문 검토 필요|
|mct_poc_dashboard_common/dashboard/streamlit_integrated.py|검토|코드 상수·경로·예시|
|mct_poc_dashboard_common/dashboard/xgb_view.py|검토|코드 상수·경로·예시|
|models/feature_columns.json|교체|학습 산출물·설정·메타데이터|
|models/train_normal_baseline.csv|교체|통계·시계열·실험값 (헤더 5열)|
|models/xgboost_model.json|교체|학습 산출물·설정·메타데이터|
|notebooks/feature_engineering.ipynb|보존|셀 6, 출력 객체 5개|
|notebooks/model_comparison.ipynb|보존|셀 16, 출력 객체 20개|
|notebooks/model_eda.ipynb|보존|셀 16, 출력 객체 30개|
|notebooks/synthetic_anomaly.ipynb|보존|셀 11, 출력 객체 24개|
|notebooks/train_xgboost.ipynb|보존|셀 5, 출력 객체 6개|
|reports/abnormal_intervals.csv|보존|통계·시계열·실험값 (헤더 4열)|
|reports/alarm_counts.csv|보존|통계·시계열·실험값 (헤더 2열)|
|reports/daily_counts.csv|보존|통계·시계열·실험값 (헤더 2열)|
|reports/eda/basic_info.csv|보존|통계·시계열·실험값 (헤더 4열)|
|reports/eda/correlation.csv|보존|통계·시계열·실험값 (헤더 8열)|
|reports/eda/correlation_heatmap.png|보존|그림 내 수치·축·라벨|
|reports/eda/daily_event_summary.csv|보존|통계·시계열·실험값 (헤더 7열)|
|reports/eda/delta_spindle_rpm_event_comparison.png|보존|그림 내 수치·축·라벨|
|reports/eda/event_comparison.csv|보존|통계·시계열·실험값 (헤더 30열)|
|reports/eda/event_summary.csv|보존|통계·시계열·실험값 (헤더 2열)|
|reports/eda/feed_rate_event_comparison.png|보존|그림 내 수치·축·라벨|
|reports/eda/numeric_distributions.png|보존|그림 내 수치·축·라벨|
|reports/eda/numeric_summary.csv|보존|통계·시계열·실험값 (헤더 9열)|
|reports/eda/rpm_error_distribution.png|보존|그림 내 수치·축·라벨|
|reports/eda/run_cutting_distribution.png|보존|그림 내 수치·축·라벨|
|reports/eda/sampling_interval_distribution.png|보존|그림 내 수치·축·라벨|
|reports/eda/spindle_load_event_comparison.png|보존|그림 내 수치·축·라벨|
|reports/eda/spindle_rate_event_comparison.png|보존|그림 내 수치·축·라벨|
|reports/eda/status_distribution.png|보존|그림 내 수치·축·라벨|
|reports/eda/tool_median_rpm.png|보존|그림 내 수치·축·라벨|
|reports/eda/tool_median_spindle_load.png|보존|그림 내 수치·축·라벨|
|reports/eda/x_axis_mm_event_comparison.png|보존|그림 내 수치·축·라벨|
|reports/eda/y_axis_mm_event_comparison.png|보존|그림 내 수치·축·라벨|
|reports/eda/z_axis_mm_event_comparison.png|보존|그림 내 수치·축·라벨|
|reports/interval_summary.csv|보존|통계·시계열·실험값 (헤더 2열)|
|reports/machine_counts.csv|보존|통계·시계열·실험값 (헤더 2열)|
|reports/missing_counts.csv|보존|통계·시계열·실험값 (헤더 2열)|
|reports/model/model_comparison.csv|보존|통계·시계열·실험값 (헤더 10열)|
|reports/model/model_comparison.png|보존|그림 내 수치·축·라벨|
|reports/model/validation_pr_curve_comparison.png|보존|그림 내 수치·축·라벨|
|reports/model/xgboost_feature_importance.png|보존|그림 내 수치·축·라벨|
|reports/model/xgboost_test_confusion_matrix.png|보존|그림 내 수치·축·라벨|
|reports/model/xgboost_test_metrics.csv|보존|통계·시계열·실험값 (헤더 9열)|
|reports/model_comparison/comparison_calibrated_p99.csv|교체|통계·시계열·실험값 (헤더 11열)|
|reports/model_comparison/comparison_calibrated_p99_common.csv|교체|통계·시계열·실험값 (헤더 11열)|
|reports/model_comparison/comparison_daily.csv|교체|통계·시계열·실험값 (헤더 5열)|
|reports/model_comparison/comparison_daily_common.csv|교체|통계·시계열·실험값 (헤더 5열)|
|reports/model_comparison/comparison_report.md|교체|경로 및 본문 검토 필요|
|reports/model_comparison/comparison_report_common.md|교체|경로 및 본문 검토 필요|
|reports/model_comparison/comparison_score090.csv|교체|통계·시계열·실험값 (헤더 11열)|
|reports/model_comparison/comparison_score090_common.csv|교체|통계·시계열·실험값 (헤더 11열)|
|reports/model_comparison/comparison_summary.csv|교체|통계·시계열·실험값 (헤더 6열)|
|reports/model_comparison/comparison_summary_common.csv|교체|통계·시계열·실험값 (헤더 6열)|
|reports/model_comparison/supervised_episodes_calibrated_p99.csv|교체|통계·시계열·실험값 (헤더 8열)|
|reports/model_comparison/supervised_episodes_calibrated_p99_common.csv|교체|통계·시계열·실험값 (헤더 8열)|
|reports/model_comparison/supervised_episodes_score090.csv|교체|통계·시계열·실험값 (헤더 8열)|
|reports/model_comparison/supervised_episodes_score090_common.csv|교체|통계·시계열·실험값 (헤더 8열)|
|reports/model_comparison/supervised_test_windows.csv|교체|통계·시계열·실험값 (헤더 29열)|
|reports/model_comparison/supervised_test_windows_common.csv|교체|통계·시계열·실험값 (헤더 29열)|
|reports/model_comparison/synthetic_same_scenario_comparison.csv|교체|통계·시계열·실험값 (헤더 11열)|
|reports/model_comparison/synthetic_same_scenario_detail.csv|교체|통계·시계열·실험값 (헤더 10열)|
|reports/model_comparison/synthetic_same_scenario_report.md|교체|경로 및 본문 검토 필요|
|reports/model_comparison/unsupervised_m2_alarms_test.csv|교체|통계·시계열·실험값 (헤더 14열)|
|reports/model_comparison/unsupervised_m2_alarms_test_common.csv|교체|통계·시계열·실험값 (헤더 14열)|
|reports/model_eda/normal_baseline_by_tool.csv|보존|통계·시계열·실험값 (헤더 20열)|
|reports/numeric_summary.csv|보존|통계·시계열·실험값 (헤더 9열)|
|reports/status_counts.csv|보존|통계·시계열·실험값 (헤더 2열)|
|reports/synthetic/load_rise_example.png|보존|그림 내 수치·축·라벨|
|reports/synthetic/rpm_error_drift_example.png|보존|그림 내 수치·축·라벨|
|reports/synthetic/rpm_instability_example.png|보존|그림 내 수치·축·라벨|
|run_app.py|검토|코드 상수·경로·예시|
|scripts/analyze_high_score_transitions.py|검토|코드 상수·경로·예시|
|scripts/analyze_real_scores.py|검토|코드 상수·경로·예시|
|scripts/analyze_segment_end_effect.py|검토|코드 상수·경로·예시|
|scripts/benchmark_xgb_same_synthetic.py|검토|코드 상수·경로·예시|
|scripts/benchmark_xgb_same_synthetic_common.py|검토|코드 상수·경로·예시|
|scripts/compare_supervised_unsupervised.py|검토|코드 상수·경로·예시|
|scripts/compare_supervised_unsupervised_common.py|검토|코드 상수·경로·예시|
|scripts/inspect_top_anomaly.py|검토|코드 상수·경로·예시|
|src/build_clean_dataset.py|검토|코드 상수·경로·예시|
|src/eda_mct.py|검토|코드 상수·경로·예시|
|src/inference_pipeline.py|검토|코드 상수·경로·예시|
|src/parse_mct_log.py|검토|코드 상수·경로·예시|
|src/validate_mct_data.py|검토|코드 상수·경로·예시|
|web_report/mct_predictive_maintenance_FINAL_2026-08-21.html|보존|내장 시각화 및 분석 수치|
