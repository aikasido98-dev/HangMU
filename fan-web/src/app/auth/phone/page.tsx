'use client';

import { startOtp } from '@hangmu/api-client/endpoints/auth/auth';
import { useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';
import { type FormEvent, useRef, useState } from 'react';

import { AuthFrame } from '@/components/auth-frame';
import { ProblemText } from '@/components/problem-text';
import { FILLED_BY_BFF, intentKey, ok } from '@/lib/answer';
import { saveChallenge } from '@/lib/journey';
import { nationalDigits } from '@/lib/phone';

/** AUTH-02 (10 §10.5): the number after a fixed +84 and the invite code of the closed beta. One
 * call for sign-up and sign-in (HM-AUTH-001); the answer is the same either way (HM-AUTH-003). */
export default function Phone() {
  const t = useTranslations('auth');
  const router = useRouter();
  const [phone, setPhone] = useState('');
  const [invite, setInvite] = useState('');
  const [invalid, setInvalid] = useState(false);
  const [problem, setProblem] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const intent = useRef<{ sent: string; key: string } | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const digits = nationalDigits(phone);
    setInvalid(digits === null);
    setProblem(null);
    if (digits === null) return;
    const sent = `${digits}|${invite.trim()}`;
    if (intent.current?.sent !== sent) intent.current = { sent, key: intentKey() };
    setBusy(true);
    try {
      const body = {
        phone: `+84${digits}`,
        installation_id: FILLED_BY_BFF,
        ...(invite.trim() ? { invite_code: invite.trim() } : {}),
      };
      const headers = { 'Idempotency-Key': intent.current.key };
      const challenge = ok(await startOtp(body, { headers }));
      const resendAt = Date.now() + challenge.resend_after_seconds * 1000;
      saveChallenge({ phone: `+84 ${digits}`, id: challenge.challenge_id, resendAt });
      router.push('/auth/otp');
    } catch (error) {
      setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  return (
    <AuthFrame title={t('phoneTitle')}>
      <form onSubmit={submit} noValidate>
        <label className="field">
          <span>{t('phoneLabel')}</span>
          <span className="prefixed">
            <span aria-hidden="true">+84</span>
            <input
              name="phone"
              type="tel"
              inputMode="tel"
              autoComplete="tel-national"
              value={phone}
              onChange={(event) => setPhone(event.target.value)}
              aria-invalid={invalid}
              aria-describedby={invalid ? 'phone-error' : undefined}
            />
          </span>
          {invalid && (
            <span id="phone-error" className="error">
              {t('phoneInvalid')}
            </span>
          )}
        </label>
        <label className="field">
          <span>{t('inviteLabel')}</span>
          <input
            name="invite"
            autoCapitalize="characters"
            value={invite}
            onChange={(event) => setInvite(event.target.value)}
          />
        </label>
        <ProblemText error={problem} />
        <button type="submit" className="wide" disabled={busy}>
          {t('getCode')}
        </button>
      </form>
    </AuthFrame>
  );
}
