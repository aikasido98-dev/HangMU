'use client';

import { staffSignIn, staffSignInOptions } from '@hangmu/api-client/endpoints/admin/admin';
import { useTranslations } from 'next-intl';
import { useState } from 'react';

import { ProblemNotice } from '@/components/problem-notice';
import { ok } from '@/lib/answer';
import { keyDeclined, touchKey } from '@/lib/key';

function go(url: string): void {
  window.location.replace(url);
}

/** ADM-01 (19.5): one button, "Đăng nhập bằng khóa bảo mật"; no password, SMS or TOTP path
 * (AC-ADM-03). The session token stays in the BFF's sealed cookie (DEC-067 item 3). A wrong key
 * and a lock of S7 show their strings; a closed prompt only asks to try again. After an ended
 * session the page says so. */
export function SignIn({ expired, navigate = go }: { expired: boolean; navigate?: (url: string) => void }) {
  const t = useTranslations('signIn');
  const [problem, setProblem] = useState<unknown>(null);
  const [declined, setDeclined] = useState(false);
  const [busy, setBusy] = useState(false);

  async function signIn() {
    setBusy(true);
    setProblem(null);
    setDeclined(false);
    try {
      const challenge = ok(await staffSignInOptions());
      const credential = await touchKey(challenge.public_key);
      await staffSignIn({ challenge_id: challenge.challenge_id, credential });
      navigate('/');
    } catch (error) {
      if (keyDeclined(error)) setDeclined(true);
      else setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth">
      <h1>{t('title')}</h1>
      {expired && <p role="status">{t('expired')}</p>}
      <p>{t('lead')}</p>
      <button type="button" onClick={signIn} disabled={busy}>
        {t('button')}
      </button>
      {declined && <p role="status">{t('declined')}</p>}
      {problem !== null && <ProblemNotice error={problem} />}
    </main>
  );
}
