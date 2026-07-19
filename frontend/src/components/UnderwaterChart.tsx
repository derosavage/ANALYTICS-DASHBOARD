import { ChartWrapper } from './ChartWrapper'

interface UnderwaterChartProps {
  data: { x: string[]; y: number[]; type: string; name: string; fill?: string }
}

export function UnderwaterChart({ data }: UnderwaterChartProps) {
  if (!data || !data.x || !data.y) return null

  return (
    <ChartWrapper
      title="Underwater Chart"
      className="col-span-2"
      plotData={{
        x: data.x,
        y: data.y,
        type: 'scatter',
        mode: 'lines',
        name: 'Underwater',
        line: { color: '#f97316', width: 2 },
        fill: 'tozeroy',
        fillcolor: 'rgba(249, 115, 22, 0.15)',
      }}
      plotLayout={{
        yaxis: { title: 'Drawdown (%)', tickformat: '.1f', range: [Math.min(...data.y) - 2, 2] },
        xaxis: { showgrid: false },
      }}
    />
  )
}
