'use client';

import { confirmOwner } from '@hangmu/api-client/endpoints/auth/auth';
import { useReadMe } from '@hangmu/api-client/endpoints/profile/profile';
import { useTranslations } from 'next-intl';
import { useRef, useState } from 'react';

import { AuthFrame } from '@/components/auth-frame';
import { ProblemText } from '@/components/problem-text';
import { intentKey, ok } from '@/lib/answer';
import { renewSession, useGoOn, useStepGuard } from '@/lib/step';

/** AUTH-13 (HM-AUTH-016): a number the carrier gave out again, on a browser that never signed in
 * to that account. Either answer is followed by new tokens, which sign in to the right account
 * (ASM-400). */
export default function Owner() {
  useStepGuard('confirm_owner');
  const t = useTranslations('onboarding');
  const goOn = useGoOn();
  const me = useReadMe();
  const [problem, setProblem] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const key = useRef(intentKey());

  async function decide(decision: 'mine' | 'not_mine') {
    setBusy(true);
    setProblem(null);
    try {
      await confirmOwner({ decision }, { headers: { 'Idempotency-Key': key.current } });
      await renewSession();
      await goOn();
    } catch (error) {
      setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  const nickname = me.data ? ok(me.data).nickname : null;
  return (
    <AuthFrame title={t('ownerTitle')}>
      <p>{t('ownerQuestion')}</p>
      {nickname && <p className="nickname">@{nickname}</p>}
      <ProblemText error={problem} />
      <p className="row">
        <button type="button" disabled={busy} onClick={() => decide('mine')}>
          {t('ownerMine')}
        </button>
        <button
          type="button"
          className="secondary"
          disabled={busy}
          onClick={() => decide('not_mine')}
        >
          {t('ownerNotMine')}
        </button>
      </p>
    </AuthFrame>
  );
}
