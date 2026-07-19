import { ChartWrapper } from './ChartWrapper'

interface WinLossPieProps {
  data: { labels: string[]; values: number[]; type: string; name: string }
}

export function WinLossPie({ data }: WinLossPieProps) {
  if (!data || !data.labels || !data.values) return null

  return (
    <ChartWrapper
      title="Win / Loss"
      className="col-span-1"
      plotData={{
        labels: data.labels,
        values: data.values,
        type: 'pie',
        marker: { colors: ['#22c55e', '#ef4444'] },
        textinfo: 'label+percent',
        textposition: 'outside',
        hole: 0.4,
      }}
      plotLayout={{
        showlegend: false,
        margin: { l: 20, r: 20, t: 10, b: 20 },
      }}
    />
  )
}
