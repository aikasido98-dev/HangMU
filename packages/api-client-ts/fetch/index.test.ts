import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { ApiError, csrfToken, hmFetch, setHooks } from './index';

type Answer = { status: number; body?: unknown; headers?: Record<string, string> };

function reply({ status, body, headers }: Answer): Response {
  const text = body === undefined ? null : JSON.stringify(body);
  const all = { 'Content-Type': 'application/json', ...headers };
  return new Response(text, { status, headers: all });
}

function envelope(code: string, details: Record<string, unknown> | null = null) {
  return { error: { code, message: 'log only', details, request_id: 'req-1' } };
}

const calls: { url: string; init: RequestInit }[] = [];

function answer(...answers: Answer[]) {
  const queue = [...answers];
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string, init: RequestInit) => {
      calls.push({ url, init });
      const next = queue.shift();
      if (!next) throw new Error('no more answers');
      return reply(next);
    }),
  );
}

function sentHeaders(index: number): Headers {
  return new Headers(calls[index]?.init.headers);
}

beforeEach(() => {
  calls.length = 0;
  setHooks({ cookies: () => 'theme=x; __Host-hm_csrf=tok-123; other=y' });
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('hmFetch', () => {
  it('sends the CSRF token with writes only (19 S4)', async () => {
    answer({ status: 200, body: { ok: 1 } }, { status: 200, body: { ok: 2 } });
    await hmFetch('/bff/api/v1/admin/me', { method: 'GET' });
    await hmFetch('/bff/api/v1/admin/auth/logout', { method: 'POST' });
    expect(sentHeaders(0).has('X-CSRF-Token')).toBe(false);
    expect(sentHeaders(1).get('X-CSRF-Token')).toBe('tok-123');
    expect(calls[1]?.init.credentials).toBe('same-origin');
  });

  it('returns data, status and headers; an empty 204 gives an empty object', async () => {
    const active = vi.fn();
    setHooks({ active, cookies: () => '' });
    answer({ status: 200, body: { staff: { id: 's1' } } }, { status: 204 });
    const me = await hmFetch<{ data: unknown; status: number }>('/me');
    const out = await hmFetch<{ data: unknown; status: number }>('/out', { method: 'POST' });
    expect(me).toMatchObject({ status: 200, data: { staff: { id: 's1' } } });
    expect(out).toMatchObject({ status: 204, data: {} });
    expect(active).toHaveBeenCalledTimes(2); // the session clock starts again (19.5)
    answer({ status: 200, body: {} });
    await hmFetch('/me', { headers: { 'X-Hm-Background': '1' } });
    expect(active).toHaveBeenCalledTimes(2); // a refresh nobody made is not activity (S5)
  });

  it('throws ApiError with the code, the details and the support code', async () => {
    answer({ status: 429, body: envelope('RATE_LIMITED', { retry_after_seconds: 840 }) });
    const error = await hmFetch('/verify', { method: 'POST' }).catch((e: unknown) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect(error).toMatchObject({ status: 429, code: 'RATE_LIMITED', requestId: 'req-1' });
    expect((error as ApiError).retryAfterSeconds).toBe(840);
  });

  it('names an answer without the envelope by its status', async () => {
    answer({ status: 502, body: 'Bad gateway' }, { status: 400, body: 'nope' });
    await expect(hmFetch('/a')).rejects.toMatchObject({ code: 'SERVICE_UNAVAILABLE' });
    await expect(hmFetch('/b')).rejects.toMatchObject({ code: 'INTERNAL_ERROR' });
  });

  it('asks for the key on ADM_STEP_UP_REQUIRED, then sends the request again (S6)', async () => {
    const stepUp = vi.fn(async () => true);
    setHooks({ stepUp, cookies: () => '' });
    answer({ status: 401, body: envelope('ADM_STEP_UP_REQUIRED') }, { status: 200, body: {} });
    const init = { method: 'POST', headers: { 'Idempotency-Key': 'ik-1' }, body: '{"a":1}' };
    const done = await hmFetch<{ status: number }>('/admin/config', init);
    expect(done.status).toBe(200);
    expect(stepUp).toHaveBeenCalledTimes(1);
    expect(calls).toHaveLength(2);
    expect(sentHeaders(1).get('Idempotency-Key')).toBe('ik-1');
    expect(calls[1]?.init.body).toBe('{"a":1}');
  });

  it('does not send again when the person closes the step-up dialog', async () => {
    setHooks({ stepUp: async () => false, cookies: () => '' });
    answer({ status: 401, body: envelope('ADM_STEP_UP_REQUIRED') });
    await expect(hmFetch('/admin/config', { method: 'POST' })).rejects.toMatchObject({
      status: 401,
      code: 'ADM_STEP_UP_REQUIRED',
    });
    expect(calls).toHaveLength(1);
  });

  it('sends the person to sign-in when the session has ended (19.5)', async () => {
    const expired = vi.fn();
    setHooks({ expired, stepUp: async () => true, cookies: () => '' });
    answer({ status: 401, body: envelope('ADM_SESSION_EXPIRED') });
    await expect(hmFetch('/admin/me')).rejects.toMatchObject({ code: 'ADM_SESSION_EXPIRED' });
    expect(expired).toHaveBeenCalledTimes(1);
    answer({ status: 401, body: envelope('ADM_WEBAUTHN_FAILED') });
    await expect(hmFetch('/verify', { method: 'POST' })).rejects.toBeInstanceOf(ApiError);
    expect(expired).toHaveBeenCalledTimes(1); // a wrong key is not an ended session
    answer({ status: 401, body: envelope('AUTH_SESSION_REVOKED') });
    await expect(hmFetch('/feed')).rejects.toBeInstanceOf(ApiError);
    expect(expired).toHaveBeenCalledTimes(2); // a fan session revoked elsewhere
  });
});

describe('csrfToken', () => {
  it('reads the cookie the BFF set, and nothing else', () => {
    expect(csrfToken('a=1; __Host-hm_csrf=abc=; b=2')).toBe('abc=');
    expect(csrfToken('hm_csrf=abc')).toBeNull();
    expect(csrfToken('')).toBeNull();
  });
});
