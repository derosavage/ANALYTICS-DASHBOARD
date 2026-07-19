import pandas as pd
import numpy as np
from scipy import stats

def calculate_sharpe_ratio(returns: np.ndarray, risk_free_rate: float = 0.02, periods_per_year: int = 365) -> float:
    if len(returns) < 2 or np.std(returns) == 0:
        return 0.0
    excess_returns = returns - (risk_free_rate / periods_per_year)
    sharpe = np.mean(excess_returns) / np.std(returns, ddof=1)
    sharpe_annualized = sharpe * np.sqrt(periods_per_year)
    return round(float(sharpe_annualized), 3)

def calculate_sortino_ratio(returns: np.ndarray, risk_free_rate: float = 0.02, periods_per_year: int = 365) -> float:
    if len(returns) < 2:
        return 0.0
    excess_returns = returns - (risk_free_rate / periods_per_year)
    downside = returns[returns < 0]
    if len(downside) == 0 or np.std(downside, ddof=1) == 0:
        return 999999.0 if np.mean(excess_returns) > 0 else 0.0
    downside_std = np.std(downside, ddof=1)
    sortino = np.mean(excess_returns) / downside_std
    sortino_annualized = sortino * np.sqrt(periods_per_year)
    return round(float(sortino_annualized), 3)

def calculate_calmar_ratio(returns: np.ndarray, max_drawdown_pct: float) -> float:
    if max_drawdown_pct == 0:
        return 0.0
    total_return = np.sum(returns)
    calmar = (total_return / len(returns)) / (max_drawdown_pct / 100)
    return round(float(calmar), 3)

def calculate_rolling_sharpe(df: pd.DataFrame, window: int = 30) -> list:
    if df.empty or 'pnl' not in df.columns:
        return []
    pnl = df['pnl'].values
    if len(pnl) < window:
        return []
    rolling = []
    for i in range(window, len(pnl) + 1):
        window_returns = pnl[i - window:i]
        sharpe = calculate_sharpe_ratio(window_returns, periods_per_year=window)
        rolling.append({
            'index': i,
            'sharpe': sharpe,
            'timestamp': str(df['timestamp'].iloc[i - 1]) if 'timestamp' in df.columns else str(i),
        })
    return rolling

def calculate_sharpe_metrics(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns:
        return {}
    returns = df['pnl'].values
    drawdown_info = {}
    return {
        'sharpe_ratio': calculate_sharpe_ratio(returns),
        'sortino_ratio': calculate_sortino_ratio(returns),
        'rolling_sharpe': calculate_rolling_sharpe(df),
    }
