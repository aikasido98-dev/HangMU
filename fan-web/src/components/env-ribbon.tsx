import { useTranslations } from 'next-intl';

const SHOWN = ['local', 'ci', 'staging'] as const;
type Shown = (typeof SHOWN)[number];

/** A thin ribbon outside production, so nobody mistakes a test copy for the real one. */
export function EnvRibbon({ environment }: { environment: string | undefined }) {
  const t = useTranslations('environment');
  const name = environment ?? 'local';
  if (!SHOWN.includes(name as Shown)) return null;
  return (
    <div role="note" className="env-ribbon" data-environment={name}>
      {t(name as Shown)}
    </div>
  );
}
