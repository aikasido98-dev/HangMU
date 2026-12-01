'use client';

import { setMyIdentity } from '@hangmu/api-client/endpoints/auth/auth';
import { useTranslations } from 'next-intl';
import { type FormEvent, useRef, useState } from 'react';

import { AuthFrame } from '@/components/auth-frame';
import { ProblemText } from '@/components/problem-text';
import { intentKey, ok } from '@/lib/answer';
import type { NextStep } from '@/lib/journey';
import { useGoOn, useStepGuard } from '@/lib/step';

/** AUTH-08 (10 §10.5, HM-AUTH-501): full name and date of birth, before any profile data. No
 * default value and no age threshold on screen; the server decides the next step (HM-AUTH-503). */
export default function Identity() {
  useStepGuard('dob');
  const t = useTranslations('onboarding');
  const goOn = useGoOn();
  const [name, setName] = useState('');
  const [born, setBorn] = useState('');
  const [missing, setMissing] = useState<{ name: boolean; born: boolean } | null>(null);
  const [problem, setProblem] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const key = useRef(intentKey());

  async function submit(event: FormEvent) {
    event.preventDefault();
    const gaps = { name: !name.trim(), born: !born };
    setMissing(gaps);
    if (gaps.name || gaps.born) return;
    setBusy(true);
    setProblem(null);
    try {
      const body = { full_name: name.trim(), birth_date: born };
      const done = ok(await setMyIdentity(body, { headers: { 'Idempotency-Key': key.current } }));
      await goOn(done.next_step as NextStep);
    } catch (error) {
      setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  return (
    <AuthFrame title={t('identityTitle')}>
      <p className="muted">{t('identityWhy')}</p>
      <form onSubmit={submit} noValidate>
        <label className="field">
          <span>{t('fullName')}</span>
          <input
            name="full_name"
            autoComplete="name"
            maxLength={100}
            value={name}
            onChange={(event) => setName(event.target.value)}
            aria-invalid={missing?.name}
          />
          {missing?.name && <span className="error">{t('requiredField')}</span>}
        </label>
        <label className="field">
          <span>{t('birthDate')}</span>
          <input
            name="birth_date"
            type="date"
            autoComplete="bday"
            value={born}
            onChange={(event) => setBorn(event.target.value)}
            aria-invalid={missing?.born}
          />
          {missing?.born && <span className="error">{t('requiredField')}</span>}
        </label>
        <ProblemText error={problem} />
        <button type="submit" className="wide" disabled={busy}>
          {t('continue')}
        </button>
      </form>
    </AuthFrame>
  );
}
