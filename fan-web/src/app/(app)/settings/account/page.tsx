'use client';

import { useReadMyAccount } from '@hangmu/api-client/endpoints/auth/auth';
import Link from 'next/link';
import { useTranslations } from 'next-intl';

import { ProblemText } from '@/components/problem-text';
import { ok } from '@/lib/answer';

/** AUTH-10 (10 §10.5): the number and the date of birth, both masked by the server (10 R8,
 * HM-AUTH-010), the way to change the number (AUTH-14) and to the sessions (AUTH-11). Export
 * (PRIV-04) and deletion (AUTH-12) come with the privacy slice, whose API they need. */
export default function Account() {
  const t = useTranslations('account');
  const account = useReadMyAccount();
  if (account.isError) return <ProblemText error={account.error} />;
  if (!account.data) return <p className="page muted">{t('loading')}</p>;
  const me = ok(account.data);
  return (
    <main className="page">
      <h1>{t('title')}</h1>
      <section className="card">
        <p className="row spread">
          <span className="muted">{t('phone')}</span>
          <span>{me.phone_masked ?? '—'}</span>
        </p>
        <p className="row spread">
          <span className="muted">{t('birthDate')}</span>
          <span>{me.birth_date_masked ?? '—'}</span>
        </p>
        {me.deletion_scheduled_for && (
          <p role="status">
            {t('deletionScheduled', {
              date: new Date(me.deletion_scheduled_for).toLocaleDateString('vi-VN'),
            })}
          </p>
        )}
      </section>
      <nav className="card list" aria-label={t('title')}>
        <Link href="/settings/account/phone">{t('changePhone')}</Link>
        <Link href="/settings/sessions">{t('sessionsTitle')}</Link>
      </nav>
    </main>
  );
}
