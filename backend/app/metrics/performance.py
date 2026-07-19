import pandas as pd
import numpy as np

def calculate_performance_metrics(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns:
        return {}

    pnl = df['pnl'].values
    total_pnl = float(pnl.sum())
    num_trades = len(pnl)
    wins = pnl[pnl > 0]
    losses = pnl[pnl < 0]

    starting_balance = float(df['starting_balance'].iloc[0]) if 'starting_balance' in df.columns else _estimate_starting_balance(df)
    ending_balance = starting_balance + total_pnl

    metrics = {
        'starting_balance': round(starting_balance, 2),
        'ending_balance': round(ending_balance, 2),
        'net_profit': round(total_pnl, 2),
        'roi_pct': round((total_pnl / starting_balance) * 100, 2) if starting_balance != 0 else 0,
        'num_trades': num_trades,
        'winning_trades': int(len(wins)),
        'losing_trades': int(len(losses)),
        'win_rate': round((len(wins) / num_trades) * 100, 2) if num_trades > 0 else 0,
        'avg_win': round(float(wins.mean()), 2) if len(wins) > 0 else 0,
        'avg_loss': round(float(abs(losses.mean())), 2) if len(losses) > 0 else 0,
        'largest_win': round(float(wins.max()), 2) if len(wins) > 0 else 0,
        'largest_loss': round(float(abs(losses.min())), 2) if len(losses) > 0 else 0,
        'avg_trade': round(float(pnl.mean()), 2),
        'std_trade': round(float(pnl.std()), 2),
        'total_fees': round(float(df['fee'].sum()), 2) if 'fee' in df.columns else 0,
    }

    if len(wins) > 0 and len(losses) > 0:
        metrics['profit_factor'] = round(float(wins.sum() / abs(losses.sum())), 2) if losses.sum() != 0 else 999999.0
        metrics['risk_reward'] = round(float(wins.mean() / abs(losses.mean())), 2) if losses.mean() != 0 else 999999.0
    else:
        metrics['profit_factor'] = 999999.0 if len(wins) > 0 else 0
        metrics['risk_reward'] = 999999.0 if len(wins) > 0 else 0

    df_cum = df.copy()
    df_cum['equity'] = starting_balance + df_cum['pnl'].cumsum()
    metrics['final_equity'] = round(float(df_cum['equity'].iloc[-1]), 2)

    if 'timestamp' in df.columns and len(df) > 1:
        time_delta = (df['timestamp'].iloc[-1] - df['timestamp'].iloc[0]).total_seconds()
        years = time_delta / (365.25 * 24 * 3600)
        if years > 0:
            cagr = ((ending_balance / starting_balance) ** (1 / years) - 1) * 100
            metrics['cagr_pct'] = round(float(cagr), 2)
        else:
            metrics['cagr_pct'] = 0

    return metrics

def _estimate_starting_balance(df: pd.DataFrame) -> float:
    if 'equity' in df.columns:
        return float(df['equity'].iloc[0])
    cumsum = df['pnl'].cumsum()
    min_cum = cumsum.min()
    if min_cum < 0:
        return float(abs(min_cum) + 10000)
    return 10000.0

def calculate_rolling_returns(df: pd.DataFrame, window: int = 20) -> list:
    if df.empty or 'pnl' not in df.columns:
        return []
    pnl = df['pnl'].values
    rolling = pd.Series(pnl).rolling(window=window).sum()
    result = []
    for i, v in enumerate(rolling):
        if not np.isnan(v):
            result.append({'index': i, 'value': round(float(v), 2)})
    return result

def calculate_monthly_returns(df: pd.DataFrame) -> list:
    if df.empty or 'pnl' not in df.columns or 'timestamp' not in df.columns:
        return []
    df = df.copy()
    df['month'] = df['timestamp'].dt.to_period('M')
    monthly = df.groupby('month')['pnl'].sum().reset_index()
    monthly['month'] = monthly['month'].astype(str)
    return monthly.to_dict('records')

def calculate_symbol_performance(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns or 'symbol' not in df.columns:
        return {}
    result = df.groupby('symbol').agg(
        total_pnl=('pnl', 'sum'),
        num_trades=('pnl', 'count'),
        win_rate=('pnl', lambda x: (x > 0).sum() / len(x) * 100)
    ).reset_index()
    return result.to_dict('records')

def calculate_strategy_performance(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns or 'strategy' not in df.columns:
        return {}
    result = df.groupby('strategy').agg(
        total_pnl=('pnl', 'sum'),
        num_trades=('pnl', 'count'),
        win_rate=('pnl', lambda x: (x > 0).sum() / len(x) * 100)
    ).reset_index()
    return result.to_dict('records')

def calculate_long_short_performance(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns or 'side' not in df.columns:
        return {}
    result = {}
    for side in ['long', 'short']:
        subset = df[df['side'] == side]
        if len(subset) > 0:
            pnl = subset['pnl']
            wins = pnl[pnl > 0]
            losses = pnl[pnl < 0]
            result[side] = {
                'num_trades': len(subset),
                'total_pnl': round(float(pnl.sum()), 2),
                'win_rate': round((len(wins) / len(pnl)) * 100, 2),
                'avg_trade': round(float(pnl.mean()), 2),
                'avg_win': round(float(wins.mean()), 2) if len(wins) > 0 else 0,
                'avg_loss': round(float(abs(losses.mean())), 2) if len(losses) > 0 else 0,
            }
    return result
