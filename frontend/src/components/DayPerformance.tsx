import { ChartWrapper } from './ChartWrapper'

interface DayPerformanceProps {
  data: { x: string[]; y: number[]; type: string; name: string }
}

export function DayPerformance({ data }: DayPerformanceProps) {
  if (!data || !data.x || !data.y) return null

  const colors = data.y.map((v: number) => v >= 0 ? '#22c55e' : '#ef4444')

  return (
    <ChartWrapper
      title="Day of Week Performance"
      className="col-span-2"
      plotData={{
        x: data.x,
        y: data.y,
        type: 'bar',
        marker: { color: colors, line: { width: 0.5, color: '#1e293b' } },
      }}
      plotLayout={{
        yaxis: { title: 'Profit ($)' },
        xaxis: { title: 'Day' },
      }}
    />
  )
}
