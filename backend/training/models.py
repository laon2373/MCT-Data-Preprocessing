"""Fixed candidates and production-compatible synthetic artifacts."""

from time import perf_counter

import joblib
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from backend.inference.m2 import pipeline_core as core
from backend.inference.xgboost.features import apply_tool_baseline
from backend.inference.xgboost.pipeline import predict_windows

from .dataset import FEATURES, tool_baseline, write_json

UNSUP = ("SPC", "M2", "PCA", "ContextIF", "GlobalIF")
SUP = ("Logistic", "RF", "XGBoost")


def inputs(rows):
    return rows[["sload", "feed", "rpm", "drpm"]].assign(error=rows.srate - rows.rpm)


def steady(rows, stats):
    # Explicit session isolation even when timestamps happen to be adjacent.
    parts = [
        core.score_steady(g.copy(), stats)
        for _, g in rows[rows.state == "steady"].groupby("sid")
    ]
    return pd.concat(parts).sort_index()


def m2_scores(rows, art):
    sd = steady(rows, art["stats"])
    sd["m3"] = -art["if3"].score_samples(sd[core.CF])
    sd = pd.concat(
        [core.flag_channels(g.copy(), art["thr"]) for _, g in sd.groupby("sid")]
    )
    return sd.sort_index()


def distance(name, model, rows):
    if name == "SPC":
        center, scale = model
        return ((rows.sload - center) / scale).abs().to_numpy()
    x = inputs(rows)
    if name == "PCA":
        scaler, pca = model
        z = scaler.transform(x)
        return np.mean((z - pca.inverse_transform(pca.transform(z))) ** 2, axis=1)
    return -model.score_samples(x)


def fit_reference(name, normal, seed):
    if name == "M2":
        stats = core.fit_stats(normal)
        sd = steady(normal, stats)
        thr, if3 = core.fit_thresholds(sd, np.ones(len(sd), dtype=bool), seed)
        return {"stats": stats, "thr": thr, "if3": if3}
    if name == "ContextIF":
        return {
            key: fit_reference("GlobalIF", g, seed)
            for key, g in normal.groupby(["tool", "band"])
        }
    if name == "SPC":
        model = (normal.sload.mean(), normal.sload.std())
    elif name == "PCA":
        scaler = StandardScaler().fit(inputs(normal))
        model = (
            scaler,
            PCA(n_components=2, svd_solver="full").fit(
                scaler.transform(inputs(normal))
            ),
        )
    else:
        model = IsolationForest(
            n_estimators=200,
            max_samples=min(1024, len(normal)),
            random_state=seed,
            n_jobs=1,
        ).fit(inputs(normal))
    threshold = float(np.quantile(distance(name, model, normal), core.Q))
    if not np.isfinite(threshold) or threshold <= 0:
        raise ValueError(f"Invalid calibration for {name}")
    return model, threshold


def fit_all(root, train, seed):
    cuts, windows = train
    normal = cuts[cuts.baseline & cuts.state.eq("steady")]
    baseline = tool_baseline(windows)
    baseline.to_csv(root / "train_normal_baseline.csv", index=False)
    write_json(root / "feature_columns.json", {"feature_columns": FEATURES})
    features = apply_tool_baseline(windows, baseline)
    if not features.supported.all() or not np.isfinite(features[FEATURES]).all().all():
        raise ValueError("Unsupported Train features")
    y = features.y
    candidates = {
        "Logistic": make_pipeline(
            StandardScaler(),
            LogisticRegression(
                class_weight="balanced", max_iter=1000, random_state=seed
            ),
        ),
        "RF": RandomForestClassifier(
            n_estimators=200, class_weight="balanced", random_state=seed, n_jobs=1
        ),
        "XGBoost": XGBClassifier(
            n_estimators=100,
            max_depth=3,
            learning_rate=0.08,
            scale_pos_weight=float((y == 0).sum() / y.sum()),
            random_state=seed,
            n_jobs=1,
            tree_method="hist",
            objective="binary:logistic",
        ),
    }
    models = {}
    timings = {}
    for name in UNSUP + SUP:
        start = perf_counter()
        model = (
            fit_reference(name, normal, seed)
            if name in UNSUP
            else candidates[name].fit(features[FEATURES], y)
        )
        timings[name] = perf_counter() - start
        models[name] = model
        if name == "M2":
            core.save_artifacts(
                root / "model_artifacts.joblib",
                **model,
                meta={"device": "synthetic", "train_range": "train/normal"},
            )
        elif name == "XGBoost":
            model.save_model(root / "xgboost_model.json")
        else:
            joblib.dump(model, root / f"{name}.joblib")
    return models, baseline, timings


def reload_all(root):
    models = {
        name: joblib.load(root / f"{name}.joblib")
        for name in ("SPC", "GlobalIF", "ContextIF", "PCA", "Logistic", "RF")
    }
    models["M2"] = core.load_artifacts(root / "model_artifacts.joblib")
    xgb = XGBClassifier(n_jobs=1)
    xgb.load_model(root / "xgboost_model.json")
    models["XGBoost"] = xgb
    return models


def predict(name, model, rows):
    """Return per-measurement decisions or per-window probabilities. NaN = unsupported."""
    out = rows[["sid", "wid", "ts", "onset", "y", "kind"]].copy()
    out["score"] = np.nan
    out["pred"] = np.nan
    if name in SUP:
        out["score"] = predict_windows(rows, model, FEATURES).anomaly_score
    elif name == "M2":
        sd = m2_scores(rows, model)
        known = sd[~sd.novel]
        out.loc[known.index, "pred"] = (known.f_pt | known.f_ew).astype(float)
        out = out.join(sd[["f_pt", "f_ew", "f_m3", "novel", "ewma", "zload", "m3"]])
        out["state"] = rows.state
    else:
        groups = (
            rows.groupby(["tool", "band"]) if name == "ContextIF" else [(None, rows)]
        )
        for key, g in groups:
            if key is not None and key not in model:
                continue
            fitted, threshold = model[key] if key is not None else model
            score = distance(name, fitted, g) / threshold
            if not np.isfinite(score).all():
                raise ValueError(f"Non-finite score: {name}")
            out.loc[g.index, "score"] = score
            out.loc[g.index, "pred"] = (score > 1).astype(float)
    return out
