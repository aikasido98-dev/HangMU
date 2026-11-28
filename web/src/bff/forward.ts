import { createHash, timingSafeEqual } from 'node:crypto';

import { CSRF_COOKIE, CSRF_HEADER } from '@hangmu/api-fetch';
import { type NextRequest, NextResponse } from 'next/server';

import type { BffConfig } from './config';
import { SESSION_ATTRIBUTES, SESSION_COOKIE } from './cookies';
import { open, seal } from './seal';

// The BFF of DEC-067 item 3: the browser calls /bff/api/v1/admin/*, the BFF calls the API with the
// staff token from its sealed cookie, its own key and the browser's address. Nothing else passes:
// not the browser's cookies, not an Authorization header it may have made up. Before sign-in the
// API counts the browser by a hash of its CSRF cookie (X-Hm-Client-Id, 19.6).

const WRITES = new Set(['POST', 'PUT', 'PATCH', 'DELETE']);
const REQUEST_HEADERS = [
  'accept',
  'content-type',
  'idempotency-key',
  'if-match',
  'if-none-match',
  'x-hm-background', // a refresh nobody asked for: not activity (S5)
];
const RESPONSE_HEADERS = [
  'content-type',
  'etag',
  'retry-after',
  'x-request-id',
  'ratelimit-limit',
  'ratelimit-remaining',
  'ratelimit-reset',
];
const SIGN_IN = 'admin/auth/webauthn/verify';
const SIGN_OUT = 'admin/auth/logout';
const ENDED = new Set(['ADM_SESSION_EXPIRED', 'AUTH_REQUIRED']);
const TIMEOUT_MS = 15_000;

function envelope(status: number, code: string): NextResponse {
  const error = { code, message: 'bff', details: null, request_id: null };
  return NextResponse.json({ error }, { status, headers: { 'Cache-Control': 'no-store' } });
}

function same(sent: string, expected: string): boolean {
  const left = Buffer.from(sent);
  const right = Buffer.from(expected);
  return left.length === right.length && timingSafeEqual(left, right);
}

/** The address `hops` from the right of X-Forwarded-For; an IPv4-mapped IPv6 stays IPv4. */
export function clientIp(headers: Headers, hops: number): string {
  const chain = (headers.get('x-forwarded-for') ?? '')
    .split(',')
    .map((part) => part.trim())
    .filter(Boolean);
  const address = chain[chain.length - hops] ?? '';
  const mapped = address.toLowerCase().startsWith('::ffff:') && address.includes('.');
  return mapped ? address.slice('::ffff:'.length) : address;
}

/** Writes come from the admin's own origin and carry the CSRF cookie's token (19 S4). */
function trusted(request: NextRequest, config: BffConfig): boolean {
  if (!WRITES.has(request.method)) return true;
  if (request.headers.get('origin') !== config.origin) return false;
  const expected = request.cookies.get(CSRF_COOKIE)?.value ?? '';
  return expected !== '' && same(request.headers.get(CSRF_HEADER) ?? '', expected);
}

function codeOf(bytes: ArrayBuffer | null): string {
  try {
    const body = JSON.parse(new TextDecoder().decode(bytes ?? new ArrayBuffer(0))) as {
      error?: { code?: string };
    };
    return body.error?.code ?? '';
  } catch {
    return '';
  }
}

/** The token goes into the sealed cookie; the page gets the rest of the answer. */
function signedIn(bytes: ArrayBuffer, headers: Headers, config: BffConfig): NextResponse {
  const body = JSON.parse(new TextDecoder().decode(bytes)) as Record<string, unknown>;
  const { session_token: token, ...shown } = body;
  const expiresAt = String(shown.session_expires_at);
  if (typeof token !== 'string') return envelope(502, 'SERVICE_UNAVAILABLE');
  const response = NextResponse.json(shown, { status: 200, headers });
  const seconds = Math.floor((Date.parse(expiresAt) - Date.now()) / 1000);
  response.cookies.set(SESSION_COOKIE, seal({ token, expiresAt }, config.sessionKey), {
    ...SESSION_ATTRIBUTES,
    ...(seconds > 0 ? { maxAge: seconds } : {}),
  });
  return response;
}

async function answer(upstream: Response, route: string, config: BffConfig): Promise<NextResponse> {
  const headers = new Headers({ 'Cache-Control': 'no-store' });
  for (const name of RESPONSE_HEADERS) {
    const value = upstream.headers.get(name);
    if (value) headers.set(name, value);
  }
  const bytes = [204, 205, 304].includes(upstream.status) ? null : await upstream.arrayBuffer();
  if (route === SIGN_IN && upstream.status === 200 && bytes) {
    return signedIn(bytes, headers, config);
  }
  const response = new NextResponse(bytes, { status: upstream.status, headers });
  if (route === SIGN_OUT || (upstream.status === 401 && ENDED.has(codeOf(bytes)))) {
    response.cookies.set(SESSION_COOKIE, '', { ...SESSION_ATTRIBUTES, maxAge: 0 });
  }
  return response;
}

export async function forward(
  request: NextRequest,
  segments: string[],
  config: BffConfig | null,
): Promise<NextResponse> {
  const odd = segments.some((part) => part === '' || part === '.' || part === '..');
  if (!config || segments[0] !== 'admin' || odd) return envelope(404, 'NOT_FOUND');
  if (!trusted(request, config)) return envelope(403, 'FORBIDDEN');
  const session = open(request.cookies.get(SESSION_COOKIE)?.value, config.sessionKey);
  const headers = new Headers({
    'X-Hm-Bff-Key': config.bffKey,
    'X-Hm-Client-Ip': clientIp(request.headers, config.proxyHops),
    'X-Hm-Client-Ua': request.headers.get('user-agent') ?? '',
  });
  for (const name of REQUEST_HEADERS) {
    const value = request.headers.get(name);
    if (value) headers.set(name, value);
  }
  if (session) headers.set('Authorization', `Staff ${session.token}`);
  const browser = request.cookies.get(CSRF_COOKIE)?.value;
  if (browser) headers.set('X-Hm-Client-Id', createHash('sha256').update(browser).digest('hex'));
  const path = segments.map(encodeURIComponent).join('/');
  let upstream: Response;
  try {
    upstream = await fetch(`${config.apiUrl}/api/v1/${path}${request.nextUrl.search}`, {
      method: request.method,
      headers,
      body: WRITES.has(request.method) ? await request.arrayBuffer() : undefined,
      redirect: 'manual',
      cache: 'no-store',
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
  } catch {
    return envelope(502, 'SERVICE_UNAVAILABLE');
  }
  return answer(upstream, segments.join('/'), config);
}
