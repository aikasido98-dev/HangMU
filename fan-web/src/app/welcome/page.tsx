import Link from 'next/link';
import { getTranslations } from 'next-intl/server';

import { AuthFrame } from '@/components/auth-frame';

import { StartButton } from './start-button';

/** AUTH-01 (10 §10.5): the wordmark, one line, "Bắt đầu", the three legal links and the
 * notice that Hang MU is not the club's. `next` is the page the visitor was opening
 * (HM-NAV-007). */
export default async function Welcome({ searchParams }: PageProps<'/welcome'>) {
  const { next } = await searchParams;
  const t = await getTranslations('welcome');
  return (
    <AuthFrame>
      <p className="wordmark">Hang MU</p>
      <p>{t('line')}</p>
      <StartButton next={typeof next === 'string' ? next : null} label={t('start')} />
      <nav className="legal-links" aria-label={t('terms')}>
        <Link href="/legal/terms">{t('terms')}</Link>
        <Link href="/legal/privacy">{t('privacy')}</Link>
        <Link href="/legal/community-standards">{t('communityStandards')}</Link>
      </nav>
      <p className="muted small">{t('notAffiliated')}</p>
    </AuthFrame>
  );
}
