import pandas as pd
import numpy as np
from scipy import stats

def calculate_expectancy(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns:
        return {}
    pnl = df['pnl'].values
    num_trades = len(pnl)
    wins = pnl[pnl > 0]
    losses = pnl[pnl < 0]
    num_wins = len(wins)
    num_losses = len(losses)

    win_rate = num_wins / num_trades if num_trades > 0 else 0
    loss_rate = num_losses / num_trades if num_trades > 0 else 0
    avg_win = float(wins.mean()) if num_wins > 0 else 0
    avg_loss = float(abs(losses.mean())) if num_losses > 0 else 0

    expectancy = (win_rate * avg_win) - (loss_rate * avg_loss)
    expectancy_ratio = expectancy / avg_loss if avg_loss > 0 else 999999.0

    return {
        'expectancy': round(float(expectancy), 2),
        'expectancy_ratio': round(float(expectancy_ratio), 2),
        'avg_win': round(avg_win, 2),
        'avg_loss': round(avg_loss, 2),
        'win_rate': round(win_rate * 100, 2),
        'loss_rate': round(loss_rate * 100, 2),
    }

def calculate_consecutive_streaks(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns:
        return {}
    pnl = df['pnl'].values
    win_streak = 0
    loss_streak = 0
    max_win_streak = 0
    max_loss_streak = 0
    current_win_streak = 0
    current_loss_streak = 0

    streaks = []

    for p in pnl:
        if p > 0:
            current_win_streak += 1
            current_loss_streak = 0
            if current_win_streak > max_win_streak:
                max_win_streak = current_win_streak
        elif p < 0:
            current_loss_streak += 1
            current_win_streak = 0
            if current_loss_streak > max_loss_streak:
                max_loss_streak = current_loss_streak
        else:
            if current_win_streak > 0:
                streaks.append({'type': 'win', 'length': current_win_streak})
            if current_loss_streak > 0:
                streaks.append({'type': 'loss', 'length': current_loss_streak})
            current_win_streak = 0
            current_loss_streak = 0

    if current_win_streak > 0:
        streaks.append({'type': 'win', 'length': current_win_streak})
    if current_loss_streak > 0:
        streaks.append({'type': 'loss', 'length': current_loss_streak})

    return {
        'max_winning_streak': max_win_streak,
        'max_losing_streak': max_loss_streak,
        'streaks': streaks,
    }

def calculate_trade_distribution(df: pd.DataFrame, bins: int = 30) -> dict:
    if df.empty or 'pnl' not in df.columns:
        return {}
    pnl = df['pnl'].values
    hist, bin_edges = np.histogram(pnl, bins=bins)
    distribution = []
    for i in range(len(hist)):
        distribution.append({
            'bin_start': round(float(bin_edges[i]), 2),
            'bin_end': round(float(bin_edges[i + 1]), 2),
            'count': int(hist[i]),
            'is_win': bin_edges[i] >= 0,
        })
    return {
        'distribution': distribution,
        'min_pnl': round(float(pnl.min()), 2),
        'max_pnl': round(float(pnl.max()), 2),
        'mean_pnl': round(float(pnl.mean()), 2),
        'median_pnl': round(float(np.median(pnl)), 2),
        'std_pnl': round(float(pnl.std()), 2),
        'skewness': round(float(stats.skew(pnl)), 3) if len(pnl) > 2 else 0,
        'kurtosis': round(float(stats.kurtosis(pnl)), 3) if len(pnl) > 2 else 0,
    }
