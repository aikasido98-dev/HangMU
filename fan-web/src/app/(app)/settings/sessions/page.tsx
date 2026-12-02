'use client';

import {
  endMySession,
  endMySessions,
  useListMySessions,
} from '@hangmu/api-client/endpoints/auth/auth';
import { useTranslations } from 'next-intl';
import { useState } from 'react';

import { Confirm } from '@/components/confirm';
import { ProblemText } from '@/components/problem-text';
import { ok } from '@/lib/answer';
import { signOut } from '@/lib/sign-out';
import { ago } from '@/lib/time';

type Asking = { id: string; current: boolean } | 'others' | null;

/** "Hoạt động 5 phút trước": when a session was last used (P-E §E.10 times; no place, P-E). */
function useLastActive() {
  const t = useTranslations('account');
  return (at: string) => {
    const when = ago(at);
    if (when.key === 'date') return t('activeOn', { date: when.text });
    if (when.key === 'justNow') return t('activeNow');
    if (when.key === 'yesterday') return t('activeYesterday');
    return t(when.key === 'minutesAgo' ? 'activeMinutes' : 'activeHours', { n: when.n });
  };
}

/** AUTH-11 (10 §10.5, P-E E.3): the sessions of my account, last used first, with "Thiết bị
 * này"; ending one, or every other, after a confirmation (HM-AUTH-012, AC-AUTH-03). Ending the
 * session of this browser is signing out. */
export default function Sessions() {
  const t = useTranslations('account');
  const lastActive = useLastActive();
  const sessions = useListMySessions();
  const [asking, setAsking] = useState<Asking>(null);
  const [problem, setProblem] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);

  async function end() {
    setBusy(true);
    setProblem(null);
    try {
      if (asking === 'others') await endMySessions({ scope: 'others' });
      else if (asking?.current) return await signOut();
      else if (asking) await endMySession(asking.id);
      setAsking(null);
      await sessions.refetch();
    } catch (error) {
      setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  if (sessions.isError) return <ProblemText error={sessions.error} />;
  if (!sessions.data) return <p className="page muted">{t('loading')}</p>;
  const rows = ok(sessions.data).data;
  return (
    <main className="page">
      <h1>{t('sessionsTitle')}</h1>
      <ul className="card list">
        {rows.map((row) => (
          <li key={row.id} className="row spread">
            <span>
              <strong>{row.device_model ?? t(`platform_${row.platform}`)}</strong>
              {row.current && <span className="badge">{t('thisDevice')}</span>}
              <br />
              <span className="muted small">
                {t(`platform_${row.platform}`)} · {lastActive(row.last_seen_at)}
              </span>
            </span>
            <button
              type="button"
              className="secondary"
              onClick={() => setAsking({ id: row.id, current: row.current })}
            >
              {t('signOutDevice')}
            </button>
          </li>
        ))}
      </ul>
      {rows.some((row) => !row.current) ? (
        <button type="button" className="secondary wide" onClick={() => setAsking('others')}>
          {t('signOutOthers')}
        </button>
      ) : (
        <p className="muted">{t('noOtherSessions')}</p>
      )}
      <ProblemText error={problem} />
      {asking && (
        <Confirm
          question={t(asking === 'others' ? 'signOutOthersQuestion' : 'signOutDeviceQuestion')}
          effect={t('signOutEffect')}
          cancel={t('cancel')}
          confirm={t('signOutDevice')}
          busy={busy}
          onCancel={() => setAsking(null)}
          onConfirm={end}
        />
      )}
    </main>
  );
}
