import { ChartWrapper } from './ChartWrapper'
import { useMemo } from 'react'

interface TradeTimelineProps {
  data: any[]
}

export function TradeTimeline({ data }: TradeTimelineProps) {
  const chartData = useMemo(() => {
    if (!data || data.length === 0) return null
    const entries = data.filter((d: any) => d.type === 'entry')
    const exits = data.filter((d: any) => d.type === 'exit')
    return {
      entries: {
        x: entries.map((d: any) => d.trade_num),
        y: entries.map((d: any) => d.price),
        mode: 'markers',
        name: 'Entry',
        marker: { color: '#22c55e', size: 8, symbol: 'triangle-up' },
      },
      exits: {
        x: exits.map((d: any) => d.trade_num),
        y: exits.map((d: any) => d.price),
        mode: 'markers',
        name: 'Exit',
        marker: { color: '#ef4444', size: 8, symbol: 'triangle-down' },
      },
    }
  }, [data])

  if (!chartData) return null

  return (
    <ChartWrapper
      title="Trade Timeline"
      className="col-span-2"
      plotData={[chartData.entries, chartData.exits]}
      plotLayout={{
        yaxis: { title: 'Price ($)' },
        xaxis: { title: 'Trade #' },
        hovermode: 'closest',
      }}
    />
  )
}
