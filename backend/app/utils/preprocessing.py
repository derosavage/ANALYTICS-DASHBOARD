import pandas as pd
import numpy as np
from io import StringIO
from typing import Optional, Dict, Any
from datetime import datetime
import re

COLUMN_ALIASES = {
    'timestamp': ['timestamp', 'date', 'time', 'datetime', 'open_time', 'closetime', 'close_time', 'entry_time', 'exit_time', 'trade_date', 'opened', 'closed', 'created_at'],
    'symbol': ['symbol', 'pair', 'instrument', 'asset', 'ticker', 'market', 'coin', 'token', 'product', 'name'],
    'side': ['side', 'direction', 'type', 'order_type', 'position', 'signal', 'action', 'trade_type', 'buysell', 'buy_sell'],
    'entry_price': ['entry_price', 'entryprice', 'entry', 'open_price', 'openprice', 'open', 'buy_price', 'buyprice'],
    'exit_price': ['exit_price', 'exitprice', 'exit', 'close_price', 'closeprice', 'close', 'sell_price', 'sellprice'],
    'quantity': ['quantity', 'qty', 'size', 'volume', 'amount', 'lots', 'shares', 'contracts', 'units', 'position_size', 'positionsize'],
    'pnl': ['pnl', 'profit', 'loss', 'net_pnl', 'netprofit', 'net_profit', 'realized_pnl', 'pl', 'p&l', 'result', 'return', 'outcome'],
    'pnl_pct': ['pnl_pct', 'pnl%', 'return_pct', 'return%', 'roi', 'roi_pct', 'profit_pct', 'profit%', 'percent', 'percentage'],
    'strategy': ['strategy', 'strategies', 'setup', 'system', 'model', 'algorithm', 'bot', 'tag', 'category', 'group', 'pattern'],
    'holding_time': ['holding_time', 'holdingtime', 'hold_time', 'holdtime', 'duration', 'period', 'holding_period', 'bars_held', 'days_held', 'hours_held', 'minutes_held'],
    'fee': ['fee', 'fees', 'commission', 'commissions', 'cost', 'slippage', 'spread', 'trading_cost'],
}

def detect_columns(df: pd.DataFrame) -> Dict[str, str]:
    detected = {}
    df_cols_lower = {c: str(c).lower().strip() for c in df.columns}
    for std_name, aliases in COLUMN_ALIASES.items():
        for col_orig, col_lower in df_cols_lower.items():
            if col_lower in aliases or any(a in col_lower for a in aliases):
                detected[std_name] = col_orig
                break
    return detected

def load_file(file_path: str, file_type: str) -> pd.DataFrame:
    if file_type == 'csv':
        df = pd.read_csv(file_path)
    elif file_type == 'xlsx':
        df = pd.read_excel(file_path, engine='openpyxl')
    elif file_type == 'json':
        df = pd.read_json(file_path)
    elif file_type == 'parquet':
        df = pd.read_parquet(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_type}")
    return df

def load_file_from_bytes(content: bytes, filename: str) -> pd.DataFrame:
    ext = filename.split('.')[-1].lower()
    if ext == 'csv':
        return pd.read_csv(StringIO(content.decode('utf-8', errors='replace')))
    elif ext in ('xlsx', 'xls'):
        import io
        return pd.read_excel(io.BytesIO(content), engine='openpyxl')
    elif ext == 'json':
        return pd.read_json(StringIO(content.decode('utf-8', errors='replace')))
    elif ext == 'parquet':
        import io
        return pd.read_parquet(io.BytesIO(content))
    else:
        raise ValueError(f"Unsupported file extension: {ext}")

def normalize_dataframe(df: pd.DataFrame, mapping: Optional[Dict[str, str]] = None) -> pd.DataFrame:
    df = df.copy()
    if mapping:
        for std_col, orig_col in mapping.items():
            if orig_col in df.columns:
                df = df.rename(columns={orig_col: std_col})

    detected = detect_columns(df)
    for std_col, orig_col in detected.items():
        if orig_col in df.columns and std_col not in df.columns:
            df = df.rename(columns={orig_col: std_col})

    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
        df = df.dropna(subset=['timestamp'])
        df = df.sort_values('timestamp').reset_index(drop=True)

    if 'entry_time' in df.columns:
        df['entry_time'] = pd.to_datetime(df['entry_time'], errors='coerce')
    if 'exit_time' in df.columns:
        df['exit_time'] = pd.to_datetime(df['exit_time'], errors='coerce')

    for col in ['pnl', 'entry_price', 'exit_price', 'quantity', 'fee', 'pnl_pct']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    if 'side' in df.columns:
        df['side'] = df['side'].astype(str).str.lower().str.strip()
        df['side'] = df['side'].map({
            'buy': 'long', 'long': 'long', 'b': 'long', '1': 'long',
            'sell': 'short', 'short': 'short', 's': 'short', '-1': 'short'
        }).fillna(df['side'])

    if 'symbol' in df.columns:
        df['symbol'] = df['symbol'].astype(str).str.strip().str.upper()

    if 'strategy' in df.columns:
        df['strategy'] = df['strategy'].astype(str).str.strip()

    if 'holding_time' not in df.columns and 'entry_time' in df.columns and 'exit_time' in df.columns:
        df['holding_time'] = (df['exit_time'] - df['entry_time']).dt.total_seconds() / 3600

    if 'pnl' not in df.columns and 'entry_price' in df.columns and 'exit_price' in df.columns and 'quantity' in df.columns:
        df['pnl'] = df.apply(
            lambda r: (r['exit_price'] - r['entry_price']) * r['quantity'] * (1 if r.get('side') == 'long' else -1),
            axis=1
        )

    return df

def validate_trades(df: pd.DataFrame) -> Dict[str, Any]:
    issues = []
    if 'pnl' not in df.columns:
        issues.append("No PnL column found or derivable")
    if df.empty:
        issues.append("DataFrame is empty after processing")
    if 'timestamp' not in df.columns:
        issues.append("No timestamp column found")
    if len(df) < 5:
        issues.append(f"Only {len(df)} trades - results may be unreliable")
    return {
        'valid': len(issues) == 0,
        'issues': issues,
        'row_count': len(df),
        'columns_present': [c for c in ['timestamp', 'symbol', 'side', 'pnl', 'entry_price', 'exit_price', 'quantity', 'strategy', 'holding_time', 'fee'] if c in df.columns]
    }
