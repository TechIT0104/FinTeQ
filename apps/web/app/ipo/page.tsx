"use client"
import { useMemo, useState } from 'react'
import useSWR from 'swr'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

type Row = { company: string; open?: string | null; close?: string | null; status?: string | null; price_band?: string | null }

export default function IPOPage() {
  const { data, error, isLoading } = useSWR<{ upcoming: Row[]; current: Row[]; closed: Row[] }>(`${API_URL}/api/ipo/summary`, (u)=>fetch(u).then(r=>{if(!r.ok) throw new Error('network'); return r.json()}), { revalidateOnFocus: false, dedupingInterval: 30_000 })
  const [q, setQ] = useState('')
  const [sortKey, setSortKey] = useState<'company' | 'open' | 'close'>('company')

  const filterSort = (rows: Row[]) => {
    let out = rows
    if (q) out = out.filter(r => r.company.toLowerCase().includes(q.toLowerCase()))
    out = [...out].sort((a,b) => String(a[sortKey]||'').localeCompare(String(b[sortKey]||'')))
    return out
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">IPOs</h1>
        <div className="flex items-center gap-2 text-sm">
          <input value={q} onChange={e=>setQ(e.target.value)} placeholder="Search companies" className="bg-white/10 rounded px-2 py-1" />
          <select value={sortKey} onChange={e=>setSortKey(e.target.value as any)} className="bg-white/10 rounded px-2 py-1">
            <option value="company">Company</option>
            <option value="open">Open</option>
            <option value="close">Close</option>
          </select>
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        {(['upcoming','current','closed'] as const).map((key) => (
          <div key={key} className="rounded-xl border border-white/10 bg-white/5 p-5">
            <h3 className="font-medium capitalize">{key}</h3>
            {isLoading && <div className="mt-3 text-sm text-white/60 animate-pulse">Loading…</div>}
            {error && <div className="mt-3 text-sm text-rose-400">Failed to load</div>}
            {data && (
              <ul className="mt-3 space-y-2">
                {filterSort(data[key]).slice(0,20).map(row => (
                  <li key={row.company} className="text-sm flex items-center justify-between gap-3">
                    <span className="truncate">{row.company}</span>
                    <span className="text-white/60 text-xs">{row.open ?? '—'} → {row.close ?? '—'}{row.price_band ? ` • ${row.price_band}`: ''}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
