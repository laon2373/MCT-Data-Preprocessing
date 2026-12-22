"""Reload only the specified synthetic run via the production inference entry points."""

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def verify(root):
    output = Path(__file__).resolve().parents[2] / "output"
    if root.parent != output.resolve() or not (root / "checks.json").is_file():
        raise ValueError("Use a verified local synthetic experiment under output/")
    directory = (root / "models").resolve()
    os.environ["MCT_MODELS_DIR"] = str(directory)
    os.environ["MCT_M2_MODEL"] = str(directory / "model_artifacts.joblib")
    from backend.inference.m2 import pipeline as m2
    from backend.inference.xgboost import pipeline as xgb

    from .dataset import FEATURES, write_json

    if (
        xgb.MODEL_PATH.parent != directory
        or m2.ARTIFACT_PATH != directory / "model_artifacts.joblib"
    ):
        raise RuntimeError("Unexpected model path")
    expected = pd.read_csv(
        root / "validation_features.csv", float_precision="round_trip"
    )
    samples = pd.read_csv(
        root / "validation_M2_samples.csv", float_precision="round_trip"
    )
    sessions = pd.read_csv(root / "sessions.csv")
    results = []
    for group in ["normal", "anomaly"]:
        item = sessions[sessions.path.str.startswith(f"validation/{group}/")].iloc[0]
        path = root / "data" / item.path
        score = xgb.run_inference(path)["results"]
        target = expected[expected.sid == item.session_id]
        cols = FEATURES + ["anomaly_score"]
        if not np.allclose(score[cols], target[cols], rtol=1e-10, atol=1e-10):
            raise ValueError("XGBoost serving mismatch")
        raw = m2.analyze_uploaded_file(path.name, path.read_bytes())["df"].set_index(
            "ts"
        )
        truth = samples[samples.sid == item.session_id].copy()
        actual = raw.loc[pd.to_datetime(truth.ts)]
        known = truth.pred.notna().to_numpy()
        if not np.array_equal(known, actual.state.eq("steady") & ~actual.novel):
            raise ValueError("M2 support mismatch")
        if not np.allclose(
            actual[["zload", "ewma", "m3"]],
            truth[["zload", "ewma", "m3"]],
            equal_nan=True,
        ):
            raise ValueError("M2 serving scores mismatch")
        for col in ["f_pt", "f_ew", "f_m3"]:
            if not np.array_equal(
                actual[col].to_numpy()[known], truth[col].to_numpy()[known]
            ):
                raise ValueError(f"M2 {col} mismatch")
        results.append(
            {
                "group": group,
                "session": item.session_id,
                "windows": len(score),
                "measurements": len(raw),
                "score_min": float(score.anomaly_score.min()),
                "score_max": float(score.anomaly_score.max()),
                "m2_supported": int(known.sum()),
                "m2_alarms": int((actual.f_pt | actual.f_ew).sum()),
            }
        )
    if not (root / "serving.json").exists():
        write_json(root / "serving.json", results)
    print(results)


if __name__ == "__main__":
    verify(Path(sys.argv[1]).resolve())
