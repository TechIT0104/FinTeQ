"use client"
import type React from 'react'
import { useRouter } from 'next/navigation'
import { useState } from 'react'

const sectors = ['Tech', 'Pharma', 'Banking', 'Energy', 'FMCG']
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function Onboarding() {
  const router = useRouter()
  const [risk, setRisk] = useState(3)
  const [horizon, setHorizon] = useState('medium')
  const [selectedSectors, setSelectedSectors] = useState<string[]>([])

  const toggleSector = (s: string) => {
    setSelectedSectors((prev: string[]) => prev.includes(s) ? prev.filter((x: string) => x !== s) : [...prev, s])
  }

  const submit = async () => {
    // Persist to localStorage for MVP
    localStorage.setItem('ipulse_profile', JSON.stringify({ risk, horizon, sectors: selectedSectors }))
    // Send to backend (requires an email; use Supabase session email if present in localStorage)
    const email = localStorage.getItem('ipulse_email') || 'guest@example.com'
    try {
      await fetch(`${API_URL}/api/user/upsert-profile`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, risk, horizon, sectors: selectedSectors })
      })
    } catch (e) {
      console.warn('profile save failed', e)
    }
    router.push('/dashboard')
  }

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-medium">Tell us about your preferences</h2>
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="rounded-xl border border-white/10 p-4">
          <label className="block text-sm mb-2">Risk appetite (1-5)</label>
          <input type="range" min={1} max={5} value={risk} onChange={(e: React.ChangeEvent<HTMLInputElement>) => setRisk(parseInt(e.target.value))} className="w-full" />
          <div className="text-sm mt-2">Selected: {risk}</div>
        </div>
        <div className="rounded-xl border border-white/10 p-4">
          <label className="block text-sm mb-2">Investment horizon</label>
          <select value={horizon} onChange={(e: React.ChangeEvent<HTMLSelectElement>) => setHorizon(e.target.value)} className="bg-white/10 rounded p-2">
            <option value="short">Short (0-6m)</option>
            <option value="medium">Medium (6-24m)</option>
            <option value="long">Long (24m+)</option>
          </select>
        </div>
      </div>

      <div className="rounded-xl border border-white/10 p-4">
        <label className="block text-sm mb-2">Preferred sectors</label>
        <div className="flex flex-wrap gap-2">
          {sectors.map((s: string) => (
            <button key={s} onClick={() => toggleSector(s)} className={`px-3 py-1 rounded-full text-sm border ${selectedSectors.includes(s) ? 'bg-brand-600 border-brand-600' : 'border-white/20'}`}>
              {s}
            </button>
          ))}
        </div>
      </div>

      <button onClick={submit} className="px-4 py-2 rounded-md bg-brand-600 hover:bg-brand-700">Continue</button>
    </div>
  )
}
