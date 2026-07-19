import pandas as pd
import numpy as np
from typing import Optional


def run_monte_carlo(
    df: pd.DataFrame,
    num_simulations: int = 1000,
    risk_free_rate: float = 0.02,
    confidence_levels: list = [0.95, 0.99],
) -> dict:
    if df.empty or 'pnl' not in df.columns:
        return {'error': 'No PnL data available'}

    pnl = df['pnl'].values
    starting_balance = float(df['starting_balance'].iloc[0]) if 'starting_balance' in df.columns else 10000.0

    np.random.seed(42)
    n_trades = len(pnl)

    simulated_equities = []
    final_equities = []
    max_drawdowns = []
    all_time_highs = []

    for _ in range(num_simulations):
        shuffled = np.random.permutation(pnl)
        equity = starting_balance + np.cumsum(shuffled)
        simulated_equities.append(equity)

        final_equities.append(equity[-1])

        peak = np.maximum.accumulate(equity)
        dd = (equity - peak) / peak * 100
        max_drawdowns.append(np.min(dd))
        all_time_highs.append(peak)

    final_equities = np.array(final_equities)
    max_drawdowns = np.array(max_drawdowns)

    mean_final = np.mean(final_equities)
    median_final = np.median(final_equities)
    std_final = np.std(final_equities)

    sorted_eq = np.sort(final_equities)
    var_95 = sorted_eq[int(len(sorted_eq) * 0.05)]
    var_99 = sorted_eq[int(len(sorted_eq) * 0.01)]

    survival_prob = np.mean(final_equities >= starting_balance) * 100

    dd_sorted = np.sort(max_drawdowns)
    expected_dd = np.mean(max_drawdowns)
    dd_var_95 = dd_sorted[int(len(dd_sorted) * 0.05)]
    worst_case_dd = np.min(max_drawdowns)

    percentiles = [5, 10, 25, 50, 75, 90, 95]
    equity_percentiles = {}
    for p in percentiles:
        equity_percentiles[f'p{p}'] = []

    for i in range(n_trades):
        values_at_step = [sim[i] for sim in simulated_equities if i < len(sim)]
        if values_at_step:
            for p in percentiles:
                equity_percentiles[f'p{p}'].append(float(np.percentile(values_at_step, p)))

    hist, bin_edges = np.histogram(final_equities, bins=30)
    distribution = []
    for i in range(len(hist)):
        distribution.append({
            'bin_start': round(float(bin_edges[i]), 2),
            'bin_end': round(float(bin_edges[i + 1]), 2),
            'count': int(hist[i]),
        })

    dd_hist, dd_bin_edges = np.histogram(max_drawdowns, bins=20)
    dd_distribution = []
    for i in range(len(dd_hist)):
        dd_distribution.append({
            'bin_start': round(float(dd_bin_edges[i]), 2),
            'bin_end': round(float(dd_bin_edges[i + 1]), 2),
            'count': int(dd_hist[i]),
        })

    return {
        'num_simulations': num_simulations,
        'starting_balance': round(starting_balance, 2),
        'mean_final_equity': round(float(mean_final), 2),
        'median_final_equity': round(float(median_final), 2),
        'std_final_equity': round(float(std_final), 2),
        'var_95': round(float(var_95), 2),
        'var_99': round(float(var_99), 2),
        'survival_probability': round(float(survival_prob), 2),
        'expected_drawdown_pct': round(float(abs(expected_dd)), 2),
        'worst_drawdown_pct': round(float(abs(worst_case_dd)), 2),
        'drawdown_var_95': round(float(abs(dd_var_95)), 2),
        'equity_percentiles': equity_percentiles,
        'final_equity_distribution': distribution,
        'drawdown_distribution': dd_distribution,
    }
