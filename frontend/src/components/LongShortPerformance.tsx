import { ChartWrapper } from './ChartWrapper'
import { formatCurrency, formatPercent } from '@/lib/utils'

interface LongShortPerformanceProps {
  data: Record<string, any>
}

export function LongShortPerformance({ data }: LongShortPerformanceProps) {
  if (!data || Object.keys(data).length === 0) return null

  const sides = ['long', 'short'].filter(s => data[s])
  if (sides.length === 0) return null

  const bars = sides.map(side => ({
    x: [side.charAt(0).toUpperCase() + side.slice(1)],
    y: [data[side].total_pnl],
    name: side.charAt(0).toUpperCase() + side.slice(1),
    marker: { color: side === 'long' ? '#22c55e' : '#ef4444' },
    type: 'bar',
  }))

  return (
    <ChartWrapper
      title="Long vs Short Performance"
      className="col-span-2"
      plotData={bars}
      plotLayout={{
        yaxis: { title: 'Profit ($)' },
        barmode: 'group',
        showlegend: false,
      }}
    >
      <div className="grid grid-cols-2 gap-4 mt-2">
        {sides.map(side => {
          const s = data[side]
          return (
            <div key={side} className="text-center p-3 rounded-lg bg-muted/30">
              <div className={`text-lg font-bold ${side === 'long' ? 'text-green-400' : 'text-red-400'}`}>
                {side.charAt(0).toUpperCase() + side.slice(1)}
              </div>
              <div className="text-xs text-muted-foreground mt-1">Win Rate: {formatPercent(s.win_rate)}</div>
              <div className="text-xs text-muted-foreground">PnL: {formatCurrency(s.total_pnl)}</div>
              <div className="text-xs text-muted-foreground">Trades: {s.num_trades}</div>
            </div>
          )
        })}
      </div>
    </ChartWrapper>
  )
}
