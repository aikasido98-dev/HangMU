import { setHooks } from '@hangmu/api-fetch';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import messages from '../../../../messages/vi.json';
import PhoneChange from './account/phone/page';
import Account from './account/page';
import Sessions from './sessions/page';

type Reply = { status: number; body?: unknown };
const calls: { url: string; method: string; body: unknown }[] = [];

function api(routes: Record<string, Reply[]>) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string, init: RequestInit) => {
      const method = init.method ?? 'GET';
      const body = typeof init.body === 'string' ? JSON.parse(init.body) : undefined;
      calls.push({ url, method, body });
      const queue = routes[`${method} ${url}`] ?? [];
      const next = queue.shift() ?? { status: 500 };
      const text = next.body === undefined ? null : JSON.stringify(next.body);
      return new Response(text, { status: next.status });
    }),
  );
}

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

const API = '/bff/api/v1';
const SEEN = new Date().toISOString();
const THIS = { id: 's-1', platform: 'web', device_model: 'Chrome', app_version: '1.0.0' };
const OTHER = { id: 's-2', platform: 'android', device_model: null, app_version: '1.0.0' };
const ROWS = {
  data: [
    { ...THIS, created_at: SEEN, last_seen_at: SEEN, current: true },
    { ...OTHER, created_at: SEEN, last_seen_at: SEEN, current: false },
  ],
};
const CONFIG = { status: 200, body: { flags: {}, values: { 'auth.otp.length': 6 } } };

beforeEach(() => {
  calls.length = 0;
  setHooks({ cookies: () => '__Host-hm_csrf=tok' });
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('AUTH-11, sessions and devices (HM-AUTH-012, AC-AUTH-03)', () => {
  it('names this device and ends another one only after asking', async () => {
    api({
      [`GET ${API}/me/sessions`]: [{ status: 200, body: ROWS }, { status: 200, body: ROWS }],
      [`DELETE ${API}/me/sessions/s-2`]: [{ status: 204 }],
    });
    show(<Sessions />);
    expect(await screen.findByText('Thiết bị này')).toBeInTheDocument();
    expect(screen.getByText('Chrome')).toBeInTheDocument();
    const rows = screen.getAllByRole('listitem');
    fireEvent.click(within(rows[1]!).getByRole('button', { name: 'Đăng xuất' }));
    const dialog = screen.getByRole('dialog', { name: 'Đăng xuất thiết bị này?' });
    expect(calls.some((call) => call.method === 'DELETE')).toBe(false);
    fireEvent.click(within(dialog).getByRole('button', { name: 'Đăng xuất' }));
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
    expect(calls.map((call) => `${call.method} ${call.url}`)).toContain(
      `DELETE ${API}/me/sessions/s-2`,
    );
  });

  it('ends every other session at once', async () => {
    api({
      [`GET ${API}/me/sessions`]: [{ status: 200, body: ROWS }, { status: 200, body: ROWS }],
      [`DELETE ${API}/me/sessions?scope=others`]: [{ status: 204 }],
    });
    show(<Sessions />);
    fireEvent.click(await screen.findByRole('button', { name: 'Đăng xuất các thiết bị khác' }));
    const dialog = screen.getByRole('dialog', { name: 'Đăng xuất mọi thiết bị khác?' });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Đăng xuất' }));
    await waitFor(() =>
      expect(calls.map((call) => `${call.method} ${call.url}`)).toContain(
        `DELETE ${API}/me/sessions?scope=others`,
      ),
    );
  });
});

describe('AUTH-10, the account (HM-AUTH-010)', () => {
  it('shows the number and the date of birth as the server masked them', async () => {
    const account = {
      phone_masked: '+84 91* *** 101',
      birth_date_masked: '**/**/1994',
      status: 'active',
      deletion_scheduled_for: null,
    };
    api({ [`GET ${API}/me/account`]: [{ status: 200, body: account }] });
    show(<Account />);
    expect(await screen.findByText('+84 91* *** 101')).toBeInTheDocument();
    expect(screen.getByText('**/**/1994')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Đổi số điện thoại' })).toHaveAttribute(
      'href',
      '/settings/account/phone',
    );
  });
});

describe('AUTH-14, changing the number (HM-AUTH-015)', () => {
  const ids = { new: 'c-new', old: 'c-old' };

  it('needs the code sent to the new number and the one sent to the current number', async () => {
    api({
      [`GET ${API}/config`]: [CONFIG],
      [`POST ${API}/me/phone-change`]: [
        { status: 200, body: { challenge_ids: ids, resend_after_seconds: 60 } },
      ],
      [`POST ${API}/me/phone-change/verify`]: [
        { status: 400, body: { error: { code: 'AUTH_OTP_INVALID', request_id: 'r-1' } } },
        { status: 204 },
      ],
    });
    show(<PhoneChange />);
    fireEvent.change(screen.getByRole('textbox', { name: 'Số di động mới' }), {
      target: { value: '0912 000 202' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Gửi mã xác minh' }));
    const fresh = await screen.findByRole('textbox', { name: 'Mã gửi tới số mới' });
    const current = screen.getByRole('textbox', { name: 'Mã gửi tới số hiện tại' });
    const change = screen.getByRole('button', { name: 'Đổi số' });
    expect(calls.find((call) => call.url.endsWith('/me/phone-change'))?.body).toEqual({
      new_phone: '+84912000202',
    });
    await waitFor(() => expect(change).toBeDisabled());
    fireEvent.change(fresh, { target: { value: '111111' } });
    expect(change).toBeDisabled(); // one code is not enough
    fireEvent.change(current, { target: { value: '222222' } });
    fireEvent.click(change);
    expect(await screen.findByRole('alert')).toHaveTextContent('Mã không đúng hoặc đã hết hạn.');
    fireEvent.change(current, { target: { value: '222223' } });
    fireEvent.click(change);
    expect(await screen.findByText(/Đã đổi số điện thoại/)).toBeInTheDocument();
    const sent = calls.filter((call) => call.url.endsWith('/verify')).map((call) => call.body);
    expect(sent).toEqual([
      { challenge_ids: ids, codes: { new: '111111', old: '222222' } },
      { challenge_ids: ids, codes: { new: '111111', old: '222223' } },
    ]);
  });
});
