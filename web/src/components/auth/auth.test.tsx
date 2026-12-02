import { setHooks } from '@hangmu/api-fetch';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { registerKey, touchKey } from '@/lib/key';

import messages from '../../../messages/vi.json';
import { Activate } from './activate';
import { SignIn } from './sign-in';
import { askStepUp, StepUpDialog } from './step-up';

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
  vi.mocked(registerKey).mockReset();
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

describe('ADM-01, activation (HM-ADM-201, 19 S9)', () => {
  const TOKEN = 'invite-token-0123456789-abcdef';

  it('checks the code shape, registers the key, then leads to sign-in', async () => {
    api({
      [`${API}/staff/activations/options`]: [{ status: 200, body: CHALLENGE }],
      [`${API}/staff/activations`]: [{ status: 201, body: { staff: { id: 's-1' } } }],
    });
    vi.mocked(registerKey).mockResolvedValue({ id: 'new-key' });
    show(<Activate token={TOKEN} />);
    const field = screen.getByRole('textbox', { name: 'Mã kích hoạt' });
    fireEvent.change(field, { target: { value: 'ab12' } });
    fireEvent.click(screen.getByRole('button', { name: 'Đăng ký khóa bảo mật' }));
    expect(screen.getByText('Mã gồm 8 chữ cái hoặc chữ số.')).toBeInTheDocument();
    expect(calls).toHaveLength(0);
    fireEvent.change(field, { target: { value: 'ab12 cd34' } });
    fireEvent.click(screen.getByRole('button', { name: 'Đăng ký khóa bảo mật' }));
    expect(await screen.findByText(/Đã kích hoạt/)).toBeInTheDocument();
    expect(calls).toEqual([
      { url: `${API}/staff/activations/options`, body: { token: TOKEN } },
      {
        url: `${API}/staff/activations`,
        body: { token: TOKEN, activation_code: 'AB12CD34', challenge_id: 'ch-1', attestation: { id: 'new-key' } },
      },
    ]);
    expect(screen.getByRole('link', { name: 'Đến trang đăng nhập' })).toHaveAttribute('href', '/sign-in');
  });

  it('says to ask the inviter when the link or the code is not valid', async () => {
    const invalid = { error: { code: 'ADM_INVITE_INVALID', request_id: 'r-2' } };
    api({ [`${API}/staff/activations/options`]: [{ status: 422, body: invalid }] });
    show(<Activate token={TOKEN} />);
    fireEvent.change(screen.getByRole('textbox', { name: 'Mã kích hoạt' }), {
      target: { value: 'AB12CD34' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Đăng ký khóa bảo mật' }));
    expect(await screen.findByText(/Hãy liên hệ người mời/)).toBeInTheDocument();
    expect(registerKey).not.toHaveBeenCalled();
  });
});

describe('ADM-01, the step-up dialog (19 S6)', () => {
  it('answers true once the key was accepted, false when cancelled', async () => {
    api({
      [`${API}/auth/step-up/options`]: [{ status: 200, body: CHALLENGE }],
      [`${API}/auth/step-up/verify`]: [{ status: 200, body: { last_auth_at: '2026-12-03T00:00:00Z' } }],
    });
    vi.mocked(touchKey).mockResolvedValue(ASSERTION);
    show(<StepUpDialog />);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    let first!: Promise<boolean>;
    act(() => {
      first = askStepUp();
    });
    const dialog = await screen.findByRole('dialog', { name: 'Xác thực lại' });
    expect(askStepUp()).toBe(first); // a second call waits for the same answer
    fireEvent.click(screen.getByRole('button', { name: 'Chạm khóa bảo mật' }));
    await expect(first).resolves.toBe(true);
    await waitFor(() => expect(dialog).not.toBeInTheDocument());

    let second!: Promise<boolean>;
    act(() => {
      second = askStepUp();
    });
    fireEvent.click(await screen.findByRole('button', { name: 'Hủy' }));
    await expect(second).resolves.toBe(false);
  });
});
