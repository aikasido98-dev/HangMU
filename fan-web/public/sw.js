// The service worker of Hang MU (ADR-013 item 3). Written by hand and kept small:
// - the offline page and the icons are kept at install;
// - built assets (/_next/static, versioned by name) come from the cache first;
// - pages come from the network, and the offline page shows when there is none;
// - /bff (the API, the person's data) never touches the cache;
// - a new version waits until the page asks it to take over ("Tải lại").
const VERSION = 'hangmu-v1';
const SHELL = ['/offline', '/icons/icon-192.png', '/icons/icon-512.png', '/manifest.webmanifest'];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(VERSION).then((cache) => cache.addAll(SHELL)));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== VERSION).map((key) => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener('message', (event) => {
  if (event.data === 'take-over') self.skipWaiting();
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== self.location.origin) return;
  if (url.pathname.startsWith('/bff/')) return; // the person's data stays out of the cache
  if (url.pathname.startsWith('/_next/static/') || url.pathname.startsWith('/icons/')) {
    event.respondWith(
      caches.match(request).then(
        (kept) =>
          kept ||
          fetch(request).then((fresh) => {
            const copy = fresh.clone();
            if (fresh.ok) caches.open(VERSION).then((cache) => cache.put(request, copy));
            return fresh;
          }),
      ),
    );
    return;
  }
  if (request.mode === 'navigate') {
    event.respondWith(fetch(request).catch(() => caches.match('/offline')));
  }
});
