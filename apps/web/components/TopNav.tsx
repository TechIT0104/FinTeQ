"use client"
import Link from 'next/link'
import AuthBar from './AuthBar'

export default function TopNav() {
  return (
    <header className="sticky top-0 z-30 backdrop-blur supports-[backdrop-filter]:bg-white/5 bg-white/5 border-b border-white/10">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 h-14 flex items-center justify-between">
        <div className="flex items-center gap-6">
          <Link href="/" className="font-semibold tracking-tight text-white">InvestorPulse</Link>
          <nav className="hidden sm:flex items-center gap-4 text-sm text-white/80">
            <Link href="/dashboard" className="hover:text-white">Dashboard</Link>
            <Link href="/ipo" className="hover:text-white">IPOs</Link>
            <Link href="/market" className="hover:text-white">Market</Link>
            <Link href="/mutual-funds" className="hover:text-white">Mutual Funds</Link>
          </nav>
        </div>
        <AuthBar />
      </div>
    </header>
  )
}
