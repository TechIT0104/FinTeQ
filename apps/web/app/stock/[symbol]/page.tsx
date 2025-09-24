"use client"
import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function StockDetail() {
  const params = useParams();
  const symbol = decodeURIComponent((params?.symbol as string) || '')
  const [data, setData] = useState<any[]>([])
  const [label, setLabel] = useState<any>(null)
  const [forecast, setForecast] = useState<any[]>([])
  const [loadingForecast, setLoadingForecast] = useState(false)

  useEffect(() => {
    if (!symbol) return
    const run = async () => {
      const h = await fetch(`${API_URL}/api/stocks/history?symbol=${symbol}&range=3mo`).then(r => r.json())
      setData((h.points || []).map((p: any) => ({ date: p.date, close: p.close })))
      setLoadingForecast(true)
      try {
        const p = await fetch(`${API_URL}/api/stocks/predict?symbol=${symbol}&horizon_days=14&range=3mo`).then(r=>r.json())
        setForecast((p.forecast || []).map((x:any)=>({ date: x.date, close: x.close })))
      } finally {
        setLoadingForecast(false)
      }
      const rec = await fetch(`${API_URL}/api/recommendations`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ symbols: [symbol] })}).then(r => r.json())
      setLabel(rec.results?.[0])
    }
    run()
  }, [symbol])

  return (
    <div className="space-y-4">
      <h2 className="text-lg font-medium">{symbol}</h2>
      <div className="text-sm text-white/70">{label?.label} · conf {label?.confidence ?? '—'}</div>
      <div className="rounded-xl border border-white/10 p-4 bg-white/5">
        <div className="h-60">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data}>
              <XAxis dataKey="date" hide />
              <YAxis hide domain={['auto', 'auto']} />
              <Tooltip contentStyle={{ background: '#111827', border: '1px solid rgba(255,255,255,0.1)' }} />
              <Line type="monotone" dataKey="close" stroke="#60a5fa" strokeWidth={2} dot={false} />
              {forecast.length>0 && (
                <Line type="monotone" data={forecast} dataKey="close" stroke="#f59e0b" strokeDasharray="4 3" strokeWidth={2} dot={false} />
              )}
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="mt-2 flex items-center gap-4 text-xs text-white/60">
          <div className="flex items-center gap-1"><span className="inline-block w-3 h-0.5 bg-blue-400"/> History</div>
          <div className="flex items-center gap-1"><span className="inline-block w-3 h-0.5 bg-amber-400" style={{borderBottom: '1px dashed #f59e0b'}}/> Forecast</div>
          {loadingForecast && <span className="animate-pulse">Predicting…</span>}
        </div>
      </div>
      <p className="text-xs text-white/50">Why this label? Coming soon: SHAP top 3 features and plain-language explanation.</p>
    </div>
  )
}
