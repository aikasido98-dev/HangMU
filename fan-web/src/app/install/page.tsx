import { useTranslations } from 'next-intl';

import { InstallButton } from '@/components/pwa/install-button';

/** How to put Hang MU on the home screen (ADR-013 item 3). iOS has no install button for web
 * apps, so its steps are written out. */
export default function Install() {
  const t = useTranslations('pwa');
  return (
    <main className="page">
      <section className="card">
        <h1>{t('installGuideTitle')}</h1>
        <InstallButton />
        <ul>
          <li>{t('installGuideIos')}</li>
          <li>{t('installGuideAndroid')}</li>
          <li>{t('installGuideDesktop')}</li>
        </ul>
      </section>
    </main>
  );
}
