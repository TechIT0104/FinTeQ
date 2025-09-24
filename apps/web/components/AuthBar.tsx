"use client"
import { useEffect, useState } from 'react'
import { supabase } from '@/lib/supabase'
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function AuthBar() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [userEmail, setUserEmail] = useState<string | null>(null)

  useEffect(() => {
    supabase.auth.getSession().then(({ data }: { data: { session: { user?: { email?: string | null } } | null } }) => {
      const e = data.session?.user?.email ?? null
      setUserEmail(e)
      if (e) localStorage.setItem('ipulse_email', e)
    })
  }, [])

  const login = async () => {
    if (!email) return
    try {
      // Try backend auth first
      const r = await fetch(`${API_URL}/api/auth/login`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email, password })})
      if (r.ok) {
        const d = await r.json()
        setUserEmail(d.user?.email || email)
        localStorage.setItem('ipulse_email', d.user?.email || email)
        return
      }
      // Fallback to Supabase if configured
      const { data, error }: any = await (supabase as any).auth.signInWithPassword?.({ email, password })
      if (error) throw error
      setUserEmail(data.user.email)
      localStorage.setItem('ipulse_email', data.user.email)
    } catch {
      // stub or failure: fallback to local-only session
      setUserEmail(email)
      localStorage.setItem('ipulse_email', email)
    }
  }

  const signup = async () => {
    if (!email || !password) return
    try {
      // Try backend signup first
      const r = await fetch(`${API_URL}/api/auth/signup`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email, password, display_name: email })})
      if (r.ok) {
        const d = await r.json()
        setUserEmail(d.user?.email || email)
        localStorage.setItem('ipulse_email', d.user?.email || email)
        return
      }
      // Supabase fallback
      const { data, error }: any = await (supabase as any).auth.signUp?.({ email, password })
      if (error) throw error
      setUserEmail(data?.user?.email ?? email)
      localStorage.setItem('ipulse_email', data?.user?.email ?? email)
    } catch {
      setUserEmail(email)
      localStorage.setItem('ipulse_email', email)
    }
  }

  const logout = async () => {
    await supabase.auth.signOut()
    setUserEmail(null)
    localStorage.removeItem('ipulse_email')
  }

  if (userEmail) {
    return (
      <div className="flex items-center gap-2 text-sm">
        <span className="text-white/70">{userEmail}</span>
        <button onClick={logout} className="px-2 py-1 rounded bg-white/10 border border-white/20">Logout</button>
      </div>
    )
  }

  return (
    <div className="flex items-center gap-2 text-sm">
      <input value={email} onChange={e => setEmail(e.target.value)} placeholder="Email" className="bg-white/10 rounded px-2 py-1" />
      <input value={password} onChange={e => setPassword(e.target.value)} placeholder="Password" type="password" className="bg-white/10 rounded px-2 py-1 hidden sm:block" />
      <button onClick={login} className="px-2 py-1 rounded bg-brand-600 hover:bg-brand-700">Login</button>
      <button onClick={signup} className="px-2 py-1 rounded bg-white/10 border border-white/20">Sign up</button>
    </div>
  )
}