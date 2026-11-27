import { useTranslations } from 'next-intl';

export type Environment = 'local' | 'ci' | 'staging' | 'production';

export function environmentOf(value: string | undefined): Environment {
  return value === 'staging' || value === 'production' || value === 'ci' ? value : 'local';
}

/** The fixed banner of every admin screen that says which environment this is (19.5). */
export function EnvBanner({ environment }: { environment: Environment }) {
  const t = useTranslations('environment');
  return (
    <div role="banner" data-environment={environment} className={`env-banner env-${environment}`}>
      {t(environment)}
    </div>
  );
}
