"""Public inference uses one locally trained synthetic run."""

import json
import logging
import math

import pandas as pd

from backend import config as cfg


def settings():
    config, selection = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in (cfg.CONFIG, cfg.SELECTION)
    ]
    if len(config["cycles"]) != 3 or not isinstance(config["seed"], int):
        raise ValueError("합성 실험 설정 오류")
    return config, selection


def score_policy(selection):
    threshold = float(selection["supervised"]["XGBoost"])
    if not 0 <= threshold <= 1:
        raise ValueError("XGBoost 임계값 오류")
    df = pd.read_csv(cfg.VALIDATION, usecols=["y", "supported", "anomaly_score"])
    scores = df.loc[df.y.eq(0) & df.supported.eq(True), "anomaly_score"]
    if scores.empty or not scores.between(0, 1).all():
        raise ValueError("Validation 정상 점수 오류")
    return {
        "threshold": threshold,
        "p95": float(scores.quantile(0.95)),
        "p99": float(scores.quantile(0.99)),
    }


def check_model(name):
    try:
        config, selection = settings()
        if name == "m2":
            from backend.inference.m2 import pipeline_core as core

            art = core.load_artifacts(cfg.ARTIFACT_PATH)
            stats = art["stats"]
            if (
                art["meta"]["device"] != "synthetic"
                or not stats["ctx"]
                or not stats["tool"]
            ):
                raise ValueError("합성 정상 기준 오류")
            for entry in [
                stats["glob"],
                *stats["ctx"].values(),
                *stats["tool"].values(),
            ]:
                load, feed = entry
                for center, scale in (load, feed):
                    if (
                        not math.isfinite(center)
                        or not math.isfinite(scale)
                        or scale <= 0
                    ):
                        raise ValueError("M2* 정상 기준 오류")
            for key in ("thr_z", "thr_ew", "thr_m3"):
                value = art["thr"][key]
                if (
                    not math.isfinite(value)
                    or value != selection["reference"]["M2"][key]
                ):
                    raise ValueError("M2* 임계값 불일치")
            art["if3"].score_samples(
                pd.DataFrame([[0.0] * len(core.CF)], columns=core.CF)
            )
            return {}
        from backend.inference.xgboost.features import _validate_baseline
        from backend.inference.xgboost.pipeline import load_model_artifacts

        _, columns, baseline = load_model_artifacts()
        if columns != config["features"] or _validate_baseline(baseline).dropna().empty:
            raise ValueError("XGBoost Feature 또는 정상 기준 오류")
        return score_policy(selection)
    except Exception:
        logging.getLogger(__name__).exception("Synthetic model unavailable: %s", name)
        return None
