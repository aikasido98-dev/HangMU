'use client';

import { activateStaff, staffActivationOptions } from '@hangmu/api-client/endpoints/admin/admin';
import { useTranslations } from 'next-intl';
import { type FormEvent, useState } from 'react';

import { ProblemNotice } from '@/components/problem-notice';
import { ok } from '@/lib/answer';
import { keyDeclined, registerKey } from '@/lib/key';

const CODE = /^[A-Z0-9]{8}$/;

/** ADM-01, activation (19 S9, HM-ADM-201): the one-time link, the 8-character code the inviter
 * read out, then the company's security key is registered (a key that syncs is refused, S2). A
 * wrong code, an expired or used link answer ADM_INVITE_INVALID, whose string says to ask the
 * inviter; sending again after a success gets the same answer, so a used link leads to sign-in.
 * Declaring one's own app account (HM-ADM-513) waits for the staff screens of slice 03b. */
export function Activate({ token }: { token: string }) {
  const t = useTranslations('activate');
  const [code, setCode] = useState('');
  const [invalid, setInvalid] = useState(false);
  const [problem, setProblem] = useState<unknown>(null);
  const [declined, setDeclined] = useState(false);
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);

  async function activate(event: FormEvent) {
    event.preventDefault();
    const typed = code.replace(/\s/g, '').toUpperCase();
    setInvalid(!CODE.test(typed));
    setProblem(null);
    setDeclined(false);
    if (!CODE.test(typed)) return;
    setBusy(true);
    try {
      const challenge = ok(await staffActivationOptions({ token }));
      const attestation = await registerKey(challenge.public_key);
      const body = { token, activation_code: typed, challenge_id: challenge.challenge_id, attestation };
      await activateStaff(body);
      setDone(true);
    } catch (error) {
      if (keyDeclined(error)) setDeclined(true);
      else setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  if (done) {
    return (
      <main className="auth">
        <h1>{t('title')}</h1>
        <p role="status">{t('done')}</p>
        <a className="button" href="/sign-in">
          {t('signIn')}
        </a>
      </main>
    );
  }
  return (
    <main className="auth">
      <h1>{t('title')}</h1>
      <p>{t('lead')}</p>
      <form onSubmit={activate} noValidate>
        <label className="field">
          <span>{t('code')}</span>
          <input
            name="activation_code"
            autoComplete="off"
            autoCapitalize="characters"
            spellCheck={false}
            maxLength={9}
            value={code}
            aria-invalid={invalid}
            onChange={(event) => setCode(event.target.value)}
          />
          {invalid && <span className="error">{t('codeInvalid')}</span>}
        </label>
        <button type="submit" disabled={busy}>
          {t('button')}
        </button>
      </form>
      {declined && <p role="status">{t('declined')}</p>}
      {problem !== null && <ProblemNotice error={problem} />}
      {problem !== null && (
        <p>
          <a href="/sign-in">{t('signIn')}</a>
        </p>
      )}
    </main>
  );
}
