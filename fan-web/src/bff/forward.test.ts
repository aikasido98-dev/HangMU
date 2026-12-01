// @vitest-environment node
import { NextRequest } from 'next/server';
import { afterEach, describe, expect, it, vi } from 'vitest';

import type { FanBffConfig } from './config';
import { INSTALLATION_COOKIE, SESSION_COOKIE } from './cookies';
import { forward } from './forward';
import { type FanSession, open, seal } from './seal';

const KEY = Buffer.alloc(32, 3);
const IID = '2b7f7c4e-8c1a-4c1e-9d3b-0a1b2c3d4e5f';
const CONFIG: FanBffConfig = {
  apiUrl: 'http://api.test',
  sessionKey: KEY,
  origin: 'http://localhost:3100',
  proxyHops: 1,
  appVersion: '1.2.0',
};
const LIVE: FanSession = { access: 'acc-1', refresh: 'ref-1', accessUntil: Date.now() + 600_000 };
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/140.0 Safari/537.36';

type Reply = { status: number; body?: unknown } | Error;
type Fetch = (url: string, init: RequestInit) => Promise<Response>;

function api(...replies: Reply[]) {
  const queue = [...replies];
  const fetchMock = vi.fn<Fetch>(async () => {
    const next = queue.shift();
    if (!next) throw new Error('no more replies');
    if (next instanceof Error) throw next;
    const text = next.body === undefined ? null : JSON.stringify(next.body);
    const headers = { 'Content-Type': 'application/json' };
    return new Response(text, { status: next.status, headers });
  });
  vi.stubGlobal('fetch', fetchMock);
  return fetchMock;
}

function call(path: string, init: { method?: string; session?: FanSession; body?: unknown } = {}) {
  const method = init.method ?? 'GET';
  const cookies = [`${INSTALLATION_COOKIE}=${IID}`, '__Host-hm_csrf=tok'];
  if (init.session) cookies.push(`${SESSION_COOKIE}=${seal(init.session, KEY)}`);
  const headers: Record<string, string> = { cookie: cookies.join('; '), 'user-agent': UA };
  if (method !== 'GET') Object.assign(headers, { origin: CONFIG.origin, 'x-csrf-token': 'tok' });
  const body = init.body === undefined ? undefined : JSON.stringify(init.body);
  const request = new NextRequest(`${CONFIG.origin}/bff/api/v1/${path}`, { method, headers, body });
  return forward(request, path.split('?')[0]!.split('/'), CONFIG);
}

function sentTo(fetchMock: ReturnType<typeof api>, index: number) {
  const [url, init] = fetchMock.mock.calls[index]!;
  return { url, headers: new Headers(init.headers), body: init.body };
}

const error = (code: string) => ({ error: { code, message: 'm', details: null, request_id: 'r' } });

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('the fan BFF (ADR-013 item 2, HM-SEC-506)', () => {
  it('signs in: the tokens go into the sealed cookie and never reach the page', async () => {
    const pair = { access_token: 'acc-9', refresh_token: 'ref-9', expires_in: 900 };
    const user = { id: 'u-1', status: 'active' };
    const fetchMock = api({ status: 200, body: { ...pair, next_step: 'none', user } });
    const done = await call('auth/otp/verify', {
      method: 'POST',
      body: { challenge_id: 'c-1', code: '123456', installation_id: 'forged' },
    });
    expect(await done.json()).toEqual({ next_step: 'none', user });
    const cookie = done.cookies.get(SESSION_COOKIE)!;
    expect(cookie).toMatchObject({ httpOnly: true, secure: true, sameSite: 'lax', path: '/' });
    expect(open(cookie.value, KEY)).toMatchObject({ access: 'acc-9', refresh: 'ref-9' });
    const sent = JSON.parse(String(sentTo(fetchMock, 0).body));
    expect(sent.installation_id).toBe(IID); // the browser cannot choose it
    expect(sent.device).toEqual({
      platform: 'web',
      app_version: '1.2.0',
      model: 'Chrome',
      os_version: 'Windows',
    });
  });

  it('fills this browser into the start of a sign-in, whatever the page sent', async () => {
    const fetchMock = api({ status: 201, body: { challenge_id: 'c-1', resend_after_seconds: 60 } });
    const phone = '0901234567';
    await call('auth/otp/start', { method: 'POST', body: { phone, installation_id: 'forged' } });
    expect(JSON.parse(String(sentTo(fetchMock, 0).body))).toEqual({ phone, installation_id: IID });
    expect(sentTo(fetchMock, 0).headers.get('x-installation-id')).toBe(IID);
  });

  it('calls the API as this browser, with the access token and the build', async () => {
    const fetchMock = api({ status: 200, body: { ok: true } });
    expect((await call('me?x=1', { session: LIVE })).status).toBe(200);
    const sent = sentTo(fetchMock, 0);
    expect(sent.url).toBe('http://api.test/api/v1/me?x=1');
    expect(sent.headers.get('authorization')).toBe('Bearer acc-1');
    expect(sent.headers.get('x-installation-id')).toBe(IID);
    expect(sent.headers.get('x-platform')).toBe('web');
    expect(sent.headers.get('x-app-version')).toBe('1.2.0');
    expect(sent.headers.has('cookie')).toBe(false);
  });

  it('refreshes an expired access token first, and keeps the new pair', async () => {
    const pair = { access_token: 'acc-2', refresh_token: 'ref-2', expires_in: 900 };
    const fetchMock = api({ status: 200, body: pair }, { status: 200, body: {} });
    const old = { ...LIVE, accessUntil: Date.now() - 1 };
    const done = await call('feed', { session: old });
    expect(done.status).toBe(200);
    expect(sentTo(fetchMock, 0).url).toBe('http://api.test/api/v1/auth/refresh');
    expect(JSON.parse(String(sentTo(fetchMock, 0).body))).toEqual({ refresh_token: 'ref-1' });
    expect(sentTo(fetchMock, 1).headers.get('authorization')).toBe('Bearer acc-2');
    expect(open(done.cookies.get(SESSION_COOKIE)!.value, KEY)).toMatchObject({ refresh: 'ref-2' });
  });

  it('sends a refused write once more after refreshing, with the same key', async () => {
    const pair = { access_token: 'acc-3', refresh_token: 'ref-3', expires_in: 900 };
    const fetchMock = api(
      { status: 401, body: error('AUTH_TOKEN_EXPIRED') },
      { status: 200, body: pair },
      { status: 201, body: { id: 'p-1' } },
    );
    const post = { body: 'xin chào' };
    const done = await call('posts', { method: 'POST', session: LIVE, body: post });
    expect(done.status).toBe(201);
    expect(fetchMock).toHaveBeenCalledTimes(3);
    expect(sentTo(fetchMock, 2).headers.get('authorization')).toBe('Bearer acc-3');
  });

  it('ends the session when the API refuses the refresh', async () => {
    api({ status: 401, body: error('AUTH_REFRESH_REUSED') });
    const done = await call('feed', { session: { ...LIVE, accessUntil: 0 } });
    expect(done.status).toBe(401);
    expect((await done.json()).error.code).toBe('AUTH_REFRESH_REUSED');
    expect(done.cookies.get(SESSION_COOKIE)?.maxAge).toBe(0);
  });

  it('keeps the session when only the network fails (no sign-out, no lost drafts)', async () => {
    api(new TypeError('connect ECONNREFUSED'));
    const done = await call('feed', { session: { ...LIVE, accessUntil: 0 } });
    expect(done.status).toBe(503);
    expect(done.cookies.get(SESSION_COOKIE)).toBeUndefined();
    api({ status: 503, body: error('SERVICE_UNAVAILABLE') });
    const busy = await call('feed', { session: { ...LIVE, accessUntil: 0 } });
    expect(busy.status).toBe(503);
    expect(busy.cookies.get(SESSION_COOKIE)).toBeUndefined();
  });

  it('signs out and ends the cookie; a revoked session ends it too', async () => {
    api({ status: 204 });
    const out = await call('auth/logout', { method: 'POST', session: LIVE });
    expect(out.cookies.get(SESSION_COOKIE)?.maxAge).toBe(0);
    api({ status: 401, body: error('AUTH_SESSION_REVOKED') });
    const revoked = await call('me', { session: LIVE });
    expect(revoked.cookies.get(SESSION_COOKIE)?.maxAge).toBe(0);
  });

  it('refuses writes from elsewhere, and hides the admin and the refresh', async () => {
    const fetchMock = api();
    const forged = new NextRequest(`${CONFIG.origin}/bff/api/v1/posts`, {
      method: 'POST',
      headers: { origin: 'https://evil.test', cookie: '__Host-hm_csrf=tok', 'x-csrf-token': 'tok' },
    });
    expect((await forward(forged, ['posts'], CONFIG)).status).toBe(403);
    expect((await call('admin/me')).status).toBe(404);
    expect((await call('auth/refresh', { method: 'POST' })).status).toBe(404);
    expect((await forward(forged, ['posts'], null)).status).toBe(503);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('gives a new browser its installation id, once', async () => {
    api({ status: 200, body: {} });
    const request = new NextRequest(`${CONFIG.origin}/bff/api/v1/config`);
    const done = await forward(request, ['config'], CONFIG);
    const iid = done.cookies.get(INSTALLATION_COOKIE);
    expect(iid?.value).toMatch(/^[0-9a-f-]{36}$/);
    expect(iid).toMatchObject({ httpOnly: true, secure: true });
  });
});
