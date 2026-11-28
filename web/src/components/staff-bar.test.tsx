import { setHooks } from '@hangmu/api-fetch';
import type { StaffMe } from '@hangmu/api-client/model/index';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { touched } from '@/lib/session-clock';

import messages from '../../messages/vi.json';
import { StaffBar } from './staff-bar';

const ME: StaffMe = {
  staff: { id: 's-1', display_name: 'An Thử', status: 'active' },
  roles: ['super_admin', 'tech_ops'],
  permissions: [],
  declared_user_id: null,
  session_expires_at: '2026-11-28T16:00:00Z',
  session_idle_seconds: 900,
};

function show(navigate: (url: string) => void) {
  return render(
    <NextIntlClientProvider locale="vi" messages={messages}>
      <StaffBar me={ME} navigate={navigate} />
    </NextIntlClientProvider>,
  );
}

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe('StaffBar (19.5)', () => {
  it('names the person and the roles, and counts the session down to sign-in', () => {
    vi.useFakeTimers({ now: Date.parse('2026-11-28T08:00:00Z') });
    touched();
    const navigate = vi.fn();
    show(navigate);
    expect(screen.getByText('An Thử')).toBeInTheDocument();
    expect(screen.getByText('Quản trị hệ thống, Kỹ thuật và vận hành')).toBeInTheDocument();
    expect(screen.getByRole('timer')).toHaveTextContent('Phiên còn 15:00');
    act(() => vi.advanceTimersByTime(60_000));
    expect(screen.getByRole('timer')).toHaveTextContent('Phiên còn 14:00');
    act(() => vi.advanceTimersByTime(14 * 60_000));
    expect(navigate).toHaveBeenCalledWith('/sign-in?expired=1');
  });

  it('signs out through the BFF with the CSRF token, then leaves for sign-in', async () => {
    setHooks({ cookies: () => '__Host-hm_csrf=tok' });
    const fetchMock = vi.fn(async () => new Response(null, { status: 204 }));
    vi.stubGlobal('fetch', fetchMock);
    const navigate = vi.fn();
    show(navigate);
    fireEvent.click(screen.getByRole('button', { name: 'Đăng xuất' }));
    await waitFor(() => expect(navigate).toHaveBeenCalledWith('/sign-in'));
    const [url, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toBe('/bff/api/v1/admin/auth/logout');
    expect(new Headers(init.headers).get('X-CSRF-Token')).toBe('tok');
  });
});
