import { CSRF_COOKIE } from '@hangmu/api-fetch';
import { type NextRequest, NextResponse } from 'next/server';

import {
  CSRF_ATTRIBUTES,
  INSTALLATION_ATTRIBUTES,
  INSTALLATION_COOKIE,
  SESSION_COOKIE,
} from '@/bff/cookies';

// Runs before every page (not /bff, not static files): a CSP with a fresh nonce (03 §3.10), the
// CSRF and installation cookies (ADR-013 item 2), and sign-in before any page that needs a
// session, coming back to it afterwards (HM-NAV-007). For a member, `/` is Home (P-E E.2, NAV-02):
// the installed app starts there (manifest start_url).

/** Pages a visitor without a session may open: the landing, sign-in, install, offline, legal. */
const OPEN = ['/', '/welcome', '/auth', '/install', '/offline', '/legal', '/about'];

function random(bytes: number, encoding: 'base64' | 'base64url'): string {
  return Buffer.from(crypto.getRandomValues(new Uint8Array(bytes))).toString(encoding);
}

export function isOpenPage(path: string): boolean {
  return OPEN.some((page) => path === page || (page !== '/' && path.startsWith(`${page}/`)));
}

/** Only a path of this site: one leading slash, no scheme, no host (CR-295 §1.5). */
export function safeNext(value: string | null): string | null {
  if (!value || !value.startsWith('/') || value.startsWith('//') || value.includes('\\')) {
    return null;
  }
  return value;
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

export function proxy(request: NextRequest) {
  const { pathname, search } = request.nextUrl;
  const member = request.cookies.has(SESSION_COOKIE);
  if (pathname === '/' && member) return NextResponse.redirect(new URL('/home', request.url));
  if (!isOpenPage(pathname) && !member) {
    const welcome = new URL('/welcome', request.url);
    welcome.searchParams.set('next', `${pathname}${search}`);
    return NextResponse.redirect(welcome);
  }
  const nonce = random(16, 'base64');
  const https = (process.env.HM_FAN_ORIGIN ?? '').startsWith('https://');
  const csp = contentSecurityPolicy(nonce, process.env.NODE_ENV === 'development', https);
  const headers = new Headers(request.headers);
  headers.set('x-nonce', nonce);
  headers.set('Content-Security-Policy', csp);
  const response = NextResponse.next({ request: { headers } });
  response.headers.set('Content-Security-Policy', csp);
  if (!request.cookies.has(CSRF_COOKIE)) {
    response.cookies.set(CSRF_COOKIE, random(32, 'base64url'), CSRF_ATTRIBUTES);
  }
  if (!request.cookies.has(INSTALLATION_COOKIE)) {
    response.cookies.set(INSTALLATION_COOKIE, crypto.randomUUID(), INSTALLATION_ATTRIBUTES);
  }
  return response;
}

export const config = {
  matcher: [
    {
      source:
        '/((?!bff/|_next/static|_next/image|icons/|sw\\.js|manifest\\.webmanifest).*)',
      missing: [
        { type: 'header', key: 'next-router-prefetch' },
        { type: 'header', key: 'purpose', value: 'prefetch' },
      ],
    },
  ],
};
