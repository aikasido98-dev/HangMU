'use client';

import { staffLogout } from '@hangmu/api-client/endpoints/admin/admin';
import type { StaffMe } from '@hangmu/api-client/model/index';
import { useTranslations } from 'next-intl';
import { useCallback, useState } from 'react';

import { SessionClock } from './session-clock';

interface Props {
  me: StaffMe;
  /** Full page loads, so nothing of the session stays in memory. */
  navigate?: (url: string) => void;
}

function go(url: string): void {
  window.location.replace(url);
}

/** Who is signed in, with which roles, and for how long (19.5); and the way out (ADM-01). */
export function StaffBar({ me, navigate = go }: Props) {
  const t = useTranslations('portal');
  const roles = useTranslations('roles');
  const [leaving, setLeaving] = useState(false);
  const ended = useCallback(() => navigate('/sign-in?expired=1'), [navigate]);

  async function signOut() {
    setLeaving(true);
    try {
      await staffLogout();
    } catch {
      // The BFF drops the cookie whatever the API answers.
    }
    navigate('/sign-in');
  }

  return (
    <header className="staff-bar">
      <span className="staff-name">{me.staff.display_name}</span>
      <span className="staff-roles">{me.roles.map((role) => roles(role)).join(', ')}</span>
      <SessionClock
        expiresAt={me.session_expires_at}
        idleSeconds={me.session_idle_seconds}
        onEnd={ended}
      />
      <button type="button" onClick={signOut} disabled={leaving}>
        {t('signOut')}
      </button>
    </header>
  );
}
