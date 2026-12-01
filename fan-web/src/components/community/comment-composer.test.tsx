import { setHooks } from '@hangmu/api-fetch';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import messages from '../../../messages/vi.json';
import { CommentComposer } from './comment-composer';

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

describe('CommentComposer (12.5, HM-COMM-109, DEC-066 item 1)', () => {
  it('keeps the text and the key after a lost answer, and sends again with the same key', async () => {
    api([new TypeError('offline'), 201]);
    show(<CommentComposer postId="p-1" />);
    const field = await screen.findByRole('textbox', { name: 'Viết bình luận…' });
    fireEvent.change(field, { target: { value: 'Đồng ý!' } });
    fireEvent.click(screen.getByRole('button', { name: 'Gửi' }));
    await waitFor(() => expect(sent).toHaveLength(1));
    expect(await screen.findByRole('alert')).toBeInTheDocument();
    expect(field).toHaveValue('Đồng ý!');
    fireEvent.click(screen.getByRole('button', { name: 'Gửi' }));
    await waitFor(() => expect(field).toHaveValue(''));
    expect(sent[1]!.key).toBe(sent[0]!.key);
  });

  it('starts a reply with "@name " picked as a mention (DEC-066 item 5)', async () => {
    api([201]);
    show(<CommentComposer postId="p-1" parentId="c-1" replyTo={{ nickname: 'bao', id: 'u-2' }} />);
    const field = await screen.findByRole('textbox', { name: 'Viết trả lời…' });
    expect(field).toHaveValue('@bao ');
    fireEvent.change(field, { target: { value: '@bao đúng rồi' } });
    fireEvent.click(screen.getByRole('button', { name: 'Gửi' }));
    await waitFor(() => expect(sent).toHaveLength(1));
    expect(sent[0]!.body).toMatchObject({ parent_comment_id: 'c-1', mention_user_ids: ['u-2'] });
  });
});
