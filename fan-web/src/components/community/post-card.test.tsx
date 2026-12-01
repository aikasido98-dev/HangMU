import { setHooks } from '@hangmu/api-fetch';
import type { Post } from '@hangmu/api-client/model/index';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import messages from '../../../messages/vi.json';
import { PostCard } from './post-card';

const ME = 'u-me';
const VALUES = { 'comm.edit.window_minutes': 15, 'ui.feed.card.collapsed_lines': 6 };
const POST: Post = {
  id: 'p-1',
  author: { id: ME, nickname: 'fan.cuong', avatar_preset: 'avatar-01' },
  body: 'Trận này hay quá',
  status: 'published',
  audience_restriction: 'all',
  comments_locked: false,
  comment_count: 2,
  reaction_count: 5,
  liked: false,
  created_at: new Date().toISOString(),
  published_at: new Date().toISOString(),
  edited_at: null,
};

type Reply = { status: number; body?: unknown };

function api(routes: Record<string, Reply[]>) {
  const fetchMock = vi.fn(async (url: string) => {
    const key = url.split('?')[0]!;
    if (key === '/bff/session') return Response.json({ user_id: ME, age_band: '18_plus' });
    if (key === '/bff/api/v1/config') return Response.json({ flags: {}, values: VALUES });
    const next = routes[key]?.shift() ?? { status: 500 };
    const text = next.body === undefined ? null : JSON.stringify(next.body);
    return new Response(text, { status: next.status });
  });
  vi.stubGlobal('fetch', fetchMock);
  return fetchMock;
}

function show(post: Post) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <NextIntlClientProvider locale="vi" messages={messages}>
        <PostCard post={post} />
      </NextIntlClientProvider>
    </QueryClientProvider>,
  );
}

beforeEach(() => setHooks({ cookies: () => '__Host-hm_csrf=tok' }));
afterEach(() => vi.unstubAllGlobals());

describe('PostCard (12.5, P-E E.9.1)', () => {
  it('likes at once, and goes back with a word when the server refuses (HM-UX-003)', async () => {
    api({ '/bff/api/v1/reactions/post/p-1': [{ status: 500 }] });
    show(POST);
    const like = screen.getByRole('button', { name: 'Thích' });
    fireEvent.click(like);
    expect(like).toHaveTextContent('6');
    expect(await screen.findByText('Chưa thích được. Thử lại nhé.')).toBeInTheDocument();
    expect(like).toHaveTextContent('5');
  });

  it('tells its author why nobody else sees a post that waits (R14, AC-COMM-13)', async () => {
    api({});
    show({ ...POST, status: 'pending_moderation', published_at: null });
    expect(await screen.findByText('Đang chờ duyệt')).toBeInTheDocument();
    expect(screen.getByText(/chỉ bạn nhìn thấy bài này/)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Chia sẻ' })).toBeNull(); // R33
  });

  it('deletes only after saying what follows (HM-UX-005)', async () => {
    const fetchMock = api({ '/bff/api/v1/posts/p-1': [{ status: 204 }] });
    show(POST);
    fireEvent.click(await screen.findByRole('button', { name: 'Xóa' }));
    expect(screen.getByText(/không còn hiện ở đâu nữa/)).toBeInTheDocument();
    const buttons = screen.getAllByRole('button', { name: 'Xóa' });
    fireEvent.click(buttons[buttons.length - 1]!);
    expect(await screen.findByText('Đã xóa bài viết')).toBeInTheDocument();
    await waitFor(() =>
      expect(fetchMock.mock.calls.some(([url]) => url === '/bff/api/v1/posts/p-1')).toBe(true),
    );
  });
});
