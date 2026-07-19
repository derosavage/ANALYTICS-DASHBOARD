import pandas as pd
import numpy as np

def calculate_drawdowns(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns:
        return {}

    starting_balance = float(df['starting_balance'].iloc[0]) if 'starting_balance' in df.columns else 10000.0
    df = df.copy()
    df['equity'] = starting_balance + df['pnl'].cumsum()
    df['peak'] = df['equity'].cummax()
    df['drawdown'] = df['equity'] - df['peak']
    df['drawdown_pct'] = (df['drawdown'] / df['peak']) * 100

    max_dd = float(df['drawdown_pct'].min())
    max_dd_value = float(df['drawdown'].min())

    avg_dd = float(df.loc[df['drawdown'] < 0, 'drawdown_pct'].mean()) if (df['drawdown'] < 0).any() else 0

    dd_series = []
    current_start = None
    for i, row in df.iterrows():
        if row['drawdown'] < 0 and current_start is None:
            current_start = row['timestamp'] if 'timestamp' in df.columns else i
        elif row['drawdown'] >= 0 and current_start is not None:
            recovery_time = (row['timestamp'] - current_start).total_seconds() / 3600 if 'timestamp' in df.columns else 1
            dd_series.append({
                'start': str(current_start),
                'end': str(row['timestamp']) if 'timestamp' in df.columns else str(i),
                'recovery_hours': round(float(recovery_time), 2),
                'max_drawdown_pct': round(float(df.loc[i, 'drawdown_pct']), 2),
            })
            current_start = None

    avg_recovery = np.mean([d['recovery_hours'] for d in dd_series]) if dd_series else 0
    max_recovery = max([d['recovery_hours'] for d in dd_series]) if dd_series else 0

    drawdown_curve = []
    for i, row in df.iterrows():
        drawdown_curve.append({
            'timestamp': str(row['timestamp']) if 'timestamp' in df.columns else str(i),
            'drawdown_pct': round(float(row['drawdown_pct']), 2),
            'equity': round(float(row['equity']), 2),
            'peak': round(float(row['peak']), 2),
        })

    return {
        'max_drawdown_pct': round(abs(max_dd), 2),
        'max_drawdown_value': round(abs(max_dd_value), 2),
        'avg_drawdown_pct': round(abs(avg_dd), 2),
        'num_drawdown_periods': len(dd_series),
        'avg_recovery_hours': round(float(avg_recovery), 2),
        'max_recovery_hours': round(float(max_recovery), 2),
        'drawdown_curve': drawdown_curve,
        'drawdown_periods': dd_series,
    }

def calculate_underwater_chart(df: pd.DataFrame) -> list:
    if df.empty or 'pnl' not in df.columns:
        return []
    starting_balance = float(df['starting_balance'].iloc[0]) if 'starting_balance' in df.columns else 10000.0
    df = df.copy()
    df['equity'] = starting_balance + df['pnl'].cumsum()
    df['peak'] = df['equity'].cummax()
    df['underwater'] = ((df['equity'] - df['peak']) / df['peak']) * 100
    result = []
    for i, row in df.iterrows():
        result.append({
            'timestamp': str(row['timestamp']) if 'timestamp' in df.columns else str(i),
            'underwater_pct': round(float(row['underwater']), 2),
        })
    return result
