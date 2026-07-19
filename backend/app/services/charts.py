import pandas as pd
import numpy as np


def prepare_chart_data(analysis_result: dict) -> dict:
    charts = {}

    if 'equity_curve' in analysis_result and analysis_result['equity_curve']:
        ec = analysis_result['equity_curve']
        charts['equity_curve'] = {
            'x': [e['timestamp'] for e in ec],
            'y': [e['equity'] for e in ec],
            'type': 'scatter',
            'name': 'Equity Curve',
        }

    if 'pnl_curve' in analysis_result and analysis_result['pnl_curve']:
        pc = analysis_result['pnl_curve']
        charts['pnl_curve'] = {
            'x': [p['timestamp'] for p in pc],
            'y': [p['cumulative_pnl'] for p in pc],
            'type': 'scatter',
            'name': 'PnL Curve',
        }

    if 'drawdown' in analysis_result and analysis_result['drawdown']:
        dd = analysis_result['drawdown']
        dd_curve = dd.get('drawdown_curve', [])
        charts['drawdown'] = {
            'x': [d['timestamp'] for d in dd_curve],
            'y': [d['drawdown_pct'] for d in dd_curve],
            'type': 'scatter',
            'name': 'Drawdown',
            'fill': 'tozeroy',
        }

    if 'underwater_chart' in analysis_result and analysis_result['underwater_chart']:
        uw = analysis_result['underwater_chart']
        charts['underwater'] = {
            'x': [u['timestamp'] for u in uw],
            'y': [u['underwater_pct'] for u in uw],
            'type': 'scatter',
            'name': 'Underwater',
            'fill': 'tozeroy',
        }

    if 'trade_distribution' in analysis_result:
        td = analysis_result['trade_distribution']
        dist = td.get('distribution', [])
        charts['trade_distribution'] = {
            'x': [f"{d['bin_start']}-{d['bin_end']}" for d in dist],
            'y': [d['count'] for d in dist],
            'type': 'bar',
            'name': 'Trade Distribution',
            'marker_colors': ['#22c55e' if d['is_win'] else '#ef4444' for d in dist],
        }

    if 'win_loss_pie' in analysis_result:
        wp = analysis_result['win_loss_pie']
        charts['win_loss_pie'] = {
            'labels': ['Wins', 'Losses'],
            'values': [wp['wins'], wp['losses']],
            'type': 'pie',
            'name': 'Win/Loss',
        }

    if 'monthly_returns' in analysis_result and analysis_result['monthly_returns']:
        mr = analysis_result['monthly_returns']
        charts['monthly_returns'] = {
            'x': [m['month'] for m in mr],
            'y': [m['pnl'] for m in mr],
            'type': 'bar',
            'name': 'Monthly Returns',
        }

    if 'symbol_performance' in analysis_result and analysis_result['symbol_performance']:
        sp = analysis_result['symbol_performance']
        charts['symbol_performance'] = {
            'x': [s['symbol'] for s in sp],
            'y': [s['total_pnl'] for s in sp],
            'type': 'bar',
            'name': 'Profit by Symbol',
        }

    if 'strategy_performance' in analysis_result and analysis_result['strategy_performance']:
        strat = analysis_result['strategy_performance']
        charts['strategy_performance'] = {
            'x': [s['strategy'] for s in strat],
            'y': [s['total_pnl'] for s in strat],
            'type': 'bar',
            'name': 'Profit by Strategy',
        }

    if 'holding_time_distribution' in analysis_result:
        htd = analysis_result['holding_time_distribution']
        hdist = htd.get('distribution', [])
        charts['holding_time_distribution'] = {
            'x': [f"{d['bin_start']:.1f}-{d['bin_end']:.1f}h" for d in hdist],
            'y': [d['count'] for d in hdist],
            'type': 'bar',
            'name': 'Holding Time',
        }

    if 'hour_performance' in analysis_result and analysis_result['hour_performance']:
        hp = analysis_result['hour_performance']
        charts['hour_performance'] = {
            'x': [f"{h['hour']:02d}" for h in hp],
            'y': [h['total_pnl'] for h in hp],
            'type': 'bar',
            'name': 'Hour Performance',
        }

    if 'day_performance' in analysis_result and analysis_result['day_performance']:
        dp = analysis_result['day_performance']
        charts['day_performance'] = {
            'x': [d['day_name'] for d in dp],
            'y': [d['total_pnl'] for d in dp],
            'type': 'bar',
            'name': 'Day of Week',
        }

    if 'risk_reward_scatter' in analysis_result:
        rs = analysis_result['risk_reward_scatter']
        scatter = rs.get('scatter_data', [])
        wins_x = [s['risk'] for s in scatter if s['is_win']]
        wins_y = [s['pnl'] for s in scatter if s['is_win']]
        losses_x = [s['risk'] for s in scatter if not s['is_win']]
        losses_y = [s['pnl'] for s in scatter if not s['is_win']]
        charts['risk_reward_scatter'] = {
            'traces': [
                {'x': wins_x, 'y': wins_y, 'type': 'scatter', 'mode': 'markers', 'name': 'Wins', 'marker_color': '#22c55e'},
                {'x': losses_x, 'y': losses_y, 'type': 'scatter', 'mode': 'markers', 'name': 'Losses', 'marker_color': '#ef4444'},
            ]
        }

    if 'rolling_sharpe' in analysis_result.get('sharpe', {}):
        rs_data = analysis_result['sharpe']['rolling_sharpe']
        charts['rolling_sharpe'] = {
            'x': [r['timestamp'] for r in rs_data],
            'y': [r['sharpe'] for r in rs_data],
            'type': 'scatter',
            'name': 'Rolling Sharpe',
        }

    if 'long_short_performance' in analysis_result:
        ls = analysis_result['long_short_performance']
        for side, data in ls.items():
            charts[f'long_short_{side}'] = data

    return charts
