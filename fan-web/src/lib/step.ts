'use client';

import { readMe } from '@hangmu/api-client/endpoints/profile/profile';
import { useRouter } from 'next/navigation';
import { useCallback, useEffect } from 'react';

import { ok } from './answer';
import { useClientValue } from './client-config';
import { type NextStep, pathOf } from './journey';

/** The onboarding step comes from the server, never from the page: opened on the wrong step,
 * or reopened later, the page goes to the first step not done yet (HM-UX-006). */
export function useStepGuard(expected: NextStep): void {
  const router = useRouter();
  const minutes = useClientValue('deeplink.pending_route_ttl_minutes');
  useEffect(() => {
    if (minutes === undefined) return;
    let gone = false;
    void readMe()
      .then((answer) => {
        const step = ok(answer).next_step as NextStep;
        if (!gone && step !== expected) router.replace(pathOf(step, minutes));
      })
      .catch(() => undefined); // the page shows its own errors when it acts
    return () => {
      gone = true;
    };
  }, [expected, minutes, router]);
}

/** After a step: ask the server what comes next and go there (10 §10.3 mục 1, ASM-395). */
export function useGoOn(): (step?: NextStep) => Promise<void> {
  const router = useRouter();
  const minutes = useClientValue('deeplink.pending_route_ttl_minutes');
  return useCallback(
    async (step?: NextStep) => {
      const next = step ?? (ok(await readMe()).next_step as NextStep);
      router.replace(pathOf(next, minutes ?? 0));
    },
    [minutes, router],
  );
}

/** New tokens after a step that changes the session's scope (src/bff/forward.ts renewNow). */
export async function renewSession(): Promise<void> {
  const csrf = document.cookie.match(/(?:^|; )__Host-hm_csrf=([^;]*)/)?.[1] ?? '';
  const answer = await fetch('/bff/session/renew', {
    method: 'POST',
    headers: { 'X-CSRF-Token': csrf },
    credentials: 'same-origin',
  });
  if (!answer.ok) throw new Error(`renew ${answer.status}`);
}
