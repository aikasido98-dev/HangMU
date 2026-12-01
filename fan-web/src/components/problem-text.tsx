'use client';

import { useTranslations } from 'next-intl';

import { problemOf } from '@/lib/problem';

/** A failed call in words, with its support code (03 §3.2, HM-UX-002). */
export function ProblemText({ error }: { error: unknown }) {
  const t = useTranslations();
  if (!error) return null;
  const problem = problemOf(error);
  return (
    <p role="alert" className="error">
      {t(problem.key, problem.values)}
      {problem.supportCode && (
        <span className="muted small">
          {' '}
          {t('common.supportCode', { code: problem.supportCode })}
        </span>
      )}
    </p>
  );
}
