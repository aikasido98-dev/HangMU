import { ApiError } from '@hangmu/api-fetch';

/** What a screen says when a call fails (19.5): the string of the code, never the code itself. */
export interface Problem {
  /** A key of messages/vi.json. */
  key: string;
  values?: Record<string, number>;
  /** The support code to quote to the Tech Lead (X-Request-Id). */
  supportCode: string | null;
}

/** Strings shown for codes; the others fall back to the general error. */
export const SHOWN_CODES = new Set([
  'AUTH_REQUIRED',
  'FORBIDDEN',
  'NOT_FOUND',
  'VALIDATION_FAILED',
  'RATE_LIMITED',
  'INTERNAL_ERROR',
  'SERVICE_UNAVAILABLE',
  'ADM_SESSION_EXPIRED',
  'ADM_STEP_UP_REQUIRED',
  'ADM_WEBAUTHN_FAILED',
  'ADM_INVITE_INVALID',
]);

export function problemOf(error: unknown): Problem {
  if (!(error instanceof ApiError)) return { key: 'errors.SERVICE_UNAVAILABLE', supportCode: null };
  const supportCode = error.requestId;
  // 19.5: a refused permission says so in the admin's own words.
  if (error.status === 403) return { key: 'problems.forbidden', supportCode };
  const wait = error.retryAfterSeconds;
  if (error.code === 'RATE_LIMITED' && wait !== null) {
    // 19.5: say how long to wait, in minutes once it is a minute or more (S7 locks for minutes).
    return wait >= 60
      ? { key: 'problems.waitMinutes', values: { minutes: Math.ceil(wait / 60) }, supportCode }
      : { key: 'problems.waitSeconds', values: { seconds: wait }, supportCode };
  }
  const code = SHOWN_CODES.has(error.code) ? error.code : 'INTERNAL_ERROR';
  return { key: `errors.${code}`, supportCode };
}
