import './globals.css'
import type { Metadata } from 'next'
import type { ReactNode } from 'react'
import TopNav from '@/components/TopNav'

export const metadata: Metadata = {
  title: 'InvestorPulse - Smart Investment Platform',
  description: 'AI-powered investment insights, real-time market data, and personalized recommendations for modern investors.',
}

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-gradient-to-br from-slate-950 via-blue-950 to-slate-900 text-white antialiased">
        <TopNav />
        <main className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          {children}
        </main>
      </body>
    </html>
  )
}
