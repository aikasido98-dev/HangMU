import { useTranslations } from 'next-intl';

/** The portal's entry. Sign-in (ADM-01) and the screens of slice 03 come next (DEC-067). */
export default function Home() {
  const t = useTranslations('app');
  return (
    <main>
      <h1>{t('heading')}</h1>
    </main>
  );
}
