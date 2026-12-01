// @vitest-environment node
import { afterEach, describe, expect, it, vi } from 'vitest';

import { type FanBffConfig, fanBffConfig } from './config';
import { deviceOf } from './device';
import { open, seal } from './seal';
import { renew } from './upstream';

const KEY = Buffer.alloc(32, 5);
const CONFIG: FanBffConfig = {
  apiUrl: 'http://api.test',
  sessionKey: KEY,
  origin: 'http://localhost:3100',
  proxyHops: 1,
  appVersion: '1.0.0',
};
const SESSION = { access: 'a', refresh: 'r', accessUntil: 0 };

function answering(status: number, body: unknown) {
  const reply = async () => new Response(JSON.stringify(body), { status });
  vi.stubGlobal('fetch', vi.fn(reply));
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('the sealed session (HM-SEC-506)', () => {
  it('opens only what it sealed with the same key', () => {
    const sealed = seal({ access: 'x', refresh: 'y', accessUntil: 1 }, KEY);
    expect(open(sealed, KEY)).toEqual({ access: 'x', refresh: 'y', accessUntil: 1 });
    expect(open(sealed, Buffer.alloc(32, 6))).toBeNull();
    expect(open(`${sealed.slice(0, -2)}AA`, KEY)).toBeNull();
    expect(open('nope', KEY)).toBeNull();
  });
});

describe('renew', () => {
  it('gives the new pair', async () => {
    answering(200, { access_token: 'a2', refresh_token: 'r2', expires_in: 60 });
    const result = await renew(SESSION, new Headers(), CONFIG);
    expect(result).toMatchObject({ session: { access: 'a2', refresh: 'r2' } });
  });

  it('ends only on a refusal; a busy or unreachable API keeps the session', async () => {
    answering(401, { error: { code: 'AUTH_REFRESH_INVALID' } });
    expect(await renew(SESSION, new Headers(), CONFIG)).toEqual({ ended: 'AUTH_REFRESH_INVALID' });
    answering(429, { error: { code: 'RATE_LIMITED' } });
    expect(await renew(SESSION, new Headers(), CONFIG)).toEqual({ unreachable: true });
    vi.stubGlobal('fetch', vi.fn(async () => Promise.reject(new TypeError('offline'))));
    expect(await renew(SESSION, new Headers(), CONFIG)).toEqual({ unreachable: true });
  });
});

describe('settings and devices', () => {
  it('needs its session key, with localhost defaults in local and ci', () => {
    const key = KEY.toString('base64');
    expect(fanBffConfig({})).toBeNull();
    expect(fanBffConfig({ HM_SESSION_KEY: key, HM_ENVIRONMENT: 'production' })).toBeNull();
    expect(fanBffConfig({ HM_SESSION_KEY: key })).toMatchObject({
      apiUrl: 'http://localhost:8000',
      origin: 'http://localhost:3100',
      appVersion: '1.0.0',
    });
  });

  it('names the browser and the system, never the whole User-Agent', () => {
    const iphone = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Safari/604.1';
    const windows = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/140.0 Safari/537.36';
    expect(deviceOf(iphone)).toEqual({ model: 'Safari', os_version: 'iOS' });
    expect(deviceOf(`${windows} Edg/140.0`)).toEqual({ model: 'Edge', os_version: 'Windows' });
    expect(deviceOf(null)).toEqual({ model: 'Trình duyệt', os_version: 'Khác' });
  });
});
