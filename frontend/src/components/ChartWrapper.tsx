import React from 'react'
import Plot from 'react-plotly.js'
import { cn } from '@/lib/utils'

interface ChartWrapperProps {
  title: string
  className?: string
  children?: React.ReactNode
  plotData?: any
  plotLayout?: any
  plotConfig?: any
}

export function ChartWrapper({ title, className, children, plotData, plotLayout, plotConfig }: ChartWrapperProps) {
  const defaultLayout: any = {
    paper_bgcolor: 'rgba(0,0,0,0)',
    plot_bgcolor: 'rgba(0,0,0,0)',
    font: { color: '#94a3b8', size: 10 },
    xaxis: { gridcolor: '#1e293b', zerolinecolor: '#334155', color: '#94a3b8' },
    yaxis: { gridcolor: '#1e293b', zerolinecolor: '#334155', color: '#94a3b8' },
    margin: { l: 50, r: 20, t: 20, b: 50 },
    hovermode: 'closest',
    ...plotLayout,
  }

  const defaultConfig: any = {
    responsive: true,
    displayModeBar: true,
    modeBarButtonsToRemove: ['lasso2d', 'select2d'],
    displaylogo: false,
    scrollZoom: true,
    toImageButtonOptions: {
      format: 'png',
      filename: `${title.toLowerCase().replace(/\s+/g, '_')}`,
      height: 600,
      width: 1200,
    },
    ...plotConfig,
  }

  return (
    <div className={cn("bg-card border border-border rounded-lg p-4", className)}>
      <h3 className="text-sm font-semibold text-foreground mb-3">{title}</h3>
      {plotData ? (
        <Plot
          data={Array.isArray(plotData) ? plotData : [plotData]}
          layout={defaultLayout}
          config={defaultConfig}
          style={{ width: '100%', height: '100%' }}
          useResizeHandler
        />
      ) : children}
    </div>
  )
}
