import { ChartWrapper } from './ChartWrapper'

interface HourPerformanceProps {
  data: { x: string[]; y: number[]; type: string; name: string }
}

export function HourPerformance({ data }: HourPerformanceProps) {
  if (!data || !data.x || !data.y) return null

  const colors = data.y.map((v: number) => v >= 0 ? '#22c55e' : '#ef4444')

  return (
    <ChartWrapper
      title="Hour of Day Performance"
      className="col-span-2"
      plotData={{
        x: data.x,
        y: data.y,
        type: 'bar',
        marker: { color: colors, line: { width: 0.5, color: '#1e293b' } },
      }}
      plotLayout={{
        yaxis: { title: 'Profit ($)' },
        xaxis: { title: 'Hour (UTC)', tickangle: 0 },
      }}
    />
  )
}
