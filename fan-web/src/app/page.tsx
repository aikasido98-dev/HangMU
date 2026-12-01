import Link from 'next/link';
import { useTranslations } from 'next-intl';

/** The landing of a visitor without a session (DEC-014 as changed by CR-295): join, sign in, or
 * install. Every screen after sign-in arrives with its slice. */
export default function Landing() {
  const t = useTranslations();
  return (
    <main className="page">
      <section className="card">
        <h1>{t('landing.heading')}</h1>
        <p className="muted">{t('landing.lead')}</p>
        <p>
          <Link className="button" href="/welcome">
            {t('landing.start')}
          </Link>
        </p>
        <p>
          <Link href="/install">{t('landing.install')}</Link>
        </p>
      </section>
      <p className="muted">{t('app.unofficial')}</p>
    </main>
  );
}
