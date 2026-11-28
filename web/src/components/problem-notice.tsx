'use client';

import { useTranslations } from 'next-intl';

import { problemOf } from '@/lib/problem';

/** A failed call (19.5): its string, the support code, and "Thử lại" when trying again is safe. */
export function ProblemNotice({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const t = useTranslations();
  const problem = problemOf(error);
  return (
    <div role="alert" className="problem">
      <p>{t(problem.key, problem.values)}</p>
      {problem.supportCode && (
        <p className="support-code">{t('portal.supportCode', { code: problem.supportCode })}</p>
      )}
      {onRetry && (
        <button type="button" onClick={onRetry}>
          {t('portal.retry')}
        </button>
      )}
    </div>
  );
}
