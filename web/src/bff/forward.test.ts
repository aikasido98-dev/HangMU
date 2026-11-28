// @vitest-environment node
import { createHash } from 'node:crypto';

import { NextRequest } from 'next/server';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { type BffConfig, bffConfig } from './config';
import { SESSION_COOKIE } from './cookies';
import { clientIp, forward } from './forward';
import { open, seal } from './seal';

const KEY = Buffer.alloc(32, 7);
const CONFIG: BffConfig = {
  apiUrl: 'http://api.test',
  bffKey: 'bff-key',
  sessionKey: KEY,
  origin: 'http://localhost:3000',
  proxyHops: 1,
};
const LATER = new Date(Date.now() + 8 * 3600_000).toISOString();

type Init = { method?: string; headers?: Record<string, string>; body?: string };

function call(path: string, init: Init = {}) {
  const url = `${CONFIG.origin}/bff/api/v1/${path}`;
  const request = new NextRequest(url, { method: init.method ?? 'GET', ...init });
  return forward(request, path.split('?')[0]!.split('/'), CONFIG);
}

function api(status: number, body?: unknown) {
  const text = body === undefined ? null : JSON.stringify(body);
  const answer = new Response(text, { status, headers: { 'Content-Type': 'application/json' } });
  type Fetch = (url: string, init: RequestInit) => Promise<Response>;
  const fetchMock = vi.fn<Fetch>(async () => answer);
  vi.stubGlobal('fetch', fetchMock);
  return fetchMock;
}

function write(extra: Record<string, string> = {}): Init {
  const cookie = `__Host-hm_csrf=abc; ${extra.cookie ?? ''}`;
  const headers = { origin: CONFIG.origin, 'x-csrf-token': 'abc', ...extra, cookie };
  return { method: 'POST', headers };
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('forward', () => {
  it('serves /admin only, and nothing at all without its keys (S3)', async () => {
    const fetchMock = api(200, {});
    const request = new NextRequest(`${CONFIG.origin}/bff/api/v1/admin/me`);
    expect((await forward(request, ['admin', 'me'], null)).status).toBe(404);
    expect((await call('feed')).status).toBe(404);
    expect((await call('admin/../feed')).status).toBe(404);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('refuses a write from another origin or without the CSRF token (19 S4)', async () => {
    const fetchMock = api(204);
    const post = { method: 'POST' };
    expect((await call('admin/auth/logout', post)).status).toBe(403);
    const elsewhere = write({ origin: 'https://evil.test' });
    expect((await call('admin/auth/logout', elsewhere)).status).toBe(403);
    const wrong = write({ 'x-csrf-token': 'abd' });
    expect((await call('admin/auth/logout', wrong)).status).toBe(403);
    expect(fetchMock).not.toHaveBeenCalled();
    expect((await call('admin/auth/logout', write())).status).toBe(204);
    expect((await call('admin/me')).status).toBe(204); // reads need no token
  });

  it('sends the staff token, its key and the address, never what the browser made up', async () => {
    const fetchMock = api(200, { ok: true });
    const sealed = seal({ token: 'tok-1', expiresAt: LATER }, KEY);
    const headers = {
      cookie: `${SESSION_COOKIE}=${sealed}; other=1`,
      authorization: 'Staff forged',
      'x-forwarded-for': '203.0.113.9, ::ffff:10.0.0.5',
      'user-agent': 'UA/1',
      'x-hm-bff-key': 'forged',
    };
    const done = await call('admin/me?x=1', { headers });
    expect(done.status).toBe(200);
    const [url, init] = fetchMock.mock.calls[0]!;
    const sent = new Headers(init.headers);
    expect(url).toBe('http://api.test/api/v1/admin/me?x=1');
    expect(sent.get('authorization')).toBe('Staff tok-1');
    expect(sent.get('x-hm-bff-key')).toBe('bff-key');
    expect(sent.get('x-hm-client-ip')).toBe('10.0.0.5');
    expect(sent.get('x-hm-client-ua')).toBe('UA/1');
    expect(sent.has('cookie')).toBe(false);
  });

  it('keeps the sign-in token in the sealed cookie, out of the page (DEC-067 item 3)', async () => {
    const roles = ['super_admin'];
    api(200, { session_token: 'tok-9', session_expires_at: LATER, staff: { id: 's' }, roles });
    const done = await call('admin/auth/webauthn/verify', write({ 'idempotency-key': 'k' }));
    expect(await done.json()).toEqual({ session_expires_at: LATER, staff: { id: 's' }, roles });
    const cookie = done.cookies.get(SESSION_COOKIE)!;
    expect(cookie).toMatchObject({ httpOnly: true, secure: true, sameSite: 'strict', path: '/' });
    expect(cookie.maxAge).toBeGreaterThan(7 * 3600);
    expect(open(cookie.value, KEY)).toEqual({ token: 'tok-9', expiresAt: LATER });
  });

  it('names the browser by a hash of its CSRF cookie, and passes on background calls', async () => {
    const fetchMock = api(200, {});
    await call('admin/me', { headers: { cookie: '__Host-hm_csrf=abc', 'x-hm-background': '1' } });
    const sent = new Headers(fetchMock.mock.calls[0]![1].headers);
    expect(sent.get('x-hm-client-id')).toBe(createHash('sha256').update('abc').digest('hex'));
    expect(sent.get('x-hm-background')).toBe('1');
  });

  it('ends the cookie on sign-out and when the API says the session is over', async () => {
    api(204);
    expect((await call('admin/auth/logout', write())).cookies.get(SESSION_COOKIE)?.maxAge).toBe(0);
    api(401, { error: { code: 'ADM_SESSION_EXPIRED', details: null } });
    expect((await call('admin/me')).cookies.get(SESSION_COOKIE)?.maxAge).toBe(0);
    api(401, { error: { code: 'ADM_STEP_UP_REQUIRED', details: null } });
    expect((await call('admin/me')).cookies.get(SESSION_COOKIE)).toBeUndefined();
  });

  it('answers 502 when the API cannot be reached', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => Promise.reject(new TypeError('refused'))));
    const done = await call('admin/me');
    expect(done.status).toBe(502);
    expect((await done.json()).error.code).toBe('SERVICE_UNAVAILABLE');
  });
});

describe('seal', () => {
  it('opens only what it sealed with the same key', () => {
    const sealed = seal({ token: 't', expiresAt: LATER }, KEY);
    expect(open(sealed, KEY)).toEqual({ token: 't', expiresAt: LATER });
    expect(open(sealed, Buffer.alloc(32, 8))).toBeNull();
    const tampered = `${sealed.slice(0, -2)}${sealed.endsWith('AA') ? 'AB' : 'AA'}`;
    expect(open(tampered, KEY)).toBeNull();
    expect(open('garbage', KEY)).toBeNull();
    expect(open(undefined, KEY)).toBeNull();
  });
});

describe('settings', () => {
  it('stays hidden without its keys, with localhost defaults in local and ci', () => {
    const keys = { HM_BFF_KEY: 'k', HM_SESSION_KEY: KEY.toString('base64') };
    expect(bffConfig({})).toBeNull();
    expect(bffConfig({ ...keys, HM_SESSION_KEY: 'c2hvcnQ=' })).toBeNull();
    expect(bffConfig({ ...keys, HM_ENVIRONMENT: 'production' })).toBeNull();
    expect(bffConfig(keys)).toMatchObject({ apiUrl: 'http://localhost:8000', proxyHops: 1 });
  });

  it('reads the address the nearest trusted proxy saw', () => {
    const headers = new Headers({ 'x-forwarded-for': '1.1.1.1, 10.0.0.1, 10.0.0.2' });
    expect(clientIp(headers, 1)).toBe('10.0.0.2');
    expect(clientIp(headers, 2)).toBe('10.0.0.1');
    expect(clientIp(new Headers(), 1)).toBe('');
  });
});
