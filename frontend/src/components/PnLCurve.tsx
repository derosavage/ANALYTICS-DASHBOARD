import { ChartWrapper } from './ChartWrapper'

interface PnLCurveProps {
  data: { x: string[]; y: number[]; type: string; name: string }
}

export function PnLCurve({ data }: PnLCurveProps) {
  if (!data || !data.x || !data.y) return null

  return (
    <ChartWrapper
      title="PnL Curve"
      className="col-span-2 lg:col-span-3"
      plotData={{
        x: data.x,
        y: data.y,
        type: 'scatter',
        mode: 'lines',
        name: 'Cumulative PnL',
        line: { color: '#22c55e', width: 2 },
        fill: 'tozeroy',
        fillcolor: 'rgba(34, 197, 94, 0.1)',
      }}
      plotLayout={{
        yaxis: { title: 'Cumulative PnL ($)' },
        xaxis: { showgrid: false },
      }}
    />
  )
}
