'use client';

import { ApiError, setHooks } from '@hangmu/api-fetch';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { type ReactNode, useState } from 'react';

import { askStepUp, StepUpDialog } from '@/components/auth/step-up';
import { touched } from '@/lib/session-clock';

/** The session ended: back to ADM-01, which says so (19.5). A full load, so nothing of the old
 * session stays in memory, and it replaces the page, so Back does not return to it. */
export function signInAgain(): void {
  window.location.replace('/sign-in?expired=1');
}

if (typeof window !== 'undefined') {
  setHooks({ expired: signInAgain, active: touched, stepUp: askStepUp });
}

/** A refused request is not tried again; the network gets one more chance. */
function retry(failures: number, error: Error): boolean {
  return failures < 1 && !(error instanceof ApiError && error.status < 500);
}

export function Providers({ children }: { children: ReactNode }) {
  // No refetch on focus, on reconnect or on a timer: a call nobody made would keep an idle
  // session alive (S5).
  const [client] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: { retry, refetchOnWindowFocus: false, refetchOnReconnect: false },
          mutations: { retry: false },
        },
      }),
  );
  return (
    <QueryClientProvider client={client}>
      {children}
      <StepUpDialog />
    </QueryClientProvider>
  );
}
