import { useTranslations } from 'next-intl';

import { RetryButton } from './retry-button';

/** What the service worker shows when a page cannot be reached (ADR-013 item 3, P-E NAV-02). */
export default function Offline() {
  const t = useTranslations('offline');
  return (
    <main className="page">
      <section className="card">
        <h1>{t('title')}</h1>
        <p className="muted">{t('body')}</p>
        <RetryButton label={t('retry')} />
      </section>
    </main>
  );
}
