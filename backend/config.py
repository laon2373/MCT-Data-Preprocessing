import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = Path(os.getenv("MCT_MODELS_DIR", PROJECT_ROOT / "models"))
DATA_DIR = Path(
    os.getenv(
        "MCT_DASHBOARD_DATA",
        PROJECT_ROOT / "mct_poc_dashboard_common" / "dashboard" / "data",
    )
)
ARTIFACT_PATH = Path(os.getenv("MCT_M2_MODEL", DATA_DIR / "model_artifacts.joblib"))
API_HOST = "127.0.0.1"
API_PORT = 8000
API_BASE = f"http://{API_HOST}:{API_PORT}"
