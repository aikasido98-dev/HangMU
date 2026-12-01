'use client';

import { nicknameAvailability, updateMe } from '@hangmu/api-client/endpoints/profile/profile';
import { useTranslations } from 'next-intl';
import { type FormEvent, useEffect, useState } from 'react';

import { AuthFrame } from '@/components/auth-frame';
import { ProblemText } from '@/components/problem-text';
import { ok } from '@/lib/answer';
import { useClientValue } from '@/lib/client-config';
import { nicknameProblem } from '@/lib/nickname';
import { renewSession, useGoOn, useStepGuard } from '@/lib/step';

const CHECK_AFTER_MS = 400;

/** AUTH-03 (HM-AUTH-009): the nickname that ends onboarding. The server says only yes or no,
 * never why (11 §11.6). The account is then active, so the session gets new tokens (ASM-395). */
export default function Nickname() {
  useStepGuard('nickname');
  const t = useTranslations('onboarding');
  const errors = useTranslations('errors');
  const goOn = useGoOn();
  const min = useClientValue('prof.nickname.min_chars');
  const max = useClientValue('prof.nickname.max_chars');
  const [name, setName] = useState('');
  const [free, setFree] = useState<boolean | null>(null);
  const [problem, setProblem] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const local = min !== undefined && max !== undefined ? nicknameProblem(name, min, max) : null;

  useEffect(() => {
    if (!name || local || min === undefined) return;
    let gone = false;
    const timer = setTimeout(async () => {
      try {
        const answer = ok(await nicknameAvailability({ nickname: name }));
        if (!gone) setFree(answer.available);
      } catch {
        if (!gone) setFree(null);
      }
    }, CHECK_AFTER_MS);
    return () => {
      gone = true;
      clearTimeout(timer);
    };
  }, [name, local, min]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (local || !name) return;
    setBusy(true);
    setProblem(null);
    try {
      await updateMe({ nickname: name }, { headers: { 'If-Match': '"v0"' } });
      await renewSession();
      await goOn();
    } catch (error) {
      setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  return (
    <AuthFrame title={t('nicknameTitle')}>
      <form onSubmit={submit} noValidate>
        <label className="field">
          <span>{t('nicknameLabel')}</span>
          <input
            name="nickname"
            autoComplete="nickname"
            autoCapitalize="none"
            value={name}
            onChange={(event) => {
              setName(event.target.value.trim());
              setFree(null);
            }}
            aria-invalid={!!local || free === false}
          />
          <span className="muted small">{t('nicknameHint')}</span>
          {name && local && <span className="error">{t(local)}</span>}
          {!local && free === true && <span className="ok">{t('nicknameFree')}</span>}
        </label>
        {!local && free === false && (
          <p role="alert" className="error">
            {errors('NICKNAME_UNAVAILABLE')}
          </p>
        )}
        <ProblemText error={problem} />
        <button
          type="submit"
          className="wide"
          disabled={busy || !!local || !name || free === false}
        >
          {t('continue')}
        </button>
      </form>
    </AuthFrame>
  );
}
