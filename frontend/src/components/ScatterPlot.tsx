import { ChartWrapper } from './ChartWrapper'

interface ScatterPlotProps {
  data: { traces: Array<{ x: number[]; y: number[]; type: string; mode: string; name: string; marker_color?: string }> }
}

export function ScatterPlot({ data }: ScatterPlotProps) {
  if (!data || !data.traces || data.traces.length === 0) return null

  const traces = data.traces.map(t => ({
    x: t.x,
    y: t.y,
    type: 'scatter',
    mode: 'markers',
    name: t.name,
    marker: {
      color: t.marker_color || '#3b82f6',
      size: 6,
      line: { width: 0.5, color: '#1e293b' },
    },
  }))

  return (
    <ChartWrapper
      title="Risk / Reward Scatter"
      className="col-span-2"
      plotData={traces}
      plotLayout={{
        yaxis: { title: 'Profit ($)' },
        xaxis: { title: 'Risk ($)' },
        hovermode: 'closest',
      }}
    />
  )
}
