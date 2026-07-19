import math
import numpy as np
from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from ..models.trade import AnalysisResponse
from ..services.analytics import run_full_analysis
from ..services.charts import prepare_chart_data
from ..services.montecarlo import run_monte_carlo
from ..services.risk import calculate_risk_metrics
from ..api.upload import sessions


def _sanitize(obj):
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_sanitize(v) for v in obj]
    elif isinstance(obj, (np.floating, float)):
        try:
            val = float(obj)
            return None if (math.isnan(val) or math.isinf(val)) else round(val, 6)
        except (ValueError, OverflowError):
            return None
    elif isinstance(obj, (np.integer, np.bool_)):
        return int(obj) if isinstance(obj, np.integer) else bool(obj)
    elif isinstance(obj, np.ndarray):
        return _sanitize(obj.tolist())
    return obj

router = APIRouter(prefix="/api", tags=["analysis"])


@router.get("/analysis/{session_id}", response_model=AnalysisResponse)
async def get_analysis(
    session_id: str,
    run_mc: bool = Query(True, description="Run Monte Carlo simulation"),
    mc_simulations: int = Query(1000, description="Number of Monte Carlo simulations"),
):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    df = sessions[session_id]['df']

    if df.empty:
        raise HTTPException(status_code=400, detail="No data in session")

    try:
        analysis = run_full_analysis(df)
        charts = prepare_chart_data(analysis)

        risk_metrics = calculate_risk_metrics(df)
        analysis['risk_metrics'] = risk_metrics
        charts['risk_metrics'] = risk_metrics

        if run_mc:
            mc = run_monte_carlo(df, num_simulations=mc_simulations)
            mc = _sanitize(mc)
            analysis['monte_carlo'] = mc
            charts['monte_carlo'] = mc

        return AnalysisResponse(
            session_id=session_id,
            metrics=_sanitize(analysis),
            charts=_sanitize(charts),
        )
    except Exception as e:
        import traceback
        err_detail = f"{type(e).__name__}: {str(e)}"
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=err_detail)


@router.get("/analysis/{session_id}/montecarlo")
async def get_monte_carlo(
    session_id: str,
    simulations: int = Query(1000, description="Number of simulations"),
):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    df = sessions[session_id]['df']
    try:
        mc = run_monte_carlo(df, num_simulations=simulations)
        return {'session_id': session_id, 'monte_carlo': mc}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Monte Carlo failed: {str(e)}")


@router.get("/analysis/{session_id}/risk")
async def get_risk_analysis(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    df = sessions[session_id]['df']
    try:
        risk = calculate_risk_metrics(df)
        return {'session_id': session_id, 'risk_metrics': risk}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Risk analysis failed: {str(e)}")
