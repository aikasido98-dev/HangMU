import { CSRF_COOKIE } from '@hangmu/api-fetch';
import { type NextRequest, NextResponse } from 'next/server';

import { CSRF_ATTRIBUTES, SESSION_COOKIE } from '@/bff/cookies';

// Runs before every page (not /bff, not static files): the CSP with a fresh nonce (03 §3.10,
// 19 S4), the CSRF cookie that the pages send back with writes, and sign-in before anything else.

const OPEN_PAGES = ['/sign-in', '/activate/'];

function random(bytes: number, encoding: 'base64' | 'base64url'): string {
  return Buffer.from(crypto.getRandomValues(new Uint8Array(bytes))).toString(encoding);
}

export function contentSecurityPolicy(nonce: string, development: boolean, https: boolean): string {
  // React's development build needs eval and injects styles without a nonce.
  const scripts = [`'self'`, `'nonce-${nonce}'`, `'strict-dynamic'`];
  const styles = development ? [`'self'`, `'unsafe-inline'`] : [`'self'`, `'nonce-${nonce}'`];
  return [
    `default-src 'self'`,
    `script-src ${[...scripts, ...(development ? [`'unsafe-eval'`] : [])].join(' ')}`,
    `style-src ${styles.join(' ')}`,
    `img-src 'self' blob: data:`,
    `font-src 'self'`,
    `connect-src 'self'`,
    `object-src 'none'`,
    `base-uri 'self'`,
    `form-action 'self'`,
    `frame-ancestors 'none'`,
    ...(https ? ['upgrade-insecure-requests'] : []),
  ].join('; ');
}

export function isOpenPage(path: string): boolean {
  return OPEN_PAGES.some((page) => (page.endsWith('/') ? path.startsWith(page) : path === page));
}

export function proxy(request: NextRequest) {
  if (!isOpenPage(request.nextUrl.pathname) && !request.cookies.has(SESSION_COOKIE)) {
    return NextResponse.redirect(new URL('/sign-in', request.url));
  }
  const nonce = random(16, 'base64');
  const https = (process.env.HM_ADMIN_ORIGIN ?? '').startsWith('https://');
  const csp = contentSecurityPolicy(nonce, process.env.NODE_ENV === 'development', https);
  const headers = new Headers(request.headers);
  headers.set('x-nonce', nonce);
  headers.set('Content-Security-Policy', csp);
  const response = NextResponse.next({ request: { headers } });
  response.headers.set('Content-Security-Policy', csp);
  if (!request.cookies.has(CSRF_COOKIE)) {
    response.cookies.set(CSRF_COOKIE, random(32, 'base64url'), CSRF_ATTRIBUTES);
  }
  return response;
}

export const config = {
  matcher: [
    {
      source: '/((?!bff/|_next/static|_next/image|favicon.ico).*)',
      missing: [
        { type: 'header', key: 'next-router-prefetch' },
        { type: 'header', key: 'purpose', value: 'prefetch' },
      ],
    },
  ],
};
