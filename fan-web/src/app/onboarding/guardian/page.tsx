'use client';

import { useTranslations } from 'next-intl';

import { AuthFrame } from '@/components/auth-frame';
import { useStepGuard } from '@/lib/step';

/** AUTH-15, the guardian of a child under 16 (HM-AUTH-503), comes with slice 17; until then the
 * account waits here and can do nothing else, as the server already enforces. */
export default function Guardian() {
  useStepGuard('guardian');
  const t = useTranslations('onboarding');
  return (
    <AuthFrame>
      <p>{t('comingNext')}</p>
    </AuthFrame>
  );
}
