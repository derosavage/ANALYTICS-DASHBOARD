import { ChartWrapper } from './ChartWrapper'

interface HoldingTimeChartProps {
  data: { x: string[]; y: number[]; type: string; name: string }
}

export function HoldingTimeChart({ data }: HoldingTimeChartProps) {
  if (!data || !data.x || !data.y) return null

  return (
    <ChartWrapper
      title="Holding Time Distribution"
      className="col-span-2"
      plotData={{
        x: data.x,
        y: data.y,
        type: 'bar',
        marker: { color: '#06b6d4', line: { width: 0.5, color: '#1e293b' } },
      }}
      plotLayout={{
        yaxis: { title: 'Trades' },
        xaxis: { title: 'Holding Time', tickangle: -45 },
      }}
    />
  )
}
