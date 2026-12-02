// @vitest-environment node
import { NextRequest } from 'next/server';
import { describe, expect, it } from 'vitest';

import { contentSecurityPolicy, isOpenPage, proxy, safeNext } from './proxy';

const ORIGIN = 'http://localhost:3100';

describe('proxy (ADR-013 item 2, HM-NAV-007)', () => {
  it('sends a visitor without a session to sign-in, keeping where they were going', () => {
    const response = proxy(new NextRequest(`${ORIGIN}/post/p-1?c=2`));
    expect(response.status).toBe(307);
    const target = new URL(response.headers.get('location')!);
    expect(target.pathname).toBe('/welcome');
    expect(target.searchParams.get('next')).toBe('/post/p-1?c=2');
  });

  it('opens Home for a member at the root, the landing for a visitor (P-E E.2)', () => {
    const member = new NextRequest(`${ORIGIN}/`, { headers: { cookie: '__Host-hm_s=sealed' } });
    const home = proxy(member);
    expect(home.status).toBe(307);
    expect(new URL(home.headers.get('location')!).pathname).toBe('/home');
    expect(proxy(new NextRequest(`${ORIGIN}/`)).headers.get('location')).toBeNull();
  });

  it('lets anyone open the landing, sign-in, install, offline and legal pages', () => {
    for (const path of ['/', '/welcome', '/auth/otp', '/install', '/offline', '/legal/terms']) {
      expect(isOpenPage(path), path).toBe(true);
    }
    for (const path of ['/home', '/post/1', '/welcome-back', '/legalese']) {
      expect(isOpenPage(path), path).toBe(false);
    }
  });

  it('gives a page its nonce, and a new browser its CSRF and installation cookies', () => {
    const first = proxy(new NextRequest(`${ORIGIN}/welcome`));
    expect(first.headers.get('content-security-policy')).toMatch(/'nonce-[\w+/=]+'/);
    expect(first.cookies.get('__Host-hm_csrf')).toMatchObject({ secure: true, httpOnly: false });
    const iid = first.cookies.get('__Host-hm_iid');
    expect(iid?.value).toMatch(/^[0-9a-f-]{36}$/);
    expect(iid).toMatchObject({ httpOnly: true, secure: true, sameSite: 'lax' });
    const cookie = '__Host-hm_csrf=a; __Host-hm_iid=b';
    const again = proxy(new NextRequest(`${ORIGIN}/welcome`, { headers: { cookie } }));
    expect(again.cookies.getAll()).toEqual([]);
  });

  it('follows only paths of this site after sign-in', () => {
    expect(safeNext('/post/1?c=2')).toBe('/post/1?c=2');
    for (const bad of ['//evil.test', 'https://evil.test', '/\\evil.test', 'post/1', null]) {
      expect(safeNext(bad), String(bad)).toBeNull();
    }
  });

  it('allows eval and inline styles in development only', () => {
    expect(contentSecurityPolicy('n', false, true)).not.toMatch(/unsafe-(eval|inline)/);
    expect(contentSecurityPolicy('n', true, false)).toContain("'unsafe-eval'");
  });
});
