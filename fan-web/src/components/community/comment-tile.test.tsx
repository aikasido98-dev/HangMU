import { setHooks } from '@hangmu/api-fetch';
import type { Comment } from '@hangmu/api-client/model/index';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import messages from '../../../messages/vi.json';
import { CommentTile } from './comment-tile';

const VALUES = { 'comm.comment.max_chars': 2000 };
const sent: { key: string | null; body: unknown }[] = [];

function api(answers: (number | Error)[]) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string, init?: RequestInit) => {
      if (url === '/bff/session') return Response.json({ user_id: 'u-1', age_band: '18_plus' });
      if (url === '/bff/api/v1/config') return Response.json({ flags: {}, values: VALUES });
      sent.push({
        key: new Headers(init?.headers).get('Idempotency-Key'),
        body: JSON.parse(String(init?.body)),
      });
      const next = answers.shift() ?? 500;
      if (next instanceof Error) throw next;
      return new Response(next === 201 ? JSON.stringify({ id: 'c-9' }) : null, { status: next });
    }),
  );
}

function show(node: ReactNode) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <NextIntlClientProvider locale="vi" messages={messages}>
        {node}
      </NextIntlClientProvider>
    </QueryClientProvider>,
  );
}

beforeEach(() => {
  sent.length = 0;
  setHooks({ cookies: () => '__Host-hm_csrf=tok' });
});
afterEach(() => vi.unstubAllGlobals());

describe('CommentTile (12.5, R44)', () => {
  const base: Comment = {
    id: 'c-1',
    post_id: 'p-1',
    parent_comment_id: null,
    kind: 'tombstone',
    tombstone: 'deleted',
    reply_count: 2,
    created_at: new Date().toISOString(),
  };

  it('keeps the place of a deleted comment and hides one from a minor', () => {
    api([]);
    const { rerender } = show(<CommentTile comment={base} />);
    expect(screen.getByText('Bình luận đã bị xóa')).toBeInTheDocument();
    rerender(
      <QueryClientProvider client={new QueryClient()}>
        <NextIntlClientProvider locale="vi" messages={messages}>
          <CommentTile comment={{ ...base, kind: 'hidden_for_minor', tombstone: undefined }} />
        </NextIntlClientProvider>
      </QueryClientProvider>,
    );
    expect(screen.getByText('Nội dung đã ẩn')).toBeInTheDocument();
  });
});

describe('CommentTile, editing and who liked (HM-COMM-103, HM-COMM-121)', () => {
  const mine: Comment = {
    id: 'c-2',
    post_id: 'p-1',
    parent_comment_id: null,
    kind: 'comment',
    author: { id: 'u-1', nickname: 'toi.day', avatar_preset: 'p01' },
    body: 'Hàng thủ chơi chắc',
    status: 'published',
    reply_count: 0,
    reaction_count: 2,
    liked: false,
    version: 2,
    created_at: new Date().toISOString(),
    edited_at: null,
  };
  const edits: { ifMatch: string | null; body: unknown }[] = [];

  function edit(statuses: number[]) {
    edits.length = 0;
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url: string, init?: RequestInit) => {
        if (url === '/bff/session') return Response.json({ user_id: 'u-1', age_band: '18_plus' });
        if (url === '/bff/api/v1/config') {
          return Response.json({ flags: {}, values: { ...VALUES, 'comm.edit.window_minutes': 15 } });
        }
        edits.push({
          ifMatch: new Headers(init?.headers).get('If-Match'),
          body: JSON.parse(String(init?.body)),
        });
        const status = statuses.shift() ?? 500;
        const body = status === 412 ? { error: { code: 'PRECONDITION_FAILED' } } : {};
        return Response.json(body, { status });
      }),
    );
  }

  it('lets the author edit within the window, sending the version it opened on', async () => {
    edit([200]);
    show(<CommentTile comment={mine} />);
    fireEvent.click(await screen.findByRole('button', { name: 'Sửa' }));
    const field = screen.getByRole('textbox', { name: 'Sửa bình luận' });
    fireEvent.change(field, { target: { value: 'Hàng thủ chơi rất chắc' } });
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }));
    await waitFor(() => expect(screen.queryByRole('textbox')).not.toBeInTheDocument());
    expect(edits).toEqual([{ ifMatch: '"v2"', body: { body: 'Hàng thủ chơi rất chắc' } }]);
  });

  it('says so when the comment changed elsewhere, and keeps the editor open', async () => {
    edit([412]);
    show(<CommentTile comment={mine} />);
    fireEvent.click(await screen.findByRole('button', { name: 'Sửa' }));
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }));
    expect(await screen.findByText(/Nội dung vừa thay đổi ở nơi khác/)).toBeInTheDocument();
    expect(screen.getByRole('textbox', { name: 'Sửa bình luận' })).toBeInTheDocument();
  });

  it('offers no edit after the window, and opens who liked a liked comment', async () => {
    edit([]);
    const old = { ...mine, created_at: new Date(Date.now() - 3_600_000).toISOString() };
    show(<CommentTile comment={old} />);
    expect(await screen.findByRole('link', { name: 'Người đã thích' })).toHaveAttribute(
      'href',
      '/likes/comment/c-2',
    );
    await waitFor(() => expect(screen.getByRole('button', { name: 'Xóa' })).toBeInTheDocument());
    expect(screen.queryByRole('button', { name: 'Sửa' })).not.toBeInTheDocument();
  });
});
