import Link from 'next/link'

export default function Home() {
  return (
    <div className="space-y-16">
      {/* Hero */}
      <section className="relative overflow-hidden rounded-2xl border border-white/10 bg-gradient-to-br from-white/10 via-blue-900/20 to-white/5 p-10">
        <div className="max-w-3xl">
          <h1 className="text-3xl sm:text-5xl font-semibold leading-tight tracking-tight">Invest smarter with realtime insights</h1>
          <p className="mt-4 text-white/80 text-base sm:text-lg">InvestorPulse brings AI-driven recommendations, live market data, and a clean, modern dashboard—so you can focus on what matters.</p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link href="/onboarding" className="px-4 py-2 rounded-md bg-brand-600 hover:bg-brand-700">Personalize setup</Link>
            <Link href="/dashboard" className="px-4 py-2 rounded-md border border-white/20 bg-white/10 hover:bg-white/15">Go to dashboard</Link>
          </div>
        </div>
        <div className="pointer-events-none absolute -right-10 -bottom-10 h-64 w-64 rounded-full bg-blue-500/10 blur-3xl" />
      </section>

      {/* Features */}
      <section className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {[
          { title: 'Personalized insights', desc: 'Your risk, horizon, and sectors inform recommendations and alerts.' },
          { title: 'Realtime market data', desc: 'Track indices, movers, and your watchlist with fast, compact charts.' },
          { title: 'IPO and funds hub', desc: 'Discover upcoming IPOs and explore mutual funds with clean comparisons.' },
          { title: 'Modern, focused UI', desc: 'A calm, Apple-inspired interface designed for everyday investing.' },
          { title: 'ML-driven signals', desc: 'From simple momentum to online learning for evolving market regimes.' },
          { title: 'Privacy first', desc: 'Local-first preferences with secure APIs; bring your own auth if preferred.' },
        ].map((f) => (
          <div key={f.title} className="rounded-xl border border-white/10 bg-white/5 p-5">
            <h3 className="font-medium">{f.title}</h3>
            <p className="text-sm text-white/70 mt-1">{f.desc}</p>
          </div>
        ))}
      </section>

      {/* Shortcuts */}
      <section className="rounded-xl border border-white/10 bg-white/5 p-6">
        <h3 className="font-medium">Explore</h3>
        <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Link href="/ipo" className="rounded-lg border border-white/10 bg-white/5 p-4 hover:bg-white/10">IPOs</Link>
          <Link href="/market" className="rounded-lg border border-white/10 bg-white/5 p-4 hover:bg-white/10">Market</Link>
          <Link href="/mutual-funds" className="rounded-lg border border-white/10 bg-white/5 p-4 hover:bg-white/10">Mutual Funds</Link>
          <Link href="/dashboard" className="rounded-lg border border-white/10 bg-white/5 p-4 hover:bg-white/10">Dashboard</Link>
        </div>
      </section>
    </div>
  )
}
