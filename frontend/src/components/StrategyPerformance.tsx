import { ChartWrapper } from './ChartWrapper'

interface StrategyPerformanceProps {
  data: { x: string[]; y: number[]; type: string; name: string }
}

export function StrategyPerformance({ data }: StrategyPerformanceProps) {
  if (!data || !data.x || !data.y) return null

  return (
    <ChartWrapper
      title="Profit by Strategy"
      className="col-span-2"
      plotData={{
        x: data.x,
        y: data.y,
        type: 'bar',
        marker: { color: '#f59e0b', line: { width: 0.5, color: '#1e293b' } },
      }}
      plotLayout={{
        yaxis: { title: 'Profit ($)' },
        xaxis: { title: 'Strategy', tickangle: -30 },
      }}
    />
  )
}
