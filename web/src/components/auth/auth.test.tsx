import { setHooks } from '@hangmu/api-fetch';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { touchKey } from '@/lib/key';

import messages from '../../../messages/vi.json';
import { SignIn } from './sign-in';

vi.mock('@/lib/key', () => ({
  touchKey: vi.fn(),
  registerKey: vi.fn(),
  keyDeclined: (error: unknown) => error instanceof Error && error.name === 'NotAllowedError',
}));

type Reply = { status: number; body?: unknown };
const calls: { url: string; body: unknown }[] = [];

function api(routes: Record<string, Reply[]>) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string, init: RequestInit = {}) => {
      calls.push({ url, body: typeof init.body === 'string' ? JSON.parse(init.body) : undefined });
      const next = routes[url]?.shift() ?? { status: 500 };
      return new Response(next.body === undefined ? null : JSON.stringify(next.body), {
        status: next.status,
      });
    }),
  );
}

function show(node: ReactNode) {
  return render(
    <NextIntlClientProvider locale="vi" messages={messages}>
      {node}
    </NextIntlClientProvider>,
  );
}

const API = '/bff/api/v1/admin';
const CHALLENGE = { challenge_id: 'ch-1', public_key: { challenge: 'abc' } };
const ASSERTION = { id: 'cred-1', type: 'public-key' };
const declined = Object.assign(new Error('closed'), { name: 'NotAllowedError' });

beforeEach(() => {
  calls.length = 0;
  setHooks({ cookies: () => '__Host-hm_csrf=tok' });
  vi.mocked(touchKey).mockReset();
});
afterEach(() => vi.unstubAllGlobals());

describe('ADM-01, sign-in with the security key (HM-ADM-502, AC-ADM-03)', () => {
  it('answers the challenge with the key and opens the portal', async () => {
    api({
      [`${API}/auth/webauthn/options`]: [{ status: 200, body: CHALLENGE }],
      [`${API}/auth/webauthn/verify`]: [{ status: 200, body: {} }],
    });
    vi.mocked(touchKey).mockResolvedValue(ASSERTION);
    const navigate = vi.fn();
    show(<SignIn expired={false} navigate={navigate} />);
    fireEvent.click(screen.getByRole('button', { name: 'Đăng nhập bằng khóa bảo mật' }));
    await waitFor(() => expect(navigate).toHaveBeenCalledWith('/'));
    expect(touchKey).toHaveBeenCalledWith({ challenge: 'abc' });
    expect(calls.at(-1)).toEqual({
      url: `${API}/auth/webauthn/verify`,
      body: { challenge_id: 'ch-1', credential: ASSERTION },
    });
  });

  it('says a wrong key, a lock and a closed prompt apart, and that a session ended', async () => {
    const wrong = { error: { code: 'ADM_WEBAUTHN_FAILED', request_id: 'r-1' } };
    const locked = { error: { code: 'RATE_LIMITED', details: { retry_after_seconds: 900 } } };
    api({
      [`${API}/auth/webauthn/options`]: [
        { status: 200, body: CHALLENGE },
        { status: 200, body: CHALLENGE },
        { status: 200, body: CHALLENGE },
      ],
      [`${API}/auth/webauthn/verify`]: [
        { status: 401, body: wrong },
        { status: 429, body: locked },
      ],
    });
    vi.mocked(touchKey)
      .mockResolvedValueOnce(ASSERTION)
      .mockResolvedValueOnce(ASSERTION)
      .mockRejectedValueOnce(declined);
    const navigate = vi.fn();
    show(<SignIn expired navigate={navigate} />);
    expect(screen.getByText('Phiên làm việc đã hết. Vui lòng đăng nhập lại.')).toBeInTheDocument();
    const button = screen.getByRole('button', { name: 'Đăng nhập bằng khóa bảo mật' });
    fireEvent.click(button);
    expect(await screen.findByText(/Khóa bảo mật không được chấp nhận/)).toBeInTheDocument();
    await waitFor(() => expect(button).toBeEnabled());
    fireEvent.click(button);
    expect(await screen.findByText('Vui lòng thử lại sau 15 phút.')).toBeInTheDocument();
    await waitFor(() => expect(button).toBeEnabled());
    fireEvent.click(button);
    expect(await screen.findByText(/Chưa nhận được khóa bảo mật/)).toBeInTheDocument();
    expect(calls.filter((call) => call.url.endsWith('/verify'))).toHaveLength(2);
    expect(navigate).not.toHaveBeenCalled();
  });
});
