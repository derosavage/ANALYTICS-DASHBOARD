import { ChartWrapper } from './ChartWrapper'

interface TradeHistogramProps {
  data: { x: string[]; y: number[]; type: string; name: string; marker_colors?: string[] }
}

export function TradeHistogram({ data }: TradeHistogramProps) {
  if (!data || !data.x || !data.y) return null

  return (
    <ChartWrapper
      title="Trade Distribution"
      className="col-span-2"
      plotData={{
        x: data.x,
        y: data.y,
        type: 'bar',
        marker: {
          color: data.marker_colors || '#3b82f6',
          line: { width: 0.5, color: '#1e293b' },
        },
      }}
      plotLayout={{
        yaxis: { title: 'Trades' },
        xaxis: { title: 'PnL Range', tickangle: -45 },
        barmode: 'overlay',
      }}
    />
  )
}
