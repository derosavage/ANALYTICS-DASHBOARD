import { ChartWrapper } from './ChartWrapper'

interface RollingSharpeProps {
  data: { x: string[]; y: number[]; type: string; name: string }
}

export function RollingSharpe({ data }: RollingSharpeProps) {
  if (!data || !data.x || !data.y) return null

  return (
    <ChartWrapper
      title="Rolling Sharpe Ratio"
      className="col-span-2"
      plotData={{
        x: data.x,
        y: data.y,
        type: 'scatter',
        mode: 'lines',
        name: 'Sharpe',
        line: { color: '#8b5cf6', width: 2 },
        fill: 'tozeroy',
        fillcolor: 'rgba(139, 92, 246, 0.1)',
      }}
      plotLayout={{
        yaxis: { title: 'Sharpe Ratio' },
        xaxis: { title: 'Time' },
        shapes: [
          { type: 'line', y0: 1, y1: 1, x0: 0, x1: 1, xref: 'paper', line: { color: '#22c55e', width: 1, dash: 'dash' } },
          { type: 'line', y0: 0, y1: 0, x0: 0, x1: 1, xref: 'paper', line: { color: '#94a3b8', width: 1 } },
        ],
      }}
    />
  )
}
