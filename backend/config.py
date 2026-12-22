import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT = (PROJECT_ROOT / "output").resolve()
_override = os.getenv("MCT_MODELS_DIR")
_default = Path(_override).resolve().parent if _override else OUTPUT / "phase4"
RUN_DIR = Path(os.getenv("MCT_RUN_DIR", _default)).resolve()
MODELS_DIR = Path(_override or RUN_DIR / "models").resolve()
ARTIFACT_PATH = Path(
    os.getenv("MCT_M2_MODEL", MODELS_DIR / "model_artifacts.joblib")
).resolve()
if (
    RUN_DIR.parent != OUTPUT
    or MODELS_DIR != RUN_DIR / "models"
    or ARTIFACT_PATH != MODELS_DIR / "model_artifacts.joblib"
):
    raise ValueError(
        "합성 실험 output/<run>/models 경로만 지원합니다. MCT 경로 설정을 확인하세요."
    )

DATA_DIR = RUN_DIR / "data"
DEMO = DATA_DIR / "test" / "anomaly.zip"
CONFIG = RUN_DIR / "config.json"
SELECTION = RUN_DIR / "selection.json"
VALIDATION = RUN_DIR / "validation_features.csv"
STRESS = RUN_DIR / "stress"
TRAIN = f"python scripts/train_synthetic_models.py --run {RUN_DIR.name} --seed 42 --cycles 16 8 8"
GUIDE = f"합성 실험을 확인하세요. 최초 생성은 {TRAIN} (기존 폴더가 있으면 새 이름으로 생성하고 MCT_RUN_DIR 지정)."
API_HOST = "127.0.0.1"
API_PORT = 8000
API_BASE = f"http://{API_HOST}:{API_PORT}"
