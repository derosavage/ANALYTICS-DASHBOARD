import pandas as pd
import numpy as np

def calculate_hour_performance(df: pd.DataFrame) -> list:
    if df.empty or 'pnl' not in df.columns or 'timestamp' not in df.columns:
        return []
    df = df.copy()
    df['hour'] = df['timestamp'].dt.hour
    result = df.groupby('hour').agg(
        total_pnl=('pnl', 'sum'),
        num_trades=('pnl', 'count'),
        win_rate=('pnl', lambda x: (x > 0).sum() / len(x) * 100),
        avg_pnl=('pnl', 'mean'),
    ).reset_index()
    return result.to_dict('records')

def calculate_day_performance(df: pd.DataFrame) -> list:
    if df.empty or 'pnl' not in df.columns or 'timestamp' not in df.columns:
        return []
    df = df.copy()
    df['day_name'] = df['timestamp'].dt.day_name()
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    result = df.groupby('day_name').agg(
        total_pnl=('pnl', 'sum'),
        num_trades=('pnl', 'count'),
        win_rate=('pnl', lambda x: (x > 0).sum() / len(x) * 100),
        avg_pnl=('pnl', 'mean'),
    ).reset_index()
    result['day_order'] = result['day_name'].map({d: i for i, d in enumerate(day_order)})
    result = result.sort_values('day_order').drop(columns='day_order')
    return result.to_dict('records')

def calculate_holding_time_distribution(df: pd.DataFrame) -> dict:
    if df.empty or 'holding_time' not in df.columns:
        return {}
    ht = df['holding_time'].dropna().values
    if len(ht) == 0:
        return {}
    hist, bin_edges = np.histogram(ht, bins=15)
    distribution = []
    for i in range(len(hist)):
        distribution.append({
            'bin_start': round(float(bin_edges[i]), 2),
            'bin_end': round(float(bin_edges[i + 1]), 2),
            'count': int(hist[i]),
        })
    return {
        'distribution': distribution,
        'min_hours': round(float(ht.min()), 2),
        'max_hours': round(float(ht.max()), 2),
        'mean_hours': round(float(ht.mean()), 2),
        'median_hours': round(float(np.median(ht)), 2),
    }

def calculate_heatmap_data(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns or 'timestamp' not in df.columns:
        return {}
    df = df.copy()
    df['hour'] = df['timestamp'].dt.hour
    df['day_name'] = df['timestamp'].dt.day_name()
    df['month'] = df['timestamp'].dt.month_name()
    df['month_num'] = df['timestamp'].dt.month
    df['day_num'] = df['timestamp'].dt.dayofweek

    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    hour_day = df.groupby(['day_num', 'hour', 'day_name']).agg(
        total_pnl=('pnl', 'sum'),
        num_trades=('pnl', 'count'),
    ).reset_index()
    hour_day = hour_day.sort_values(['day_num', 'hour'])

    month_hour = df.groupby(['month_num', 'month', 'hour']).agg(
        total_pnl=('pnl', 'sum'),
        num_trades=('pnl', 'count'),
    ).reset_index()
    month_hour = month_hour.sort_values(['month_num', 'hour'])

    return {
        'hour_day': hour_day.to_dict('records'),
        'month_hour': month_hour.to_dict('records'),
        'day_order': day_order,
    }
