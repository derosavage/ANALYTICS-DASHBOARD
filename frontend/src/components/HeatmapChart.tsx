import { ChartWrapper } from './ChartWrapper'
import { useMemo } from 'react'

interface HeatmapChartProps {
  data: Record<string, any>
}

export function HeatmapChart({ data }: HeatmapChartProps) {
  const hourDayData = useMemo(() => {
    if (!data?.hour_day || data.hour_day.length === 0) return null
    const dayOrder: string[] = data.day_order || ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    const allDays: string[] = [...new Set(data.hour_day.map((d: any) => d.day_name as string))] as string[]

    const dayNameToIndex = (name: string) => {
      const idx = dayOrder.indexOf(name)
      return idx === -1 ? 999 : idx
    }

    const days = allDays.sort((a: string, b: string) => dayNameToIndex(a) - dayNameToIndex(b))
    const hours: number[] = [...new Set(data.hour_day.map((d: any) => d.hour as number))].sort((a: any, b: any) => Number(a) - Number(b)) as number[]

    const z = days.map((day: string) =>
      hours.map((hour: number) => {
        const match = data.hour_day.find((d: any) => d.day_name === day && Number(d.hour) === hour)
        return match ? match.total_pnl : 0
      })
    )

    return {
      z,
      x: hours.map((h: number) => `${h}:00`),
      y: days,
    }
  }, [data])

  if (!hourDayData) return null

  const maxVal = Math.max(...hourDayData.z.flat().map(Math.abs), 1)

  return (
    <ChartWrapper
      title="Heatmap (Day x Hour)"
      className="col-span-2 lg:col-span-3"
      plotData={{
        z: hourDayData.z,
        x: hourDayData.x,
        y: hourDayData.y,
        type: 'heatmap',
        colorscale: [
          [0, '#7f1d1d'],
          [0.25, '#dc2626'],
          [0.45, '#fca5a5'],
          [0.5, '#1e293b'],
          [0.55, '#86efac'],
          [0.75, '#22c55e'],
          [1, '#166534'],
        ],
        zmin: -maxVal,
        zmax: maxVal,
        hoverongaps: false,
      }}
      plotLayout={{
        yaxis: { title: 'Day' },
        xaxis: { title: 'Hour' },
        margin: { l: 80, r: 20, t: 10, b: 60 },
      }}
    />
  )
}
