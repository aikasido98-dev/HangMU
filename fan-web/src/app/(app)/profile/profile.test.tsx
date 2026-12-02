import { setHooks } from '@hangmu/api-fetch';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { FollowList } from '@/components/profile/follow-list';

import messages from '../../../../messages/vi.json';
import Privacy from '../settings/privacy/page';
import EditProfile from './edit/page';

const router = { push: vi.fn(), replace: vi.fn(), back: vi.fn() };
vi.mock('next/navigation', () => ({ useRouter: () => router }));

type Reply = { status: number; body?: unknown };
type Call = { url: string; method: string; body: unknown; ifMatch: string | null };
const calls: Call[] = [];

function api(routes: Record<string, Reply[]>) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string, init: RequestInit = {}) => {
      const method = init.method ?? 'GET';
      const body = typeof init.body === 'string' ? JSON.parse(init.body) : undefined;
      calls.push({ url, method, body, ifMatch: new Headers(init.headers).get('if-match') });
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
const VALUES = {
  'prof.nickname.min_chars': 3,
  'prof.nickname.max_chars': 30,
  'prof.bio.max_chars': 160,
  'prof.favorite_text.max_chars': 50,
  'prof.fan_since.min_year': 1900,
};
const CONFIG = { status: 200, body: { flags: {}, values: VALUES } };
const LEVELS = {
  bio: 'public',
  favorite_player_text: 'public',
  favorite_era_text: 'public',
  favorite_topics_text: 'public',
  fan_since_year: 'public',
  follow_lists: 'public',
  prediction_stats: 'public',
};
const ME = {
  id: 'u-1',
  status: 'active',
  nickname: 'fan.thu_nghiem',
  avatar_preset: 'p01',
  version: 3,
  next_step: 'none',
  bio: 'Fan từ bé',
  favorite_player_text: null,
  favorite_era_text: null,
  favorite_topics_text: null,
  fan_since_year: 2001,
  field_visibility: LEVELS,
  counts: { followers: 2, following: 1, posts: 0 },
  nickname_changeable_at: null,
};

beforeEach(() => {
  calls.length = 0;
  setHooks({ cookies: () => '__Host-hm_csrf=tok' });
});

afterEach(() => {
  vi.unstubAllGlobals();
  router.push.mockReset();
});

describe('PROF-03, editing my profile (HM-PROF-001, HM-PROF-101, HM-API-202)', () => {
  it('sends only the changed fields with the version it was opened on', async () => {
    api({
      [`GET ${API}/me`]: [{ status: 200, body: ME }],
      [`GET ${API}/config`]: [CONFIG],
      [`PATCH ${API}/me`]: [{ status: 200, body: { ...ME, version: 4, bio: 'Fan từ năm 2001' } }],
    });
    show(<EditProfile />);
    const bio = await screen.findByRole('textbox', { name: 'Giới thiệu' });
    fireEvent.change(bio, { target: { value: 'Fan từ năm 2001' } });
    const [bioLevel] = screen.getAllByRole('combobox', { name: 'Ai xem được' });
    fireEvent.change(bioLevel!, { target: { value: 'followers' } });
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }));
    await waitFor(() => expect(router.push).toHaveBeenCalledWith('/profile'));
    const saved = calls.find((call) => call.method === 'PATCH');
    expect(saved?.ifMatch).toBe('"v3"');
    expect(saved?.body).toEqual({ bio: 'Fan từ năm 2001', field_visibility: { bio: 'followers' } });
  });

  it('locks the nickname until it may change again, with the date', async () => {
    const later = new Date(Date.now() + 10 * 86_400_000).toISOString();
    api({
      [`GET ${API}/me`]: [{ status: 200, body: { ...ME, nickname_changeable_at: later } }],
      [`GET ${API}/config`]: [CONFIG],
    });
    show(<EditProfile />);
    expect(await screen.findByRole('textbox', { name: /^Nickname/ })).toBeDisabled();
    expect(screen.getByText(/Bạn có thể đổi nickname lần tiếp theo từ/)).toBeInTheDocument();
  });

  it('reloads when the profile changed elsewhere, and says so', async () => {
    api({
      [`GET ${API}/me`]: [
        { status: 200, body: ME },
        { status: 200, body: { ...ME, version: 5, bio: 'Sửa ở máy khác' } },
      ],
      [`GET ${API}/config`]: [CONFIG],
      [`PATCH ${API}/me`]: [{ status: 412, body: { error: { code: 'PRECONDITION_FAILED' } } }],
    });
    show(<EditProfile />);
    fireEvent.change(await screen.findByRole('textbox', { name: 'Giới thiệu' }), {
      target: { value: 'Bản của tôi' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }));
    expect(await screen.findByText(/Hồ sơ vừa được sửa ở nơi khác/)).toBeInTheDocument();
    expect(await screen.findByDisplayValue('Sửa ở máy khác')).toBeInTheDocument();
    expect(router.push).not.toHaveBeenCalled();
  });
});

describe('PRIV-01, who sees what (HM-PROF-101, HM-PROF-103)', () => {
  it('saves the levels that changed and keeps the page', async () => {
    api({
      [`GET ${API}/me`]: [{ status: 200, body: ME }, { status: 200, body: { ...ME, version: 4 } }],
      [`PATCH ${API}/me`]: [{ status: 200, body: { ...ME, version: 4 } }],
    });
    show(<Privacy />);
    const lists = await screen.findByRole('combobox', {
      name: 'Danh sách người theo dõi và đang theo dõi',
    });
    expect(screen.getByRole('button', { name: 'Lưu' })).toBeDisabled();
    fireEvent.change(lists, { target: { value: 'private' } });
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }));
    expect(await screen.findByText('Đã lưu')).toBeInTheDocument();
    const saved = calls.find((call) => call.method === 'PATCH');
    expect(saved?.body).toEqual({ field_visibility: { follow_lists: 'private' } });
    expect(saved?.ifMatch).toBe('"v3"');
  });
});

describe('PROF-04, followers and following (HM-PROF-203)', () => {
  const member = (id: string, nickname: string, following: boolean) => ({
    id,
    nickname,
    avatar_preset: 'p01',
    following,
  });

  it('lists page by page, with a Follow button on every row but mine', async () => {
    api({
      [`GET /bff/session`]: [{ status: 200, body: { user_id: 'u-1', age_band: '18_plus', scope: 'user' } }],
      [`GET ${API}/users/u-2/followers`]: [
        {
          status: 200,
          body: {
            data: [member('u-1', 'toi.day', false), member('u-3', 'ban.moi', false)],
            next_cursor: 'c2',
            has_more: true,
          },
        },
      ],
      [`GET ${API}/users/u-2/followers?cursor=c2`]: [
        { status: 200, body: { data: [member('u-4', 'fan.cu', true)], next_cursor: null, has_more: false } },
      ],
      [`PUT ${API}/users/u-3/follow`]: [{ status: 204 }],
    });
    show(<FollowList userId="u-2" side="followers" />);
    const rows = await screen.findAllByRole('listitem');
    expect(within(rows[0]!).queryByRole('button')).toBeNull(); // my own row
    fireEvent.click(within(rows[1]!).getByRole('button', { name: 'Theo dõi' }));
    expect(await within(rows[1]!).findByRole('button', { name: 'Đang theo dõi' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Xem thêm' }));
    expect(await screen.findByText('@fan.cu')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Người theo dõi' })).toHaveAttribute('aria-current', 'page');
  });

  it('answers like missing content when the list is not for the viewer (HM-NAV-008)', async () => {
    api({
      [`GET /bff/session`]: [{ status: 200, body: { user_id: 'u-1', age_band: '18_plus', scope: 'user' } }],
      [`GET ${API}/users/u-9/following`]: [{ status: 404, body: { error: { code: 'NOT_FOUND' } } }],
    });
    show(<FollowList userId="u-9" side="following" />);
    expect(await screen.findByText(/không tồn tại hoặc bạn không thể xem/)).toBeInTheDocument();
  });
});
