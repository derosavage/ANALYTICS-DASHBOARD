import { ChartWrapper } from './ChartWrapper'
import { formatPercent } from '@/lib/utils'

interface DrawdownChartProps {
  chartData: { x: string[]; y: number[]; type: string; name: string; fill?: string }
  drawdownMetrics?: Record<string, any>
}

export function DrawdownChart({ chartData, drawdownMetrics }: DrawdownChartProps) {
  if (!chartData || !chartData.x || !chartData.y) return null

  return (
    <ChartWrapper
      title="Drawdown"
      className="col-span-2 lg:col-span-2"
      plotData={{
        x: chartData.x,
        y: chartData.y,
        type: 'scatter',
        mode: 'lines',
        name: 'Drawdown',
        line: { color: '#ef4444', width: 2 },
        fill: 'tozeroy',
        fillcolor: 'rgba(239, 68, 68, 0.15)',
      }}
      plotLayout={{
        yaxis: { title: 'Drawdown (%)', tickformat: '.1f' },
        xaxis: { showgrid: false },
      }}
    >
      {drawdownMetrics && (
        <div className="grid grid-cols-3 gap-2 mb-2">
          <div className="text-center">
            <div className="text-xs text-muted-foreground">Max DD</div>
            <div className="text-sm font-bold text-red-400">{formatPercent(drawdownMetrics.max_drawdown_pct || 0)}</div>
          </div>
          <div className="text-center">
            <div className="text-xs text-muted-foreground">Avg DD</div>
            <div className="text-sm font-bold text-yellow-400">{formatPercent(drawdownMetrics.avg_drawdown_pct || 0)}</div>
          </div>
          <div className="text-center">
            <div className="text-xs text-muted-foreground">Recovery</div>
            <div className="text-sm font-bold text-foreground">{(drawdownMetrics.avg_recovery_hours || 0).toFixed(1)}h</div>
          </div>
        </div>
      )}
    </ChartWrapper>
  )
}
