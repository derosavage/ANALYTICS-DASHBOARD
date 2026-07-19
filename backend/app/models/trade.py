from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class Trade(BaseModel):
    timestamp: Optional[datetime] = None
    symbol: Optional[str] = None
    side: Optional[str] = None
    entry_price: Optional[float] = None
    exit_price: Optional[float] = None
    quantity: Optional[float] = None
    pnl: Optional[float] = None
    pnl_pct: Optional[float] = None
    strategy: Optional[str] = None
    holding_time: Optional[float] = None
    entry_time: Optional[datetime] = None
    exit_time: Optional[datetime] = None
    fee: Optional[float] = 0.0
    tags: Optional[List[str]] = None

class UploadResponse(BaseModel):
    session_id: str
    filename: str
    rows: int
    columns: List[str]
    detected_columns: dict

class AnalysisResponse(BaseModel):
    session_id: str
    metrics: dict
    charts: dict
    error: Optional[str] = None

class ColumnMapping(BaseModel):
    timestamp: Optional[str] = None
    symbol: Optional[str] = None
    side: Optional[str] = None
    entry_price: Optional[str] = None
    exit_price: Optional[str] = None
    quantity: Optional[str] = None
    pnl: Optional[str] = None
    pnl_pct: Optional[str] = None
    strategy: Optional[str] = None
    holding_time: Optional[str] = None
    entry_time: Optional[str] = None
    exit_time: Optional[str] = None
    fee: Optional[str] = None
