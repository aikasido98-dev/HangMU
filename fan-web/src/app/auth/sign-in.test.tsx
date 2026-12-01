import { setHooks } from '@hangmu/api-fetch';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { loadChallenge, saveChallenge } from '@/lib/journey';

import messages from '../../../messages/vi.json';
import Otp from './otp/page';
import Phone from './phone/page';

const router = { push: vi.fn(), replace: vi.fn(), back: vi.fn() };
vi.mock('next/navigation', () => ({ useRouter: () => router }));

type Reply = { status: number; body?: unknown };
const calls: { url: string; init: RequestInit }[] = [];

function api(routes: Record<string, Reply[]>) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string, init: RequestInit) => {
      calls.push({ url, init });
      const queue = routes[url.split('?')[0]!] ?? [];
      const next = queue.shift() ?? { status: 500 };
      const text = next.body === undefined ? null : JSON.stringify(next.body);
      return new Response(text, { status: next.status });
    }),
  );
}

const VALUES = { 'auth.otp.length': 6, 'deeplink.pending_route_ttl_minutes': 30 };
const CONFIG = { status: 200, body: { flags: {}, values: VALUES } };
const number = () => screen.getByRole('textbox', { name: 'Số di động' });

function show(page: ReactNode) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <NextIntlClientProvider locale="vi" messages={messages}>
        {page}
      </NextIntlClientProvider>
    </QueryClientProvider>,
  );
}

beforeEach(() => {
  calls.length = 0;
  setHooks({ cookies: () => '__Host-hm_csrf=tok' });
});

afterEach(() => {
  vi.unstubAllGlobals();
  sessionStorage.clear();
  router.push.mockReset();
  router.replace.mockReset();
});

const WRONG = { code: 'AUTH_OTP_INVALID', details: { attempts_left: 4 } };

describe('AUTH-02 and AUTH-05 on the web (10 §10.5, CR-295)', () => {
  it('refuses a number that is not Vietnamese before calling the API', () => {
    api({});
    show(<Phone />);
    fireEvent.change(number(), { target: { value: '12345' } });
    fireEvent.click(screen.getByRole('button', { name: 'Nhận mã' }));
    expect(screen.getByText('Số di động Việt Nam chưa đúng')).toBeInTheDocument();
    expect(calls).toHaveLength(0);
  });

  it('asks for a code once per intent and keeps the challenge for AUTH-05', async () => {
    const started = { challenge_id: 'c-1', resend_after_seconds: 60 };
    api({ '/bff/api/v1/auth/otp/start': [{ status: 201, body: started }] });
    show(<Phone />);
    fireEvent.change(number(), { target: { value: '0901 234 567' } });
    fireEvent.click(screen.getByRole('button', { name: 'Nhận mã' }));
    await waitFor(() => expect(router.push).toHaveBeenCalledWith('/auth/otp'));
    const sent = JSON.parse(String(calls[0]!.init.body));
    expect(sent.phone).toBe('+84901234567');
    expect(new Headers(calls[0]!.init.headers).get('Idempotency-Key')).toMatch(/^[0-9a-f-]{36}$/);
    expect(loadChallenge()).toMatchObject({ id: 'c-1', phone: '+84 901234567' });
  });

  it('checks a full code at once and says how many tries are left', async () => {
    saveChallenge({ phone: '+84 901234567', id: 'c-1', resendAt: Date.now() + 60_000 });
    api({
      '/bff/api/v1/config': [CONFIG],
      '/bff/api/v1/auth/otp/verify': [
        { status: 400, body: { error: { ...WRONG, request_id: 'r' } } },
        { status: 200, body: { next_step: 'dob', user: { id: 'u-1', status: 'active' } } },
      ],
    });
    show(<Otp />);
    const field = await screen.findByRole('textbox', { name: 'Mã xác minh' });
    expect(screen.getByText('Mã 6 số đã gửi tới +84 901234567')).toBeInTheDocument();
    expect(field).toHaveAttribute('autocomplete', 'one-time-code');
    fireEvent.change(field, { target: { value: '111111' } });
    expect(await screen.findByText('Mã không đúng, bạn còn 4 lần')).toBeInTheDocument();
    fireEvent.change(field, { target: { value: '123456' } });
    await waitFor(() => expect(router.replace).toHaveBeenCalledWith('/onboarding/dob'));
  });
});
