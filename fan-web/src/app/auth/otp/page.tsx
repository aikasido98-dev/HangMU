'use client';

import { resendOtp, verifyOtp } from '@hangmu/api-client/endpoints/auth/auth';
import { useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';
import { useEffect, useRef, useState, useSyncExternalStore } from 'react';

import { AuthFrame } from '@/components/auth-frame';
import { ProblemText } from '@/components/problem-text';
import { FILLED_BY_BFF, intentKey, ok } from '@/lib/answer';
import { useClientValue } from '@/lib/client-config';
import {
  type Challenge,
  loadChallenge,
  type NextStep,
  parseChallenge,
  pathOf,
  saveChallenge,
  storedChallenge,
} from '@/lib/journey';

const still = () => () => undefined; // sessionStorage does not tell; the page writes it itself

/** AUTH-05 (10 §10.5): the code, filled from the SMS by the browser (`one-time-code`, CR-295), a
 * countdown before "Gửi lại mã", and "Đổi số". A full code is checked at once. */
export default function Otp() {
  const t = useTranslations('auth');
  const router = useRouter();
  const length = useClientValue('auth.otp.length');
  const minutes = useClientValue('deeplink.pending_route_ttl_minutes');
  const kept = useSyncExternalStore(still, storedChallenge, () => null);
  const [renewed, setRenewed] = useState<Challenge | null>(null);
  const challenge = renewed ?? parseChallenge(kept);
  const [code, setCode] = useState('');
  const [problem, setProblem] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const [now, setNow] = useState(() => Date.now());
  const resendKey = useRef<string | null>(null);

  useEffect(() => {
    if (!loadChallenge()) router.replace('/auth/phone');
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, [router]);

  async function verify(typed: string) {
    if (!challenge || length === undefined) return;
    setBusy(true);
    setProblem(null);
    try {
      const device = { platform: 'web' as const, app_version: 'web' }; // the BFF fills it in
      const body = {
        challenge_id: challenge.id,
        code: typed,
        installation_id: FILLED_BY_BFF,
        device,
      };
      const done = ok(await verifyOtp(body));
      router.replace(pathOf(done.next_step as NextStep, minutes ?? 0));
    } catch (error) {
      setCode('');
      setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  async function resend() {
    if (!challenge) return;
    resendKey.current ??= intentKey();
    setProblem(null);
    try {
      const headers = { 'Idempotency-Key': resendKey.current };
      const next = ok(await resendOtp({ challenge_id: challenge.id }, { headers }));
      const fresh = {
        ...challenge,
        id: next.challenge_id,
        resendAt: Date.now() + next.resend_after_seconds * 1000,
      };
      saveChallenge(fresh);
      setRenewed(fresh);
      resendKey.current = null;
    } catch (error) {
      setProblem(error);
    }
  }

  if (!challenge || length === undefined) return null;
  const wait = Math.max(0, Math.ceil((challenge.resendAt - now) / 1000));
  return (
    <AuthFrame title={t('otpTitle')}>
      <p>{t('otpSentTo', { length, phone: challenge.phone })}</p>
      <label className="field">
        <span>{t('codeLabel')}</span>
        <input
          name="code"
          inputMode="numeric"
          autoComplete="one-time-code"
          maxLength={length}
          value={code}
          disabled={busy}
          autoFocus
          onChange={(event) => {
            const typed = event.target.value.replace(/\D/g, '').slice(0, length);
            setCode(typed);
            if (typed.length === length) void verify(typed);
          }}
        />
      </label>
      <ProblemText error={problem} />
      <p className="row">
        <button type="button" className="secondary" disabled={wait > 0 || busy} onClick={resend}>
          {wait > 0 ? t('resendIn', { seconds: wait }) : t('resend')}
        </button>
        <button type="button" className="secondary" onClick={() => router.back()}>
          {t('changeNumber')}
        </button>
      </p>
    </AuthFrame>
  );
}
