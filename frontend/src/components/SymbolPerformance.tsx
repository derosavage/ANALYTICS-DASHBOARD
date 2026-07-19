import { ChartWrapper } from './ChartWrapper'

interface SymbolPerformanceProps {
  data: { x: string[]; y: number[]; type: string; name: string }
}

export function SymbolPerformance({ data }: SymbolPerformanceProps) {
  if (!data || !data.x || !data.y) return null

  return (
    <ChartWrapper
      title="Profit by Symbol"
      className="col-span-2"
      plotData={{
        x: data.x,
        y: data.y,
        type: 'bar',
        marker: { color: '#8b5cf6', line: { width: 0.5, color: '#1e293b' } },
      }}
      plotLayout={{
        yaxis: { title: 'Profit ($)' },
        xaxis: { title: 'Symbol' },
      }}
    />
  )
}
