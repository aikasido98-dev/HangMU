'use client';

import Link from 'next/link';
import { useTranslations } from 'next-intl';

/** NAV-06 (HM-NAV-008): one message for content that does not exist, is blocked, private or
 * removed, so nothing tells them apart; and the way home. */
export function Denied() {
  const t = useTranslations('community');
  return (
    <main className="page">
      <section className="card empty">
        <p>{t('deniedGeneric')}</p>
        <Link href="/home" className="button secondary">
          {t('goHome')}
        </Link>
      </section>
    </main>
  );
}
