"""Render portable Plotly charts and a Markdown experiment report."""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def comparison(root):
    """Combine the two frozen runs in a self-contained browser report."""
    import json

    selection = json.loads((root / "selection.json").read_text(encoding="utf-8"))
    winners = selection["winners"]
    frames = [root, root / "stress"]
    metrics = pd.concat([pd.read_csv(folder / "metrics.csv") for folder in frames])
    details = pd.concat([pd.read_csv(folder / "by_type.csv") for folder in frames])
    windows = metrics[metrics.unit == "window"]
    titles = {
        "validation": "Validation · 모델 선정",
        "test": "Test · 독립 평가",
        "stress": "강건성 · 독립 Seed, 강도 25%",
    }
    html = [
        """<!doctype html><html lang="ko"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>MCT | 합성데이터 검증</title>
    <style>body{max-width:1180px;margin:auto;padding:3vw;background:#f4f7fa;color:#163043;font:15px/1.65 system-ui,sans-serif}
    h1,h2{letter-spacing:-.04em}h2{margin-top:2em}small,a{font-weight:700;color:#076f6a}
    article,section{overflow:auto;background:white;padding:18px;border:1px solid #d7e1e8;border-radius:12px;margin:12px 0}
    table{border-collapse:collapse;width:100%;white-space:nowrap;font-variant-numeric:tabular-nums;font-size:14px}
    td,th{padding:8px;text-align:right;border-bottom:1px solid #e6edf2}th{color:#3f6177}
    td:first-child,th:first-child{text-align:left}td.bar{min-width:135px}
    b{color:#076f6a}summary{cursor:pointer;font-weight:600;padding:10px 0}
    @media print{body{font-size:12px;padding:0}table{font-size:10px}td,th{padding:4px}section{break-inside:avoid}}</style>
    <small>MCT &nbsp; / &nbsp; PHASE 04 &nbsp; / &nbsp; SYNTHETIC ONLY</small>
    <h1>합성 이상 탐지 모델 비교</h1>""",
        (
            f"<article>Validation 선정 &nbsp; 비지도 <b>{winners['unsupervised']}</b> · 지도 <b>{winners['supervised']}</b>"
            "<p>선정 순서는 1분 Window F1, 오탐률, 지원율, 평균 지연, 설명 용이성이다. Test와 강건성 결과로 다시 선정하지 않았다. 기존 서비스 모델은 유지한다.</p>"
            "<a href='charts.html'>혼동행렬과 비교 그래프</a> · <a href='metrics.csv'>기본 지표 CSV</a> · <a href='stress/metrics.csv'>강건성 CSV</a></article>"
        ),
        "<h2>1분 Window F1</h2><p>모델별 지원 대상에서 계산한 값이다. M2*의 미지원 양성은 아래 전체 양성 탐지율에 반영했다.</p><section><table><tr><th>모델</th><th>Validation</th><th>Test</th><th>강건성</th></tr>",
    ]
    for name, group in windows.groupby("model", sort=False):
        html.append(f"<tr><td>{name}</td>")
        for split, color in zip(titles, ["#dae7f7", "#b9e7dc", "#ffdfb3"]):
            val = group[group.split == split].f1.iloc[0]
            html.append(
                f'<td class="bar" style="background:linear-gradient(90deg,{color} {val:.2%},transparent {val:.2%})">{val:.4f}</td>'
            )
        html.append("</tr>")
    html.append("</table></section>")

    def grid(data):
        return data.to_html(
            index=False, border=0, na_rep="N/A", float_format=lambda v: f"{v:.4f}"
        )

    for split, title in titles.items():
        html.append(f"<h2>{title}</h2><section>")
        for unit, label in [
            ("window", "1분 Window"),
            ("sample", "절삭 측정"),
            ("common_window", "동시 지원 Window"),
        ]:
            if unit != "window":
                html.append(f"<details><summary>{label}</summary>")
            group = metrics[(metrics.split == split) & (metrics.unit == unit)]
            html.append(
                grid(
                    group[
                        [
                            "model",
                            "total",
                            "supported",
                            "accuracy",
                            "precision",
                            "recall",
                            "f1",
                            "fpr",
                            "roc_auc",
                            "ap",
                            "overall_recall",
                            "delay_s",
                        ]
                    ]
                )
            )
            html.append(
                grid(
                    group[
                        [
                            "model",
                            "tn",
                            "fp",
                            "fn",
                            "tp",
                            "positives",
                            "positive_supported",
                            "events",
                            "found_events",
                        ]
                    ]
                )
            )
            rows = details[(details.split == split) & (details.unit == unit)].copy()
            rows["hit"] = rows.hits.astype(str) + "/" + rows.positives.astype(str)
            html.append("<h3>유형별 탐지 / 전체 양성</h3>")
            html.append(
                grid(
                    rows.pivot(
                        index="model", columns="kind", values="hit"
                    ).reset_index()
                )
            )
            if unit != "window":
                html.append("</details>")
        html.append("</section>")
    html.append("""<p>overall_recall은 전체 양성 중 탐지한 비율이다. 혼동행렬은 지원 대상만 포함한다.
    delay_s는 탐지된 주입 세션의 첫 탐지까지 평균 초다. Window는 마감 시점, 측정은 해당 시각을 사용한다.
    합성 이상 탐지 결과로 실제 설비 고장 성능을 추정할 수 없다.</p></html>""")
    with (root / "comparison.html").open("x", encoding="utf8") as out:
        out.write("\n".join(html))


def table(df):
    def fmt(v):
        if pd.isna(v):
            return "N/A"
        return f"{v:.4f}" if isinstance(v, float) else str(v)

    rows = ["|" + "|".join(df.columns) + "|", "|" + "---|" * len(df.columns)]
    for values in df.itertuples(index=False, name=None):
        rows.append("|" + "|".join(map(fmt, values)) + "|")
    return "\n".join(rows)


def render(root, metrics, details, selection, distribution, timing):
    plots = []
    sections = []
    for unit, title in [
        ("window", "1분 Window"),
        ("sample", "절삭 측정"),
        ("common_window", "전 모델 동시 지원 Window"),
    ]:
        section = metrics[metrics.unit == unit]
        for split in ["validation", "test"]:
            d = section[section.split == split]
            label = f"{split} / {title}"
            sections.extend(["## " + label, table(d.drop(columns=["unit", "split"]))])
            fig = go.Figure()
            for col in ["f1", "fpr", "coverage", "overall_recall"]:
                fig.add_bar(x=d.model, y=d[col], name=col)
            fig.update_layout(
                title=label, yaxis_range=[0, 1.05], template="plotly_white"
            )
            plots.append(fig)
            cm = make_subplots(rows=2, cols=4, subplot_titles=d.model.tolist())
            for i, row in enumerate(d.itertuples()):
                cm.add_trace(
                    go.Heatmap(
                        z=[[row.tn, row.fp], [row.fn, row.tp]],
                        x=["예측 0", "예측 1"],
                        y=["정답 0", "정답 1"],
                        texttemplate="%{z}",
                        colorscale="Blues",
                        showscale=False,
                    ),
                    row=i // 4 + 1,
                    col=i % 4 + 1,
                )
            cm.update_yaxes(autorange="reversed")
            cm.update_layout(title=label + " · 지원 대상 혼동행렬", height=530)
            plots.append(cm)
    with (root / "charts.html").open("x", encoding="utf8") as out:
        out.write('<!doctype html><meta charset="utf-8"><title>MCT Phase 4</title>')
        for i, fig in enumerate(plots):
            out.write(fig.to_html(full_html=False, include_plotlyjs=i == 0))
    m2 = metrics.query("model=='M2' and split=='test' and unit=='sample'").iloc[0]
    rpm = details.query(
        "split=='test' and model=='M2' and unit=='sample' and kind in ['rpm_instability','rpm_error']"
    )
    summary = [
        "# 독립 합성데이터 모델 비교",
        f"Validation Window 기준 비지도 후보는 {selection['unsupervised']}, 지도 후보는 {selection['supervised']}이다. Test는 선정 이후에만 평가했다. 기존 서비스 설정은 유지했다.",
        "고정 정책은 plan.md, 선정 시점의 기준값은 selection.json, 오프라인 그래프는 charts.html에 있다.",
        f"M2*의 Test 측정 양성 {int(m2.positives)}개 중 {int(m2.positive_supported)}개가 분석 가능했다. RPM 오차·불안정 주입 표본 {rpm.positives.sum()}개 중 {rpm.positive_supported.sum()}개를 분석할 수 있었다. steady 필터가 만드는 사각지대를 전체 양성 대비 탐지 비율과 함께 해석한다.",
        "지원 대상만 혼동행렬과 F1에 포함한다. overall_recall은 미지원을 포함한 해당 평가군 전체 양성 중 TP의 비율이다. common_window는 모든 모델이 분석 가능한 교집합만 쓰므로 전체 성능으로 일반화할 수 없다.",
        "1분 Window는 한 표본 주입과 긴 주입을 동일한 양성으로 처리한다. delay_s는 탐지한 이벤트의 평균 첫 탐지 지연이며 Window 마감 시각으로 계산한다. 단일 시각의 반응 속도와 구분한다.",
        "단일 생성 규칙과 소수 운전조건에 대한 평가다. 실제 설비 고장률 또는 고장 예측 성능을 추정하지 않는다.",
        "## 데이터 분포",
        table(distribution),
        "## 시간 (초)",
        table(timing),
        "공통 데이터 준비와 파일 입출력을 제외한 단일 실행 시간이다. 추론은 모델별 점수 계산 기준이고 측정·Window 단위의 입력 수가 다르다.",
    ]
    (root / "report.md").write_text(
        "\n\n".join(summary + sections + ["## 유형별 탐지", table(details)]) + "\n",
        encoding="utf8",
    )
