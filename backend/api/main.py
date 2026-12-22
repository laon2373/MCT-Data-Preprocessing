import logging
import os
import shutil
import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from starlette.background import BackgroundTask

from backend.config import GUIDE
from backend.inference.m2.pipeline import analyze_uploaded_file as analyze_m2_uploaded
from backend.preprocessing.errors import UploadInputError
from backend.services.experiment import check_model
from backend.services.m2_response import _build_m2_response_zip
from backend.services.xgb_response import analyze_log

app = FastAPI(
    title="MCT 예지보전 통합 AI API",
    version="1.0.0",
)


@app.get("/health")
def health_check():
    models = {
        name: "ready" if check_model(name) is not None else "unavailable"
        for name in ("m2", "xgboost")
    }
    ready = all(value == "ready" for value in models.values())
    return JSONResponse(
        {
            "instance": os.getenv("MCT_API_INSTANCE"),
            "status": "ok" if ready else "not_ready",
            "message": "Synthetic models ready" if ready else GUIDE,
            "models": models,
            "endpoints": {"m2": "/predict/m2", "xgboost": "/predict"},
        },
        status_code=200 if ready else 503,
    )


def require_model(name):
    policy = check_model(name)
    if policy is None:
        raise HTTPException(status_code=503, detail=GUIDE)
    return policy


@app.post("/predict/m2")
def predict_m2(file: Annotated[UploadFile, File()]):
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

        require_model("m2")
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

    except UploadInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except HTTPException:
        raise

    except Exception:
        logging.getLogger(__name__).exception("Log analysis failed")
        raise HTTPException(
            status_code=500,
            detail="로그 분석 실패. 파일 내용과 서버 기록을 확인하세요.",
        )

    finally:
        file.file.close()


# =========================================================
# MCT LOG 추론
# =========================================================


@app.post("/predict")
def predict_log(file: Annotated[UploadFile, File()]):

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
            if temp_file.tell() == 0:
                raise UploadInputError("업로드 파일이 비어 있습니다.")

        policy = require_model("xgboost")
        return {**analyze_log(temp_path, file.filename), "score_policy": policy}

    except UploadInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except HTTPException:
        raise

    except Exception:
        logging.getLogger(__name__).exception("Log analysis failed")
        raise HTTPException(
            status_code=500,
            detail="로그 분석 실패. 파일 내용과 서버 기록을 확인하세요.",
        )

    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()

        file.file.close()
