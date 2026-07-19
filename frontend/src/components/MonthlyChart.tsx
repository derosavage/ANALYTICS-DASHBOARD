import { ChartWrapper } from './ChartWrapper'

interface MonthlyChartProps {
  data: { x: string[]; y: number[]; type: string; name: string }
}

export function MonthlyChart({ data }: MonthlyChartProps) {
  if (!data || !data.x || !data.y) return null

  const colors = data.y.map((v: number) => v >= 0 ? '#22c55e' : '#ef4444')

  return (
    <ChartWrapper
      title="Profit by Month"
      className="col-span-2"
      plotData={{
        x: data.x,
        y: data.y,
        type: 'bar',
        marker: {
          color: colors,
          line: { width: 0.5, color: '#1e293b' },
        },
      }}
      plotLayout={{
        yaxis: { title: 'Profit ($)' },
        xaxis: { tickangle: -45 },
      }}
    />
  )
}
