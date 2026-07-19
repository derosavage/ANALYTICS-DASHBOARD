import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Loader2, AlertCircle, RefreshCw, BarChart3, Upload as UploadIcon } from 'lucide-react'
import { useDashboardStore } from '@/store/dashboardStore'
import { getAnalysis } from '@/api/client'
import { MetricCards } from '@/components/MetricCards'
import { EquityCurve } from '@/components/EquityCurve'
import { PnLCurve } from '@/components/PnLCurve'
import { DrawdownChart } from '@/components/DrawdownChart'
import { TradeHistogram } from '@/components/TradeHistogram'
import { WinLossPie } from '@/components/WinLossPie'
import { MonthlyChart } from '@/components/MonthlyChart'
import { SymbolPerformance } from '@/components/SymbolPerformance'
import { StrategyPerformance } from '@/components/StrategyPerformance'
import { LongShortPerformance } from '@/components/LongShortPerformance'
import { HoldingTimeChart } from '@/components/HoldingTimeChart'
import { HourPerformance } from '@/components/HourPerformance'
import { DayPerformance } from '@/components/DayPerformance'
import { ScatterPlot } from '@/components/ScatterPlot'
import { UnderwaterChart } from '@/components/UnderwaterChart'
import { RollingSharpe } from '@/components/RollingSharpe'
import { ConsecutiveStreaks } from '@/components/ConsecutiveStreaks'
import { HeatmapChart } from '@/components/HeatmapChart'
import { MonteCarlo } from '@/components/MonteCarlo'
import { TradeTimeline } from '@/components/TradeTimeline'
import { cn } from '@/lib/utils'

const TABS = [
  { id: 'overview', label: 'Overview' },
  { id: 'performance', label: 'Performance' },
  { id: 'risk', label: 'Risk' },
  { id: 'timing', label: 'Timing' },
  { id: 'montecarlo', label: 'Monte Carlo' },
  { id: 'distribution', label: 'Distribution' },
]

export function DashboardPage() {
  const { sessionId, analysisData, loading, setAnalysisData, setLoading, setError, error, activeTab, setActiveTab, reset } = useDashboardStore()
  const navigate = useNavigate()
  const [analyzing, setAnalyzing] = useState(false)

  useEffect(() => {
    if (!sessionId) {
      navigate('/')
      return
    }
    if (!analysisData && !analyzing) {
      fetchAnalysis()
    }
  }, [sessionId])

  const fetchAnalysis = async () => {
    if (!sessionId) return
    setAnalyzing(true)
    setLoading(true)
    try {
      const result = await getAnalysis(sessionId, true, 1000)
      setAnalysisData(result)
      setError(null)
    } catch (e: any) {
      setError(e.response?.data?.detail || e.message || 'Analysis failed')
    } finally {
      setAnalyzing(false)
      setLoading(false)
    }
  }

  if (loading && !analysisData) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-10 h-10 text-primary animate-spin mx-auto mb-4" />
          <p className="text-muted-foreground">Running comprehensive analysis...</p>
          <p className="text-xs text-muted-foreground mt-2">Calculating metrics, running Monte Carlo simulations...</p>
        </div>
      </div>
    )
  }

  if (error && !analysisData) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-center max-w-md">
          <AlertCircle className="w-12 h-12 text-red-400 mx-auto mb-4" />
          <p className="text-red-400 mb-4">{error}</p>
          <div className="flex gap-3 justify-center">
            <button onClick={fetchAnalysis} className="px-4 py-2 bg-primary text-primary-foreground rounded-lg text-sm hover:opacity-90">
              Retry
            </button>
            <button onClick={() => { reset(); navigate('/') }} className="px-4 py-2 bg-muted text-muted-foreground rounded-lg text-sm hover:opacity-90">
              Upload New File
            </button>
          </div>
        </div>
      </div>
    )
  }

  if (!analysisData || !sessionId) return null

  const { metrics, charts } = analysisData
  if (!metrics || !charts) return null

  return (
    <div className="min-h-screen bg-background">
      <header className="sticky top-0 z-50 border-b border-border bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <BarChart3 className="w-5 h-5 text-primary" />
            <h1 className="text-lg font-bold text-foreground">Trading Analytics</h1>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={fetchAnalysis}
              disabled={analyzing}
              className="flex items-center gap-2 px-3 py-1.5 text-sm bg-muted text-muted-foreground rounded-lg hover:bg-muted/80 transition-colors"
            >
              <RefreshCw className={`w-4 h-4 ${analyzing ? 'animate-spin' : ''}`} />
              Refresh
            </button>
            <button
              onClick={() => { reset(); navigate('/') }}
              className="flex items-center gap-2 px-3 py-1.5 text-sm bg-primary text-primary-foreground rounded-lg hover:opacity-90 transition-colors"
            >
              <UploadIcon className="w-4 h-4" />
              New File
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6 space-y-6">
        <div className="flex flex-wrap gap-2 border-b border-border pb-4">
          {TABS.map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={cn(
                "px-4 py-2 text-sm rounded-lg transition-all",
                activeTab === tab.id
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:text-foreground hover:bg-muted/50"
              )}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="space-y-6">
          <MetricCards metrics={metrics} />
        </div>

        {/* Overview Tab */}
        {activeTab === 'overview' && (
          <div className="grid grid-cols-1 lg:grid-cols-6 gap-4">
            <EquityCurve data={charts.equity_curve} />
            <DrawdownChart chartData={charts.drawdown} drawdownMetrics={metrics.drawdown} />
            <PnLCurve data={charts.pnl_curve} />
            <UnderwaterChart data={charts.underwater} />
            <WinLossPie data={charts.win_loss_pie} />
            <TradeHistogram data={charts.trade_distribution} />
            <ConsecutiveStreaks data={metrics.streaks} />
          </div>
        )}

        {/* Performance Tab */}
        {activeTab === 'performance' && (
          <div className="grid grid-cols-1 lg:grid-cols-6 gap-4">
            <EquityCurve data={charts.equity_curve} />
            <PnLCurve data={charts.pnl_curve} />
            <MonthlyChart data={charts.monthly_returns} />
            <RollingSharpe data={charts.rolling_sharpe} />
            <SymbolPerformance data={charts.symbol_performance} />
            <StrategyPerformance data={charts.strategy_performance} />
            <LongShortPerformance data={{
              long: metrics.long_short_performance?.long,
              short: metrics.long_short_performance?.short,
            }} />
          </div>
        )}

        {/* Risk Tab */}
        {activeTab === 'risk' && (
          <div className="grid grid-cols-1 lg:grid-cols-6 gap-4">
            <DrawdownChart chartData={charts.drawdown} drawdownMetrics={metrics.drawdown} />
            <UnderwaterChart data={charts.underwater} />
            <ScatterPlot data={charts.risk_reward_scatter} />
            <RollingSharpe data={charts.rolling_sharpe} />
            <ConsecutiveStreaks data={metrics.streaks} />
            {metrics.risk_metrics && (
              <div className="bg-card border border-border rounded-lg p-4 col-span-2">
                <h3 className="text-sm font-semibold text-foreground mb-3">Risk Metrics</h3>
                <div className="grid grid-cols-2 gap-3">
                  {[
                    { label: 'VaR (95%)', value: metrics.risk_metrics.var_95?.toFixed(2) },
                    { label: 'VaR (99%)', value: metrics.risk_metrics.var_99?.toFixed(2) },
                    { label: 'CVaR (95%)', value: metrics.risk_metrics.cvar_95?.toFixed(2) },
                    { label: 'CVaR (99%)', value: metrics.risk_metrics.cvar_99?.toFixed(2) },
                    { label: 'Downside Std', value: metrics.risk_metrics.downside_std?.toFixed(4) },
                    { label: 'Upside Std', value: metrics.risk_metrics.upside_std?.toFixed(4) },
                    { label: 'Skewness', value: metrics.risk_metrics.skewness?.toFixed(3) },
                    { label: 'Kurtosis', value: metrics.risk_metrics.kurtosis?.toFixed(3) },
                  ].map(m => (
                    <div key={m.label} className="flex justify-between items-center p-2 rounded bg-muted/20">
                      <span className="text-xs text-muted-foreground">{m.label}</span>
                      <span className="text-sm font-mono font-bold text-foreground">{m.value}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Timing Tab */}
        {activeTab === 'timing' && (
          <div className="grid grid-cols-1 lg:grid-cols-6 gap-4">
            <MonthlyChart data={charts.monthly_returns} />
            <HourPerformance data={charts.hour_performance} />
            <DayPerformance data={charts.day_performance} />
            <HoldingTimeChart data={charts.holding_time_distribution} />
            <HeatmapChart data={metrics.heatmap} />
            <TradeTimeline data={metrics.trade_timeline} />
          </div>
        )}

        {/* Monte Carlo Tab */}
        {activeTab === 'montecarlo' && (
          <MonteCarlo data={metrics.monte_carlo} />
        )}

        {/* Distribution Tab */}
        {activeTab === 'distribution' && (
          <div className="grid grid-cols-1 lg:grid-cols-6 gap-4">
            <TradeHistogram data={charts.trade_distribution} />
            <WinLossPie data={charts.win_loss_pie} />
            <ScatterPlot data={charts.risk_reward_scatter} />
            <HoldingTimeChart data={charts.holding_time_distribution} />
            <ConsecutiveStreaks data={metrics.streaks} />
            {metrics.trade_distribution && (
              <div className="bg-card border border-border rounded-lg p-4 col-span-2">
                <h3 className="text-sm font-semibold text-foreground mb-3">Distribution Stats</h3>
                <div className="grid grid-cols-2 gap-3">
                  {[
                    { label: 'Mean PnL', value: metrics.trade_distribution.mean_pnl?.toFixed(2) },
                    { label: 'Median PnL', value: metrics.trade_distribution.median_pnl?.toFixed(2) },
                    { label: 'Std Dev', value: metrics.trade_distribution.std_pnl?.toFixed(2) },
                    { label: 'Skewness', value: metrics.trade_distribution.skewness?.toFixed(3) },
                    { label: 'Kurtosis', value: metrics.trade_distribution.kurtosis?.toFixed(3) },
                    { label: 'Min PnL', value: metrics.trade_distribution.min_pnl?.toFixed(2) },
                    { label: 'Max PnL', value: metrics.trade_distribution.max_pnl?.toFixed(2) },
                    { label: 'Expectancy', value: metrics.expectancy?.expectancy?.toFixed(2) },
                  ].map(m => (
                    <div key={m.label} className="flex justify-between items-center p-2 rounded bg-muted/20">
                      <span className="text-xs text-muted-foreground">{m.label}</span>
                      <span className="text-sm font-mono font-bold text-foreground">{m.value}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  )
}
