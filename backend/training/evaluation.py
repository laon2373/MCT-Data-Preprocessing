"""Coverage-aware metrics. Abstentions are never treated as negative predictions."""

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, confusion_matrix, roc_auc_score

from .models import SUP, UNSUP


def aggregate(frame, windows):
    agg = (
        frame.groupby(["sid", "wid"])
        .agg(
            pred=("pred", "max"),
            score=("score", "max"),
            n=("pred", "size"),
            supported=("pred", "count"),
        )
        .reset_index()
    )
    agg.loc[agg.n != agg.supported, ["pred", "score"]] = np.nan
    result = windows[["sid", "wid", "ts", "onset", "y", "kind"]].merge(
        agg, on=["sid", "wid"], how="left", validate="one_to_one"
    )
    if result.n.isna().any():
        raise ValueError("Missing evaluation window")
    return result


def ratio(x, y):
    return float(x / y) if y else np.nan


def detections(frame):
    positive = frame[frame.y == 1]
    hits = positive[positive.pred == 1]
    delays = (hits.ts - hits.onset).dt.total_seconds().groupby(hits.sid).min()
    return {
        "positives": len(positive),
        "positive_supported": int(positive.pred.notna().sum()),
        "hits": len(hits),
        "positive_coverage": ratio(positive.pred.notna().sum(), len(positive)),
        "overall_recall": ratio(len(hits), len(positive)),
        "events": positive.sid.nunique(),
        "found_events": len(delays),
        "delay_s": delays.mean(),
    }


def metrics(frame):
    ok = frame.dropna(subset=["pred"])
    tn, fp, fn, tp = map(int, confusion_matrix(ok.y, ok.pred, labels=[0, 1]).ravel())
    continuous = ok.y.nunique() == 2 and ok.score.notna().all()
    return dict(
        total=len(frame),
        supported=len(ok),
        coverage=ratio(len(ok), len(frame)),
        tn=tn,
        fp=fp,
        fn=fn,
        tp=tp,
        accuracy=ratio(tp + tn, len(ok)),
        precision=ratio(tp, tp + fp),
        recall=ratio(tp, tp + fn),
        f1=ratio(2 * tp, 2 * tp + fp + fn),
        fpr=ratio(fp, tn + fp),
        roc_auc=roc_auc_score(ok.y, ok.score) if continuous else np.nan,
        ap=average_precision_score(ok.y, ok.score) if continuous else np.nan,
        **detections(frame),
    )


def classify(frame, threshold):
    return frame.assign(
        pred=(frame.score >= threshold).astype(float).where(frame.score.notna())
    )


def tune(outputs):
    grid = []
    thresholds = {}
    for model in SUP:
        for n in range(5, 100, 5):
            grid.append(
                dict(
                    model=model,
                    threshold=n / 100,
                    **metrics(classify(outputs[model], n / 100)),
                )
            )
        best = min(
            (r for r in grid if r["model"] == model),
            key=lambda r: (-r["f1"], r["fpr"], -r["threshold"]),
        )
        thresholds[model] = best["threshold"]
    return thresholds, pd.DataFrame(grid)


def evaluate(root, split, outputs, windows, thresholds):
    summaries = []
    details = []
    aligned = {}

    def record(model, unit, frame):
        key = {"split": split, "model": model, "unit": unit}
        summaries.append({**key, **metrics(frame)})
        for kind, g in frame[frame.y == 1].groupby("kind"):
            details.append(dict(**key, kind=kind, **detections(g)))

    for model in UNSUP + SUP:
        frame = outputs[model]
        if model in UNSUP:
            record(model, "sample", frame)
            frame.to_csv(root / f"{split}_{model}_samples.csv", index=False)
            frame = aggregate(frame, windows)
        else:
            frame = classify(frame, thresholds[model])
        record(model, "window", frame)
        aligned[model] = frame.set_index(["sid", "wid"], drop=False)
    mask = pd.concat([d.pred for d in aligned.values()], axis=1).notna().all(axis=1)
    for name, frame in aligned.items():
        record(name, "common_window", frame.loc[mask])
    pd.concat([d.assign(model=name) for name, d in aligned.items()]).to_csv(
        root / f"{split}_windows.csv", index=False
    )
    return pd.DataFrame(summaries), pd.DataFrame(details)


def select(validation):
    ranked = validation[validation.unit == "window"].set_index("model")
    order = ["f1", "fpr", "coverage", "delay_s", "priority"]
    result = {}
    for family, names in [("unsupervised", UNSUP), ("supervised", SUP)]:
        rows = ranked.loc[list(names)].assign(priority=range(len(names)))
        result[family] = rows.sort_values(
            order, ascending=[False, True, False, True, True]
        ).index[0]
    return result
