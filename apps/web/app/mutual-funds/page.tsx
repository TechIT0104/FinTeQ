"use client"
import { useMemo, useState } from 'react'
import useSWR from 'swr'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
type Fund = { code: string; name: string; nav: number; ret_1m: number; ret_3m: number }

export default function MutualFundsPage() {
  const [sort, setSort] = useState<'ret_1m'|'ret_3m'|'name'>('ret_1m')
  const { data, error, isLoading } = useSWR<{ items: Fund[] }>(`${API_URL}/api/funds/list`, (u)=>fetch(u).then(r=>{if(!r.ok) throw new Error('network'); return r.json()}), { revalidateOnFocus: false, dedupingInterval: 3600_000 })
  const items = data?.items || []
  const rows = useMemo(()=>{
    const r = [...items]
    r.sort((a,b)=> sort==='name' ? a.name.localeCompare(b.name) : (b[sort]-a[sort]))
    return r
  }, [items, sort])
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Mutual Funds</h1>
        <select value={sort} onChange={e=>setSort(e.target.value as any)} className="bg-white/10 rounded px-2 py-1 text-sm">
          <option value="ret_1m">Sort by 1M</option>
          <option value="ret_3m">Sort by 3M</option>
          <option value="name">Name</option>
        </select>
      </div>
      <div className="rounded-xl border border-white/10 bg-white/5 p-5">
        <table className="w-full text-sm">
          <thead className="text-white/60">
            <tr>
              <th className="text-left font-medium py-1">Fund</th>
              <th className="text-right font-medium py-1">NAV</th>
              <th className="text-right font-medium py-1">1M</th>
              <th className="text-right font-medium py-1">3M</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(f=> (
              <tr key={f.code} className="border-t border-white/10">
                <td className="py-2 pr-2">{f.name}</td>
                <td className="text-right">{f.nav.toFixed(2)}</td>
                <td className={`text-right ${f.ret_1m>=0?'text-emerald-400':'text-rose-400'}`}>{f.ret_1m.toFixed(2)}%</td>
                <td className={`text-right ${f.ret_3m>=0?'text-emerald-400':'text-rose-400'}`}>{f.ret_3m.toFixed(2)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
        {isLoading && <div className="text-white/60 text-sm animate-pulse">Loading…</div>}
        {error && <div className="text-rose-400 text-sm">Failed to load</div>}
      </div>
    </div>
  )
}
