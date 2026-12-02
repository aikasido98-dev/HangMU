import { setHooks } from '@hangmu/api-fetch';
import type { Comment } from '@hangmu/api-client/model/index';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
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

