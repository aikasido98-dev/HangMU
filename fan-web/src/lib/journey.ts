// The sign-in journey of the web (10 §10.3, CR-295): where each step of the server leads, the
// code that was sent, and the page a visitor was opening before sign-in (HM-NAV-007). Kept in
// sessionStorage: it dies with the tab, never holds a token, and is cleared at sign-out.

export type NextStep = 'dob' | 'guardian' | 'consents' | 'nickname' | 'confirm_owner' | 'none';

export const HOME = '/home';

const STEPS: Record<Exclude<NextStep, 'none'>, string> = {
  dob: '/onboarding/dob',
  guardian: '/onboarding/guardian',
  consents: '/onboarding/consents',
  nickname: '/onboarding/nickname',
  confirm_owner: '/onboarding/confirm_owner',
};

const CHALLENGE = 'hm.challenge';
const NEXT = 'hm.next';

export interface Challenge {
  /** The number as the person typed it, shown on AUTH-05. */
  phone: string;
  id: string;
  /** When a new code may be asked for, in epoch milliseconds. */
  resendAt: number;
}

function store(): Storage | null {
  return typeof window === 'undefined' ? null : window.sessionStorage;
}

/** Only a path of this site: one leading slash, no scheme, no host (CR-295 §1.5). */
export function isLocalPath(path: string | null | undefined): path is string {
  return !!path && path.startsWith('/') && !path.startsWith('//') && !path.includes('\\');
}

/** Where a step of the server leads; `none` goes to the page kept before sign-in (if kept less
 * than `minutes` ago, deeplink.pending_route_ttl_minutes), or home. */
export function pathOf(step: NextStep, minutes: number, now = Date.now()): string {
  return step === 'none' ? (takeNext(minutes, now) ?? HOME) : STEPS[step];
}

export function saveChallenge(challenge: Challenge): void {
  store()?.setItem(CHALLENGE, JSON.stringify(challenge));
}

/** The stored challenge as text, for useSyncExternalStore; null on the server. */
export function storedChallenge(): string | null {
  return store()?.getItem(CHALLENGE) ?? null;
}

export function parseChallenge(raw: string | null): Challenge | null {
  try {
    const kept = JSON.parse(raw ?? 'null') as Challenge | null;
    return kept && typeof kept.id === 'string' ? kept : null;
  } catch {
    return null;
  }
}

export function loadChallenge(): Challenge | null {
  return parseChallenge(storedChallenge());
}

/** Keeps the page a visitor was opening before sign-in, if it is a path of this site. */
export function rememberNext(path: string | null, now = Date.now()): void {
  if (!isLocalPath(path)) return;
  store()?.setItem(NEXT, JSON.stringify({ path, at: now }));
}

/** The kept page, once, if it was kept less than `minutes` ago. */
export function takeNext(minutes: number, now = Date.now()): string | null {
  const kept = store()?.getItem(NEXT);
  store()?.removeItem(NEXT);
  try {
    const value = JSON.parse(kept ?? 'null') as { path: string; at: number } | null;
    return value && isLocalPath(value.path) && now - value.at < minutes * 60_000
      ? value.path
      : null;
  } catch {
    return null;
  }
}

/** Sign-out and a revoked session forget the journey with everything else on the device. */
export function forgetJourney(): void {
  store()?.removeItem(CHALLENGE);
  store()?.removeItem(NEXT);
}
