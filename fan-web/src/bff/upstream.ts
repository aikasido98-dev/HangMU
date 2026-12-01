import type { FanBffConfig } from './config';
import type { FanSession } from './seal';

// How the fan BFF talks to the API (ADR-013 item 2): one call with a timeout, the error code of an
// answer, and the renewal of a session, which only an explicit refusal ends.

const TIMEOUT_MS = 15_000;

/** The codes that mean the session is over: the BFF drops its cookie. */
export const ENDED = new Set([
  'AUTH_REQUIRED',
  'AUTH_REFRESH_INVALID',
  'AUTH_REFRESH_REUSED',
  'AUTH_SESSION_REVOKED',
]);

export type Renewal =
  | { session: FanSession }
  | { ended: string }
  | { unreachable: true };

/** The API's answer, or null when it could not be reached in time. */
export async function call(url: string, method: string, headers: Headers, body?: BodyInit) {
  try {
    return await fetch(url, {
      method,
      headers,
      body,
      redirect: 'manual',
      cache: 'no-store',
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
  } catch {
    return null;
  }
}

export async function codeOf(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { error?: { code?: string } };
    return body.error?.code ?? '';
  } catch {
    return '';
  }
}

type Tokens = { access_token: string; refresh_token: string; expires_in: number };

export function fromTokens(pair: Tokens) {
  const session: FanSession = {
    access: pair.access_token,
    refresh: pair.refresh_token,
    accessUntil: Date.now() + pair.expires_in * 1000,
  };
  return session;
}

/** Only an explicit refusal ends the session; a network failure, 429 or 5xx keeps it. */
export async function renew(
  session: FanSession,
  base: Headers,
  config: FanBffConfig,
): Promise<Renewal> {
  const headers = new Headers({ 'content-type': 'application/json' });
  for (const name of ['X-Platform', 'X-App-Version', 'X-Installation-Id', 'X-Forwarded-For']) {
    const value = base.get(name);
    if (value) headers.set(name, value);
  }
  const body = JSON.stringify({ refresh_token: session.refresh });
  const answer = await call(`${config.apiUrl}/api/v1/auth/refresh`, 'POST', headers, body);
  if (!answer) return { unreachable: true };
  if (answer.ok) return { session: fromTokens(await answer.json()) };
  const code = await codeOf(answer);
  if (answer.status === 401 || ENDED.has(code)) return { ended: code || 'AUTH_SESSION_REVOKED' };
  return { unreachable: true };
}
