// @vitest-environment node
import { readFileSync } from 'node:fs';

import { describe, expect, it, vi } from 'vitest';

import { takeOverHandler } from '@/components/pwa/service-worker';

import manifest from './manifest';

type Handler = (event: Record<string, unknown>) => void;

/** Loads public/sw.js into a fake service worker scope and returns its event handlers. */
function serviceWorker() {
  const handlers: Record<string, Handler> = {};
  const scope = {
    location: { origin: 'https://hangmu.test' },
    addEventListener: (name: string, handler: Handler) => {
      handlers[name] = handler;
    },
    skipWaiting: vi.fn(),
    clients: { claim: vi.fn() },
  };
  const caches = {
    match: vi.fn(async () => undefined),
    open: vi.fn(async () => ({ put: vi.fn(), addAll: vi.fn() })),
    keys: vi.fn(async () => []),
  };
  const network = vi.fn(async () => new Response('ok'));
  const code = readFileSync(new URL('../../public/sw.js', import.meta.url), 'utf8');
  new Function('self', 'caches', 'fetch', code)(scope, caches, network);
  return { handlers, scope };
}

function request(path: string, mode = 'cors', method = 'GET') {
  const respondWith = vi.fn();
  return { event: { request: { url: `https://hangmu.test${path}`, mode, method }, respondWith } };
}

describe('the installable app (ADR-013 item 3)', () => {
  it('declares a standalone app with the icons phones need', () => {
    const app = manifest();
    expect(app).toMatchObject({ display: 'standalone', start_url: '/', scope: '/', lang: 'vi' });
    const sizes = (app.icons ?? []).map((icon) => `${icon.sizes}:${icon.purpose ?? 'any'}`);
    expect(sizes).toEqual(['192x192:any', '512x512:any', '512x512:maskable']);
  });

  it('never answers the API from its cache: the person’s data stays out of it', () => {
    const { handlers } = serviceWorker();
    for (const path of ['/bff/api/v1/me', '/bff/api/v1/feed?mode=latest']) {
      const { event } = request(path);
      handlers.fetch!(event);
      expect(event.respondWith).not.toHaveBeenCalled();
    }
    const write = request('/bff/api/v1/posts', 'cors', 'POST');
    handlers.fetch!(write.event);
    expect(write.event.respondWith).not.toHaveBeenCalled();
  });

  it('serves pages from the network with the offline page as fallback, assets from the cache', () => {
    const { handlers } = serviceWorker();
    const page = request('/community', 'navigate');
    handlers.fetch!(page.event);
    expect(page.event.respondWith).toHaveBeenCalledTimes(1);
    const asset = request('/_next/static/chunks/app.js');
    handlers.fetch!(asset.event);
    expect(asset.event.respondWith).toHaveBeenCalledTimes(1);
  });

  it('takes over only when the page asks ("Tải lại")', () => {
    const { handlers, scope } = serviceWorker();
    handlers.message!({ data: 'something else' });
    expect(scope.skipWaiting).not.toHaveBeenCalled();
    handlers.message!({ data: 'take-over' });
    expect(scope.skipWaiting).toHaveBeenCalledTimes(1);
  });

  it('reloads the page for a new version, never for the first install', () => {
    const reload = vi.fn();
    const firstVisit = takeOverHandler(false, reload);
    firstVisit(); // the first install claims the page: the visitor keeps what they opened
    expect(reload).not.toHaveBeenCalled();
    firstVisit(); // a later version replaces it
    expect(reload).toHaveBeenCalledTimes(1);
    const update = takeOverHandler(true, reload);
    update();
    update();
    expect(reload).toHaveBeenCalledTimes(2);
  });
});
