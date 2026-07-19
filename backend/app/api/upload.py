import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from typing import Optional

from ..utils.preprocessing import load_file_from_bytes, detect_columns, validate_trades, normalize_dataframe
from ..models.trade import UploadResponse, ColumnMapping

router = APIRouter(prefix="/api", tags=["upload"])

sessions = {}

@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    session_id = str(uuid.uuid4())
    content = await file.read()
    filename = file.filename or "unknown"

    try:
        df = load_file_from_bytes(content, filename)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {str(e)}")

    if df.empty:
        raise HTTPException(status_code=400, detail="File contains no data")

    detected = detect_columns(df)

    try:
        df_normalized = normalize_dataframe(df)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to normalize data: {str(e)}")

    validation = validate_trades(df_normalized)

    sessions[session_id] = {
        'df': df_normalized,
        'filename': filename,
        'validation': validation,
    }

    return UploadResponse(
        session_id=session_id,
        filename=filename,
        rows=len(df_normalized),
        columns=list(df.columns),
        detected_columns=detected,
    )

@router.post("/upload/{session_id}/map")
async def map_columns(session_id: str, mapping: ColumnMapping):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    df = sessions[session_id]['df']
    mapping_dict = {k: v for k, v in mapping.dict().items() if v is not None}
    try:
        df_mapped = normalize_dataframe(df, mapping_dict)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to apply mapping: {str(e)}")
    validation = validate_trades(df_mapped)
    sessions[session_id]['df'] = df_mapped
    sessions[session_id]['validation'] = validation
    return {
        'session_id': session_id,
        'rows': len(df_mapped),
        'validation': validation,
    }

@router.get("/upload/{session_id}/columns")
async def get_columns(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    df = sessions[session_id]['df']
    return {
        'session_id': session_id,
        'columns': list(df.columns),
        'dtypes': {str(k): str(v) for k, v in df.dtypes.items()},
        'sample': df.head(5).to_dict('records'),
    }
