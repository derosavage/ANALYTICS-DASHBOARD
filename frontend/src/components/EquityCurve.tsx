import { ChartWrapper } from './ChartWrapper'

interface EquityCurveProps {
  data: { x: string[]; y: number[]; type: string; name: string }
}

export function EquityCurve({ data }: EquityCurveProps) {
  if (!data || !data.x || !data.y) return null

  return (
    <ChartWrapper
      title="Equity Curve"
      className="col-span-2 lg:col-span-3"
      plotData={{
        x: data.x,
        y: data.y,
        type: 'scatter',
        mode: 'lines',
        name: 'Equity',
        line: { color: '#3b82f6', width: 2 },
        fill: 'tozeroy',
        fillcolor: 'rgba(59, 130, 246, 0.1)',
      }}
      plotLayout={{
        yaxis: { title: 'Equity ($)' },
        xaxis: { title: '', showgrid: false },
        showlegend: false,
      }}
    />
  )
}
