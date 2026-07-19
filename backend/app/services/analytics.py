import math
import pandas as pd
import numpy as np
from typing import Optional, Dict, Any
from ..metrics.performance import (
    calculate_performance_metrics,
    calculate_monthly_returns,
    calculate_symbol_performance,
    calculate_strategy_performance,
    calculate_long_short_performance,
)
from ..metrics.drawdown import calculate_drawdowns, calculate_underwater_chart
from ..metrics.sharpe import calculate_sharpe_metrics
from ..metrics.expectancy import (
    calculate_expectancy,
    calculate_consecutive_streaks,
    calculate_trade_distribution,
)
from ..metrics.timing import (
    calculate_hour_performance,
    calculate_day_performance,
    calculate_holding_time_distribution,
    calculate_heatmap_data,
)
from ..metrics.distributions import (
    calculate_risk_reward_scatter,
    calculate_win_loss_pie,
    calculate_trade_timeline,
)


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


def run_full_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    if df.empty:
        return {'error': 'No data to analyze'}

    df = df.copy()

    if 'starting_balance' not in df.columns:
        estimated_balance = _estimate_starting_balance(df)
        df['starting_balance'] = estimated_balance
        df['equity'] = estimated_balance + df['pnl'].cumsum()
    else:
        df['equity'] = df['starting_balance'].iloc[0] + df['pnl'].cumsum()

    performance = calculate_performance_metrics(df)
    drawdown = calculate_drawdowns(df)
    sharpe = calculate_sharpe_metrics(df)
    expectancy = calculate_expectancy(df)
    streaks = calculate_consecutive_streaks(df)
    distribution = calculate_trade_distribution(df)
    underwater = calculate_underwater_chart(df)
    scatter = calculate_risk_reward_scatter(df)
    pie = calculate_win_loss_pie(df)
    timeline = calculate_trade_timeline(df)
    monthly = calculate_monthly_returns(df)
    symbol_perf = calculate_symbol_performance(df)
    strategy_perf = calculate_strategy_performance(df)
    long_short = calculate_long_short_performance(df)
    holding_time = calculate_holding_time_distribution(df)
    hour_perf = calculate_hour_performance(df)
    day_perf = calculate_day_performance(df)
    heatmap = calculate_heatmap_data(df)

    equity_curve = []
    for i, row in df.iterrows():
        equity_curve.append({
            'timestamp': str(row['timestamp']) if 'timestamp' in df.columns else str(i),
            'equity': round(float(row['equity']), 2),
            'pnl': round(float(row['pnl']), 2),
        })

    pnl_curve = []
    cum_pnl = 0
    for i, row in df.iterrows():
        cum_pnl += row['pnl']
        pnl_curve.append({
            'timestamp': str(row['timestamp']) if 'timestamp' in df.columns else str(i),
            'cumulative_pnl': round(float(cum_pnl), 2),
            'pnl': round(float(row['pnl']), 2),
        })

    result = {
        'performance': performance,
        'drawdown': drawdown,
        'sharpe': sharpe,
        'expectancy': expectancy,
        'streaks': streaks,
        'trade_distribution': distribution,
        'underwater_chart': underwater,
        'risk_reward_scatter': scatter,
        'win_loss_pie': pie,
        'trade_timeline': timeline,
        'equity_curve': equity_curve,
        'pnl_curve': pnl_curve,
        'monthly_returns': monthly,
        'symbol_performance': symbol_perf,
        'strategy_performance': strategy_perf,
        'long_short_performance': long_short,
        'holding_time_distribution': holding_time,
        'hour_performance': hour_perf,
        'day_performance': day_perf,
        'heatmap': heatmap,
    }
    return _sanitize(result)


def _estimate_starting_balance(df: pd.DataFrame) -> float:
    if 'equity' in df.columns:
        return float(df['equity'].iloc[0])
    cumsum = df['pnl'].cumsum()
    min_cum = cumsum.min()
    if min_cum < 0:
        return float(abs(min_cum) + 10000)
    return 10000.0
