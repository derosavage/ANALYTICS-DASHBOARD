import { ChartWrapper } from './ChartWrapper'
import { formatCurrency, formatPercent } from '@/lib/utils'

interface MonteCarloProps {
  data: Record<string, any>
}

export function MonteCarlo({ data }: MonteCarloProps) {
  if (!data || data.error) return null

  const equityDist = data.final_equity_distribution || []
  const ddDist = data.drawdown_distribution || []
  const percentiles = data.equity_percentiles || {}

  const mcChartData = equityDist.length > 0 ? {
    x: equityDist.map((d: any) => `${d.bin_start.toFixed(0)}`),
    y: equityDist.map((d: any) => d.count),
    type: 'bar',
    name: 'Final Equity',
    marker: { color: '#8b5cf6' },
  } : null

  const ddChartData = ddDist.length > 0 ? {
    x: ddDist.map((d: any) => `${d.bin_start.toFixed(1)}%`),
    y: ddDist.map((d: any) => d.count),
    type: 'bar',
    name: 'Max Drawdown',
    marker: { color: '#ef4444' },
  } : null

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <div className="bg-card border border-border rounded-lg p-3 text-center">
          <div className="text-xs text-muted-foreground">Survival Probability</div>
          <div className="text-lg font-bold text-green-400">{data.survival_probability?.toFixed(1)}%</div>
        </div>
        <div className="bg-card border border-border rounded-lg p-3 text-center">
          <div className="text-xs text-muted-foreground">Expected Drawdown</div>
          <div className="text-lg font-bold text-yellow-400">{data.expected_drawdown_pct?.toFixed(1)}%</div>
        </div>
        <div className="bg-card border border-border rounded-lg p-3 text-center">
          <div className="text-xs text-muted-foreground">Worst Drawdown</div>
          <div className="text-lg font-bold text-red-400">{data.worst_drawdown_pct?.toFixed(1)}%</div>
        </div>
        <div className="bg-card border border-border rounded-lg p-3 text-center">
          <div className="text-xs text-muted-foreground">VaR (95%)</div>
          <div className="text-lg font-bold text-foreground">{formatCurrency(data.var_95 || 0)}</div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {mcChartData && (
          <ChartWrapper
            title="Final Equity Distribution"
            plotData={mcChartData}
            plotLayout={{
              yaxis: { title: 'Frequency' },
              xaxis: { title: 'Final Equity ($)' },
            }}
          />
        )}
        {ddChartData && (
          <ChartWrapper
            title="Drawdown Distribution"
            plotData={ddChartData}
            plotLayout={{
              yaxis: { title: 'Frequency' },
              xaxis: { title: 'Max Drawdown (%)' },
            }}
          />
        )}
      </div>

      {Object.keys(percentiles).length > 0 && (
        <ChartWrapper
          title="Equity Curve Percentiles"
          className="col-span-2"
          plotData={Object.entries(percentiles).map(([key, values]) => ({
            y: values as number[],
            type: 'scatter',
            mode: 'lines',
            name: key,
            line: {
              color: key === 'p50' ? '#3b82f6' : '#64748b',
              width: key === 'p50' ? 2 : 1,
              dash: key === 'p50' ? 'solid' : 'dash',
            },
          }))}
          plotLayout={{
            yaxis: { title: 'Equity ($)' },
            xaxis: { title: 'Trade Number' },
            showlegend: true,
          }}
        />
      )}
    </div>
  )
}
