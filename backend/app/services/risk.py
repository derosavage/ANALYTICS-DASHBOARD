import pandas as pd
import numpy as np
from typing import Optional


def calculate_var(returns: np.ndarray, confidence: float = 0.95) -> float:
    if len(returns) == 0:
        return 0.0
    return round(float(np.percentile(returns, (1 - confidence) * 100)), 2)


def calculate_cvar(returns: np.ndarray, confidence: float = 0.95) -> float:
    if len(returns) == 0:
        return 0.0
    var = np.percentile(returns, (1 - confidence) * 100)
    cvar = returns[returns <= var].mean()
    return round(float(cvar), 2)


def calculate_risk_metrics(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns:
        return {}
    pnl = df['pnl'].values
    returns = pnl / abs(pnl).max() if abs(pnl).max() > 0 else pnl

    var_95 = calculate_var(returns, 0.95)
    var_99 = calculate_var(returns, 0.99)
    cvar_95 = calculate_cvar(returns, 0.95)
    cvar_99 = calculate_cvar(returns, 0.99)

    downside = returns[returns < 0]
    upside = returns[returns > 0]

    downside_std = float(np.std(downside, ddof=1)) if len(downside) > 1 else 0
    upside_std = float(np.std(upside, ddof=1)) if len(upside) > 1 else 0

    if downside_std > 0:
        gain_loss_ratio = upside_std / downside_std if downside_std > 0 else 0
    else:
        gain_loss_ratio = 999999.0 if len(upside) > 0 else 0

    return {
        'var_95': var_95,
        'var_99': var_99,
        'cvar_95': cvar_95,
        'cvar_99': cvar_99,
        'downside_std': round(downside_std, 4),
        'upside_std': round(upside_std, 4),
        'gain_loss_ratio': round(float(gain_loss_ratio), 3),
        'skewness': round(float(pd.Series(pnl).skew()), 3),
        'kurtosis': round(float(pd.Series(pnl).kurtosis()), 3),
    }
