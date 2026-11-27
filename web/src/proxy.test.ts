// @vitest-environment node
import { NextRequest } from 'next/server';
import { describe, expect, it } from 'vitest';

import { contentSecurityPolicy, isOpenPage, proxy } from './proxy';

const ORIGIN = 'http://localhost:3000';

describe('proxy', () => {
  it('sends a visitor without a session to sign-in first (ADM-01)', () => {
    const response = proxy(new NextRequest(`${ORIGIN}/`));
    expect(response.status).toBe(307);
    expect(response.headers.get('location')).toBe(`${ORIGIN}/sign-in`);
    expect(isOpenPage('/activate/abc')).toBe(true);
    expect(isOpenPage('/sign-in')).toBe(true);
    expect(isOpenPage('/sign-in-elsewhere')).toBe(false);
  });

  it('gives each page a fresh nonce and the CSRF cookie once (03 §3.10, 19 S4)', () => {
    const first = proxy(new NextRequest(`${ORIGIN}/sign-in`));
    const second = proxy(new NextRequest(`${ORIGIN}/sign-in`));
    const policy = first.headers.get('content-security-policy') ?? '';
    expect(policy).toMatch(/script-src 'self' 'nonce-[\w+/=]+' 'strict-dynamic'/);
    expect(policy).not.toBe(second.headers.get('content-security-policy'));
    const csrf = first.cookies.get('__Host-hm_csrf');
    expect(csrf).toMatchObject({ secure: true, sameSite: 'strict', path: '/', httpOnly: false });
    expect(csrf?.value.length).toBeGreaterThanOrEqual(43);
    const again = new NextRequest(`${ORIGIN}/sign-in`, { headers: { cookie: '__Host-hm_csrf=x' } });
    expect(proxy(again).cookies.get('__Host-hm_csrf')).toBeUndefined();
  });

  it('allows eval and inline styles in development only', () => {
    const production = contentSecurityPolicy('n', false, true);
    expect(production).not.toContain('unsafe-eval');
    expect(production).not.toContain('unsafe-inline');
    expect(production).toContain("frame-ancestors 'none'");
    expect(production).toContain('upgrade-insecure-requests');
    expect(contentSecurityPolicy('n', true, false)).toContain("'unsafe-eval'");
  });
});
