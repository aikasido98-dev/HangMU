'use client';

import { logout } from '@hangmu/api-client/endpoints/auth/auth';

import { forgetDrafts } from './drafts';
import { forgetJourney } from './journey';

/** What stays on this browser goes with the session: drafts and the journey (DEC-065 item 15).
 * A full load follows, so nothing of the account stays in memory either. */
export async function leaveBrowser(to: string): Promise<void> {
  await forgetDrafts().catch(() => undefined);
  forgetJourney();
  window.location.replace(to);
}

/** "Đăng xuất" (HM-AUTH-012): the API ends this session, the BFF drops its cookie. */
export async function signOut(): Promise<void> {
  await logout().catch(() => undefined); // the BFF drops the cookie whatever the answer
  await leaveBrowser('/');
}
