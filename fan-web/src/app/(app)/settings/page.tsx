'use client';

import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { useState } from 'react';

import { signOut } from '@/lib/sign-out';

/** Settings (AUTH-10 part, 11 §11.5): install the app, sign out (HM-AUTH-012) and the build's
 * version. Sessions and devices (AUTH-11), privacy and the account come with W2. */
export default function Settings() {
  const t = useTranslations('profile');
  const [leaving, setLeaving] = useState(false);
  return (
    <main className="page">
      <h1>{t('settingsTitle')}</h1>
      <section className="card">
        <p>
          <Link href="/install">{t('install')}</Link>
        </p>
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
