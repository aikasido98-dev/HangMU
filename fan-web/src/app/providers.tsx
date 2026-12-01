'use client';

import { ApiError, setHooks } from '@hangmu/api-fetch';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { type ReactNode, useState } from 'react';

import { leaveBrowser } from '@/lib/sign-out';

if (typeof window !== 'undefined') {
  // A session that ended elsewhere (revoked, signed out on another device) leaves nothing of the
  // account on this browser and goes back to the welcome page (DEC-065 item 15).
  setHooks({ expired: () => void leaveBrowser('/welcome') });
}

/** A refused request (4xx) is never tried again; the network gets one more chance. A lesson of
 * the Flutter review: retrying a 404 kept a spinner on screen for half a minute. */
function retry(failures: number, error: Error): boolean {
  return failures < 1 && !(error instanceof ApiError && error.status < 500);
}

export function Providers({ children }: { children: ReactNode }) {
  const [client] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: { retry, refetchOnWindowFocus: false },
          mutations: { retry: false },
        },
      }),
  );
  return <QueryClientProvider client={client}>{children}</QueryClientProvider>;
}
