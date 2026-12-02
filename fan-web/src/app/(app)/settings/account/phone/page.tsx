'use client';

import {
  getReadMyAccountQueryKey,
  startPhoneChange,
  verifyPhoneChange,
} from '@hangmu/api-client/endpoints/auth/auth';
import type { PhoneChangePair } from '@hangmu/api-client/model/phoneChangePair';
import { useQueryClient } from '@tanstack/react-query';
import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { type FormEvent, useEffect, useRef, useState } from 'react';

import { ProblemText } from '@/components/problem-text';
import { intentKey, ok } from '@/lib/answer';
import { useClientValue } from '@/lib/client-config';
import { nationalDigits } from '@/lib/phone';

/** One Idempotency-Key per content: a retry of the same send reuses it, a change makes a new one. */
function useIntent() {
  const intent = useRef<{ sent: string; key: string } | null>(null);
  return (sent: string) => {
    if (intent.current?.sent !== sent) intent.current = { sent, key: intentKey() };
    return { 'Idempotency-Key': intent.current.key };
  };
}

/** AUTH-14 (10 §10.5, HM-AUTH-015): the new number, then a code sent to it and one sent to the
 * current number, both needed. A number that belongs to someone else gets the same answer as a
 * wrong one (TC-AUTH-011). On success every other session ends (`phone_changed`). */
export default function PhoneChange() {
  const t = useTranslations('account');
  const auth = useTranslations('auth');
  const client = useQueryClient();
  const length = useClientValue('auth.otp.length');
  const keyFor = useIntent();
  const [phone, setPhone] = useState('');
  const [invalid, setInvalid] = useState(false);
  const [sent, setSent] = useState<{ ids: PhoneChangePair; resendAt: number } | null>(null);
  const [codes, setCodes] = useState({ new: '', old: '' });
  const [now, setNow] = useState(() => Date.now());
  const [done, setDone] = useState(false);
  const [problem, setProblem] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, []);

  async function send(event?: FormEvent) {
    event?.preventDefault();
    const digits = nationalDigits(phone);
    setInvalid(digits === null);
    setProblem(null);
    if (digits === null) return;
    setBusy(true);
    try {
      const headers = keyFor(`start|${digits}|${sent?.resendAt ?? 0}`);
      const answer = ok(await startPhoneChange({ new_phone: `+84${digits}` }, { headers }));
      setSent({ ids: answer.challenge_ids, resendAt: Date.now() + answer.resend_after_seconds * 1000 });
      setCodes({ new: '', old: '' });
    } catch (error) {
      setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  async function verify(event: FormEvent) {
    event.preventDefault();
    if (!sent) return;
    setBusy(true);
    setProblem(null);
    try {
      const headers = keyFor(`verify|${sent.ids.new}|${codes.new}|${codes.old}`);
      await verifyPhoneChange({ challenge_ids: sent.ids, codes }, { headers });
      await client.invalidateQueries({ queryKey: getReadMyAccountQueryKey() });
      setDone(true);
    } catch (error) {
      setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  if (done) {
    return (
      <main className="page">
        <section className="card">
          <p role="status">{t('phoneChanged')}</p>
          <Link href="/settings/account" className="button secondary">
            {t('backToAccount')}
          </Link>
        </section>
      </main>
    );
  }

  const wait = sent ? Math.max(0, Math.ceil((sent.resendAt - now) / 1000)) : 0;
  const code = (which: 'new' | 'old') => (
    <label className="field">
      <span>{t(which === 'new' ? 'codeNew' : 'codeOld')}</span>
      <input
        name={`code_${which}`}
        inputMode="numeric"
        autoComplete="one-time-code"
        maxLength={length}
        value={codes[which]}
        onChange={(event) => {
          const typed = event.target.value.replace(/\D/g, '').slice(0, length);
          setCodes((before) => ({ ...before, [which]: typed }));
        }}
      />
    </label>
  );
  return (
    <main className="page">
      <h1>{t('changePhoneTitle')}</h1>
      <form className="card" onSubmit={send} noValidate>
        <label className="field">
          <span>{t('newPhone')}</span>
          <span className="prefixed">
            <span aria-hidden="true">+84</span>
            <input
              name="phone"
              type="tel"
              inputMode="tel"
              autoComplete="tel-national"
              value={phone}
              disabled={sent !== null}
              onChange={(event) => setPhone(event.target.value)}
              aria-invalid={invalid}
            />
          </span>
          {invalid && <span className="error">{auth('phoneInvalid')}</span>}
        </label>
        {!sent && (
          <button type="submit" className="wide" disabled={busy}>
            {t('sendCodes')}
          </button>
        )}
      </form>
      {sent && (
        <form className="card" onSubmit={verify} noValidate>
          <p>{t('codesSent')}</p>
          {code('new')}
          {code('old')}
          <button
            type="submit"
            className="wide"
            disabled={busy || !length || codes.new.length < length || codes.old.length < length}
          >
            {t('confirmChange')}
          </button>
          <button type="button" className="secondary" disabled={busy || wait > 0} onClick={() => send()}>
            {wait > 0 ? auth('resendIn', { seconds: wait }) : auth('resend')}
          </button>
        </form>
      )}
      <ProblemText error={problem} />
      <p className="muted small">{t('oldPhoneLost')}</p>
    </main>
  );
}
