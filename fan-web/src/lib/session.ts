'use client';

import { useQuery } from '@tanstack/react-query';

/** Who is signed in, from GET /bff/session (the BFF reads the access token for the page). */
export interface SessionInfo {
  user_id: string;
  age_band: 'under_13' | '13_15' | '16_17' | '18_plus' | 'unknown';
  scope: string;
}

export async function readSession(): Promise<SessionInfo | null> {
  const answer = await fetch('/bff/session', { credentials: 'same-origin', cache: 'no-store' });
  return answer.ok ? ((await answer.json()) as SessionInfo) : null;
}

export function useSession() {
  return useQuery({ queryKey: ['bff-session'], queryFn: readSession, staleTime: 60_000 });
}

/** Under 13: reads and likes, never posts nor comments (12 R39). */
export function readsOnly(session: SessionInfo | null | undefined): boolean {
  return session?.age_band === 'under_13';
}

/** 13–15: everything written waits for a moderator (12 R40). */
export function premoderated(session: SessionInfo | null | undefined): boolean {
  return session?.age_band === '13_15';
}
