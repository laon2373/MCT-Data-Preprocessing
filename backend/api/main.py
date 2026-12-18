import shutil
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from backend.inference.m2.pipeline import analyze_uploaded_file as analyze_m2_uploaded
from backend.services.m2_response import _build_m2_response_zip
from backend.services.xgb_response import analyze_log

app = FastAPI(
    title="MCT 예지보전 통합 AI API",
    version="1.0.0",
)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "message": "MCT Predictive Maintenance Unified API is running",
        "models": {
            "m2": "ready",
            "xgboost": "ready",
        },
        "endpoints": {
            "m2": "/predict/m2",
            "xgboost": "/predict",
        },
    }


@app.post("/predict/m2")
def predict_m2(file: UploadFile = File(...)):
    """
    .log / .zip을 받아 M2* batch 분석을 수행한다.

    Streamlit → FastAPI → 공통 전처리 → M2* → 결과 ZIP → Streamlit
    """
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="파일명이 없습니다.",
        )

    suffix = Path(file.filename).suffix.lower()

    if suffix not in {".log", ".zip"}:
        raise HTTPException(
            status_code=400,
            detail="M2* 분석은 .log 또는 .zip만 지원합니다.",
        )

    try:
        file_bytes = file.file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="업로드 파일이 비어 있습니다.",
            )

        result = analyze_m2_uploaded(
            file.filename,
            file_bytes,
        )

        result_zip = _build_m2_response_zip(result)

        return FileResponse(
            result_zip,
            media_type="application/zip",
            filename="m2_analysis_result.zip",
            background=BackgroundTask(lambda: result_zip.unlink(missing_ok=True)),
        )

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"M2* 분석 중 오류가 발생했습니다: {exc}",
        )

    finally:
        file.file.close()


# =========================================================
# MCT LOG 추론
# =========================================================


@app.post("/predict")
def predict_log(file: UploadFile = File(...)):

    # -----------------------------------------------------
    # 1. 파일 확인
    # -----------------------------------------------------

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="파일명이 없습니다.",
        )

    suffix = Path(file.filename).suffix.lower()

    if suffix != ".log":
        raise HTTPException(
            status_code=400,
            detail=".log 파일만 업로드할 수 있습니다.",
        )

    temp_path = None

    try:
        # -------------------------------------------------
        # 2. 업로드 파일 임시 저장
        # -------------------------------------------------

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".log",
        ) as temp_file:
            temp_path = Path(temp_file.name)
            shutil.copyfileobj(file.file, temp_file)

        return analyze_log(temp_path, file.filename)

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=(f"분석 중 오류가 발생했습니다: {str(e)}"),
        )

    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()

        file.file.close()
