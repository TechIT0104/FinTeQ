"use client"
import type React from 'react'
import { useEffect, useState } from 'react'
import Link from 'next/link'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, ReferenceLine, Label } from 'recharts'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const DEFAULT_SYMBOLS = ['TCS.NS', 'INFY.NS', 'RELIANCE.NS']

function useProfile() {
  const [profile, setProfile] = useState<any>(null)
  useEffect(() => {
    const raw = localStorage.getItem('ipulse_profile')
    if (raw) setProfile(JSON.parse(raw))
  }, [])
  return profile
}

export default function Dashboard() {
  const profile = useProfile()
  const [email, setEmail] = useState<string | null>(null)
  const [symbols, setSymbols] = useState<string[]>(DEFAULT_SYMBOLS)
  const [data, setData] = useState<Record<string, any[]>>({})
  const [labels, setLabels] = useState<Record<string, any>>({})
  const [newSymbol, setNewSymbol] = useState("")
  const [buys, setBuys] = useState<Record<string, number>>({})

  useEffect(() => {
    const e = localStorage.getItem('ipulse_email')
    setEmail(e)
    const braw = localStorage.getItem('ipulse_buys')
    if (braw) {
      try { setBuys(JSON.parse(braw)) } catch {}
    }
  }, [])

  useEffect(() => {
    const loadWatchlist = async () => {
      try {
        if (email) {
          const wl = await fetch(`${API_URL}/api/user/watchlist?email=${encodeURIComponent(email)}`).then(r => r.json())
          const syms: string[] = wl.symbols || []
          setSymbols(syms.length ? syms : DEFAULT_SYMBOLS)
        } else {
          setSymbols(DEFAULT_SYMBOLS)
        }
      } catch (e) {
        setSymbols(DEFAULT_SYMBOLS)
      }
    }
    loadWatchlist()
  }, [email])

  useEffect(() => {
    const fetchAll = async (): Promise<void> => {
  const entries = await Promise.all(symbols.map(async (s: string) => {
        const h = await fetch(`${API_URL}/api/stocks/history?symbol=${encodeURIComponent(s)}&range=1mo`).then(r => r.json())
        const points = (h.points || []).map((p: any) => ({ date: p.date, close: p.close }))
        return [s, points]
      }))
      setData(Object.fromEntries(entries))

      const rec = await fetch(`${API_URL}/api/recommendations`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ symbols, risk_appetite: profile?.risk || 3 })}).then(r => r.json())
      const dict: Record<string, any> = {}
      for (const r of rec.results || []) dict[r.symbol] = r
      setLabels(dict)
    }
    if (symbols.length) fetchAll().catch(console.error)
  }, [symbols, profile])

  const addToWatchlist = async (symbol: string) => {
    if (!email) { alert('Please login to manage watchlist.'); return }
    await fetch(`${API_URL}/api/user/watchlist/add`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email, symbol })})
    // refresh symbols
    const wl = await fetch(`${API_URL}/api/user/watchlist?email=${encodeURIComponent(email)}`).then(r => r.json())
    setSymbols((wl.symbols || []).length ? wl.symbols : DEFAULT_SYMBOLS)
  }

  return (
    <div className="space-y-6">
      {!email && (
        <div className="rounded-lg border border-white/10 bg-amber-500/10 text-amber-200 p-3 text-sm">
          You&apos;re browsing as a guest. Login via the top bar to save your watchlist and get personalized insights. Or start with <Link className="underline" href="/onboarding">Onboarding</Link>.
        </div>
      )}
      <h2 className="text-lg font-medium">Your dashboard</h2>
      <div className="flex items-center gap-2">
        <input value={newSymbol} onChange={(e: React.ChangeEvent<HTMLInputElement>) => setNewSymbol(e.target.value)} placeholder="Add symbol e.g. TCS.NS" className="bg-white/10 rounded px-2 py-1" />
        <button onClick={() => newSymbol && addToWatchlist(newSymbol.trim().toUpperCase())} className="px-2 py-1 rounded bg-brand-600 hover:bg-brand-700">Add</button>
      </div>
      <div className="grid gap-4 sm:grid-cols-2">
  {symbols.map((s: string) => (
          <div key={s} className="rounded-xl border border-white/10 p-4 bg-white/5">
            <div className="flex items-center justify-between mb-2">
              <Link className="font-medium" href={`/stock/${encodeURIComponent(s)}`}>{s}</Link>
              <div className="text-xs text-white/70">
                {labels[s]?.label || '—'} · conf {labels[s]?.confidence ?? '—'}
              </div>
            </div>
            <div className="h-40">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data[s] || []} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                  <XAxis dataKey="date" hide tick={{ fontSize: 10 }} />
                  <YAxis hide domain={['auto', 'auto']} />
                  <Tooltip contentStyle={{ background: '#111827', border: '1px solid rgba(255,255,255,0.1)' }} />
                  <Line type="monotone" dataKey="close" stroke="#60a5fa" strokeWidth={2} dot={false} />
                  {buys[s] && <ReferenceLine y={buys[s]} stroke="#94a3b8" strokeDasharray="4 4">
                    <Label position="insideTopRight" value={`Buy @ ${buys[s].toFixed(2)}`} fill="#94a3b8" offset={10} />
                  </ReferenceLine>}
                </LineChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-2 flex items-center justify-between text-xs">
              <div className="text-white/70">
                {(() => { const last = (data[s]||[]).at(-1)?.close; const buy = buys[s]; if (!last||!buy) return null; const pl = ((last-buy)/buy*100).toFixed(2); const cls = parseFloat(pl)>=0?'text-emerald-400':'text-rose-400'; return <span className={cls}>{pl}%</span> })()}
              </div>
              <div>
                <button onClick={() => addToWatchlist(s)} className="text-xs px-2 py-1 rounded bg-white/10 border border-white/20">Add to watchlist</button>
                <button onClick={() => { const price = prompt(`Set buy price for ${s}`); if (!price) return; const v = parseFloat(price); if (isNaN(v)) return; const next = { ...buys, [s]: v }; setBuys(next); localStorage.setItem('ipulse_buys', JSON.stringify(next)); }} className="ml-2 text-xs px-2 py-1 rounded bg-white/5 border border-white/10">Set baseline</button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
