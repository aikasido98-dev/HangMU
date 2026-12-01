import { randomUUID, timingSafeEqual } from 'node:crypto';

import { CSRF_COOKIE, CSRF_HEADER } from '@hangmu/api-fetch';
import { type NextRequest, NextResponse } from 'next/server';

import type { FanBffConfig } from './config';
import {
  INSTALLATION_ATTRIBUTES,
  INSTALLATION_COOKIE,
  SESSION_ATTRIBUTES,
  SESSION_COOKIE,
} from './cookies';
import { clientIp, deviceOf } from './device';
import { type FanSession, open, seal } from './seal';
import { call, codeOf, ENDED, fromTokens, renew } from './upstream';

// The fan BFF (ADR-013 item 2, HM-SEC-506): the browser calls /bff/api/v1/*, the BFF calls the
// API with the access token from its sealed cookie, the browser's installation and the build's
// version. Only the BFF refreshes the session; a refusal of the refresh ends it, a network failure
// does not (the lesson of the Flutter review: a flaky link must not sign anyone out).

const WRITES = new Set(['POST', 'PUT', 'PATCH', 'DELETE']);
const REQUEST_HEADERS = [
  'accept',
  'accept-language',
  'content-type',
  'idempotency-key',
  'if-match',
  'if-none-match',
  'x-client-request-id',
];
const RESPONSE_HEADERS = [
  'cache-control',
  'content-type',
  'etag',
  'retry-after',
  'x-request-id',
  'ratelimit-limit',
  'ratelimit-remaining',
  'ratelimit-reset',
];
const SIGN_IN = 'auth/otp/verify';
const NAMES_INSTALLATION = new Set(['auth/otp/start', SIGN_IN]); // body must match the header
const SIGN_OUT = 'auth/logout';
const BFF_ONLY = new Set(['auth/refresh']);
const SKEW_MS = 30_000; // refresh a little early, so a call never leaves with a dying token
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

type Installation = { id: string; fresh: boolean };
type Build = { installation: string; version: string };
type Outcome = { installation: Installation; session: FanSession | null; write: boolean };

function envelope(status: number, code: string): NextResponse {
  const error = { code, message: 'bff', details: null, request_id: null };
  return NextResponse.json({ error }, { status, headers: { 'Cache-Control': 'no-store' } });
}

function same(sent: string, expected: string): boolean {
  const left = Buffer.from(sent);
  const right = Buffer.from(expected);
  return left.length === right.length && timingSafeEqual(left, right);
}

/** Writes come from the app's own origin and carry the CSRF cookie's token (HM-SEC-506). */
function trusted(request: NextRequest, config: FanBffConfig): boolean {
  if (!WRITES.has(request.method)) return true;
  if (request.headers.get('origin') !== config.origin) return false;
  const expected = request.cookies.get(CSRF_COOKIE)?.value ?? '';
  return expected !== '' && same(request.headers.get(CSRF_HEADER) ?? '', expected);
}

function installationOf(request: NextRequest): Installation {
  const kept = request.cookies.get(INSTALLATION_COOKIE)?.value ?? '';
  return UUID.test(kept) ? { id: kept, fresh: false } : { id: randomUUID(), fresh: true };
}

function baseHeaders(request: NextRequest, config: FanBffConfig, installation: Installation) {
  const headers = new Headers({
    'X-Platform': 'web',
    'X-App-Version': config.appVersion,
    'X-Installation-Id': installation.id,
  });
  const address = clientIp(request.headers, config.proxyHops);
  if (address) headers.set('X-Forwarded-For', address); // trusted only from the BFF (slice 18)
  for (const name of REQUEST_HEADERS) {
    const value = request.headers.get(name);
    if (value) headers.set(name, value);
  }
  return headers;
}

/** Sign-in names this browser: its installation, and at the code step what kind of device it is
 * (CR-295). The page cannot read the installation cookie, so the BFF fills both in. */
function namedBody(route: string, body: ArrayBuffer, request: NextRequest, build: Build) {
  try {
    const sent = JSON.parse(new TextDecoder().decode(body)) as Record<string, unknown>;
    const named = { ...sent, installation_id: build.installation };
    if (route !== SIGN_IN) return JSON.stringify(named);
    const device = { platform: 'web', app_version: build.version };
    const agent = deviceOf(request.headers.get('user-agent'));
    return JSON.stringify({ ...named, device: { ...device, ...agent } });
  } catch {
    return body; // not JSON: the API answers 400
  }
}

function settle(response: NextResponse, outcome: Outcome, config: FanBffConfig): NextResponse {
  if (outcome.installation.fresh) {
    response.cookies.set(INSTALLATION_COOKIE, outcome.installation.id, INSTALLATION_ATTRIBUTES);
  }
  if (outcome.write) {
    const value = outcome.session ? seal(outcome.session, config.sessionKey) : '';
    const attributes = outcome.session ? SESSION_ATTRIBUTES : { ...SESSION_ATTRIBUTES, maxAge: 0 };
    response.cookies.set(SESSION_COOKIE, value, attributes);
  }
  return response;
}

async function answer(upstream: Response, route: string, outcome: Outcome, config: FanBffConfig) {
  const headers = new Headers({ 'Cache-Control': 'no-store' });
  for (const name of RESPONSE_HEADERS) {
    const value = upstream.headers.get(name);
    if (value) headers.set(name, value);
  }
  if (route === SIGN_IN && upstream.status === 200) {
    const { access_token, refresh_token, expires_in, ...shown } = await upstream.json();
    const session = fromTokens({ access_token, refresh_token, expires_in });
    const response = NextResponse.json(shown, { status: 200, headers });
    return settle(response, { ...outcome, session, write: true }, config);
  }
  const bytes = [204, 205, 304].includes(upstream.status) ? null : await upstream.arrayBuffer();
  const response = new NextResponse(bytes, { status: upstream.status, headers });
  let code = '';
  if (upstream.status === 401 && bytes) code = await codeOf(new Response(bytes));
  if (route === SIGN_OUT || ENDED.has(code)) {
    return settle(response, { ...outcome, session: null, write: true }, config);
  }
  return settle(response, outcome, config);
}

/** GET /bff/session: who is signed in, as the access token says (`sub`, `age_band`, `scope`),
 * read on the server. Only to shape screens, such as the composer of a member under 13; the API
 * checks every write itself (12 R38). The token itself never leaves the BFF. */
export function sessionInfo(request: NextRequest, config: FanBffConfig | null) {
  if (!config) return envelope(503, 'SERVICE_UNAVAILABLE');
  const session = open(request.cookies.get(SESSION_COOKIE)?.value, config.sessionKey);
  const payload = session?.access.split('.')[1];
  if (!payload) return envelope(401, 'AUTH_REQUIRED');
  try {
    const claims = JSON.parse(Buffer.from(payload, 'base64url').toString('utf8'));
    const shown = { user_id: claims.sub, age_band: claims.age_band, scope: claims.scope };
    return NextResponse.json(shown, { headers: { 'Cache-Control': 'no-store' } });
  } catch {
    return envelope(401, 'AUTH_REQUIRED');
  }
}

/** POST /bff/session/renew: new tokens now, after a step that changes the session's scope (the
 * nickname that ends onboarding, the owner check; 10 §10.3, ASM-395). */
export async function renewNow(request: NextRequest, config: FanBffConfig | null) {
  if (!config) return envelope(503, 'SERVICE_UNAVAILABLE');
  if (request.method !== 'POST' || !trusted(request, config)) return envelope(403, 'FORBIDDEN');
  const installation = installationOf(request);
  const session = open(request.cookies.get(SESSION_COOKIE)?.value, config.sessionKey);
  const outcome: Outcome = { installation, session, write: false };
  if (!session) return settle(envelope(401, 'AUTH_REQUIRED'), outcome, config);
  const result = await renew(session, baseHeaders(request, config, installation), config);
  if ('ended' in result) {
    return settle(envelope(401, result.ended), { ...outcome, session: null, write: true }, config);
  }
  if ('unreachable' in result) {
    return settle(envelope(503, 'SERVICE_UNAVAILABLE'), outcome, config);
  }
  const renewed = { ...outcome, session: result.session, write: true };
  return settle(new NextResponse(null, { status: 204 }), renewed, config);
}

export async function forward(
  request: NextRequest,
  segments: string[],
  config: FanBffConfig | null,
): Promise<NextResponse> {
  if (!config) return envelope(503, 'SERVICE_UNAVAILABLE');
  const route = segments.join('/');
  const odd = segments.some((part) => part === '' || part === '.' || part === '..');
  if (odd || segments[0] === 'admin' || BFF_ONLY.has(route)) return envelope(404, 'NOT_FOUND');
  if (!trusted(request, config)) return envelope(403, 'FORBIDDEN');
  const installation = installationOf(request);
  const base = baseHeaders(request, config, installation);
  const outcome: Outcome = {
    installation,
    session: open(request.cookies.get(SESSION_COOKIE)?.value, config.sessionKey),
    write: false,
  };
  const refresh = async (): Promise<NextResponse | null> => {
    const result = await renew(outcome.session!, base, config);
    if ('ended' in result) {
      const ended = { ...outcome, session: null, write: true };
      return settle(envelope(401, result.ended), ended, config);
    }
    if ('unreachable' in result) {
      return settle(envelope(503, 'SERVICE_UNAVAILABLE'), outcome, config);
    }
    outcome.session = result.session;
    outcome.write = true;
    return null;
  };
  if (outcome.session && outcome.session.accessUntil - SKEW_MS <= Date.now()) {
    const stopped = await refresh();
    if (stopped) return stopped;
  }
  const sent = WRITES.has(request.method) ? await request.arrayBuffer() : undefined;
  const named = NAMES_INSTALLATION.has(route) && sent;
  const build = { installation: installation.id, version: config.appVersion };
  const body = named ? namedBody(route, sent, request, build) : sent;
  const path = segments.map(encodeURIComponent).join('/');
  const url = `${config.apiUrl}/api/v1/${path}${request.nextUrl.search}`;
  const send = () => {
    const headers = new Headers(base);
    if (outcome.session) headers.set('Authorization', `Bearer ${outcome.session.access}`);
    return call(url, request.method, headers, body);
  };
  let upstream = await send();
  if (upstream?.status === 401 && outcome.session) {
    if ((await codeOf(upstream.clone())) === 'AUTH_TOKEN_EXPIRED') {
      const stopped = await refresh(); // the API refused before doing anything: safe to send again
      if (stopped) return stopped;
      upstream = await send();
    }
  }
  if (!upstream) return settle(envelope(502, 'SERVICE_UNAVAILABLE'), outcome, config);
  return answer(upstream, route, outcome, config);
}
