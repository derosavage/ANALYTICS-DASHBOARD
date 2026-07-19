import pandas as pd
import numpy as np
from scipy import stats

def calculate_risk_reward_scatter(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns:
        return {}
    result = []
    for i, row in df.iterrows():
        pnl = row['pnl']
        risk = abs(pnl) if pnl < 0 else 0
        result.append({
            'trade_num': i + 1,
            'pnl': round(float(pnl), 2),
            'risk': round(float(risk), 2),
            'is_win': bool(pnl > 0),
            'timestamp': str(row['timestamp']) if 'timestamp' in df.columns else '',
            'symbol': str(row.get('symbol', '')),
        })
    return {'scatter_data': result}

def calculate_win_loss_pie(df: pd.DataFrame) -> dict:
    if df.empty or 'pnl' not in df.columns:
        return {}
    pnl = df['pnl'].values
    wins = int((pnl > 0).sum())
    losses = int((pnl < 0).sum())
    breakeven = int((pnl == 0).sum())
    return {
        'wins': wins,
        'losses': losses,
        'breakeven': breakeven,
        'total': len(pnl),
        'win_pct': round(wins / len(pnl) * 100, 2) if len(pnl) > 0 else 0,
        'loss_pct': round(losses / len(pnl) * 100, 2) if len(pnl) > 0 else 0,
    }

def calculate_trade_timeline(df: pd.DataFrame) -> list:
    if df.empty or 'pnl' not in df.columns:
        return []
    result = []
    for i, row in df.iterrows():
        entry = {
            'trade_num': i + 1,
            'type': 'entry',
            'price': round(float(row.get('entry_price', 0)), 2) if 'entry_price' in df.columns else 0,
            'timestamp': str(row['timestamp']) if 'timestamp' in df.columns else '',
            'pnl': round(float(row['pnl']), 2),
            'symbol': str(row.get('symbol', '')),
        }
        exit_p = {
            'trade_num': i + 1,
            'type': 'exit',
            'price': round(float(row.get('exit_price', 0)), 2) if 'exit_price' in df.columns else 0,
            'timestamp': str(row['exit_time']) if 'exit_time' in df.columns else (str(row['timestamp']) if 'timestamp' in df.columns else ''),
            'pnl': round(float(row['pnl']), 2),
            'symbol': str(row.get('symbol', '')),
        }
        result.append(entry)
        result.append(exit_p)
    return result
