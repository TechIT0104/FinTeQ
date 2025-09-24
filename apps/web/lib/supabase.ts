import { createClient } from '@supabase/supabase-js'

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY

function isValidUrl(v?: string | null): v is string {
	if (!v) return false
	try {
		const u = new URL(v)
		return u.protocol === 'https:' || u.protocol === 'http:'
	} catch {
		return false
	}
}

function createStub() {
	if (process.env.NODE_ENV !== 'production') {
		// eslint-disable-next-line no-console
		console.warn('[Supabase] NEXT_PUBLIC_SUPABASE_URL/ANON_KEY not set or invalid; using stubbed auth (guest mode).')
	}
	return {
		auth: {
			getSession: async () => ({ data: { session: null } }),
			signInWithOtp: async (_opts: unknown) => {},
			signOut: async () => {},
		},
	} as any
}

const canCreate = isValidUrl(supabaseUrl) && typeof supabaseAnonKey === 'string' && supabaseAnonKey.trim().length > 0

export const supabase = canCreate
	? createClient(supabaseUrl as string, supabaseAnonKey as string)
	: createStub()
