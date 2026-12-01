// The fetch every call of @hangmu/api-client goes through: Orval's mutator (DEC-067 items 2, 3).
// Hand-written; the browser only talks to the BFF under /bff, never to the API itself (19 S4).
//
// - Writes carry the token of the __Host-hm_csrf cookie in X-CSRF-Token (S4).
// - 401 ADM_STEP_UP_REQUIRED: the step-up hook asks for the security key; once it is accepted the
//   same request goes again, once, with the same Idempotency-Key (S6, 19.5).
// - 401 for an ended session (EXPIRED below): the expiry hook takes the person to sign in again.
// - Any status outside 2xx throws ApiError, so TanStack Query shows its error state.

export const CSRF_COOKIE = '__Host-hm_csrf';
export const CSRF_HEADER = 'X-CSRF-Token';
const SAFE_METHODS = new Set(['GET', 'HEAD', 'OPTIONS']);
// A staff session that ended, or a fan session revoked or refused at refresh (10 §10.3).
const EXPIRED = new Set([
  'ADM_SESSION_EXPIRED',
  'AUTH_REQUIRED',
  'AUTH_SESSION_REVOKED',
  'AUTH_REFRESH_INVALID',
  'AUTH_REFRESH_REUSED',
]);

export interface ApiErrorBody {
  code: string;
  details: Record<string, unknown> | null;
  request_id: string | null;
}

/** An answer outside 2xx: the envelope of spec 03 §3.2.1. Show the Vietnamese string of `code`. */
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details: Record<string, unknown> | null;
  readonly requestId: string | null;

  constructor(status: number, body: ApiErrorBody) {
    super(`${status} ${body.code}`);
    this.name = 'ApiError';
    this.status = status;
    this.code = body.code;
    this.details = body.details;
    this.requestId = body.request_id;
  }

  /** The seconds a 429 asks to wait (`details.retry_after_seconds`), or null. */
  get retryAfterSeconds(): number | null {
    const value = this.details?.['retry_after_seconds'];
    return typeof value === 'number' && value > 0 ? value : null;
  }
}

/** The error the generated hooks see; Orval reads this name from the mutator. */
export type ErrorType<_Body> = ApiError;

export interface Hooks {
  /** Opens the step-up dialog; true once the key was touched and accepted. */
  stepUp?: () => Promise<boolean>;
  /** The session ended (idle, maximum, revoked). */
  expired?: () => void;
  /** The API answered 2xx to a call someone made: the session's idle time starts again (the
   * session clock, 19.5). A call sent with `X-Hm-Background: 1` is a refresh, not activity. */
  active?: () => void;
  /** The page's cookies; document.cookie when absent. */
  cookies?: () => string;
}

let hooks: Hooks = {};

/** The web registers its dialog and its redirect once, at start. */
export function setHooks(next: Hooks): void {
  hooks = next;
}

export function csrfToken(cookies: string): string | null {
  for (const part of cookies.split(';')) {
    const [name, ...value] = part.trim().split('=');
    if (name === CSRF_COOKIE) return value.join('=') || null;
  }
  return null;
}

function pageCookies(): string {
  if (hooks.cookies) return hooks.cookies();
  return typeof document === 'undefined' ? '' : document.cookie;
}

function send(url: string, init: RequestInit): Promise<Response> {
  const headers = new Headers(init.headers);
  if (!SAFE_METHODS.has((init.method ?? 'GET').toUpperCase())) {
    const token = csrfToken(pageCookies());
    if (token) headers.set(CSRF_HEADER, token);
  }
  return fetch(url, { ...init, headers, credentials: 'same-origin' });
}

async function failure(response: Response): Promise<ApiError> {
  const requestId = response.headers.get('X-Request-Id');
  try {
    const { error } = (await response.json()) as { error?: Partial<ApiErrorBody> };
    if (error && typeof error.code === 'string') {
      const details = error.details ?? null;
      return new ApiError(response.status, {
        code: error.code,
        details,
        request_id: error.request_id ?? requestId,
      });
    }
  } catch {
    // Not the envelope: the network or a proxy answered.
  }
  const code = response.status >= 500 ? 'SERVICE_UNAVAILABLE' : 'INTERNAL_ERROR';
  return new ApiError(response.status, { code, details: null, request_id: requestId });
}

/** Orval's mutator: `{data, status, headers}` for 2xx; throws ApiError otherwise. */
export async function hmFetch<T>(url: string, init: RequestInit = {}): Promise<T> {
  let response = await send(url, init);
  if (response.status === 401 && hooks.stepUp) {
    const first = await failure(response.clone());
    if (first.code === 'ADM_STEP_UP_REQUIRED' && (await hooks.stepUp())) {
      response = await send(url, init);
    }
  }
  if (!response.ok) {
    const error = await failure(response);
    if (error.status === 401 && EXPIRED.has(error.code)) hooks.expired?.();
    throw error;
  }
  if (new Headers(init.headers).get('X-Hm-Background') !== '1') hooks.active?.();
  const text = [204, 205, 304].includes(response.status) ? '' : await response.text();
  const data: unknown = text ? JSON.parse(text) : {};
  return { data, status: response.status, headers: response.headers } as T;
}
