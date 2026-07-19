import React from 'react'
import { TrendingUp, TrendingDown, DollarSign, Percent, BarChart3, Activity, Shield, Target } from 'lucide-react'
import { formatCurrency, formatPercent, formatNumber } from '@/lib/utils'

interface MetricCardProps {
  title: string
  value: string
  icon: React.ReactNode
  positive?: boolean
  negative?: boolean
}

function MetricCard({ title, value, icon, positive, negative }: MetricCardProps) {
  return (
    <div className="bg-card border border-border rounded-lg p-4 hover:shadow-lg transition-shadow">
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs font-medium text-muted-foreground uppercase tracking-wider">{title}</span>
        <span className={`${positive ? 'text-green-500' : negative ? 'text-red-500' : 'text-muted-foreground'}`}>
          {icon}
        </span>
      </div>
      <div className={`text-xl font-bold ${positive ? 'text-green-400' : negative ? 'text-red-400' : 'text-foreground'}`}>
        {value}
      </div>
    </div>
  )
}

interface MetricCardsProps {
  metrics: Record<string, any>
}

export function MetricCards({ metrics }: MetricCardsProps) {
  if (!metrics || !metrics.performance) return null

  const p = metrics.performance

  const cards = [
    { title: 'Starting Balance', value: formatCurrency(p.starting_balance || 0), icon: <DollarSign size={16} /> },
    { title: 'Ending Balance', value: formatCurrency(p.ending_balance || 0), icon: <DollarSign size={16} />, positive: (p.net_profit || 0) >= 0 },
    { title: 'Net Profit', value: formatCurrency(p.net_profit || 0), icon: <TrendingUp size={16} />, positive: (p.net_profit || 0) >= 0, negative: (p.net_profit || 0) < 0 },
    { title: 'ROI', value: formatPercent(p.roi_pct || 0), icon: <Percent size={16} />, positive: (p.roi_pct || 0) >= 0, negative: (p.roi_pct || 0) < 0 },
    { title: 'Win Rate', value: formatPercent(p.win_rate || 0), icon: <Activity size={16} />, positive: (p.win_rate || 0) >= 50, negative: (p.win_rate || 0) < 50 },
    { title: 'Profit Factor', value: formatNumber(p.profit_factor || 0, 2), icon: <BarChart3 size={16} />, positive: (p.profit_factor || 0) >= 1.5, negative: (p.profit_factor || 0) < 1 },
    { title: 'Sharpe Ratio', value: formatNumber(metrics.sharpe?.sharpe_ratio || metrics.sharpe_ratio || 0, 2), icon: <Shield size={16} />, positive: (metrics.sharpe?.sharpe_ratio || 0) >= 1, negative: (metrics.sharpe?.sharpe_ratio || 0) < 0.5 },
    { title: 'Sortino', value: formatNumber(metrics.sharpe?.sortino_ratio || 0, 2), icon: <Target size={16} />, positive: (metrics.sharpe?.sortino_ratio || 0) >= 1, negative: (metrics.sharpe?.sortino_ratio || 0) < 0.5 },
    { title: 'Max Drawdown', value: formatPercent(metrics.drawdown?.max_drawdown_pct || 0), icon: <TrendingDown size={16} />, negative: true },
    { title: 'Avg Win', value: formatCurrency(p.avg_win || 0), icon: <TrendingUp size={16} />, positive: true },
    { title: 'Avg Loss', value: formatCurrency(p.avg_loss || 0), icon: <TrendingDown size={16} />, negative: true },
    { title: 'Risk/Reward', value: `${formatNumber(p.risk_reward || 0, 2)}:1`, icon: <BarChart3 size={16} />, positive: (p.risk_reward || 0) >= 2 },
    { title: 'Trades', value: formatNumber(p.num_trades || 0, 0), icon: <Activity size={16} /> },
    { title: 'Avg Trade', value: formatCurrency(p.avg_trade || 0), icon: <DollarSign size={16} />, positive: (p.avg_trade || 0) >= 0, negative: (p.avg_trade || 0) < 0 },
    { title: 'Expectancy', value: formatCurrency(metrics.expectancy?.expectancy || 0), icon: <Target size={16} />, positive: (metrics.expectancy?.expectancy || 0) >= 0, negative: (metrics.expectancy?.expectancy || 0) < 0 },
    { title: 'Largest Win', value: formatCurrency(p.largest_win || 0), icon: <TrendingUp size={16} />, positive: true },
    { title: 'Largest Loss', value: formatCurrency(p.largest_loss || 0), icon: <TrendingDown size={16} />, negative: true },
  ]

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6 gap-3">
      {cards.map((card) => (
        <MetricCard key={card.title} {...card} />
      ))}
    </div>
  )
}
