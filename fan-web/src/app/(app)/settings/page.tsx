'use client';

import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { useState } from 'react';

import { signOut } from '@/lib/sign-out';

/** PROF-05 (11 §11.5, P-E E.3): Tài khoản (AUTH-10), Quyền riêng tư (PRIV-01), the legal
 * documents (LEGAL-01, within two taps of PROF-01), installing the app (CR-295 CR295-W1), sign-out
 * (HM-AUTH-012) and the build's version. Notifications (NOTI-02), help (LEGAL-02) and appearance
 * (PROF-06) join with their screens. */
export default function Settings() {
  const t = useTranslations('profile');
  const account = useTranslations('account');
  const legal = useTranslations('legal');
  const privacy = useTranslations('privacy');
  const [leaving, setLeaving] = useState(false);
  return (
    <main className="page">
      <h1>{t('settingsTitle')}</h1>
      <nav className="card list" aria-label={t('settingsTitle')}>
        <Link href="/settings/account">{account('title')}</Link>
        <Link href="/settings/privacy">{privacy('title')}</Link>
        <Link href="/install">{t('install')}</Link>
      </nav>
      <section className="card">
        <h2>{t('legalTitle')}</h2>
        <nav className="list" aria-label={t('legalTitle')}>
          <Link href="/legal/terms">{legal('terms')}</Link>
          <Link href="/legal/privacy">{legal('privacy')}</Link>
          <Link href="/legal/guidelines">{legal('guidelines')}</Link>
        </nav>
      </section>
      <section className="card">
        <button
          type="button"
          className="secondary"
          disabled={leaving}
          onClick={async () => {
            setLeaving(true);
            await signOut();
          }}
        >
          {t('signOut')}
        </button>
        <p className="muted small">
          {t('appVersion', { version: process.env.NEXT_PUBLIC_HM_APP_VERSION ?? '1.0.0' })}
        </p>
      </section>
    </main>
  );
}
