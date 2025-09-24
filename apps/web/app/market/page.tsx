"use client"
import { useMemo } from 'react'
import useSWR from 'swr'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const fetcher = (url: string) => fetch(url).then(r => {
  if (!r.ok) throw new Error('Network error')
  return r.json()
})

type Index = { symbol: string; name: string; last: number; change_pct: number }
type Mover = { symbol: string; name?: string | null; last: number; change_pct: number; spark: number[] }

function Spark({ data }: { data: number[] }) {
  const path = useMemo(() => {
    if (!data?.length) return ''
    const w = 80, h = 28
    const min = Math.min(...data), max = Math.max(...data)
    const scaleX = (i: number) => (i / (data.length - 1)) * w
    const scaleY = (v: number) => h - (max === min ? h/2 : ((v - min) / (max - min)) * h)
    return data.map((v,i) => `${i===0?'M':'L'} ${scaleX(i)},${scaleY(v)}`).join(' ')
  }, [data])
  return (
    <svg viewBox="0 0 80 28" width="80" height="28" className="opacity-80"><path d={path} stroke="#60a5fa" fill="none" strokeWidth="2"/></svg>
  )
}

export default function MarketPage() {
  const { data: summary, error, isLoading } = useSWR<{ indices: Index[]; gainers: Mover[]; losers: Mover[] }>(`${API_URL}/api/market/summary`, fetcher, { revalidateOnFocus: false, dedupingInterval: 60_000 })
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Market</h1>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <div className="rounded-xl border border-white/10 bg-white/5 p-5">
          <h3 className="font-medium">Indices</h3>
          <ul className="mt-3 space-y-2 text-sm">
            {isLoading && <li className="animate-pulse text-white/60">Loading…</li>}
            {error && <li className="text-rose-400">Failed to load</li>}
            {summary?.indices?.map((i: Index) => (
              <li key={i.symbol} className="flex items-center justify-between"><span>{i.name}</span><span className={i.change_pct>=0?"text-emerald-400":"text-rose-400"}>{i.last.toFixed(2)} ({i.change_pct.toFixed(2)}%)</span></li>
            ))}
          </ul>
        </div>
        <div className="rounded-xl border border-white/10 bg-white/5 p-5">
          <h3 className="font-medium">Top Gainers</h3>
          <ul className="mt-3 space-y-3 text-sm">
            {isLoading && <li className="animate-pulse text-white/60">Loading…</li>}
            {error && <li className="text-rose-400">Failed to load</li>}
            {summary?.gainers?.map((m: Mover) => (
              <li key={m.symbol} className="flex items-center justify-between gap-2"><div className="min-w-0">{m.symbol}</div><Spark data={m.spark}/><div className="text-emerald-400">{m.change_pct.toFixed(2)}%</div></li>
            ))}
          </ul>
        </div>
        <div className="rounded-xl border border-white/10 bg-white/5 p-5">
          <h3 className="font-medium">Top Losers</h3>
          <ul className="mt-3 space-y-3 text-sm">
            {isLoading && <li className="animate-pulse text-white/60">Loading…</li>}
            {error && <li className="text-rose-400">Failed to load</li>}
            {summary?.losers?.map((m: Mover) => (
              <li key={m.symbol} className="flex items-center justify-between gap-2"><div className="min-w-0">{m.symbol}</div><Spark data={m.spark}/><div className="text-rose-400">{m.change_pct.toFixed(2)}%</div></li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  )
}
