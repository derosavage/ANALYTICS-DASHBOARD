interface ConsecutiveStreaksProps {
  data: Record<string, any>
}

export function ConsecutiveStreaks({ data }: ConsecutiveStreaksProps) {
  if (!data) return null

  return (
    <div className="bg-card border border-border rounded-lg p-4">
      <h3 className="text-sm font-semibold text-foreground mb-3">Consecutive Streaks</h3>
      <div className="grid grid-cols-2 gap-4">
        <div>
          <div className="text-xs text-muted-foreground mb-1">Longest Winning Streak</div>
          <div className="flex items-center gap-2">
            <div className="h-4 bg-green-500/30 rounded" style={{ width: `${Math.min((data.max_winning_streak || 0) * 10, 100)}%` }} />
            <span className="text-sm font-bold text-green-400">{data.max_winning_streak || 0}</span>
          </div>
        </div>
        <div>
          <div className="text-xs text-muted-foreground mb-1">Longest Losing Streak</div>
          <div className="flex items-center gap-2">
            <div className="h-4 bg-red-500/30 rounded" style={{ width: `${Math.min((data.max_losing_streak || 0) * 10, 100)}%` }} />
            <span className="text-sm font-bold text-red-400">{data.max_losing_streak || 0}</span>
          </div>
        </div>
      </div>
      {data.streaks && data.streaks.length > 0 && (
        <div className="mt-3 max-h-32 overflow-y-auto">
          <div className="text-xs text-muted-foreground mb-1">Streak History</div>
          <div className="flex flex-wrap gap-1">
            {data.streaks.slice(-30).map((s: any, i: number) => (
              <div
                key={i}
                className={`text-xs px-1.5 py-0.5 rounded ${s.type === 'win' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}
                title={`${s.length} ${s.type} streak`}
              >
                {s.length}{s.type === 'win' ? 'W' : 'L'}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
