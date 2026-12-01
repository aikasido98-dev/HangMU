import { setHooks } from '@hangmu/api-fetch';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import messages from '../../../messages/vi.json';
import { PostEditor } from './post-editor';

const router = { replace: vi.fn(), back: vi.fn() };
vi.mock('next/navigation', () => ({ useRouter: () => router }));
const sent: { url: string; init?: RequestInit }[] = [];

beforeEach(() => {
  sent.length = 0;
  setHooks({ cookies: () => '__Host-hm_csrf=tok' });
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url: string, init?: RequestInit) => {
      if (url === '/bff/session') return Response.json({ user_id: 'u-1', age_band: '13_15' });
      if (url === '/bff/api/v1/config') {
        return Response.json({ flags: {}, values: { 'comm.post.max_chars': 5000 } });
      }
      sent.push({ url, init });
      return new Response(JSON.stringify({ id: 'p-9' }), { status: 201 });
    }),
  );
});

afterEach(() => vi.unstubAllGlobals());

describe('PostEditor, COMM-02 (12.5)', () => {
  it('posts once per intent, then opens the new post; 13–15 is told it waits (R40)', async () => {
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={client}>
        <NextIntlClientProvider locale="vi" messages={messages}>
          <PostEditor />
        </NextIntlClientProvider>
      </QueryClientProvider>,
    );
    const field = await screen.findByRole('textbox', { name: 'Bạn đang nghĩ gì về United?' });
    expect(screen.getByText(/được kiểm duyệt trước khi hiển thị/)).toBeInTheDocument();
    fireEvent.change(field, { target: { value: 'Trận đấu tuyệt vời' } });
    fireEvent.click(screen.getByRole('button', { name: 'Đăng' }));
    await waitFor(() => expect(router.replace).toHaveBeenCalledWith('/post/p-9'));
    const post = sent.find((call) => call.url === '/bff/api/v1/posts')!;
    expect(JSON.parse(String(post.init?.body))).toEqual({
      body: 'Trận đấu tuyệt vời',
      mention_user_ids: [],
    });
    expect(new Headers(post.init?.headers).get('Idempotency-Key')).toMatch(/^[0-9a-f-]{36}$/);
  });
});
